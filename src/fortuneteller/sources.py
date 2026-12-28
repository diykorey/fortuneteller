"""The outside sources: request each one's data and parse the reply into plain records.

FRED (``docs/steps/step-1-releases.md``): the CPI and jobs-report release histories, each value as
first published with its release date. Yahoo (``docs/steps/step-2-prices.md``): each instrument's
daily closes, by trading date in the exchange's own time zone. The Cleveland Fed: CPI nowcasts.
The Federal Reserve (``docs/steps/rung-1-more-events.md``): the days it announced its decisions.
Nothing here touches the database.
"""

from __future__ import annotations

import csv
import html
import io
import http.client
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from collections.abc import Callable, Iterable
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from email.utils import parsedate_to_datetime
from pathlib import Path
from time import sleep
from typing import Any
from zoneinfo import ZoneInfo

# Every US release time in this project is New York's, and most market closes.
NEW_YORK = ZoneInfo("America/New_York")
# The ECB's decisions and Europe's market closes.
FRANKFURT = ZoneInfo("Europe/Berlin")
# London's close, and the day Yahoo stamps on a currency pair's bar.
LONDON = ZoneInfo("Europe/London")
# The STOXX indices are computed in Zurich.
ZURICH = ZoneInfo("Europe/Zurich")
TOKYO = ZoneInfo("Asia/Tokyo")
# China's releases and Shanghai's close (docs/steps/china.md).
SHANGHAI = ZoneInfo("Asia/Shanghai")
# Bitcoin trades every hour of every day; Yahoo's daily bar is the UTC day.
UTC_ZONE = ZoneInfo("UTC")


# A reply that is not the expected JSON shape raises one of these while it is read.
MALFORMED_REPLY = (ValueError, KeyError, IndexError, TypeError)
# Network failures urllib does not wrap in URLError, e.g. a read that times out or a dropped reply.
NETWORK_FAILURE = (OSError, http.client.HTTPException)

# A source that fails for a minute is asked again (docs/steps/loop-nets.md): after a 5xx, a timeout
# or a broken connection, once after each wait, never past the seconds a process may wait in all.
RETRY_WAITS = (30, 90)
RETRY_BUDGET = 300
_waited = 0


def _ask(request: urllib.request.Request | str, timeout: float, source: str) -> bytes:
    """The body of the reply to ``request``. A 4xx, or a failure the budget leaves no wait for, is
    raised as urllib raised it, for the caller to word as its source's error."""
    global _waited
    for wait in (*RETRY_WAITS, None):
        try:
            with urllib.request.urlopen(request, timeout=timeout) as response:
                body: bytes = response.read()
                return body
        except NETWORK_FAILURE as exc:
            if isinstance(exc, urllib.error.HTTPError) and exc.code < 500:
                raise
            if wait is None or _waited + wait > RETRY_BUDGET:
                raise
            # The reason never quotes the failure's text, which may hold the URL and FRED's key.
            if isinstance(exc, urllib.error.HTTPError):
                reason = f"HTTP {exc.code}"
                exc.close()
            elif isinstance(exc, urllib.error.URLError) and isinstance(exc.reason, BaseException):
                reason = type(exc.reason).__name__
            else:
                reason = type(exc).__name__
        print(f"retrying {source} after {reason}, in {wait} s", file=sys.stderr)
        sleep(wait)
        _waited += wait
    raise AssertionError("unreachable: the last ask returns or raises")


# ONS (step 67, docs/steps/uk-food-basket.md)


ONS_SERIES_URL = "https://www.ons.gov.uk/economy/inflationandpriceindices/timeseries/{}/mm23/data"
ONS_MONTHS = ("JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC")


class OnsError(RuntimeError):
    """ONS gave no usable series."""


def fetch_ons_series(cdid: str, timeout: float = 30.0) -> bytes:
    """One series of ONS's consumer price dataset ``mm23``, as its time series page's JSON."""
    request = urllib.request.Request(
        ONS_SERIES_URL.format(cdid.lower()), headers={"User-Agent": "fortuneteller"}
    )
    try:
        return _ask(request, timeout, "ONS")
    except NETWORK_FAILURE as exc:
        raise OnsError(f"ONS {cdid}: {type(exc).__name__}") from None


def parse_ons_months(payload: bytes) -> list[DailyClosingPrice]:
    """The monthly values of an ONS series, the first of each month, oldest first; a month with no
    value is left out."""
    try:
        months = json.loads(payload)["months"]
    except (ValueError, KeyError, TypeError) as exc:
        raise OnsError(f"ONS: unreadable series ({type(exc).__name__})") from None
    out = []
    for m in months:
        year, name = str(m["date"]).split()
        if str(m.get("value") or "").strip():
            out.append(
                DailyClosingPrice(date(int(year), ONS_MONTHS.index(name) + 1, 1), float(m["value"]))
            )
    return sorted(out, key=lambda c: c.day)


# StatCan (step 68, docs/steps/canada-food-basket.md)


STATCAN_URL = "https://www150.statcan.gc.ca/t1/wds/rest/getDataFromVectorsAndLatestNPeriods"


class StatCanError(RuntimeError):
    """StatCan gave no usable series."""


def fetch_statcan_vectors(wanted: Iterable[tuple[str, int]], timeout: float = 60.0) -> bytes:
    """StatCan's latest months of many series in one reply; each is a vector such as v41690994,
    with how many of its latest months to send."""
    body = json.dumps([{"vectorId": int(v.lstrip("v")), "latestN": n} for v, n in wanted])
    request = urllib.request.Request(
        STATCAN_URL,
        data=body.encode(),
        headers={"User-Agent": "fortuneteller", "Content-Type": "application/json"},
    )
    try:
        return _ask(request, timeout, "StatCan")
    except NETWORK_FAILURE as exc:
        raise StatCanError(f"StatCan: {type(exc).__name__}") from None


def parse_statcan_vectors(payload: bytes) -> dict[str, list[DailyClosingPrice]]:
    """Each series StatCan answered, by its vector, its months oldest first; a month with no
    value is left out, and a series StatCan did not answer is missing."""
    try:
        answers = json.loads(payload)
        out: dict[str, list[DailyClosingPrice]] = {}
        for a in answers:
            if a.get("status") != "SUCCESS":
                continue
            months = [
                DailyClosingPrice(date.fromisoformat(p["refPer"]), float(p["value"]))
                for p in a["object"]["vectorDataPoint"]
                if p.get("value") is not None
            ]
            out[f"v{a['object']['vectorId']}"] = sorted(months, key=lambda c: c.day)
    except (ValueError, KeyError, TypeError, AttributeError) as exc:
        raise StatCanError(f"StatCan: unreadable reply ({type(exc).__name__})") from None
    return out


# Tankerkönig (step 92, docs/steps/germany-pump-today.md)

TANKERKOENIG_LIST_URL = "https://creativecommons.tankerkoenig.de/json/list.php"


class TankerkoenigError(RuntimeError):
    """Tankerkönig gave no reply; the message never holds the key."""


def fetch_tankerkoenig(lat: float, lng: float, rad: int, key: str, timeout: float = 30.0) -> bytes:
    """The stations within ``rad`` km of a point, with their prices, as Tankerkönig's JSON."""
    query = urllib.parse.urlencode(
        {"lat": lat, "lng": lng, "rad": rad, "sort": "dist", "type": "all", "apikey": key}
    )
    request = urllib.request.Request(
        f"{TANKERKOENIG_LIST_URL}?{query}", headers={"User-Agent": "fortuneteller"}
    )
    try:
        return _ask(request, timeout, "Tankerkönig")
    except NETWORK_FAILURE as exc:
        raise TankerkoenigError(f"Tankerkönig: {type(exc).__name__}") from None


# The OECD (step 69, docs/steps/germany-food-basket.md)


OECD_PRICES_URL = (
    "https://sdmx.oecd.org/public/rest/data/OECD.SDD.TPS,DSD_PRICES@DF_PRICES_ALL,1.0/"
)


class OecdError(RuntimeError):
    """The OECD gave no usable series."""


def fetch_oecd_prices(key: str, timeout: float = 90.0) -> bytes:
    """One series of the OECD's prices dataset as its CSV reply; ``key`` is its key, such as
    DEU.M.N.CPI.IX.CP01.N._Z for Germany's food and non-alcoholic beverages."""
    request = urllib.request.Request(
        f"{OECD_PRICES_URL}{key}?startPeriod=1950&format=csv",
        headers={"User-Agent": "fortuneteller"},
    )
    try:
        return _ask(request, timeout, "OECD")
    except NETWORK_FAILURE as exc:
        raise OecdError(f"OECD: {type(exc).__name__}") from None


def parse_oecd_months(payload: bytes) -> list[DailyClosingPrice]:
    """The months of an OECD CSV reply, oldest first; a month with no value is left out."""
    rows = payload.decode("utf-8-sig").splitlines()
    try:
        head = rows[0].split(",")
        when, value = head.index("TIME_PERIOD"), head.index("OBS_VALUE")
    except (IndexError, ValueError):
        raise OecdError("OECD: unreadable reply") from None
    out = []
    for row in rows[1:]:
        cells = row.split(",")
        try:
            out.append(
                DailyClosingPrice(date.fromisoformat(cells[when] + "-01"), float(cells[value]))
            )
        except (IndexError, ValueError):
            continue
    if not out:
        raise OecdError("OECD: no months in the reply")
    return sorted(out, key=lambda c: c.day)


# The Bundesbank (step 69, docs/steps/germany-food-basket.md)


BUNDESBANK_URL = "https://api.statistiken.bundesbank.de/rest/data/"


class BundesbankError(RuntimeError):
    """The Bundesbank gave no usable series."""


def fetch_bundesbank_series(key: str, timeout: float = 60.0) -> bytes:
    """One Bundesbank series as its CSV reply; ``key`` is its flow and key, such as
    BBDP1/M.DE.N.VPI.C.C2C011.I20.A."""
    request = urllib.request.Request(
        f"{BUNDESBANK_URL}{key}?format=csv&lang=en", headers={"User-Agent": "fortuneteller"}
    )
    try:
        return _ask(request, timeout, "Bundesbank")
    except NETWORK_FAILURE as exc:
        raise BundesbankError(f"Bundesbank: {type(exc).__name__}") from None


def parse_bundesbank_months(payload: bytes) -> list[DailyClosingPrice]:
    """The months of a Bundesbank CSV reply, oldest first; a month with no value, or one marked
    *Estimated value* (its early figure), is left out."""
    out = []
    for row in payload.decode("utf-8-sig").splitlines():
        cells = row.split(",")
        if len(cells) < 2 or not re.fullmatch(r"\d{4}-\d{2}", cells[0]):
            continue
        if not cells[1].strip() or (len(cells) > 2 and cells[2].strip()):
            continue
        try:
            out.append(DailyClosingPrice(date.fromisoformat(cells[0] + "-01"), float(cells[1])))
        except ValueError:
            continue
    if not out:
        raise BundesbankError("Bundesbank: no months in the reply")
    return sorted(out, key=lambda c: c.day)


# FRED


FRED_OBSERVATIONS_URL = "https://api.stlouisfed.org/fred/series/observations"
FRED_SERIES_URL = "https://api.stlouisfed.org/fred/series"
CPI_SERIES_ID = "CPIAUCSL"
CORE_CPI_SERIES_ID = "CPILFESL"
NFP_SERIES_ID = "PAYEMS"
RETAIL_SALES_SERIES_ID = "RSAFS"
CORE_PCE_SERIES_ID = "PCEPILFE"
GDP_SERIES_ID = "GDPC1"
MISSING_VALUE = "."

# FRED release dates checked against BLS and found wrong, by series and reference month. CPI: every
# date from 1994 matches BLS's release archive, and a sample of earlier years its printed schedules,
# except these. NFP: every date from 1994 matches BLS's release texts. Source beside each.
RELEASE_DATE_CORRECTIONS: dict[str, dict[date, date]] = {
    CPI_SERIES_ID: {
        # FRED: Sunday 1992-12-13. BLS: "November — December 11" (CPI Detailed Report, May 1992).
        date(1992, 11, 1): date(1992, 12, 11),
    },
}


@dataclass(frozen=True)
class FirstRelease:
    reference_month: date
    released: date
    value: float


class FredError(RuntimeError):
    pass


def _fred_get(
    api_key: str, params: dict[str, str], timeout: float, address: str = FRED_OBSERVATIONS_URL
) -> bytes:
    """One FRED request, observations unless another address is given; any failure becomes a
    ``FredError`` with the key redacted."""
    if not api_key:
        raise FredError("the FRED API key is empty")
    query = {**params, "api_key": api_key, "file_type": "json"}
    url = f"{address}?{urllib.parse.urlencode(query)}"
    try:
        return _ask(url, timeout, "FRED")
    except urllib.error.HTTPError as exc:
        # FRED echoes the request URL, key included, in its error body.
        detail = exc.read().decode("utf-8", errors="replace")
        message = f"FRED returned HTTP {exc.code}: {detail}".replace(api_key, "<redacted>")
        raise FredError(message) from None
    except urllib.error.URLError as exc:
        raise FredError(
            f"FRED request failed: {exc.reason}".replace(api_key, "<redacted>")
        ) from None
    except NETWORK_FAILURE as exc:
        raise FredError(f"FRED request failed: {exc}".replace(api_key, "<redacted>")) from None


def fetch_first_releases(
    api_key: str, series_id: str = CPI_SERIES_ID, timeout: float = 30.0
) -> bytes:
    """Return the raw FRED response: each month of a CPI series as first published, with its date."""
    params = {
        "series_id": series_id,
        # 4 = initial release only: per reference month, the value as first printed.
        "output_type": "4",
        "realtime_start": "1776-07-04",
        "realtime_end": "9999-12-31",
    }
    return _fred_get(api_key, params, timeout)


def fetch_vintages(api_key: str, series_id: str, timeout: float = 120.0) -> bytes:
    """Return the raw FRED response: every level of a series as it stood on each release day."""
    params = {
        "series_id": series_id,
        # 3 = new and revised: one column per release day, holding the months published that day.
        "output_type": "3",
        "realtime_start": "1776-07-04",
        "realtime_end": "9999-12-31",
    }
    return _fred_get(api_key, params, timeout)


def parse_vintages(payload: bytes, series_id: str) -> dict[date, dict[date, float]]:
    """Parse a FRED new-and-revised response: each month's levels, keyed by the day each came out.

    Columns are named ``<series_id>_YYYYMMDD``; an empty cell means the month was not published or
    revised that day.
    """
    prefix = f"{series_id}_"
    try:
        document: Any = json.loads(payload)
        observations: list[dict[str, str]] = document["observations"]
        if document["count"] != len(observations):
            raise FredError(f"FRED reported {document['count']} rows but sent {len(observations)}")
        return {
            date.fromisoformat(row["date"]): {
                datetime.strptime(column.removeprefix(prefix), "%Y%m%d").date(): float(value)
                for column, value in row.items()
                if column.startswith(prefix) and value != MISSING_VALUE
            }
            for row in observations
        }
    except MALFORMED_REPLY as exc:
        raise FredError(f"FRED sent an unexpected reply: {exc!r}") from None


def fetch_level_as_of(
    api_key: str, series_id: str, month: date, as_of: date, timeout: float = 30.0
) -> bytes:
    """Return the raw FRED response: one month's level as it stood on ``as_of``."""
    params = {
        "series_id": series_id,
        "observation_start": month.isoformat(),
        "observation_end": month.isoformat(),
        "realtime_start": as_of.isoformat(),
        "realtime_end": as_of.isoformat(),
    }
    return _fred_get(api_key, params, timeout)


def parse_level(payload: bytes) -> float:
    """Parse a FRED reply that must hold exactly one valued row, as ``fetch_level_as_of`` asks."""
    try:
        observations: list[dict[str, str]] = json.loads(payload)["observations"]
        if len(observations) != 1 or observations[0]["value"] == MISSING_VALUE:
            raise FredError(f"FRED sent {observations!r}, not one value")
        return float(observations[0]["value"])
    except MALFORMED_REPLY as exc:
        raise FredError(f"FRED sent an unexpected reply: {exc!r}") from None


def parse_first_releases(payload: bytes, series_id: str) -> tuple[list[FirstRelease], list[date]]:
    """Parse a FRED initial-release response into records, plus the months printed with no value.

    Raises if a release date is not after its reference month — the sign that the series view,
    not the initial-release view, was fetched — or falls on a weekend, which BLS never publishes on.
    Release dates known to be wrong in FRED are replaced from ``series_id``'s entry in
    ``RELEASE_DATE_CORRECTIONS``.
    """
    corrections = RELEASE_DATE_CORRECTIONS.get(series_id, {})
    try:
        document: Any = json.loads(payload)
        observations: list[dict[str, str]] = document["observations"]
        if document["count"] != len(observations):
            raise FredError(f"FRED reported {document['count']} rows but sent {len(observations)}")

        releases: list[FirstRelease] = []
        valueless: list[date] = []
        for row in observations:
            reference_month = date.fromisoformat(row["date"])
            released = date.fromisoformat(row["realtime_start"])
            released = corrections.get(reference_month, released)
            if released <= reference_month:
                raise FredError(f"{reference_month}: released {released}, not after its month")
            if released.weekday() >= 5:
                raise FredError(
                    f"{reference_month}: released {released:%A} {released}, a weekend; "
                    "check it against BLS and add it to RELEASE_DATE_CORRECTIONS"
                )
            if row["value"] == MISSING_VALUE:
                valueless.append(reference_month)
                continue
            releases.append(FirstRelease(reference_month, released, float(row["value"])))
        return releases, valueless
    except MALFORMED_REPLY as exc:
        raise FredError(f"FRED sent an unexpected reply: {exc!r}") from None


# Yahoo


YAHOO_CHART_URL = "https://query1.finance.yahoo.com/v8/finance/chart/"
# Yahoo refuses requests without a browser-like User-Agent; the Fed's pages are sent it too.
BROWSER_HEADERS = {"User-Agent": "Mozilla/5.0"}


@dataclass(frozen=True)
class DailyClosingPrice:
    day: date
    price: float


class YahooError(RuntimeError):
    pass


def fetch_daily_bars(ticker: str, timeout: float = 30.0) -> bytes:
    """Return the raw Yahoo chart response: the ticker's whole daily history."""
    params = {"period1": "0", "period2": "9999999999", "interval": "1d"}
    url = f"{YAHOO_CHART_URL}{urllib.parse.quote(ticker, safe='')}?{urllib.parse.urlencode(params)}"
    request = urllib.request.Request(url, headers=BROWSER_HEADERS)
    try:
        return _ask(request, timeout, f"Yahoo {ticker}")
    except urllib.error.HTTPError as exc:
        raise YahooError(f"Yahoo returned HTTP {exc.code} for {ticker}") from None
    except urllib.error.URLError as exc:
        raise YahooError(f"Yahoo request for {ticker} failed: {exc.reason}") from None
    except NETWORK_FAILURE as exc:
        raise YahooError(f"Yahoo request for {ticker} failed: {exc}") from None


def parse_daily_bars(
    payload: bytes, today: date | None = None, weekends: bool = False
) -> list[DailyClosingPrice]:
    """Parse a Yahoo chart response into closes by trading date, oldest first.

    Each bar's timestamp is read as a date in the exchange's own time zone, named in the response:
    the dollar index and gold are stamped at midnight New York time, which any other zone can put
    on the previous day. Yahoo's ``gmtoffset`` is today's offset, not the bar's, so it is not used.
    Bars with no close, bars dated on a weekend unless ``weekends`` (bitcoin's and ether's, step
    59), and today's bar (still trading, so its close is not final; ``today`` defaults to the
    exchange's current date) are dropped. Two bars on one date with different closes are rejected:
    that is what a misread time zone looks like; a bar repeating the day's close, as Yahoo sent
    ^AXJO's and ^NZ50's of 2026-12-11 again later that day, is dropped (step 95).
    """
    try:
        document: Any = json.loads(payload)
        chart = document["chart"]
        if chart.get("error"):
            raise YahooError(f"Yahoo returned an error: {chart['error']}")
        result = chart["result"][0]
        zone = ZoneInfo(result["meta"]["exchangeTimezoneName"])
        today = today if today is not None else datetime.now(zone).date()
        timestamps: list[int] = result.get("timestamp", [])
        closes: list[float | None] = result["indicators"]["quote"][0]["close"]
        if len(timestamps) != len(closes):
            raise YahooError(f"Yahoo sent {len(timestamps)} timestamps but {len(closes)} closes")

        by_day: dict[date, float] = {}
        for timestamp, close in zip(timestamps, closes, strict=True):
            if close is None:
                continue
            day = datetime.fromtimestamp(timestamp, zone).date()
            if (day.weekday() >= 5 and not weekends) or day >= today:
                continue
            if day in by_day and by_day[day] == close:
                continue
            if day in by_day:
                raise YahooError(f"Yahoo sent two bars on {day}")
            by_day[day] = close
        return [DailyClosingPrice(day, by_day[day]) for day in sorted(by_day)]
    except MALFORMED_REPLY as exc:
        raise YahooError(f"Yahoo sent an unexpected reply: {exc!r}") from None


# Cleveland Fed


CLEVELAND_NOWCAST_URL = (
    "https://www.clevelandfed.org/-/media/files/webcharts/inflationnowcasting/nowcast_month.json"
)
CORE = "core"
HEADLINE = "headline"
# The jobs report's measure (rung 1): the monthly change in non-farm payrolls, in thousands.
PAYROLLS = "payrolls"
# Step 4's measures (docs/steps/step-4-more-events.md), each a change in percent.
RETAIL_SALES = "retail_sales"
CORE_PCE = "core_pce"
GDP = "gdp"
# The euro area's flash inflation, year on year (docs/steps/euro-inflation.md): names of their own,
# so no US source reads them.
EURO_CORE = "euro_core"
EURO_HEADLINE = "euro_headline"
# The US manufacturing survey's index (docs/steps/ism-manufacturing.md), in index points.
ISM_PMI = "ism_pmi"
INITIAL_CLAIMS = "initial_claims"
# FRED's initial claims, seasonally adjusted, in people; its first prints are the actuals.
CLAIMS_SERIES_ID = "ICSA"
# Germany's calendar (docs/steps/germany-calendar.md): the two surveys in index points, the flash
# CPI year on year in percent.
DE_ZEW = "de_zew"
DE_IFO = "de_ifo"
DE_CPI = "de_cpi"
# Canada's CPI, year on year in percent (docs/steps/canada.md).
CA_CPI = "ca_cpi"
# Switzerland's CPI, year on year in percent (docs/steps/switzerland.md).
CH_CPI = "ch_cpi"
# China's CPI, year on year in percent (docs/steps/china.md).
CN_CPI = "cn_cpi"
# China's NBS manufacturing PMI in index points, and its industrial production year on year in
# percent, each the first line of its release moment (docs/steps/china.md).
CN_PMI = "cn_pmi"
CN_IP = "cn_ip"
# China's exports, year on year in percent, the first line of its trade release (docs/steps/china.md).
CN_EXPORTS = "cn_exports"
# US producer prices, month on month in percent, the headline (docs/steps/us-releases.md).
US_PPI = "us_ppi"
# US housing starts, new homes begun at a yearly rate in millions (docs/steps/us-releases.md).
US_HOUSING = "us_housing"
# US durable goods orders, month on month in percent, the headline (docs/steps/us-releases.md).
US_DURABLE = "us_durable"
# US job openings (JOLTS), in millions (docs/steps/us-releases.md).
US_JOLTS = "us_jolts"
# Michigan consumer sentiment, the preliminary reading, in index points (docs/steps/us-releases.md).
US_UMICH = "us_umich"
NOWCAST = "nowcast"
ACTUAL = "actual"
# The chart series step 4 reads, by name in the file; the PCE series are left out.
CLEVELAND_SERIES = {
    "Core CPI Inflation": (CORE, NOWCAST),
    "CPI Inflation": (HEADLINE, NOWCAST),
    "Actual Core CPI Inflation": (CORE, ACTUAL),
    "Actual CPI Inflation": (HEADLINE, ACTUAL),
}


@dataclass(frozen=True)
class NowcastPoint:
    """One value from the Cleveland Fed's chart: a month's CPI change in percent, as estimated on
    ``day`` (``NOWCAST``) or as published that day (``ACTUAL``)."""

    reference_month: date
    measure: str
    kind: str
    day: date
    percent: float


class ClevelandError(RuntimeError):
    pass


def fetch_nowcasts(timeout: float = 30.0) -> bytes:
    """Return the raw Cleveland Fed chart data: every month's daily nowcast path since 2013."""
    try:
        return _ask(CLEVELAND_NOWCAST_URL, timeout, "the Cleveland Fed")
    except urllib.error.HTTPError as exc:
        raise ClevelandError(f"Cleveland Fed returned HTTP {exc.code}") from None
    except urllib.error.URLError as exc:
        raise ClevelandError(f"Cleveland Fed request failed: {exc.reason}") from None
    except NETWORK_FAILURE as exc:
        raise ClevelandError(f"Cleveland Fed request failed: {exc}") from None


def parse_nowcasts(payload: bytes) -> list[NowcastPoint]:
    """Parse the Cleveland Fed's chart data into dated values.

    One record per reference month, with day labels as ``MM/DD`` and no year. A month's path runs
    from that month up to three months on, so a label month before the reference month belongs to
    the next year (December's path ends in January).
    """
    try:
        records: Any = json.loads(payload)
        points: list[NowcastPoint] = []
        for record in records:
            year, month = (int(part) for part in record["chart"]["subcaption"].split("-"))
            labels = [c["label"] for c in record["categories"][0]["category"] if not c.get("vline")]
            days = [
                date(year if int(m) >= month else year + 1, int(m), int(d))
                for m, d in (label.split("/") for label in labels)
            ]
            for series in record["dataset"]:
                if series["seriesname"] not in CLEVELAND_SERIES:
                    continue
                measure, kind = CLEVELAND_SERIES[series["seriesname"]]
                values = series["data"]
                if len(values) != len(days):
                    raise ClevelandError(f"{year}-{month}: {len(values)} values, {len(days)} days")
                points += [
                    NowcastPoint(date(year, month, 1), measure, kind, day, float(value["value"]))
                    for day, value in zip(days, values, strict=True)
                    if value["value"]
                ]
        return points
    except MALFORMED_REPLY as exc:
        raise ClevelandError(f"Cleveland Fed sent an unexpected reply: {exc!r}") from None


# Federal Reserve


FED_HISTORY_URL = "https://www.federalreserve.gov/monetarypolicy/fomchistorical{year}.htm"
FED_CALENDAR_URL = "https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm"
MONTHS = ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")
# A year page's heading per meeting, in the forms the pages use: "January 29-30 Meeting - 2008",
# "January 31-February 1 Meeting - 1995", "April/May 30-1 Meeting - 2013",
# "March 15 (unscheduled) Meeting - 2020", "October 4 (unscheduled) - 2019",
# "March 19 (notation vote) - 2020", "January 21 Conference Call - 2008".
# From this meeting on, the Fed issued a statement after every one, change or not.
EVERY_MEETING_STATEMENT = date(1999, 5, 18)
FOMC_HEADING = re.compile(
    r"\s*(?P<month>[A-Za-z/]+)\s+(?P<first>\d+)(?:-(?:(?P<last_month>[A-Za-z]+)\s+)?(?P<last>\d+))?"
    r"\s*(?:\((?P<note>[^)]*)\))?\s*(?P<kind>Meeting|Conference Call)?\s*-\s*(?P<year>\d{4})"
)
STATEMENT_LINK = re.compile(r'href="[^"]*?(\d{8})[^"]*"[^>]*>\s*Statement')
CALENDAR_STATEMENT = re.compile(r"Statement:.*?pressreleases/monetary(\d{8})a\.htm", re.S)


@dataclass(frozen=True)
class FomcDecision:
    """A day the Fed announced a policy decision; unscheduled ones came between meetings."""

    day: date
    scheduled: bool


class FedError(RuntimeError):
    pass


def fed_history_url(year: int) -> str:
    return FED_HISTORY_URL.format(year=year)


def fetch_fed_page(url: str, timeout: float = 30.0) -> bytes:
    """Return one of the Fed's calendar pages."""
    request = urllib.request.Request(url, headers=BROWSER_HEADERS)
    try:
        return _ask(request, timeout, f"the Fed {url}")
    except urllib.error.HTTPError as exc:
        raise FedError(f"the Fed returned HTTP {exc.code} for {url}") from None
    except urllib.error.URLError as exc:
        raise FedError(f"the Fed request for {url} failed: {exc.reason}") from None
    except NETWORK_FAILURE as exc:
        raise FedError(f"the Fed request for {url} failed: {exc}") from None


def _day(digits: str) -> date:
    return date(int(digits[:4]), int(digits[4:6]), int(digits[6:]))


def parse_fomc_history(payload: bytes) -> list[FomcDecision]:
    """Parse one of the Fed's year pages (1994–2020) into its decisions, oldest first.

    A meeting or call that issued a statement is a decision on the statement's date: the day the
    market heard it (the call of 2008-01-21 was announced on the 22nd). A scheduled meeting with
    no statement before May 1999 is a decision on its last day: the Fed then announced only
    changes, and the market watched for one. Cancelled meetings, notation votes, calls without a
    statement and later meetings without one (2003-09-15, a briefing) are not decisions.
    """
    html = payload.decode("utf-8", errors="replace")
    blocks = re.split(r"<h5[^>]*>", html)[1:]
    if not blocks:
        raise FedError("the Fed's year page lists no FOMC meetings")
    decisions: dict[date, bool] = {}
    for block in blocks:
        heading, body = block.split("</h5>", 1)
        match = FOMC_HEADING.match(heading)
        if match is None:
            raise FedError(f"unrecognised FOMC heading: {heading.strip()!r}")
        note = (match["note"] or "").lower()
        if note in ("cancelled", "notation vote"):
            continue
        scheduled = match["kind"] == "Meeting" and note != "unscheduled"
        statement = STATEMENT_LINK.search(body.split("<h5", 1)[0])
        if statement:
            decisions.setdefault(_day(statement[1]), scheduled)
        elif scheduled:
            month = match["last_month"] or match["month"].split("/")[-1]
            day = date(
                int(match["year"]),
                MONTHS.index(month[:3]) + 1,
                int(match["last"] or match["first"]),
            )
            if day < EVERY_MEETING_STATEMENT:
                decisions.setdefault(day, True)
    return [FomcDecision(day, scheduled) for day, scheduled in sorted(decisions.items())]


def parse_fomc_calendar(payload: bytes) -> list[FomcDecision]:
    """Parse the Fed's current calendar (2021 on): each meeting with a statement, on its date.

    Meetings still to come have no statement yet, so they are not decisions.
    """
    html = payload.decode("utf-8", errors="replace")
    rows = re.split(r'class="(?:fomc-meeting--shaded )?row fomc-meeting"', html)[1:]
    if not rows:
        raise FedError("the Fed's calendar lists no FOMC meetings")
    decisions: dict[date, bool] = {}
    for row in rows:
        statement = CALENDAR_STATEMENT.search(row)
        if statement:
            decisions.setdefault(_day(statement[1]), "unscheduled" not in row[:600])
    return [FomcDecision(day, scheduled) for day, scheduled in sorted(decisions.items())]


# The Fed statement's tone (docs/steps/fed-statement-tone.md): a link whose whole text is
# "Statement" on a year page, the HTML link after "Statement:" on the calendar.
FED_SITE = "https://www.federalreserve.gov"
STATEMENT_ONLY_LINK = re.compile(r'href="([^"]*?(\d{8})[^"]*)"[^>]*>\s*Statement\s*<')
CALENDAR_STATEMENT_LINK = re.compile(
    r'Statement:.*?href="([^"]*pressreleases/monetary(\d{8})a\.htm)"', re.S
)
STATEMENT_STARTS = re.compile(r"(for immediate release|for release at)\b", re.I)
STATEMENT_ENDS = re.compile(
    r"voting for|voting against|for media inquiries|last update|\d{4} monetary policy$|home$", re.I
)


def parse_fomc_statement_links(payload: bytes) -> dict[date, str]:
    """Each decision's statement address on one of the Fed's year pages or its calendar, by the
    statement's date; refused if a date has two."""
    html = payload.decode("utf-8", errors="replace")
    if "row fomc-meeting" in html:
        units = re.split(r'class="(?:fomc-meeting--shaded )?row fomc-meeting"', html)[1:]
        pattern = CALENDAR_STATEMENT_LINK
    else:
        units = [block.split("</h5>", 1)[-1] for block in re.split(r"<h5[^>]*>", html)[1:]]
        pattern = STATEMENT_ONLY_LINK
    found: dict[date, set[str]] = {}
    for unit in units:
        for match in pattern.finditer(unit):
            found.setdefault(_day(match[2]), set()).add(urllib.parse.urljoin(FED_SITE, match[1]))
    if twice := sorted(day for day, urls in found.items() if len(urls) > 1):
        raise FedError(f"two statements on {', '.join(str(day) for day in twice)}")
    return {day: urls.pop() for day, urls in sorted(found.items())}


def statement_text(payload: bytes) -> str:
    """A statement page's body, one line per paragraph: after "For immediate release" or "For
    release at …" (and a "Share" line), up to the vote, the media line, the old pages' footer or
    "Last update"."""
    page = payload.decode("utf-8", errors="replace")
    page = re.sub(r"(?is)<(script|style)\b[^>]*>.*?</\1>|<!--.*?-->", " ", page)
    text = html.unescape(re.sub(r"<[^>]+>", "\n", page))
    lines = [" ".join(line.split()) for line in text.splitlines()]
    lines = [line for line in lines if line]
    start = next((i for i, line in enumerate(lines) if STATEMENT_STARTS.match(line)), None)
    if start is None:
        raise FedError("a statement page has no release line")
    body = lines[start + 1 :]
    if body and body[0].lower() == "share":
        body = body[1:]
    end = next((i for i, line in enumerate(body) if STATEMENT_ENDS.match(line)), None)
    if end is None:
        raise FedError("a statement page has no end")
    return "\n".join(body[:end])


def fetch_statement(day: date, url: str, cache_dir: Path) -> bytes:
    """The statement of ``day``, kept under ``cache_dir/fed`` once fetched: it never changes."""
    return _cached(cache_dir / "fed" / f"{day}.html", True, lambda: fetch_fed_page(url), bool)


def fetch_series(api_key: str, series_id: str, timeout: float = 30.0) -> bytes:
    """Return the raw FRED response: a series' observations as they stand today."""
    return _fred_get(api_key, {"series_id": series_id}, timeout)


def fetch_series_info(api_key: str, series_id: str, timeout: float = 30.0) -> bytes:
    """Return the raw FRED response describing a series: its title, units and adjustment."""
    return _fred_get(api_key, {"series_id": series_id}, timeout, FRED_SERIES_URL)


def parse_series_info(payload: bytes) -> tuple[str, str, str]:
    """A series' title, units and seasonal adjustment (``NSA``, ``SA`` …) from FRED's reply."""
    try:
        series = json.loads(payload)["seriess"][0]
        return series["title"], series["units"], series["seasonal_adjustment_short"]
    except MALFORMED_REPLY as exc:
        raise FredError(f"FRED sent an unexpected reply: {exc!r}") from None


def parse_series(payload: bytes) -> list[tuple[date, float]]:
    """Parse a FRED observations response into (date, value), skipping days with no value."""
    try:
        observations: list[dict[str, str]] = json.loads(payload)["observations"]
        return [
            (date.fromisoformat(row["date"]), float(row["value"]))
            for row in observations
            if row["value"] != MISSING_VALUE
        ]
    except MALFORMED_REPLY as exc:
        raise FredError(f"FRED sent an unexpected reply: {exc!r}") from None


# Economic calendars: the published consensus (docs/steps/free-consensus.md).


NASDAQ_CALENDAR_URL = "https://api.nasdaq.com/api/calendar/economicevents?date={day}"
TRADINGVIEW_CALENDAR_URL = "https://economic-calendar.tradingview.com/events"
CALENDAR_HEADERS = {
    **BROWSER_HEADERS,
    "Accept": "application/json",
    "Origin": "https://www.tradingview.com",
}
UNITED_STATES_NAMES = ("United States", "US")
# A value's suffix and the factor that puts it in the project's unit: thousands of jobs, percent.
CALENDAR_SUFFIXES = {"K": 1.0, "M": 1000.0, "%": 1.0}


@dataclass(frozen=True)
class CalendarRow:
    """One US release on an economic calendar, on its New York day, in percent or thousands."""

    name: str
    day: date
    actual: float | None
    consensus: float | None


class CalendarError(RuntimeError):
    pass


def _calendar_get(url: str, what: str, timeout: float) -> bytes:
    request = urllib.request.Request(url, headers=CALENDAR_HEADERS)
    try:
        return _ask(request, timeout, what)
    except urllib.error.HTTPError as exc:
        raise CalendarError(f"{what}: HTTP {exc.code}") from None
    except urllib.error.URLError as exc:
        raise CalendarError(f"{what} failed: {exc.reason}") from None
    except NETWORK_FAILURE as exc:
        raise CalendarError(f"{what} failed: {exc}") from None


def _cached(
    path: Path, final: bool, fetch: Callable[[], bytes], sound: Callable[[bytes], bool]
) -> bytes:
    """A reply kept in ``path`` once it can no longer change; fetched while it still might. Only a
    reply ``sound`` accepts is kept, written beside ``path`` and moved into place, so a refusal or a
    write cut short is never read back as the answer (step 57, R1, docs/steps/technical-fixes.md)."""
    if path.exists():
        return path.read_bytes()
    body = fetch()
    if final and sound(body):
        path.parent.mkdir(parents=True, exist_ok=True)
        part = path.with_name(path.name + ".part")
        try:
            part.write_bytes(body)
            os.replace(part, path)
        finally:
            part.unlink(missing_ok=True)
    return body


def _nasdaq_sound(body: bytes) -> bool:
    """A day's calendar, or Nasdaq's "No record found" (code 1002), the one refusal that is an
    answer: a day with no releases. "Error while calling vendor" (2004) is not kept."""
    document = _json_document(body)
    if isinstance(document.get("data"), dict):
        return True
    status = document.get("status")
    codes = status.get("bCodeMessage") if isinstance(status, dict) else None
    return isinstance(codes, list) and any(
        isinstance(c, dict) and c.get("code") == 1002 for c in codes
    )


def _json_document(body: bytes) -> dict[str, Any]:
    try:
        document = json.loads(body)
    except ValueError:
        return {}
    return document if isinstance(document, dict) else {}


def fetch_nasdaq_day(
    day: date, cache_dir: Path, today: date | None = None, timeout: float = 60.0
) -> bytes:
    """Nasdaq's calendar for one New York day.

    Nasdaq answers a request for a day with the day before's releases, so the next day is asked.
    Once that next day is past, the reply is final and kept under ``cache_dir/nasdaq``.
    """
    asked = day + timedelta(days=1)
    today = today if today is not None else datetime.now(NEW_YORK).date()
    return _cached(
        cache_dir / "nasdaq" / f"{day}.json",
        asked < today,
        lambda: _calendar_get(NASDAQ_CALENDAR_URL.format(day=asked), f"Nasdaq {day}", timeout),
        _nasdaq_sound,
    )


# Step 44 (docs/steps/readers.md): the companies reporting on a day, by Nasdaq's earnings calendar,
# the page step 31 reads; a day ahead holds no actuals yet.
NASDAQ_EARNINGS_URL = "https://api.nasdaq.com/api/calendar/earnings?date={day}"


def fetch_earnings_day(day: date, timeout: float = 60.0) -> list[dict[str, str]]:
    """Each report Nasdaq lists for ``day``: its ``symbol``, ``name``, ``time`` and ``marketCap``."""
    body = _calendar_get(NASDAQ_EARNINGS_URL.format(day=day), f"Nasdaq earnings {day}", timeout)
    try:
        rows = json.loads(body)["data"]["rows"] or []
    except (ValueError, KeyError, TypeError):
        raise CalendarError(f"Nasdaq earnings {day}: an unreadable reply") from None
    return [{k: str(r.get(k) or "") for k in ("symbol", "name", "time", "marketCap")} for r in rows]


def calendar_number(text: str | float | None) -> float | None:
    """A calendar value as a number in percent or thousands; ``None`` when blank."""
    if text is None or isinstance(text, (int, float)):
        return text
    cleaned = html.unescape(text).replace("\xa0", " ").replace(",", "").strip()
    if not cleaned:
        return None
    factor = CALENDAR_SUFFIXES.get(cleaned[-1], 1.0)
    try:
        return float(cleaned.rstrip("".join(CALENDAR_SUFFIXES))) * factor
    except ValueError:
        raise CalendarError(f"unreadable calendar value {text!r}") from None


def parse_nasdaq_day(payload: bytes, day: date, names: Iterable[str]) -> list[CalendarRow]:
    """The US rows named in ``names`` from one Nasdaq calendar day."""
    wanted = set(names)
    try:
        rows: Any = (json.loads(payload).get("data") or {}).get("rows") or []
        return [
            CalendarRow(
                row["eventName"],
                day,
                calendar_number(row["actual"]),
                calendar_number(row["consensus"]),
            )
            for row in rows
            if row["country"] in UNITED_STATES_NAMES and row["eventName"] in wanted
        ]
    except MALFORMED_REPLY as exc:
        raise CalendarError(f"Nasdaq sent an unexpected reply for {day}: {exc!r}") from None


def quarter_start(day: date) -> date:
    return date(day.year, (day.month - 1) // 3 * 3 + 1, 1)


def fetch_tradingview_quarter(
    start: date,
    cache_dir: Path,
    today: date | None = None,
    timeout: float = 60.0,
    country: str = "US",
) -> bytes:
    """TradingView's calendar of ``country`` (US, EU, DE, GB or JP) for the quarter starting ``start``; kept
    under ``cache_dir/tradingview`` once the quarter is over."""
    end = date(start.year + start.month // 10, (start.month + 2) % 12 + 1, 1) - timedelta(days=1)
    today = today if today is not None else datetime.now(NEW_YORK).date()
    params = {
        "from": f"{start}T00:00:00.000Z",
        "to": f"{end}T23:59:59.000Z",
        "countries": country,
    }
    url = f"{TRADINGVIEW_CALENDAR_URL}?{urllib.parse.urlencode(params)}"
    name = f"{start}.json" if country == "US" else f"{country}-{start}.json"
    return _cached(
        cache_dir / "tradingview" / name,
        end < today,
        lambda: _calendar_get(url, f"TradingView {start}", timeout),
        lambda body: _json_document(body).get("status") == "ok",
    )


def fetch_tradingview_since(start: date, cache_dir: Path, today: date, country: str) -> list[bytes]:
    """TradingView's calendar of ``country``, a quarter at a time from ``start`` to ``today``."""
    payloads = []
    while start <= today:
        payloads.append(fetch_tradingview_quarter(start, cache_dir, today, country=country))
        start = date(start.year + start.month // 10, (start.month + 2) % 12 + 1, 1)
    return payloads


def _tradingview_rows(payload: bytes) -> list[Any]:
    document: Any = json.loads(payload)
    if document.get("status") == "no_data":
        return []
    if document.get("status") != "ok":
        raise CalendarError(f"TradingView answered {document.get('status')!r}")
    return list(document.get("result", []))


def _utc(stamp: str) -> datetime:
    return datetime.fromisoformat(stamp.replace("Z", "+00:00"))


def calendar_rows(payload: bytes) -> list[tuple[datetime, str, str]]:
    """Every row of a TradingView calendar reply, held or still ahead: its time in UTC, its
    country and its title."""
    try:
        return [
            (_utc(row["date"]), row.get("country") or "", row["title"])
            for row in _tradingview_rows(payload)
        ]
    except MALFORMED_REPLY as exc:
        raise CalendarError(f"TradingView sent an unexpected reply: {exc!r}") from None


ECB_DECISION = "ECB Interest Rate Decision"
SNB_DECISION = "SNB Interest Rate Decision"


def parse_ecb_decisions(payload: bytes) -> list[datetime]:
    """When each ECB rate decision in a TradingView euro-area calendar reply was announced, in UTC;
    a meeting not yet held (no actual) is left out."""
    return parse_rate_decisions(payload, ECB_DECISION)


# The Bank of England's and the Bank of Japan's decisions, as the GB and JP calendars title them.
RATE_DECISION = "Interest Rate"


def parse_rate_decisions(
    payload: bytes, title: str = RATE_DECISION, held_before: datetime | None = None
) -> list[datetime]:
    """When each held decision titled ``title`` in a TradingView calendar reply was announced, in
    UTC; one not yet held (no actual) is left out. With ``held_before``, a row with no actual
    announced before it is held too: the calendar lists the decision without its rate."""
    try:
        return [
            _utc(row["date"])
            for row in _tradingview_rows(payload)
            if row["title"] == title
            and (
                row.get("actual") is not None
                or (held_before is not None and _utc(row["date"]) < held_before)
            )
        ]
    except MALFORMED_REPLY as exc:
        raise CalendarError(f"TradingView sent an unexpected reply: {exc!r}") from None


def parse_rates(payload: bytes, title: str = RATE_DECISION) -> list[tuple[datetime, float]]:
    """Each held decision titled ``title`` in a TradingView calendar reply: when, in UTC, and the
    rate it set."""
    try:
        return [
            (_utc(row["date"]), float(row["actual"]))
            for row in _tradingview_rows(payload)
            if row["title"] == title and row.get("actual") is not None
        ]
    except MALFORMED_REPLY as exc:
        raise CalendarError(f"TradingView sent an unexpected reply: {exc!r}") from None


DEPOSIT_RATE = "Deposit Facility Rate"
# The calendar's spelling of the deposit rate until 2017.
DEPOSIT_RATE_TITLES = (DEPOSIT_RATE, "Deposit Facilty Rate")


def parse_ecb_rates(payload: bytes) -> list[tuple[datetime, str, float]]:
    """Each ECB rate set in a TradingView euro-area calendar reply: when, in UTC, which rate
    (``ECB_DECISION`` for the main refinancing rate, ``DEPOSIT_RATE``) and its value; a meeting not
    yet held is left out."""
    try:
        return [
            (
                _utc(row["date"]),
                DEPOSIT_RATE if row["title"] in DEPOSIT_RATE_TITLES else ECB_DECISION,
                float(row["actual"]),
            )
            for row in _tradingview_rows(payload)
            if row["title"] in (ECB_DECISION, *DEPOSIT_RATE_TITLES)
            and row.get("actual") is not None
        ]
    except MALFORMED_REPLY as exc:
        raise CalendarError(f"TradingView sent an unexpected reply: {exc!r}") from None


# A speech or a testimony, as the calendar writes them (once "Testymony").
STATEMENT_WORDS = re.compile(r"speech|speaks|testi|testy", re.IGNORECASE)


def is_statement(title: str, prefix: str) -> bool:
    """Whether a calendar row titled ``title`` is a speech or a testimony titled ``prefix …``."""
    return title.startswith(f"{prefix} ") and STATEMENT_WORDS.search(title) is not None


def parse_statements(payload: bytes, prefix: str) -> list[tuple[datetime, str]]:
    """When each speech or testimony titled ``prefix …`` in a TradingView calendar reply is given,
    in UTC, with its title."""
    try:
        return [
            (_utc(row["date"]), row["title"])
            for row in _tradingview_rows(payload)
            if is_statement(row["title"], prefix)
        ]
    except MALFORMED_REPLY as exc:
        raise CalendarError(f"TradingView sent an unexpected reply: {exc!r}") from None


@dataclass(frozen=True)
class TradingViewRow:
    """A release read from TradingView's calendar alone: the calendar's country, the row's title,
    the first quarter it is listed in, and the zone its day is told in. A ``weekly`` row's period
    is the week's end, where a monthly row's is its month. A row with ``thousands_above`` is read in
    millions, a shown value above it taken as thousands: TradingView shows housing starts in
    thousands on some releases to 2017 and in millions on the rest, whatever its scale label and
    its raw counts say (each wrong on one release)."""

    country: str
    title: str
    since: date
    zone: ZoneInfo
    weekly: bool = False
    thousands_above: float | None = None


# Checked 2026-10-22: flashes from 2014-11-28; 2026-10-23: ISM from 2013-04-01; 2026-10-26: claims
# from 2013-03-07.
EURO_FLASH_FROM = date(2014, 10, 1)
ISM_FROM = date(2013, 4, 1)
CLAIMS_FROM = date(2013, 1, 1)
# Checked 2026-11-02: ZEW from 2013-10-15, Ifo from 2018-02-22, the German flash CPI from 2014-11-27.
ZEW_FROM = date(2013, 10, 1)
IFO_FROM = date(2018, 1, 1)
DE_CPI_FROM = date(2014, 10, 1)
# Checked 2026-11-22: Canada's CPI from 2008-01-25.
CA_CPI_FROM = date(2008, 1, 1)
# Checked 2026-11-23: China's CPI from 2008-01-24, its forecasts from 2010-12-11.
CN_CPI_FROM = date(2008, 1, 1)
# Checked 2026-11-23: the NBS PMI from 2008-01-01, its forecasts from 2009-05-01; industrial
# production from 2008-01-24, its forecasts from 2010-12-11.
CN_PMI_FROM = date(2008, 1, 1)
CN_IP_FROM = date(2008, 1, 1)
# Checked 2026-11-23: exports from 2008-01-11, their forecasts from 2010-12-10.
CN_EXPORTS_FROM = date(2008, 1, 1)
# Checked 2026-11-23: Switzerland's CPI from 2008-01-04.
CH_CPI_FROM = date(2008, 1, 1)
# Checked 2026-11-28: producer prices' forecasts from 2013-03-14.
US_PPI_FROM = date(2013, 1, 1)
# Checked 2026-11-28: housing starts' forecasts from 2013-03-19.
US_HOUSING_FROM = date(2013, 1, 1)
# Checked 2026-11-28: durable goods' forecasts from 2013-03-26.
US_DURABLE_FROM = date(2013, 1, 1)
# Checked 2026-11-28: job openings' forecasts from 2014-07-08.
US_JOLTS_FROM = date(2014, 1, 1)
# Checked 2026-11-28: Michigan sentiment's forecasts from 2015-02-13.
US_UMICH_FROM = date(2015, 1, 1)
TRADINGVIEW_ROWS = {
    EURO_CORE: TradingViewRow("EU", "Core Inflation Rate YoY Flash", EURO_FLASH_FROM, FRANKFURT),
    EURO_HEADLINE: TradingViewRow("EU", "Inflation Rate YoY Flash", EURO_FLASH_FROM, FRANKFURT),
    ISM_PMI: TradingViewRow("US", "ISM Manufacturing PMI", ISM_FROM, NEW_YORK),
    INITIAL_CLAIMS: TradingViewRow("US", "Initial Jobless Claims", CLAIMS_FROM, NEW_YORK, True),
    DE_ZEW: TradingViewRow("DE", "ZEW Economic Sentiment Index", ZEW_FROM, FRANKFURT),
    DE_IFO: TradingViewRow("DE", "Ifo Business Climate", IFO_FROM, FRANKFURT),
    DE_CPI: TradingViewRow("DE", "Inflation Rate YoY Prel", DE_CPI_FROM, FRANKFURT),
    CA_CPI: TradingViewRow("CA", "Inflation Rate YoY", CA_CPI_FROM, NEW_YORK),
    CN_CPI: TradingViewRow("CN", "Inflation Rate YoY", CN_CPI_FROM, SHANGHAI),
    CN_PMI: TradingViewRow("CN", "NBS Manufacturing PMI", CN_PMI_FROM, SHANGHAI),
    CN_IP: TradingViewRow("CN", "Industrial Production YoY", CN_IP_FROM, SHANGHAI),
    CN_EXPORTS: TradingViewRow("CN", "Exports YoY", CN_EXPORTS_FROM, SHANGHAI),
    CH_CPI: TradingViewRow("CH", "Inflation Rate YoY", CH_CPI_FROM, ZURICH),
    US_PPI: TradingViewRow("US", "PPI MoM", US_PPI_FROM, NEW_YORK),
    US_HOUSING: TradingViewRow(
        "US", "Housing Starts", US_HOUSING_FROM, NEW_YORK, thousands_above=100
    ),
    US_DURABLE: TradingViewRow("US", "Durable Goods Orders MoM", US_DURABLE_FROM, NEW_YORK),
    US_JOLTS: TradingViewRow("US", "JOLTs Job Openings", US_JOLTS_FROM, NEW_YORK),
    US_UMICH: TradingViewRow("US", "Michigan Consumer Sentiment Prel", US_UMICH_FROM, NEW_YORK),
}


@dataclass(frozen=True)
class TradingViewRelease:
    """One measure of a release on TradingView's calendar: when it was announced (UTC), the month
    it measures, the printed value and TradingView's forecast."""

    measure: str
    announced: datetime
    period: date
    actual: float
    forecast: float | None


def _in_millions(value: float, thousands_above: float | None) -> float:
    """``value`` as a float, divided by a thousand when it is above ``thousands_above``."""
    if thousands_above is not None and value > thousands_above:
        return float(value) / 1000
    return float(value)


def parse_tradingview_releases(payload: bytes, measures: Iterable[str]) -> list[TradingViewRelease]:
    """The releases of ``measures`` in a TradingView calendar reply; one not yet out is left out."""
    rows = {(TRADINGVIEW_ROWS[m].country, TRADINGVIEW_ROWS[m].title): m for m in measures}
    releases = []
    try:
        for row in _tradingview_rows(payload):
            measure = rows.get((row.get("country"), row["title"]))
            if measure is None or row.get("actual") is None:
                continue
            period = _utc(row["referenceDate"]).date()
            cut = TRADINGVIEW_ROWS[measure].thousands_above
            actual, forecast = (_in_millions(row["actual"], cut), row.get("forecast"))
            if forecast is not None:
                forecast = _in_millions(forecast, cut)
            releases.append(
                TradingViewRelease(
                    measure,
                    _utc(row["date"]),
                    period if TRADINGVIEW_ROWS[measure].weekly else period.replace(day=1),
                    actual,
                    forecast,
                )
            )
        return releases
    except MALFORMED_REPLY as exc:
        raise CalendarError(f"TradingView sent an unexpected reply: {exc!r}") from None


def tradingview_releases(
    cache_dir: Path, measures: Iterable[str], today: date | None = None
) -> list[TradingViewRelease]:
    """Every release of ``measures``, all from one calendar, from the first quarter listing them to
    ``today``, oldest first."""
    measures = list(measures)
    (country, zone), *others = {
        (TRADINGVIEW_ROWS[m].country, TRADINGVIEW_ROWS[m].zone) for m in measures
    }
    if others:
        raise ValueError(f"{', '.join(measures)}: not one calendar")
    today = today if today is not None else datetime.now(zone).date()
    since = min(TRADINGVIEW_ROWS[m].since for m in measures)
    payloads = fetch_tradingview_since(since, cache_dir, today, country)
    releases = {r for payload in payloads for r in parse_tradingview_releases(payload, measures)}
    return sorted(releases, key=lambda r: (r.announced, r.measure))


def parse_tradingview(payload: bytes, names: Iterable[str]) -> list[CalendarRow]:
    """The US rows named in ``names`` from a TradingView calendar reply, on their New York day."""
    wanted = set(names)
    try:
        return [
            CalendarRow(
                row["title"],
                _utc(row["date"]).astimezone(NEW_YORK).date(),
                calendar_number(row.get("actual")),
                calendar_number(row.get("forecast")),
            )
            for row in _tradingview_rows(payload)
            if row.get("country") in UNITED_STATES_NAMES and row["title"] in wanted
        ]
    except MALFORMED_REPLY as exc:
        raise CalendarError(f"TradingView sent an unexpected reply: {exc!r}") from None


# Umami Cloud (docs/steps/be-seen.md): the scoreboard page's distinct visitors over a range, read
# through the site's public share link; the free plan has no API key. The site is in Umami's EU
# region.
UMAMI_API = "https://cloud.umami.is/analytics/eu/api"


class UmamiError(RuntimeError):
    pass


def _umami_get(url: str, headers: dict[str, str], timeout: float) -> Any:
    request = urllib.request.Request(
        url, headers={**BROWSER_HEADERS, **headers, "Accept": "application/json"}
    )
    try:
        return json.loads(_ask(request, timeout, "Umami"))
    except urllib.error.HTTPError as exc:
        raise UmamiError(f"Umami returned HTTP {exc.code}") from None
    except urllib.error.URLError as exc:
        raise UmamiError(f"the Umami request failed: {exc.reason}") from None
    except NETWORK_FAILURE as exc:
        raise UmamiError(f"the Umami request failed: {exc}") from None
    except MALFORMED_REPLY as exc:
        raise UmamiError(f"Umami's reply cannot be read: {exc!r}") from None


def fetch_umami_visitors(share: str, start: datetime, end: datetime, timeout: float = 30.0) -> int:
    """Distinct visitors from ``start`` to ``end``, both aware, by Umami's stats: the share link
    gives the site and a signed token, and the stats are asked with it."""
    try:
        link = _umami_get(f"{UMAMI_API}/share/{share}", {}, timeout)
        site, token = str(link["websiteId"]), str(link["token"])
        query = urllib.parse.urlencode(
            {"startAt": int(start.timestamp() * 1000), "endAt": int(end.timestamp() * 1000)}
        )
        reply = _umami_get(
            f"{UMAMI_API}/websites/{site}/stats?{query}",
            {"x-umami-share-token": token, "x-umami-share-context": "1"},
            timeout,
        )
        visitors = reply["visitors"]
        return int(visitors["value"] if isinstance(visitors, dict) else visitors)
    except MALFORMED_REPLY as exc:
        raise UmamiError(f"Umami's reply cannot be read: {exc!r}") from None


# Step 71 (docs/steps/bloomberg-headlines.md): Bloomberg's free RSS feeds, read for their items
# only; the articles they link are paywalled and never fetched.
BLOOMBERG_FEEDS = ("markets", "economics", "businessweek")
BLOOMBERG_URL = "https://feeds.bloomberg.com/{}/news.rss"


class BloombergError(RuntimeError):
    """A Bloomberg feed that did not answer, or answered with no readable items."""


@dataclass(frozen=True)
class FeedItem:
    when: datetime
    title: str
    summary: str
    link: str


def fetch_bloomberg_feed(name: str, timeout: float = 30.0) -> bytes:
    """One of ``BLOOMBERG_FEEDS`` as its RSS reply."""
    request = urllib.request.Request(
        BLOOMBERG_URL.format(name), headers={"User-Agent": "Mozilla/5.0 (rss reader)"}
    )
    try:
        return _ask(request, timeout, "Bloomberg")
    except NETWORK_FAILURE as exc:
        raise BloombergError(f"Bloomberg {name}: {type(exc).__name__}") from None


def parse_rss_items(payload: bytes) -> list[FeedItem]:
    """The items of an RSS reply, each with its time (aware), title, summary and link, each text
    on one line; an item with no title or no readable time is left out."""
    try:
        root = ET.fromstring(payload)
    except ET.ParseError as exc:
        raise BloombergError(f"not RSS: {exc}") from None
    out = []
    for item in root.iter("item"):
        title = " ".join((item.findtext("title") or "").split())
        try:
            when = parsedate_to_datetime(item.findtext("pubDate") or "")
        except (TypeError, ValueError):
            continue
        if title and when.tzinfo:
            summary = " ".join((item.findtext("description") or "").split())
            out.append(FeedItem(when, title, summary, (item.findtext("link") or "").strip()))
    return out


# Step 72 (docs/steps/germany-foods.md): Eurostat's HICP by kind of food, 2018 classification.
EUROSTAT_URL = (
    "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/prc_hicp_minr"
    "?format=JSON&geo={}&unit=I25&sinceTimePeriod=1996-01"
)


class EurostatError(RuntimeError):
    """Eurostat did not answer, or answered with no readable months."""


def fetch_eurostat_hicp(geo: str, timeout: float = 90.0) -> bytes:
    """Every HICP index of one country, monthly from 1996, as Eurostat's JSON reply."""
    request = urllib.request.Request(
        EUROSTAT_URL.format(geo), headers={"User-Agent": "fortuneteller"}
    )
    try:
        return _ask(request, timeout, "Eurostat")
    except NETWORK_FAILURE as exc:
        raise EurostatError(f"Eurostat: {type(exc).__name__}") from None


def parse_eurostat_months(
    payload: bytes, codes: Iterable[str]
) -> dict[str, list[DailyClosingPrice]]:
    """The months of each COICOP code in ``codes`` from a Eurostat JSON reply with one country
    and one unit, oldest first; a code with no months is left out."""
    try:
        reply = json.loads(payload)
        dims, size = reply["id"], reply["size"]
        kinds = reply["dimension"]["coicop18"]["category"]["index"]
        times = reply["dimension"]["time"]["category"]["index"]
        values = reply["value"]
    except (ValueError, KeyError, TypeError) as exc:
        raise EurostatError(f"Eurostat: not its JSON ({type(exc).__name__})") from None
    if any(n != 1 for d, n in zip(dims, size, strict=True) if d not in ("coicop18", "time")):
        raise EurostatError("Eurostat: more than one country or unit")
    month = {i: t for t, i in times.items()}
    width = size[dims.index("time")]
    out: dict[str, list[DailyClosingPrice]] = {}
    for code in codes:
        if code not in kinds:
            continue
        base = kinds[code] * width
        months = [
            DailyClosingPrice(date.fromisoformat(month[t] + "-01"), float(values[str(base + t)]))
            for t in range(width)
            if str(base + t) in values
        ]
        if months:
            out[code] = months
    return out


# Step 76 (docs/steps/oil-expert.md): the US stocks of EIA's Weekly Petroleum Status Report, its
# table 1's three rows, read as each row's weekly series from EIA's service for programs, with a
# free key (amended 2026-12-26: its web pages answer our requests 403).
EIA_SERIES_URL = "https://api.eia.gov/v2/seriesid/PET.{series}.W?api_key={key}"
EIA_ROWS = {
    "Commercial (Excluding SPR)": "WCESTUS1",
    "Total Motor Gasoline": "WGTSTUS1",
    "Distillate Fuel Oil": "WDISTUS1",
}


class EiaError(RuntimeError):
    """EIA did not answer, or answered with something not a weekly series."""


@dataclass(frozen=True)
class EiaStocks:
    """One row of EIA's table 1, in millions of barrels: this week, last week, a year before."""

    name: str
    now: float
    week_before: float
    year_before: float


def fetch_eia_series(series: str, api_key: str, timeout: float = 60.0) -> bytes:
    """One weekly series from EIA. No error quotes the URL, which holds the key. The request has
    urllib's own User-Agent: EIA's server answers 403 to the name fortuneteller."""
    if not api_key:
        raise EiaError("EIA: no FT_EIA_API_KEY")
    url = EIA_SERIES_URL.format(series=series, key=urllib.parse.quote(api_key, safe=""))
    request = urllib.request.Request(url)
    try:
        return _ask(request, timeout, "EIA")
    except urllib.error.HTTPError as exc:
        raise EiaError(f"EIA: HTTP {exc.code}") from None
    except NETWORK_FAILURE as exc:
        raise EiaError(f"EIA: {type(exc).__name__}") from None


def parse_eia_series(payload: bytes) -> dict[date, float]:
    """A weekly series as each week's end and its value, in millions of barrels (EIA gives
    thousands, ``MBBL``); anything else raises ``EiaError``."""
    try:
        rows = json.loads(payload)["response"]["data"]
        weeks = {
            date.fromisoformat(r["period"]): float(r["value"]) / 1000
            for r in rows
            if r["value"] is not None
        }
        units = {r["units"] for r in rows}
    except (ValueError, KeyError, TypeError):
        raise EiaError("EIA: not a weekly series") from None
    if not weeks:
        raise EiaError("EIA: not a weekly series")
    if units != {"MBBL"}:
        raise EiaError(f"EIA: units {sorted(map(str, units))}, not MBBL")
    return weeks


def eia_stocks(
    fetch: Callable[[str], bytes],
) -> tuple[date, date, date, list[EiaStocks]]:
    """The latest week's end, the week before's and the same week a year before (52 weeks back,
    as table 1 compares), and ``EIA_ROWS`` in that order; series that end on different weeks, or
    lack one of the three, raise ``EiaError``."""
    series = {name: parse_eia_series(fetch(code)) for name, code in EIA_ROWS.items()}
    now = max(next(iter(series.values())))
    before, year = now - timedelta(days=7), now - timedelta(days=364)
    out = []
    for name, weeks in series.items():
        if max(weeks) != now:
            raise EiaError(f"EIA: {name!r} ends on {max(weeks)}, not {now}")
        try:
            out.append(EiaStocks(name, weeks[now], weeks[before], weeks[year]))
        except KeyError as exc:
            raise EiaError(f"EIA: {name!r} has no week to {exc.args[0]}") from None
    return now, before, year, out


# Step 75 (docs/steps/usda-food-forecasts.md): ERS's Food Price Outlook, its forecasts of the
# food CPI as first published and by its current method, and each group's change of the year.
ERS_URL = "https://www.ers.usda.gov/media/"
ERS_PUBLISHED = "6456/consumer-price-index-cpi-forecasts-previously-published-estimates.csv"
ERS_METHOD = "6464/historical-consumer-price-index-cpi-forecast-series.csv"
ERS_CHANGES = "6462/annual-percent-changes-in-selected-consumer-price-indexes-1974-through-2025.csv"


class ErsError(RuntimeError):
    """ERS did not answer, or answered with a file that is not the one asked for."""


@dataclass(frozen=True)
class ErsForecast:
    """One forecast of a food group's change of the yearly average, in percent: made in the
    month ``made`` for the year ``year``, its low and high ends, and its middle where given."""

    group: str
    made: date
    year: int
    low: float
    high: float
    mid: float | None


def fetch_ers(path: str, timeout: float = 90.0) -> bytes:
    """One of ERS's CSV files, ``path`` after its media address."""
    request = urllib.request.Request(ERS_URL + path, headers={"User-Agent": "fortuneteller"})
    try:
        return _ask(request, timeout, "ERS")
    except NETWORK_FAILURE as exc:
        raise ErsError(f"ERS: {type(exc).__name__}") from None


def ers_group(name: str) -> str:
    """A group's name as ERS's changes file spells it: "&" written "and"."""
    return name.strip().replace(" & ", " and ")


def _ers_rows(payload: bytes, need: tuple[str, ...]) -> list[dict[str, str]]:
    rows = list(csv.DictReader(io.StringIO(payload.decode("utf-8-sig"))))
    if not rows or any(n not in rows[0] for n in need):
        raise ErsError("ERS: not the file asked for")
    return rows


def parse_ers_forecasts(payload: bytes, kind: str) -> list[ErsForecast]:
    """The forecasts of an ERS forecast file whose ends are its ``kind`` ("range" or
    "interval"): the rows "Lower bound of forecast <kind>", "Upper bound …" and "Midpoint …" of
    one group, month and year made one forecast; one without both ends is left out."""
    rows = _ers_rows(
        payload,
        (
            "Consumer Price Index item",
            "Month of forecast",
            "Year of forecast",
            "Year being forecast",
            "Attribute",
            "Forecast percent change",
        ),
    )
    parts: dict[tuple[str, date, int], dict[str, float]] = {}
    for r in rows:
        attribute = r["Attribute"].strip()
        if not attribute.endswith(f"of forecast {kind}"):
            continue
        try:
            key = (
                ers_group(r["Consumer Price Index item"]),
                date(int(r["Year of forecast"]), int(r["Month of forecast"]), 1),
                int(r["Year being forecast"]),
            )
            value = float(r["Forecast percent change"])
        except ValueError:
            continue
        parts.setdefault(key, {})[attribute.split(" ", 1)[0]] = value
    return [
        ErsForecast(group, made, year, p["Lower"], p["Upper"], p.get("Midpoint"))
        for (group, made, year), p in sorted(parts.items())
        if "Lower" in p and "Upper" in p
    ]


def parse_ers_changes(payload: bytes) -> dict[tuple[str, int], float]:
    """Each group's change of the yearly average, in percent, by group and year."""
    rows = _ers_rows(payload, ("Consumer Price Index item", "Year", "Percent change"))
    out = {}
    for r in rows:
        try:
            out[(ers_group(r["Consumer Price Index item"]), int(r["Year"]))] = float(
                r["Percent change"]
            )
        except ValueError:
            continue
    return out


# Step 77 (docs/steps/second-sources.md): a second free source of a market's closes, for the days
# Yahoo fails to send. FRED's are read through fetch_series; these are the other three.
NASDAQ_HISTORY_URL = "https://api.nasdaq.com/api/quote/{symbol}/historical?{query}"
KRAKEN_DAILY_URL = "https://api.kraken.com/0/public/OHLC?pair={pair}&interval=1440"
FRANKFURTER_URL = "https://api.frankfurter.dev/v1/{start}..?from=USD&to={currency}"


class SecondSourceError(RuntimeError):
    pass


def _second_get(url: str, what: str, timeout: float) -> bytes:
    request = urllib.request.Request(url, headers={**BROWSER_HEADERS, "Accept": "application/json"})
    try:
        return _ask(request, timeout, what)
    except urllib.error.HTTPError as exc:
        raise SecondSourceError(f"{what}: HTTP {exc.code}") from None
    except urllib.error.URLError as exc:
        raise SecondSourceError(f"{what} failed: {exc.reason}") from None
    except NETWORK_FAILURE as exc:
        raise SecondSourceError(f"{what} failed: {exc}") from None


def fetch_nasdaq_history(
    symbol: str, asset: str, start: date, end: date, timeout: float = 60.0
) -> bytes:
    """Nasdaq's daily history of a fund (``asset`` "etf") or a company ("stocks")."""
    query = urllib.parse.urlencode(
        {"assetclass": asset, "fromdate": start, "todate": end, "limit": 9999}
    )
    return _second_get(
        NASDAQ_HISTORY_URL.format(symbol=symbol, query=query), f"Nasdaq {symbol}", timeout
    )


def parse_nasdaq_history(payload: bytes) -> list[DailyClosingPrice]:
    """Closes by day, oldest first, from Nasdaq's "12/02/2026" and "63.64" or "$108.10"."""
    try:
        rows = json.loads(payload)["data"]["tradesTable"]["rows"]
        closes = [
            DailyClosingPrice(
                datetime.strptime(row["date"], "%m/%d/%Y").date(),
                float(row["close"].replace("$", "").replace(",", "")),
            )
            for row in rows
        ]
    except MALFORMED_REPLY as exc:
        raise SecondSourceError(f"Nasdaq sent an unexpected reply: {exc!r}") from None
    return sorted(closes, key=lambda c: c.day)


def fetch_kraken_daily(pair: str, timeout: float = 30.0) -> bytes:
    """Kraken's daily candles of ``pair``: its last 721 UTC days, today's still open."""
    return _second_get(KRAKEN_DAILY_URL.format(pair=pair), f"Kraken {pair}", timeout)


def parse_kraken_daily(payload: bytes) -> list[DailyClosingPrice]:
    """Each candle's close on its UTC day, the day it opens at 00:00 UTC, oldest first."""
    try:
        document = json.loads(payload)
        if document["error"]:
            raise SecondSourceError(f"Kraken returned an error: {document['error']}")
        (candles,) = [v for k, v in document["result"].items() if k != "last"]
        return [
            DailyClosingPrice(datetime.fromtimestamp(int(c[0]), UTC_ZONE).date(), float(c[4]))
            for c in candles
        ]
    except MALFORMED_REPLY as exc:
        raise SecondSourceError(f"Kraken sent an unexpected reply: {exc!r}") from None


def fetch_frankfurter(currency: str, start: date, timeout: float = 60.0) -> bytes:
    """The ECB's reference rates of ``currency`` per US dollar, each working day from ``start``."""
    return _second_get(
        FRANKFURTER_URL.format(start=start, currency=currency), f"Frankfurter {currency}", timeout
    )


def parse_frankfurter(payload: bytes, pair: str) -> list[DailyClosingPrice]:
    """A pair's rates in its own way: ``USDJPY`` yen per dollar, ``EURUSD`` dollars per euro."""
    currency = pair[3:] if pair.startswith("USD") else pair[:3]
    try:
        rates = json.loads(payload)["rates"]
        closes = [
            DailyClosingPrice(
                date.fromisoformat(day),
                rate if pair.startswith("USD") else 1 / rate,
            )
            for day, by_currency in rates.items()
            for rate in [float(by_currency[currency])]
        ]
    except (*MALFORMED_REPLY, ZeroDivisionError) as exc:
        raise SecondSourceError(f"Frankfurter sent an unexpected reply: {exc!r}") from None
    return sorted(closes, key=lambda c: c.day)


# China's statistics bureau, its new data platform (step 82, docs/steps/china-foods.md)


NBS_URL = "https://data.stats.gov.cn/dg/website/publicrelease/web/external/"
NBS_HEADERS = {
    "Referer": "https://data.stats.gov.cn/dg/website/page.html",
    "X-Requested-With": "XMLHttpRequest",
    "Accept": "application/json, text/plain, */*",
    "User-Agent": "Mozilla/5.0",
}
NBS_NATIONAL = "000000000000"


class NbsError(RuntimeError):
    """NBS did not answer, or answered with nothing readable."""


def ask_nbs(path: str, body: dict[str, object] | None = None, timeout: float = 90.0) -> bytes:
    """NBS's reply to ``path`` under its API root: a GET, or with ``body`` a JSON POST, sent with
    the headers its own page sends."""
    headers = dict(NBS_HEADERS)
    data = None
    if body is not None:
        headers["Content-Type"] = "application/json;charset=UTF-8"
        data = json.dumps(body).encode()
    request = urllib.request.Request(NBS_URL + path, data=data, headers=headers)
    try:
        return _ask(request, timeout, "NBS")
    except NETWORK_FAILURE as exc:
        raise NbsError(f"NBS: {type(exc).__name__}") from None


def _nbs_data(payload: bytes) -> Any:
    try:
        reply = json.loads(payload)
        ok = reply["success"] is True
        data = reply["data"]
    except (ValueError, KeyError, TypeError) as exc:
        raise NbsError(f"NBS: not its JSON ({type(exc).__name__})") from None
    if not ok:
        raise NbsError(f"NBS: {reply.get('message', 'no success')}")
    return data


def parse_nbs_catalogue(payload: bytes, catalogue: str) -> tuple[str, str, dict[str, str]]:
    """From NBS's monthly index tree, the tree's root id, the id of the catalogue named
    ``catalogue``, and its series' ids by their names, spaces trimmed."""
    try:
        root = _nbs_data(payload)[0]

        def find(node: dict[str, Any]) -> dict[str, Any] | None:
            if str(node.get("othername", "")).strip() == catalogue:
                return node
            for child in node.get("children") or []:
                if found := find(child):
                    return found
            return None

        node = find(root)
        if node is None:
            raise NbsError(f"NBS: no catalogue {catalogue}")
        series = {
            str(c["name"]).strip(): str(c["_id"])
            for c in node.get("children") or []
            if c.get("type") == "indicator"
        }
        return str(root["_id"]), str(node["_id"]), series
    except MALFORMED_REPLY as exc:
        raise NbsError(f"NBS: an unexpected tree ({type(exc).__name__})") from None


def parse_nbs_months(payload: bytes) -> list[DailyClosingPrice]:
    """The national figures of one NBS series by month, oldest first; a month with none is left
    out, and a figure for any other place is an error."""
    out = []
    try:
        for point in _nbs_data(payload):
            if point["v"] in ("", None):
                continue
            if point["code"] != NBS_NATIONAL:
                raise NbsError(f"NBS: a figure for place {point['code']}, not the nation")
            when = str(point["dt"])
            if not when.endswith("MM"):
                raise NbsError(f"NBS: not a month, {when}")
            out.append(DailyClosingPrice(date(int(when[:4]), int(when[4:6]), 1), float(point["v"])))
    except MALFORMED_REPLY as exc:
        raise NbsError(f"NBS: an unexpected series ({type(exc).__name__})") from None
    return sorted(out, key=lambda c: c.day)
