"""The event study's measurements: what the events did to the five markets.

Fetching and parsing the outside sources lives in ``sources``; each event type's way in, from its
source to stored events and first-published actuals, in ``flows``; expected values and surprises
in ``expectations``. This module measures.

Step 2 (see ``docs/steps/step-2-prices.md``): store each instrument's daily closes; then measure
each instrument's move around every stored event into ``observations``.

Step 3 (see ``docs/steps/step-3-raw-move.md``): compare each instrument's moves on an event's days
with its moves on ordinary days, the days no stored event reacted on.

Step 4 (see ``docs/steps/step-4-surprise.md``): whether each instrument's release-day move follows
the event's surprise.

Roadmap step 17 (see ``docs/steps/what-follows.md``): what each market did over a day, a week and
a month after each kind of Fed decision, against its own spans of that length.
"""

from __future__ import annotations

import csv
import fcntl
import io
import json
import math
import random
import re
import subprocess
from bisect import bisect_left, bisect_right, insort
from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass, replace
from decimal import ROUND_HALF_UP, Decimal
from datetime import UTC, date, datetime, time, timedelta
from functools import partial
from pathlib import Path
from statistics import median, quantiles
from typing import NamedTuple, cast
from zoneinfo import ZoneInfo

import duckdb

from . import db, expectations, sources, stats
from .models import DailyBar, EventInstance, Observation
from .flows import (
    CA_CPI_FLOW,
    CH_CPI_FLOW,
    CHINA_FLOWS,
    SHARING_GROUPS,
    US_RELEASE_FLOWS,
    EVENT_FLOWS,
    RELEASE_TIME,
    TARGET_EFFECT_DAYS,
    DatedShockFlow,
    EventFlow,
    OPEC_FLOW,
    CRYPTO_FLOW,
    WAR_FLOW,
    WEATHER_FLOW,
    FLOOD_FLOW,
    SurpriseRule,
    called_live,
    event_date,
    release_date,
    stored_events,
)
from .sources import (
    FRANKFURT,
    LONDON,
    NEW_YORK,
    UTC_ZONE,
    SHANGHAI,
    TOKYO,
    ZURICH,
    DailyClosingPrice,
    FredError,
    YahooError,
)


# Step 2 — each instrument's daily closes from Yahoo, and the breakeven's from FRED
# (docs/steps/step-2-prices.md, docs/steps/breakeven.md).


class PriceSeries(NamedTuple):
    ticker: str
    unit: str
    close: time
    zone: ZoneInfo
    # The first close kept: the yuan's from the end of its peg (docs/steps/china.md).
    since: date | None = None


# Every market measured: the five MVP instruments, Europe's two stock indices
# (docs/steps/cross-country.md) and the nine more outcomes (docs/steps/more-outcomes.md), keyed by
# the exact symbol in data/seed/instruments.csv, with the Yahoo ticker (or FRED series) each is read from, the unit
# its move is measured in (pct for prices, bps for a yield) and the local time and zone of its
# daily close: the intraday price Yahoo's close matches, measured on 2026-09 and 2026-10 data.
# Gold's and Brent's are their settlements; a stock index's the closing auction after its last
# 5-minute bar; EUR/USD's the price at 00:00 London of the bar's own day, which is how Yahoo
# stamps a currency pair, so the next London day's bar is the first to follow a US release. The
# seven markets people feel (docs/steps/markets-people-feel.md) are US-listed funds closing at 16:00.
# Coffee (docs/steps/coffee.md) is `KC=F`, ICE's arabica front month, at its 13:30 settlement.
# The pound and the yen (docs/steps/other-central-banks.md) are stamped as the euro is; the
# Nikkei 225 closes at 15:30 Tokyo, 15:00 before 2024-11-05, a known miss written in the spec.
# The Canadian dollar (docs/steps/canada.md) is stamped as the euro is; Toronto's S&P/TSX closes
# at 16:00 Toronto, New York's zone. The yuan (docs/steps/china.md) is FRED's noon buying rate in
# New York, the value Yahoo's `CNY=X` stamps on the next day, kept from 2010-06-21, when its second
# peg to the dollar ended (held, it does not move); the Shanghai Composite closes at 15:00 Shanghai.
# The franc (docs/steps/switzerland.md) is stamped as the euro is; the SMI closes at 17:30 Zurich.
# A `fred:` ticker is FRED's series: the breakeven (docs/steps/breakeven.md) and the 2-year yield
# (docs/steps/two-year-yield.md), read at 15:30, the time of the bid quotes the Treasury builds
# its daily curve from.
MVP_PRICE_SERIES = {
    "SPY / ES": PriceSeries("^GSPC", "pct", time(16, 0), NEW_YORK),
    "UST10Y / ZN": PriceSeries("^TNX", "bps", time(15, 0), NEW_YORK),
    "DXY": PriceSeries("DX-Y.NYB", "pct", time(15, 0), NEW_YORK),
    "GC / XAU": PriceSeries("GC=F", "pct", time(13, 30), NEW_YORK),
    "VIX": PriceSeries("^VIX", "pct", time(16, 15), NEW_YORK),
    "DAX": PriceSeries("^GDAXI", "pct", time(17, 30), FRANKFURT),
    "SX5E": PriceSeries("^STOXX50E", "pct", time(17, 30), FRANKFURT),
    "BRN": PriceSeries("BZ=F", "pct", time(14, 30), NEW_YORK),
    "EURUSD": PriceSeries("EURUSD=X", "pct", time(0, 0), LONDON),
    "COMP": PriceSeries("^IXIC", "pct", time(16, 0), NEW_YORK),
    "UST5Y / ZF": PriceSeries("^FVX", "bps", time(15, 0), NEW_YORK),
    "UKX": PriceSeries("^FTSE", "pct", time(16, 30), LONDON),
    "SXXP": PriceSeries("^STOXX", "pct", time(17, 30), ZURICH),
    "BTC": PriceSeries("BTC-USD", "pct", time(23, 59), UTC_ZONE),
    "ITA": PriceSeries("ITA", "pct", time(16, 0), NEW_YORK),
    "XLE": PriceSeries("XLE", "pct", time(16, 0), NEW_YORK),
    "CORN": PriceSeries("CORN", "pct", time(16, 0), NEW_YORK),
    "WEAT": PriceSeries("WEAT", "pct", time(16, 0), NEW_YORK),
    "SOYB": PriceSeries("SOYB", "pct", time(16, 0), NEW_YORK),
    "UGA": PriceSeries("UGA", "pct", time(16, 0), NEW_YORK),
    "UNG": PriceSeries("UNG", "pct", time(16, 0), NEW_YORK),
    "XLU": PriceSeries("XLU", "pct", time(16, 0), NEW_YORK),
    "ITB": PriceSeries("ITB", "pct", time(16, 0), NEW_YORK),
    "KC": PriceSeries("KC=F", "pct", time(13, 30), NEW_YORK),
    "T5YIE": PriceSeries("fred:T5YIE", "bps", time(15, 30), NEW_YORK),
    "GBPUSD": PriceSeries("GBPUSD=X", "pct", time(0, 0), LONDON),
    "USDJPY": PriceSeries("JPY=X", "pct", time(0, 0), LONDON),
    "NKY": PriceSeries("^N225", "pct", time(15, 30), TOKYO),
    "ETH": PriceSeries("ETH-USD", "pct", time(23, 59), UTC_ZONE),
    "COIN": PriceSeries("COIN", "pct", time(16, 0), NEW_YORK),
    "ALL": PriceSeries("ALL", "pct", time(16, 0), NEW_YORK),
    "USDCAD": PriceSeries("CAD=X", "pct", time(0, 0), LONDON),
    "TSX": PriceSeries("^GSPTSE", "pct", time(16, 0), NEW_YORK),
    "USDCNY": PriceSeries("fred:DEXCHUS", "pct", time(12, 0), NEW_YORK, date(2010, 6, 21)),
    "SHCOMP": PriceSeries("000001.SS", "pct", time(15, 0), SHANGHAI),
    "USDCHF": PriceSeries("CHF=X", "pct", time(0, 0), LONDON),
    "SMI": PriceSeries("^SSMI", "pct", time(17, 30), ZURICH),
    "UST2Y / ZT": PriceSeries("fred:DGS2", "bps", time(15, 30), NEW_YORK),
}


def store_daily_bars(
    instrument: str,
    ticker: str,
    closes: Sequence[DailyClosingPrice],
    con: duckdb.DuckDBPyConnection | None = None,
) -> int:
    """Replace one instrument's closes in ``daily_bars`` with ``closes``.

    Every earlier row of the instrument goes, so closes from a previous ticker can never mix with
    the new ones.
    """
    source = ticker if ticker.startswith(FRED_PREFIX) else f"{YAHOO}:{ticker}"
    bars = [
        DailyBar(instrument=instrument, day=c.day, close=c.price, source=source) for c in closes
    ]
    return db.replace_rows("daily_bars", bars, "instrument = ?", [instrument], con=con)


def load_daily_bars(
    api_key: str, con: duckdb.DuckDBPyConnection | None = None, now: datetime | None = None
) -> tuple[dict[str, int], list[str]]:
    """Fetch, parse and store every MVP instrument's daily closes; return the count per instrument
    stored from Yahoo or FRED, and a line for each market Yahoo failed for.

    All are fetched and parsed before any is stored, so a FRED failure leaves ``daily_bars`` as it
    was. A market Yahoo fails for keeps its stored closes and, if it has a second source that
    passed step 77's check, gains that source's closes for the days after them
    (docs/steps/second-sources.md). A ``fred:`` ticker is read from FRED with ``api_key``.
    """
    fetched: dict[str, tuple[str, list[DailyClosingPrice]]] = {}
    failed: dict[str, str] = {}
    for instrument, (ticker, *_rest) in MVP_PRICE_SERIES.items():
        if ticker.startswith(FRED_PREFIX):
            series_id = ticker.removeprefix(FRED_PREFIX)
            values = sources.parse_series(sources.fetch_series(api_key, series_id))
            if not values:
                raise FredError(f"FRED sent no usable closes for {series_id}")
            fetched[instrument] = (ticker, [DailyClosingPrice(d, v) for d, v in values])
            continue
        try:
            payload = sources.fetch_daily_bars(ticker)
            closes = sources.parse_daily_bars(payload, weekends=instrument in CRYPTO)
        except YahooError as exc:
            failed[instrument] = str(exc)
            continue
        if not closes:
            failed[instrument] = f"Yahoo sent no usable closes for {ticker}"
            continue
        fetched[instrument] = (ticker, closes)
    counts = {
        instrument: store_daily_bars(
            instrument,
            ticker,
            [
                c
                for c in closes
                if (since := MVP_PRICE_SERIES[instrument].since) is None or c.day >= since
            ],
            con=con,
        )
        for instrument, (ticker, closes) in fetched.items()
    }
    at = now if now is not None else datetime.now(UTC)
    return counts, [
        f"{instrument}: Yahoo failed ({why}); {_fall_back(instrument, api_key, at, con)}"
        for instrument, why in failed.items()
    ]


def _fall_back(
    instrument: str, api_key: str, now: datetime, con: duckdb.DuckDBPyConnection | None
) -> str:
    """Step 77's fallback for a market Yahoo failed for: its stored closes kept, its second
    source's added for the days after them whose close has passed, one more than
    ``FALLBACK_JUMP`` from the close before refused; says what the market now has."""
    connection = con if con is not None else db.get_connection()
    series = MVP_PRICE_SERIES[instrument]
    row = connection.execute(
        "SELECT day, close FROM daily_bars WHERE instrument = ? ORDER BY day DESC LIMIT 1",
        [instrument],
    ).fetchone()
    if row is None:
        return "none stored"
    last, before = cast(date, row[0]), cast(float, row[1])
    source = FALLBACKS.get(instrument)
    if source is None:
        return f"kept to {last}"
    try:
        closes = second_closes(source, api_key, now.astimezone(sources.NEW_YORK).date())
    except (sources.SecondSourceError, FredError) as exc:
        return f"kept to {last}; {source} failed too: {exc}"
    added: list[DailyBar] = []
    refused = ""
    for c in closes:
        if c.day <= last or (instrument not in CRYPTO and c.day.weekday() >= 5):
            continue
        if datetime.combine(c.day, series.close, series.zone) > now:
            break
        if abs(c.price / before - 1) > FALLBACK_JUMP:
            refused = f"; {c.day} not stored, {c.price / before - 1:+.0%} from the close before"
            break
        added.append(DailyBar(instrument=instrument, day=c.day, close=c.price, source=source))
        before = c.price
    db.insert_models("daily_bars", added, con=connection)
    kept = f"{source} to {added[-1].day}" if added else f"kept to {last}"
    return f"{kept}{refused}"


def load_company_bars(
    tickers: Iterable[str], con: duckdb.DuckDBPyConnection | None = None
) -> tuple[dict[str, int], list[str]]:
    """Fetch and store each company's daily closes from Yahoo, under its ticker
    (docs/steps/ceo-scandals.md); one that fails is reported and the others still load."""
    counts: dict[str, int] = {}
    failed: list[str] = []
    for ticker in tickers:
        try:
            closes = sources.parse_daily_bars(sources.fetch_daily_bars(ticker))
            if not closes:
                raise YahooError("Yahoo sent no usable closes")
        except YahooError as exc:
            failed.append(f"{ticker}: {exc}")
            continue
        counts[ticker] = store_daily_bars(ticker, ticker, closes, con=con)
    return counts, failed


# Step 77 (docs/steps/second-sources.md): each market's second source, checked against Yahoo's
# closes on the releases of 2025-01-01 to 2026-11-30 by the moves whose way it would flip.
SECOND_SOURCES = {
    "SPY / ES": "fred:SP500",
    "COMP": "fred:NASDAQCOM",
    "VIX": "fred:VIXCLS",
    **{
        f: f"nasdaq:{f}" for f in ("ITA", "XLE", "CORN", "WEAT", "SOYB", "UGA", "UNG", "XLU", "ITB")
    },
    "COIN": "nasdaq:COIN",
    "ALL": "nasdaq:ALL",
    "BTC": "kraken:XBTUSD",
    "ETH": "kraken:ETHUSD",
    **{p: f"frankfurter:{p}" for p in ("EURUSD", "GBPUSD", "USDJPY", "USDCAD", "USDCHF")},
}
NASDAQ_COMPANIES = ("COIN", "ALL")
# Whether each source's documented close is the market's: the official close, the UTC day; the
# ECB's rates are fixed at about 14:10 Frankfurt, not 00:00 London.
SAME_MOMENT = {"fred": True, "nasdaq": True, "kraken": True, "frankfurter": False}
# The sources that passed step 77's check (step 1's results): every second source but
# Frankfurter's, whose rates are fixed at 14:10 Frankfurt, not at the pairs' 00:00 London.
FALLBACKS = {m: s for m, s in SECOND_SOURCES.items() if not s.startswith("frankfurter:")}
# A second source's close this far from the close before is refused: a split, or a wrong reply.
FALLBACK_JUMP = 0.25
CHECK_FROM = date(2025, 1, 1)
CHECK_TO = date(2026, 11, 30)
SECOND_FETCH_FROM = date(2024, 12, 1)


def second_closes(source: str, api_key: str, today: date) -> list[DailyClosingPrice]:
    """A second source's closes from 2024-12-01, in the market's own way."""
    name, code = source.split(":")
    if name == "fred":
        return [
            DailyClosingPrice(d, v)
            for d, v in sources.parse_series(sources.fetch_series(api_key, code))
            if d >= SECOND_FETCH_FROM
        ]
    if name == "nasdaq":
        asset = "stocks" if code in NASDAQ_COMPANIES else "etf"
        payload = sources.fetch_nasdaq_history(code, asset, SECOND_FETCH_FROM, today)
        return sources.parse_nasdaq_history(payload)
    if name == "kraken":
        return sources.parse_kraken_daily(sources.fetch_kraken_daily(code))
    currency = code[3:] if code.startswith("USD") else code[:3]
    return sources.parse_frankfurter(sources.fetch_frankfurter(currency, SECOND_FETCH_FROM), code)


@dataclass(frozen=True)
class SecondCheck:
    """One market's second source against Yahoo's closes in the window."""

    shared: int
    equal: int
    median_gap: float
    largest_gap: float
    moves: int
    flips: int
    missing: int

    @property
    def flips_allowed(self) -> int:
        return max(1, self.moves // 100)


def second_source_check(
    instrument: str,
    yahoo: Sequence[DailyClosingPrice],
    second: Sequence[DailyClosingPrice],
    events: Iterable[EventInstance],
) -> SecondCheck:
    """Each release's move worked out again with the second source's reaction close in Yahoo's
    place, a *way flip* when its sign differs (zero against either counts, both zero does not);
    and the two sources' closes compared day by day, a gap in percent of Yahoo's."""
    series = MVP_PRICE_SERIES[instrument]
    theirs = {c.day: c.price for c in second}
    # Equal to the cent, or to 0.0001 for a currency.
    tolerance = 0.00005 if SECOND_SOURCES[instrument].startswith("frankfurter") else 0.005
    gaps: list[float] = []
    equal = 0
    for c in yahoo:
        if CHECK_FROM <= c.day <= CHECK_TO and c.day in theirs:
            gaps.append(abs(theirs[c.day] / c.price - 1) * 100)
            equal += abs(theirs[c.day] - c.price) < tolerance
    moves = flips = missing = 0
    for event in events:
        if not CHECK_FROM <= event.event_ts.date() <= CHECK_TO:
            continue
        pair = closing_price_before_after(yahoo, first_reaction_day(event, series))
        if isinstance(pair, str):
            continue
        before, after = pair
        if after.day not in theirs:
            missing += 1
            continue
        ours = release_move(before, after, series.unit)
        swapped = release_move(before, DailyClosingPrice(after.day, theirs[after.day]), series.unit)
        moves += 1
        # Rounded to six decimals, as release_move's basis points are: Yahoo's 63.6399993 for
        # 63.64 must not turn a flat day into a rise (step 57, R9).
        flips += _way(round(ours, 6)) != _way(round(swapped, 6))
    return SecondCheck(
        shared=len(gaps),
        equal=equal,
        median_gap=median(gaps) if gaps else math.nan,
        largest_gap=max(gaps, default=math.nan),
        moves=moves,
        flips=flips,
        missing=missing,
    )


# Step 2 — each instrument's move around each release, into observations.


# A close more than this many calendar days from the release is not "the day before" or "the
# reaction": four admits Friday -> Tuesday after a Monday holiday and rejects a hole in the data.
MAX_CLOSE_GAP_DAYS = 4
BEFORE_HISTORY = "before_history"
NO_CLOSE_NEARBY = "no_close_nearby"
YAHOO = "yahoo"
FRED = "fred"
FRED_PREFIX = f"{FRED}:"
DAILY_CLOSE = "daily_close"


@dataclass
class ReleaseCounts:
    """For one instrument: how many CPI releases were measured, and how many skipped and why."""

    measured: int = 0
    skipped_before_history: int = 0
    skipped_no_close_nearby: int = 0


def closing_price_before_after(
    closes: Sequence[DailyClosingPrice], release_date: date, gap: int = MAX_CLOSE_GAP_DAYS
) -> tuple[DailyClosingPrice, DailyClosingPrice] | str:
    """The last close before the release date and the first on or after it, or why there is none.

    ``closes`` must be in date order. Returns ``BEFORE_HISTORY`` when no close precedes the release,
    and ``NO_CLOSE_NEARBY`` when the reaction close is missing or either close is more than
    ``MAX_CLOSE_GAP_DAYS`` from the release.
    """
    i = bisect_left(closes, release_date, key=lambda close: close.day)
    if i == 0:
        return BEFORE_HISTORY
    if i == len(closes):
        return NO_CLOSE_NEARBY
    before, after = closes[i - 1], closes[i]
    if (release_date - before.day).days > gap:
        return NO_CLOSE_NEARBY
    if (after.day - release_date).days > gap:
        return NO_CLOSE_NEARBY
    return before, after


def release_move(before: DailyClosingPrice, after: DailyClosingPrice, unit: str) -> float:
    """The move from ``before`` to ``after``: relative for prices, in basis points for yields. Basis
    points are rounded to six decimals so float noise never decides a cut: 2.35 − 2.34 is 1 bp,
    not 0.99999… (step 57, R9, docs/steps/technical-fixes.md)."""
    if unit == "bps":
        return round((after.price - before.price) * 100, 6)
    if unit == "pct":
        return after.price / before.price - 1
    if unit == "pp":
        return round(after.price - before.price, 6)
    raise ValueError(f"unknown unit {unit!r}: expected 'pct', 'bps' or 'pp'")


def first_close_after(at: datetime, series: PriceSeries) -> date:
    """The first day whose close comes after ``at`` (aware): the next day if ``at`` is at or after
    that day's close, both read in the market's own time zone."""
    local = at.astimezone(series.zone)
    return local.date() + timedelta(days=1 if local.time() >= series.close else 0)


def first_reaction_day(event: EventInstance, series: PriceSeries) -> date:
    """The first day whose close can carry the event: the next day if it came at or after the close,
    both read in the market's own time zone.

    Passed to ``closing_price_before_after``, this pairs the last close before the event with the
    first after it: a Fed decision at 14:00 reacts in gold, which closes at 13:30, the next day.
    """
    return first_close_after(event.event_ts.replace(tzinfo=UTC), series)


# The markets whose weekend closes are stored, read only to grade a guess
# (docs/steps/crypto-weekends.md); every measurement reads weekday closes alone.
CRYPTO = ("BTC", "ETH")
WEEKDAYS = "isodow(day) < 6"


def stored_until(con: duckdb.DuckDBPyConnection) -> date | None:
    """The latest weekday close stored for any market, none in an empty store."""
    (day,) = con.execute(f"SELECT max(day) FROM daily_bars WHERE {WEEKDAYS}").fetchone() or (None,)
    return cast(date | None, day)


def stored_closes(
    instrument: str, con: duckdb.DuckDBPyConnection | None = None, weekends: bool = False
) -> list[DailyClosingPrice]:
    """One instrument's weekday closes from ``daily_bars`` in date order, every day's if
    ``weekends``; none at all is an error."""
    bars = db.fetch_all(
        DailyBar,
        "SELECT * FROM daily_bars WHERE instrument = ?"
        + ("" if weekends else f" AND {WEEKDAYS}")
        + " ORDER BY day",
        [instrument],
        con,
    )
    if not bars:
        raise ValueError(f"no daily_bars for {instrument}: load its prices first")
    return [DailyClosingPrice(bar.day, bar.close) for bar in bars]


def build_observations(
    con: duckdb.DuckDBPyConnection | None = None,
) -> tuple[list[Observation], dict[EventFlow, dict[str, ReleaseCounts]]]:
    """Measure every MVP instrument around every stored event, from ``daily_bars``.

    The counts are per event flow, then per instrument; a flow with no stored events is left out.
    """
    events = {flow: stored_events(flow, con=con) for flow in EVENT_FLOWS}
    observations: list[Observation] = []
    release_counts: dict[EventFlow, dict[str, ReleaseCounts]] = {
        flow: {} for flow, typed in events.items() if typed
    }
    for instrument, series in MVP_PRICE_SERIES.items():
        closes = stored_closes(instrument, con=con)
        for flow, by_instrument in release_counts.items():
            counts = by_instrument[instrument] = ReleaseCounts()
            observations += _observe(events[flow], instrument, series, closes, counts)
    return observations, release_counts


def _observe(
    events: Sequence[EventInstance],
    instrument: str,
    series: PriceSeries,
    closes: Sequence[DailyClosingPrice],
    counts: ReleaseCounts,
) -> list[Observation]:
    observations: list[Observation] = []
    for event in events:
        pair = closing_price_before_after(closes, first_reaction_day(event, series))
        if pair == BEFORE_HISTORY:
            counts.skipped_before_history += 1
            continue
        if isinstance(pair, str):
            counts.skipped_no_close_nearby += 1
            continue
        before, after = pair
        counts.measured += 1
        observations.append(
            Observation(
                event_id=event.event_id,
                instrument=instrument,
                px_t0=before.price,
                ret_unit=series.unit,
                ret_5m=None,
                ret_1h=None,
                ret_1d=release_move(before, after, series.unit),
                ret_1w=None,
                abn_ret_1d=None,
                car=None,
                peak_move=None,
                half_life_min=None,
                realized_dir=None,
                data_source=FRED if series.ticker.startswith(FRED_PREFIX) else YAHOO,
                quality=DAILY_CLOSE,
            )
        )
    return observations


def store_observations(
    con: duckdb.DuckDBPyConnection | None = None,
) -> dict[EventFlow, dict[str, ReleaseCounts]]:
    """Rebuild the observations: the table ends up holding exactly what this run measured."""
    connection = con if con is not None else db.get_connection()
    observations, release_counts = build_observations(con=connection)
    db.replace_rows("observations", observations, "TRUE", con=connection)
    return release_counts


# Step 3 — moves on an event's days against ordinary days (docs/steps/step-3-raw-move.md).


# Step 3's rule for "moves", fixed before the verdicts were run; see docs/steps/step-3-raw-move.md.
MOVE_RATIO_BAR = 1.10
# Fewer event days than this give no verdict (docs/steps/elections.md); chosen, not derived.
MIN_EVENT_DAYS = 10
MOVE_P_BAR = 0.01
MOVES = "moves"
UNCLEAR = "unclear"
DOESNT_MOVE = "doesn't"
# Context only, no verdict: each era's last year. The last era runs to today.
ERAS = (("1970-1989", 1989), ("1990-2007", 2007), ("2008-2019", 2019), ("2020-now", 9999))


def daily_moves(closes: Sequence[DailyClosingPrice], unit: str) -> dict[date, float]:
    """Each day's absolute move from the previous close, keyed by the day.

    ``closes`` must be in date order. A pair more than ``MAX_CLOSE_GAP_DAYS`` apart is a hole in the
    data, not a day, and is skipped.
    """
    return {
        after.day: abs(release_move(before, after, unit))
        for before, after in zip(closes, closes[1:], strict=False)
        if (after.day - before.day).days <= MAX_CLOSE_GAP_DAYS
    }


# A week's move: from the close before a day to the fifth close from it (docs/steps/elections.md).
WEEK_CLOSES = 5


def weekly_moves(closes: Sequence[DailyClosingPrice], unit: str) -> dict[date, float]:
    """Each day's absolute five-day move, from the previous close to the fifth close from the day,
    keyed by the day; a window with a hole in the data is skipped, as in ``daily_moves``."""
    moves = {}
    for i in range(1, len(closes) - WEEK_CLOSES + 1):
        window = closes[i - 1 : i + WEEK_CLOSES]
        if all(
            (after.day - before.day).days <= MAX_CLOSE_GAP_DAYS
            for before, after in zip(window, window[1:], strict=False)
        ):
            moves[closes[i].day] = abs(release_move(window[0], window[-1], unit))
    return moves


def reaction_days(closes: Sequence[DailyClosingPrice], first_days: Iterable[date]) -> set[date]:
    """The days whose move is an event's reaction: the close step 2 pairs each event with.

    ``first_days`` are the events' ``first_reaction_day`` for this instrument.
    """
    return {day for first_day in first_days if (day := reaction_close(closes, first_day))}


def reaction_close(closes: Sequence[DailyClosingPrice], first_day: date) -> date | None:
    """The stored close an event with this ``first_reaction_day`` is paired with; none while it
    has no close before and after."""
    pair = closing_price_before_after(closes, first_day)
    return None if isinstance(pair, str) else pair[1].day


@dataclass(frozen=True)
class MoveComparison:
    """One instrument's moves on an event's days against its moves on ordinary days."""

    event_days: int
    other_days: int
    median_event: float
    median_other: float
    ratio: float
    p: float
    verdict: str


def move_verdict(ratio: float, p: float) -> str:
    """``MOVES`` if the ratio is big enough and unlikely to be chance, ``UNCLEAR`` if only one."""
    big, significant = ratio >= MOVE_RATIO_BAR, p < MOVE_P_BAR
    if big and significant:
        return MOVES
    if big or significant:
        return UNCLEAR
    return DOESNT_MOVE


def compare_moves(
    event: Sequence[float],
    other: Sequence[float],
    permutations: int = stats.PERMUTATIONS,
    seed: int = stats.PERMUTATION_SEED,
) -> MoveComparison:
    """Median event-day move over median other-day move, and how often chance does as well.

    ``p`` is the share of random relabellings, drawing as many days as there are event days from
    all of them, whose ratio is at least the real one, counting the real labelling itself.
    Under ``MIN_EVENT_DAYS`` event days there is no verdict, only ``TOO_FEW``, with no ratio and
    no ``p`` (docs/steps/elections.md).
    """
    if len(event) < MIN_EVENT_DAYS:
        middle = median(event) if event else math.nan
        return MoveComparison(
            len(event),
            len(other),
            middle,
            median(other) if other else math.nan,
            math.nan,
            math.nan,
            TOO_FEW,
        )
    median_event, median_other = median(event), median(other)
    ratio = median_event / median_other
    pool = sorted([*event, *other])

    def draw(rng: random.Random) -> float:
        drawn = sorted(rng.sample(range(len(pool)), len(event)))
        return median([pool[i] for i in drawn]) / stats.median_not_drawn(pool, drawn)

    p = stats.permutation_p(ratio, draw, permutations, seed)
    verdict = move_verdict(ratio, p)
    return MoveComparison(len(event), len(other), median_event, median_other, ratio, p, verdict)


class EraRatio(NamedTuple):
    event_days: int
    ratio: float | None


@dataclass(frozen=True)
class RawMove:
    """Step 3's answer for one instrument: the verdict over all history, and each era's ratio."""

    unit: str
    overall: MoveComparison
    eras: dict[str, EraRatio]


def era_of(day: date) -> str:
    return next(label for label, last_year in ERAS if day.year <= last_year)


def measure_raw_moves(
    flow: EventFlow, con: duckdb.DuckDBPyConnection | None = None, week: bool = False
) -> dict[str, RawMove]:
    """Each MVP instrument's moves on the event's days against its moves on ordinary days.

    An ordinary day is one that is no stored event's reaction day, of any type: a jobs-report or
    Fed day is not a fair "other day" for CPI. A lesser flow's days stay ordinary, and its own
    event days are the ones it has alone. Ordinary days start at the flow's first reaction day on
    each market, so a flow is not judged against years it has no days in
    (docs/steps/own-years-baseline.md). A dated shock (an election, a tariff action) is alone if
    its reaction day is no other flow's, and its days end at its ``ordinary_until``
    (docs/steps/presidential-posts.md); ``week`` compares five-day moves (docs/steps/elections.md).
    """
    dated = isinstance(flow, DatedShockFlow)
    until = flow.ordinary_until if isinstance(flow, DatedShockFlow) else None
    events = stored_events(flow, con=con)
    shared = shared_by_market(flow, con=con) if flow.lesser and not dated else {}
    every_event = [
        e for each in EVENT_FLOWS if not each.lesser for e in stored_events(each, con=con)
    ]
    measured: dict[str, tuple[str, list[float], list[float], dict[str, EraRatio]]] = {}
    for instrument, series in MVP_PRICE_SERIES.items():
        closes = stored_closes(instrument, con=con)
        alone = [e for e in events if e.event_id not in shared.get(instrument, set())]
        days = reaction_days(closes, [first_reaction_day(event, series) for event in alone])
        busy = reaction_days(closes, [first_reaction_day(event, series) for event in every_event])
        if dated:
            days -= busy
        first = min(days, default=None)
        by_era: dict[str, tuple[list[float], list[float]]] = {label: ([], []) for label, _ in ERAS}
        moves = weekly_moves(closes, series.unit) if week else daily_moves(closes, series.unit)
        for day, move in moves.items():
            if (first is not None and day < first) or (until is not None and day > until):
                continue
            on_event, other = by_era[era_of(day)]
            if day in days:
                on_event.append(move)
            elif day not in busy:
                other.append(move)
        eras = {
            label: EraRatio(
                len(on_event), median(on_event) / median(other) if on_event and other else None
            )
            for label, (on_event, other) in by_era.items()
        }
        measured[instrument] = (
            series.unit,
            [move for on_event, _ in by_era.values() for move in on_event],
            [move for _, other in by_era.values() for move in other],
            eras,
        )
    overall = stats.parallel_map(
        compare_moves, [m[1] for m in measured.values()], [m[2] for m in measured.values()]
    )
    return {
        instrument: RawMove(unit, comparison, eras)
        for (instrument, (unit, _event, _other, eras)), comparison in zip(
            measured.items(), overall, strict=True
        )
    }


# Step 4's rule for "tracks", fixed before any move was measured; see docs/steps/step-4-surprise.md.
TRACK_P_BAR = 0.01
HIT_RATE_BAR = 0.60
TRACKS = "tracks"
DOESNT_TRACK = "doesn't"


@dataclass(frozen=True)
class SurpriseTracking:
    """How one instrument's release-day moves follow one kind of CPI surprise.

    ``rank_corr`` is multiplied by the expected sign, so positive means "as expected" (absolute for
    gold). ``slope`` is the move per 0.1 pp of surprise, in the instrument's unit. ``verdict`` is
    ``None`` on a context row.
    """

    n: int
    rank_corr: float
    p: float
    hit_rate: float | None
    hit_n: int
    slope: float
    verdict: str | None


def track_verdict(p: float, hit_rate: float | None) -> str:
    """``TRACKS`` if the relation is unlikely to be chance and the direction usually right."""
    significant = p < TRACK_P_BAR
    usually_right = hit_rate is not None and hit_rate >= HIT_RATE_BAR
    if significant and usually_right:
        return TRACKS
    if significant or usually_right:
        return UNCLEAR
    return DOESNT_TRACK


def track_pairs(
    surprises: Sequence[float],
    moves: Sequence[float],
    expected_sign: int,
    judged: bool,
    step: float,
) -> SurpriseTracking:
    """Measure how ``moves`` follow ``surprises``, pair by pair; give a verdict if ``judged``.

    Surprises of at least ``step`` count for the hit rate; the slope is per ``step``.
    """
    rho = stats.spearman(surprises, moves)
    p = stats.spearman_permutation_p(surprises, moves, expected_sign)
    noticeable = [(s, m) for s, m in zip(surprises, moves, strict=True) if abs(s) >= step]
    hits = sum(expected_sign * s * m > 0 for s, m in noticeable)
    hit_rate = hits / len(noticeable) if expected_sign and noticeable else None
    return SurpriseTracking(
        n=len(surprises),
        rank_corr=abs(rho) if expected_sign == 0 else expected_sign * rho,
        p=p,
        hit_rate=hit_rate,
        hit_n=len(noticeable) if hit_rate is not None else 0,
        slope=stats.theil_sen(surprises, moves) * step,
        verdict=track_verdict(p, hit_rate) if judged else None,
    )


def surprise_pairs(
    flow: EventFlow,
    combinations: Sequence[tuple[str, str]],
    con: duckdb.DuckDBPyConnection | None = None,
) -> dict[tuple[str, str], dict[str, tuple[list[float], list[float]]]]:
    """For each measure × baseline, then each instrument: one flow's surprises and release-day
    moves, its event type in its country only."""
    connection = con if con is not None else db.get_connection()
    pairs: dict[tuple[str, str], dict[str, tuple[list[float], list[float]]]] = {}
    for measure, baseline in combinations:
        by_instrument: dict[str, tuple[list[float], list[float]]] = {}
        for instrument in MVP_PRICE_SERIES:
            rows = _flow_pairs(flow, measure, baseline, instrument, connection)
            by_instrument[instrument] = ([r[2] for r in rows], [r[3] for r in rows])
        pairs[(measure, baseline)] = by_instrument
    return pairs


def _sharers(flow: EventFlow, con: duckdb.DuckDBPyConnection | None) -> list[EventInstance]:
    """The events a release of ``flow`` can share a close with: every other flow's but a lesser
    one's, though the lesser flows of one group share each other's: China's
    (docs/steps/china.md) and the US releases with forecasts (docs/steps/us-releases.md)."""
    return [
        event
        for each in EVENT_FLOWS
        if (each.event_type, each.country) != (flow.event_type, flow.country)
        and (not each.lesser or any(flow in g and each in g for g in SHARING_GROUPS))
        for event in stored_events(each, con=con)
    ]


def shared_in(
    flow: EventFlow,
    market: str,
    con: duckdb.DuckDBPyConnection | None = None,
    closes: Sequence[DailyClosingPrice] | None = None,
) -> set[int]:
    """The flow's stored releases another flow's event reaches in ``market`` at the same close, by
    event id, as ``raw-move`` reads its busy days (step 57, R4, docs/steps/technical-fixes.md)."""
    return shared_by_market(flow, con=con, markets={market: closes})[market]


def shared_by_market(
    flow: EventFlow,
    con: duckdb.DuckDBPyConnection | None = None,
    markets: Mapping[str, Sequence[DailyClosingPrice] | None] | None = None,
) -> dict[str, set[int]]:
    """``shared_in`` for each market, every MVP market by default; a market's closes are read
    from the store unless given, and a market with none shares nothing."""
    others = _sharers(flow, con)
    mine = stored_events(flow, con=con)
    shared = {}
    for market, given in (markets or dict.fromkeys(MVP_PRICE_SERIES)).items():
        series = MVP_PRICE_SERIES[market]
        if given is not None:
            closes = given
        else:
            try:
                closes = stored_closes(market, con)
            except ValueError:
                closes = []
        taken = reaction_days(closes, [first_reaction_day(e, series) for e in others])
        shared[market] = {
            e.event_id
            for e in mine
            if reaction_close(closes, first_reaction_day(e, series)) in taken
        }
    return shared


def _flow_pairs(
    flow: EventFlow, measure: str, baseline: str, instrument: str, con: duckdb.DuckDBPyConnection
) -> list[tuple[int, str, float, float]]:
    """One flow's (event id, month, surprise, release-day move) rows, oldest first; without its
    shared days if its rule says so."""
    rows = con.execute(
        "SELECT s.event_id, e.detail, s.surprise, o.ret_1d FROM surprises s "
        "JOIN observations o ON o.event_id = s.event_id "
        "JOIN event_instances e ON e.event_id = s.event_id "
        "WHERE e.event_type = ? AND e.country = ? "
        "AND s.measure = ? AND s.baseline = ? AND o.instrument = ? ORDER BY s.event_id",
        [flow.event_type, flow.country, measure, baseline, instrument],
    ).fetchall()
    rule = flow.surprise_rule
    shared = shared_in(flow, instrument, con=con) if rule is not None and rule.alone else set()
    return [(r[0], _month(r[0], r[1]), r[2], r[3]) for r in rows if r[0] not in shared]


def _month(event_id: int, detail: str | None) -> str:
    """The month a release reports on: its detail when that begins with one, as for every flow but
    the Fed's, whose detail says "scheduled meeting"; else the month of its day."""
    if detail is not None and re.match(r"\d{4}-\d{2}", detail):
        return detail
    return f"{event_date(event_id):%Y-%m}"


def side_by_side(
    flow: EventFlow,
    baselines: tuple[str, ...],
    leave_out: tuple[date, date] | None = None,
    con: duckdb.DuckDBPyConnection | None = None,
) -> dict[str, dict[str, SurpriseTracking]]:
    """``baselines`` of the rule's verdict measure, each judged on exactly the reports they all
    cover, per instrument; months from ``leave_out[0]`` to ``leave_out[1]`` are dropped. Empty when
    they share no report."""
    connection = con if con is not None else db.get_connection()
    rule = flow.surprise_rule
    if rule is None:
        raise ValueError(f"{flow.event_type} in {flow.country} has no surprise rule")
    measure = rule.combinations[0][0]
    results: dict[str, dict[str, SurpriseTracking]] = {b: {} for b in baselines}
    for instrument in MVP_PRICE_SERIES:
        rows = {b: _flow_pairs(flow, measure, b, instrument, connection) for b in baselines}
        shared = set.intersection(*({r[0] for r in found} for found in rows.values()))
        if leave_out is not None:
            first, last = (f"{month:%Y-%m}" for month in leave_out)
            shared -= {r[0] for r in rows[baselines[0]] if first <= r[1] <= last}
        if not shared:
            continue
        for baseline, found in rows.items():
            kept = [r for r in found if r[0] in shared]
            results[baseline][instrument] = track_pairs(
                [r[2] for r in kept],
                [r[3] for r in kept],
                rule.expected_sign[instrument],
                True,
                rule.noticeable,
            )
    return results if all(results.values()) else {}


def track_surprises(
    flow: EventFlow, con: duckdb.DuckDBPyConnection | None = None
) -> dict[tuple[str, str], dict[str, SurpriseTracking]]:
    """Step 4's answer for one flow's rule: each instrument × measure × baseline, with the verdict
    on the rule's first combination (core against the trend for CPI, payrolls for NFP)."""
    rule = flow.surprise_rule
    if rule is None:
        raise ValueError(f"{flow.event_type} in {flow.country} has no surprise rule")
    verdict_combination = rule.combinations[0]
    return {
        combination: dict(
            zip(
                by_instrument,
                stats.parallel_map(
                    track_pairs,
                    [surprises for surprises, _moves in by_instrument.values()],
                    [moves for _surprises, moves in by_instrument.values()],
                    [rule.expected_sign[instrument] for instrument in by_instrument],
                    [combination == verdict_combination] * len(by_instrument),
                    [rule.noticeable] * len(by_instrument),
                ),
                strict=True,
            )
        )
        for combination, by_instrument in surprise_pairs(flow, rule.combinations, con=con).items()
        if combination == verdict_combination
        or any(surprises for surprises, _moves in by_instrument.values())
    }


# Rung 2 — predict the next release (docs/steps/rung-2-predict.md).

# The gate runs at every release, so it draws fewer permutations than a one-off test; p < 0.01
# still resolves.
GATE_PERMUTATIONS = 2_000


@dataclass(frozen=True)
class Prediction:
    """A link's call at one release: the day's close moves in ``direction`` (+1 up, -1 down)."""

    event_id: int
    month: str
    surprise: float
    direction: int
    move: float

    @property
    def right(self) -> bool:
        return self.direction * self.move > 0


def is_open(
    surprises: Sequence[float], moves: Sequence[float], expected_sign: int, step: float
) -> bool:
    """Whether a link passes the surprise test (``TRACKS``) on these releases.

    The hit rate is checked first: when it misses the bar the permutation test cannot change the
    answer, and it is the expensive part.
    """
    noticeable = [(s, m) for s, m in zip(surprises, moves, strict=True) if abs(s) >= step]
    if not noticeable or len(set(surprises)) < 2 or len(set(moves)) < 2:
        return False
    hits = sum(expected_sign * s * m > 0 for s, m in noticeable)
    if hits / len(noticeable) < HIT_RATE_BAR:
        return False
    p = stats.spearman_permutation_p(surprises, moves, expected_sign, GATE_PERMUTATIONS)
    return p < TRACK_P_BAR


def walk_forward(
    pairs: Sequence[tuple[int, str, float, float]], expected_sign: int, step: float
) -> list[Prediction]:
    """Replay a link's releases, oldest first, as (event id, month, surprise, move).

    At each release with a noticeable surprise the link predicts only if it is open on the releases
    before it; the prediction is the expected sign times the surprise's sign.
    """
    noticeable = [i for i, pair in enumerate(pairs) if not abs(pair[2]) < step]
    opens = stats.parallel_map(
        is_open,
        [[e[2] for e in pairs[:i]] for i in noticeable],
        [[e[3] for e in pairs[:i]] for i in noticeable],
        [expected_sign] * len(noticeable),
        [step] * len(noticeable),
    )
    predictions: list[Prediction] = []
    for i, open_before in zip(noticeable, opens, strict=True):
        event_id, month, surprise, move = pairs[i]
        if open_before:
            direction = expected_sign if surprise > 0 else -expected_sign
            predictions.append(Prediction(event_id, month, surprise, direction, move))
    return predictions


# Claim 3 holds for a link if it was right this often, on at least this many predictions, and a
# coin could not have done it (binomial p under the step 4 bar).
MIN_PREDICTIONS = 30
HOLDS = "holds"
DOESNT_HOLD = "doesn't hold"
TOO_FEW = "too few"


@dataclass(frozen=True)
class LinkGrade:
    """A link's walk-forward record; ``always_right`` is how often its expected direction alone,
    whatever the surprise, would have been right on the same releases."""

    predictions: int
    right: int
    p: float
    always_right: int
    first: str | None
    verdict: str


def grade(predictions: Sequence[Prediction], expected_sign: int) -> LinkGrade:
    n = len(predictions)
    right = sum(p.right for p in predictions)
    p = stats.binomial_p(right, n)
    if n < MIN_PREDICTIONS:
        verdict = TOO_FEW
    elif right / n >= HIT_RATE_BAR and p < TRACK_P_BAR:
        verdict = HOLDS
    else:
        verdict = DOESNT_HOLD
    return LinkGrade(
        predictions=n,
        right=right,
        p=p,
        always_right=sum(expected_sign * call.move > 0 for call in predictions),
        first=predictions[0].month if predictions else None,
        verdict=verdict,
    )


# The release ``predict --actual`` asks about: after every stored one, whose ids are positive.
NEXT_RELEASE = -1


def confident_links(
    flow: EventFlow,
    baseline: str,
    con: duckdb.DuckDBPyConnection | None = None,
    next_surprise: float | None = None,
) -> dict[str, list[ConfidentCall]]:
    """Each instrument with an expected direction, replayed walk-forward against ``baseline``'s
    surprises of the flow's verdict measure, each call with its probability and band.

    With ``next_surprise``, a release after every stored one is replayed too; its call, if the link
    makes one, is the last and has ``event_id`` ``NEXT_RELEASE``."""
    connection = con if con is not None else db.get_connection()
    rule = flow.surprise_rule
    if rule is None:
        raise ValueError(f"{flow.event_type} in {flow.country} has no surprise rule")
    measure = rule.combinations[0][0]
    linked = {}
    for instrument, sign in rule.expected_sign.items():
        if sign:
            pairs = _flow_pairs(flow, measure, baseline, instrument, connection)
            if next_surprise is not None:
                pairs.append((NEXT_RELEASE, "next", next_surprise, 0.0))
            linked[instrument] = confident_calls(pairs, sign, rule.noticeable)
    return linked


# Rung 3: a call states a probability and a move band only once its link has made this many calls.
MIN_CALLS = 20


@dataclass(frozen=True)
class ConfidentCall:
    """A walk-forward call with what was known before it: ``probability`` is the link's smoothed
    record on its earlier calls, ``drift`` how often earlier noticeable releases closed the called
    way, and ``band`` the 25th to 75th percentile of the expected move, in the market's unit. All
    three are ``None`` before ``MIN_CALLS`` earlier calls; the band also when the earlier noticeable
    surprises are all equal, as no slope can be fitted."""

    call: Prediction
    probability: float | None
    drift: float | None
    band: tuple[float, float] | None


def confident_calls(
    pairs: Sequence[tuple[int, str, float, float]], expected_sign: int, step: float
) -> list[ConfidentCall]:
    """``walk_forward``'s calls on ``pairs``, each with its probability, drift probability and band,
    from the releases and calls before it."""
    calls = walk_forward(pairs, expected_sign, step)
    position = {pair[0]: i for i, pair in enumerate(pairs)}
    confident = []
    for n, call in enumerate(calls):
        if n < MIN_CALLS:
            confident.append(ConfidentCall(call, None, None, None))
            continue
        right = sum(c.right for c in calls[:n])
        earlier = [p for p in pairs[: position[call.event_id]] if abs(p[2]) >= step]
        surprises = [p[2] for p in earlier]
        moves = [p[3] for p in earlier]
        with_call = sum(call.direction * m > 0 for m in moves)
        band = None
        if len(set(surprises)) > 1:
            slope = stats.theil_sen(surprises, moves)
            low, _, high = quantiles(
                [m - slope * s for s, m in zip(surprises, moves, strict=True)],
                n=4,
                method="inclusive",
            )
            middle = slope * call.surprise
            band = (middle + low, middle + high)
        confident.append(
            ConfidentCall(call, (right + 1) / (n + 2), (with_call + 1) / (len(moves) + 2), band)
        )
    return confident


# Rung 3's rule (docs/steps/rung-3-confidence.md): a link's stated confidence is honest if, on at
# least MIN_STATED calls with a probability, each calibration group of at least MIN_GROUP calls is
# right as often as it says, its Brier score beats a coin's and the drift's with p under
# BRIER_P_BAR, and half of its moves land in their band.
MIN_STATED = 30
MIN_GROUP = 10
BRIER_P_BAR = 0.05
COIN_BRIER = 0.25
CALIBRATION_GROUPS = (("under 60%", 0.0, 0.6), ("60–70%", 0.6, 0.7), ("70% and over", 0.7, 1.01))
HONEST = "honest"
NOT_HONEST = "not honest"
TOO_CLOSE = "too close to tell"


@dataclass(frozen=True)
class CalibrationGroup:
    """Calls whose probability falls in one group: how many were right, what they stated on
    average, and the range of rights a binomial at that average allows (95%)."""

    label: str
    calls: int
    right: int
    stated: float
    allowed: tuple[int, int]

    @property
    def passes(self) -> bool:
        return self.calls < MIN_GROUP or self.allowed[0] <= self.right <= self.allowed[1]


@dataclass(frozen=True)
class ConfidenceGrade:
    """A link's calls with a probability, graded: ``missed`` names the checks it failed outright,
    ``unproven`` those it passed without p under ``BRIER_P_BAR``."""

    calls: int
    right: int
    stated: float
    brier: float
    coin_p: float
    drift_brier: float
    drift_p: float
    banded: int
    inside: int
    band_allowed: tuple[int, int]
    groups: tuple[CalibrationGroup, ...]
    by_size: tuple[tuple[int, int], tuple[int, int]]
    verdict: str
    missed: tuple[str, ...]
    unproven: tuple[str, ...]


def grade_confidence(calls: Sequence[ConfidentCall], step: float) -> ConfidenceGrade:
    stated = [
        (c.call, c.probability, c.drift, c.band)
        for c in calls
        if c.probability is not None and c.drift is not None
    ]
    n = len(stated)
    link = [(p - call.right) ** 2 for call, p, _, _ in stated]
    against_drift = [(d - call.right) ** 2 for call, _, d, _ in stated]
    brier = sum(link) / n if n else 0.0
    drift_brier = sum(against_drift) / n if n else 0.0
    coin_p = stats.sign_flip_p([COIN_BRIER - b for b in link])
    drift_p = stats.sign_flip_p([d - b for d, b in zip(against_drift, link, strict=True)])
    banded = [(call, band) for call, _, _, band in stated if band is not None]
    inside = sum(low <= call.move <= high for call, (low, high) in banded)
    band_allowed = stats.binomial_range(len(banded), 0.5)
    groups = []
    for label, low, high in CALIBRATION_GROUPS:
        members = [(call, p) for call, p, _, _ in stated if low <= p < high]
        mean = sum(p for _, p in members) / len(members) if members else 0.0
        groups.append(
            CalibrationGroup(
                label,
                len(members),
                sum(call.right for call, _ in members),
                mean,
                stats.binomial_range(len(members), mean),
            )
        )
    small = [call for call, _, _, _ in stated if abs(call.surprise) < 2 * step]
    large = [call for call, _, _, _ in stated if abs(call.surprise) >= 2 * step]
    missed = tuple(
        name
        for name, fails in (
            ("calibration", not all(g.passes for g in groups)),
            ("coin", brier >= COIN_BRIER),
            ("drift", brier >= drift_brier),
            ("band", not banded or not band_allowed[0] <= inside <= band_allowed[1]),
        )
        if fails
    )
    unproven = tuple(
        name
        for name, p in (("coin", coin_p), ("drift", drift_p))
        if p >= BRIER_P_BAR and name not in missed
    )
    if n < MIN_STATED:
        verdict = TOO_FEW
    elif missed:
        verdict = NOT_HONEST
    elif unproven:
        verdict = TOO_CLOSE
    else:
        verdict = HONEST
    return ConfidenceGrade(
        calls=n,
        right=sum(call.right for call, _, _, _ in stated),
        stated=sum(p for _, p, _, _ in stated) / n if n else 0.0,
        brier=brier,
        coin_p=coin_p,
        drift_brier=drift_brier,
        drift_p=drift_p,
        banded=len(banded),
        inside=inside,
        band_allowed=band_allowed,
        groups=tuple(groups),
        by_size=(
            (sum(call.right for call in small), len(small)),
            (sum(call.right for call in large), len(large)),
        ),
        verdict=verdict,
        missed=missed if n >= MIN_STATED else (),
        unproven=unproven if n >= MIN_STATED else (),
    )


def overall_confidence(grades: Sequence[ConfidenceGrade]) -> str:
    """One verdict from a link's grades with and without COVID: honest only if every one is."""
    verdicts = {g.verdict for g in grades}
    for verdict in (NOT_HONEST, TOO_FEW, TOO_CLOSE):
        if verdict in verdicts:
            return verdict
    return HONEST


# Rung 4: what `predict --actual` said for each link, one row per link per release.
CALLED, TOO_FEW_CALLS, SILENT, SMALL = "call", "too_few", "silent", "small"
LOG_COLUMNS = (
    "logged_at",
    "flow",
    "day",
    "actual",
    "instrument",
    "outcome",
    "direction",
    "probability",
    "band_low",
    "band_high",
)


@dataclass(frozen=True)
class LoggedCall:
    """A link's line at a live release, as stated then: ``direction`` +1 or -1 for a call (with or
    without a probability), ``None`` otherwise; ``band`` in the market's unit as in
    ``observations`` (a fraction for prices, basis points for the yield)."""

    logged_at: datetime
    flow: str
    day: date
    actual: float
    instrument: str
    outcome: str
    direction: int | None = None
    probability: float | None = None
    band: tuple[float, float] | None = None


def _blank(value: float | None) -> str:
    return "" if value is None else repr(value)


def append_calls(path: Path, calls: Sequence[LoggedCall]) -> None:
    """Adds ``calls`` to the log at ``path``, writing its header if the log is new. The log is read
    again under a lock on it, and a call whose flow, day and market it already holds is left out,
    so two runs at once log a call once (step 57, R8, docs/steps/technical-fixes.md)."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a+", newline="") as log:
        fcntl.flock(log, fcntl.LOCK_EX)
        log.seek(0)
        before = log.read()
        logged = {
            (r["flow"], r["day"], r["instrument"]) for r in csv.DictReader(io.StringIO(before))
        }
        log.write(
            _log_lines(
                before,
                [c for c in calls if (c.flow, c.day.isoformat(), c.instrument) not in logged],
            )
        )


def _log_lines(before: str, calls: Sequence[LoggedCall]) -> str:
    """``calls`` as the log's rows, after the header when ``before`` is empty."""
    lines = io.StringIO()
    writer = csv.writer(lines, lineterminator="\n")
    if not before:
        writer.writerow(LOG_COLUMNS)
    elif not before.endswith("\n"):
        lines.write("\n")
    for c in calls:
        writer.writerow(
            [
                c.logged_at.astimezone(UTC).isoformat(timespec="seconds"),
                c.flow,
                c.day.isoformat(),
                repr(c.actual),
                c.instrument,
                c.outcome,
                "" if c.direction is None else ("up" if c.direction > 0 else "down"),
                _blank(c.probability),
                _blank(c.band[0] if c.band else None),
                _blank(c.band[1] if c.band else None),
            ]
        )
    return lines.getvalue()


def _logged(r: dict[str, str]) -> LoggedCall:
    logged_at = datetime.fromisoformat(r["logged_at"])
    if logged_at.tzinfo is None:
        raise ValueError(f"logged_at {r['logged_at']!r} has no zone")
    if r["outcome"] not in (CALLED, TOO_FEW_CALLS, SILENT, SMALL):
        raise ValueError(f"unknown outcome {r['outcome']!r}")
    if r["direction"] not in ("", "up", "down"):
        raise ValueError(f"unknown direction {r['direction']!r}")
    if bool(r["band_low"]) != bool(r["band_high"]):
        raise ValueError("half a band")
    return LoggedCall(
        logged_at,
        r["flow"],
        date.fromisoformat(r["day"]),
        float(r["actual"]),
        r["instrument"],
        r["outcome"],
        {"up": 1, "down": -1}.get(r["direction"]),
        float(r["probability"]) if r["probability"] else None,
        (float(r["band_low"]), float(r["band_high"])) if r["band_low"] else None,
    )


def read_calls(path: Path) -> list[LoggedCall]:
    """Every row of the log at ``path``, in order; none if there is no log yet."""
    if not path.exists():
        return []
    calls = []
    with path.open(newline="") as log:
        reader = csv.DictReader(log)
        if reader.fieldnames is not None and tuple(reader.fieldnames) != LOG_COLUMNS:
            raise ValueError(f"{path} line 1 is not the log's header: {reader.fieldnames}")
        for r in reader:
            try:
                calls.append(_logged(r))
            except (KeyError, TypeError, ValueError) as exc:
                raise ValueError(f"{path} line {reader.line_num} cannot be read: {exc!r}") from None
    return calls


def _earliest(rows: Iterable[LoggedCall]) -> list[LoggedCall]:
    """One row per day and market, the earliest logged (step 57, R8)."""
    first: dict[tuple[date, str], LoggedCall] = {}
    for r in rows:
        kept = first.get((r.day, r.instrument))
        if kept is None or r.logged_at < kept.logged_at:
            first[(r.day, r.instrument)] = r
    return list(first.values())


@dataclass(frozen=True)
class LiveScore:
    """One flow's logged calls: each link's graded calls, and the rows left ungraded, with why.
    A void row is never graded; a pending one is once its release, surprise and move are loaded; a
    waiting one is once a close published a day late arrives, and holds up nothing meanwhile."""

    calls: dict[str, list[ConfidentCall]]
    void: list[str]
    pending: list[str]
    waiting: list[str]


def score_calls(
    flow: EventFlow, rows: Sequence[LoggedCall], con: duckdb.DuckDBPyConnection | None = None
) -> LiveScore:
    """The flow's logged calls (rows with a direction) graded on the day's close, as the replay
    grades its own. A row counts if logged from the release until its market's close that day, with
    the first print typed in; its drift, which the log does not hold, is reckoned as the replay's
    from the releases before it."""
    connection = con if con is not None else db.get_connection()
    rule = flow.surprise_rule
    if rule is None:
        raise ValueError(f"{flow.event_type} in {flow.country} has no surprise rule")
    measure = rule.combinations[0][0]
    decimals = expectations.CONSENSUS_ROWS[measure][2]
    baseline = expectations.NASDAQ_CONSENSUS
    events = {release_date(event): event for event in stored_events(flow, con=connection)}
    pairs = {
        instrument: _flow_pairs(flow, measure, baseline, instrument, connection)
        for instrument, sign in rule.expected_sign.items()
        if sign
    }
    calls: dict[str, list[ConfidentCall]] = {instrument: [] for instrument in pairs}
    void: list[str] = []
    pending: list[str] = []
    waiting: list[str] = []
    made = _earliest(r for r in rows if r.flow == flow.cli_name and r.direction is not None)
    for day in sorted({r.day for r in made}):
        where = f"{flow.cli_name} {day}"
        released = datetime.combine(day, RELEASE_TIME, tzinfo=NEW_YORK)
        in_time = []
        for r in (r for r in made if r.day == day):
            series = MVP_PRICE_SERIES[r.instrument]
            close = datetime.combine(day, series.close, tzinfo=series.zone)
            if released <= r.logged_at < close:
                in_time.append(r)
            else:
                void.append(
                    f"{where} {r.instrument}: logged {r.logged_at.astimezone(NEW_YORK):%H:%M} "
                    f"New York, not from the release at {released:%H:%M} until its close at "
                    f"{close:%H:%M}"
                )
        event = events.get(day)
        if not in_time:
            continue
        if event is None:
            pending.append(f"{where}: the release is not loaded")
            continue
        stored = {
            name: (actual, surprise)
            for name, actual, surprise in connection.execute(
                "SELECT baseline, actual_mom, surprise FROM surprises "
                "WHERE event_id = ? AND measure = ?",
                [event.event_id, measure],
            ).fetchall()
        }
        if not stored:
            pending.append(f"{where}: its first print is not loaded")
            continue
        first = next(iter(stored.values()))[0]
        typo = [r for r in in_time if not expectations.published(first, decimals, r.actual)]
        if typo:
            void.append(
                f"{where}: actual {typo[0].actual:g} is not FRED's first print {first:.{decimals}f}"
            )
            in_time = [r for r in in_time if r not in typo]
        if not in_time:
            continue
        if baseline not in stored:
            pending.append(f"{where}: its consensus surprise is not loaded")
            continue
        surprise = stored[baseline][1]
        moves = dict(
            connection.execute(
                "SELECT instrument, ret_1d FROM observations WHERE event_id = ?",
                [event.event_id],
            ).fetchall()
        )
        for r in in_time:
            move = moves.get(r.instrument)
            if move is None or r.direction is None:
                late = MVP_PRICE_SERIES[r.instrument].ticker.startswith("fred:")
                (waiting if late else pending).append(
                    f"{where} {r.instrument}: its move is not loaded"
                )
                continue
            earlier = [
                p
                for p in pairs[r.instrument]
                if p[0] < event.event_id and abs(p[2]) >= rule.noticeable
            ]
            drift = (sum(r.direction * p[3] > 0 for p in earlier) + 1) / (len(earlier) + 2)
            call = Prediction(event.event_id, event.detail or "", surprise, r.direction, move)
            calls[r.instrument].append(
                ConfidentCall(
                    call, r.probability, drift if r.probability is not None else None, r.band
                )
            )
    return LiveScore(calls, void, pending, waiting)


def missed_releases(
    rows: Sequence[LoggedCall], con: duckdb.DuckDBPyConnection | None = None
) -> list[str]:
    """Each stored release of a flow `live` calls, from its rule's ``logged_since``, that has no row
    in the log, oldest first."""
    logged = {(r.flow, r.day) for r in rows}
    missed = [
        (day, flow.cli_name)
        for flow in EVENT_FLOWS
        if called_live(flow) and (rule := flow.surprise_rule) is not None
        for event in stored_events(flow, con=con)
        if (day := release_date(event)) >= rule.logged_since and (flow.cli_name, day) not in logged
    ]
    return [f"{name} {day}" for day, name in sorted(missed)]


# Step 12: a person's guess, graded beside the machine's call (docs/steps/beat-the-fortune-teller.md).
GUESS_COLUMNS = ("flow", "instrument", "direction")
GITHUB_REPO = "diykorey/fortuneteller"
# The trigger files merged before 2026-12-24, whose pull requests stayed in the old repository
# (docs/decisions.md): the commit that added each, and when GitHub merged it.
OLD_REPOSITORY_MERGES = {
    "d1f248098ece82bc60839b311be2ced2f969c1e3": "2026-11-11T08:33:18Z",
    "708aa93bfb4221e9abc3d0bbb0b0909f896bb23f": "2026-11-19T15:44:22Z",
}
GUESS_FILE = re.compile(r"(\d{4}-\d{2}-\d{2})-([a-z0-9-]{1,20})\.csv")
RIGHT, WRONG, WAITING, VOID = "right", "wrong", "waiting", "void"


@dataclass(frozen=True)
class Guess:
    """One row of a guess file: ``direction`` +1 or -1; ``sha`` the commit that added the file."""

    day: date
    who: str
    flow: str
    instrument: str
    direction: int
    path: str
    sha: str


@dataclass(frozen=True)
class GradedGuess:
    """A guess and its state, with why when it is void or waiting."""

    guess: Guess
    state: str
    reason: str | None = None


def _git(repo: Path, *args: str) -> bytes:
    return subprocess.run(
        ["git", "-c", "core.quotePath=false", "-C", str(repo), *args],
        check=True,
        capture_output=True,
    ).stdout


def guess_files(directory: Path) -> list[tuple[str, str, bytes | None]]:
    """Every file ever added to ``directory`` along ``HEAD``'s first parents, as (path, the oldest
    commit that added it, its bytes there, ``None`` if they cannot be read); none when the directory
    does not exist. A file deleted, renamed or edited later is read as it was added."""
    if not directory.is_dir():
        return []
    log = _git(
        directory,
        "log",
        "--first-parent",
        "--diff-merges=first-parent",
        "--no-renames",
        "--diff-filter=A",
        "--relative",
        "--name-only",
        "--format=%x00%H",
        "HEAD",
        "--",
        ".",
    ).decode("utf-8", errors="replace")
    added: dict[str, str] = {}
    for block in log.split("\0")[1:]:
        sha, *paths = [line for line in block.splitlines() if line]
        for path in paths:
            added[path] = sha
    files: list[tuple[str, str, bytes | None]] = []
    for path, sha in sorted(added.items()):
        if path == ".gitkeep":
            continue
        try:
            files.append((path, sha, _git(directory, "show", f"{sha}:./{path}")))
        except subprocess.CalledProcessError:
            files.append((path, sha, None))
    return files


def read_guesses(
    files: Sequence[tuple[str, str, bytes | None]],
) -> tuple[list[Guess], list[str]]:
    """The guesses in ``files``, and a note for each file that cannot be read; its guesses are
    void, and no file can stop the others."""
    guesses: list[Guess] = []
    bad: list[str] = []
    for path, sha, content in files:
        name = GUESS_FILE.fullmatch(path)
        try:
            if name is None:
                raise ValueError("its name is not <day>-<handle>.csv, lowercase, in data/guesses/")
            if content is None:
                raise ValueError("it cannot be read from its commit")
            reader = csv.DictReader(io.StringIO(content.decode("utf-8-sig")))
            if tuple(reader.fieldnames or ()) != GUESS_COLUMNS:
                raise ValueError(f"its header is not {','.join(GUESS_COLUMNS)}")
            day = date.fromisoformat(name[1])
            rows = []
            for r in reader:
                if None in r or None in r.values():
                    raise ValueError(f"line {reader.line_num}: not three columns")
                if r["direction"] not in ("up", "down"):
                    raise ValueError(f"line {reader.line_num}: direction {r['direction']!r}")
                rows.append(
                    Guess(
                        day,
                        name[2],
                        r["flow"],
                        r["instrument"],
                        1 if r["direction"] == "up" else -1,
                        path,
                        sha,
                    )
                )
        except (ValueError, csv.Error) as exc:
            bad.append(f"{path}: void, {exc}")
            continue
        guesses.extend(rows)
    return guesses, bad


def merged_at(directory: Path, sha: str) -> datetime | None:
    """When GitHub merged the pull request whose merge commit is ``sha``; ``None`` when GitHub
    answers and none matches. A failure to ask is an error, so an outage cannot void a guess."""
    if sha in OLD_REPOSITORY_MERGES:
        return datetime.fromisoformat(OLD_REPOSITORY_MERGES[sha])
    reply = subprocess.run(
        ["gh", "api", f"repos/{GITHUB_REPO}/commits/{sha}/pulls"],
        cwd=directory,
        check=True,
        capture_output=True,
        text=True,
    ).stdout
    for pull in json.loads(reply):
        if pull.get("merge_commit_sha") == sha and pull.get("merged_at"):
            return datetime.fromisoformat(pull["merged_at"])
    return None


def score_guesses(
    guesses: Sequence[Guess],
    merged: Callable[[str], datetime | None],
    con: duckdb.DuckDBPyConnection | None = None,
) -> list[GradedGuess]:
    """Each guess right or wrong on its market's move that day, as rung 2 grades a call; void with
    why when a rule fails; waiting while its release or move is not loaded."""
    connection = con if con is not None else db.get_connection()
    by_name = {flow.cli_name: flow for flow in EVENT_FLOWS}
    times: dict[str, datetime | None] = {}
    seen: set[tuple[str, str, str]] = set()
    releases: dict[str, dict[date, EventInstance]] = {}
    graded = []
    for g in guesses:
        flow = by_name.get(g.flow)
        rule = flow.surprise_rule if flow is not None else None
        released = datetime.combine(g.day, RELEASE_TIME, tzinfo=NEW_YORK)
        if g.sha not in times:
            times[g.sha] = merged(g.sha)
        at = times[g.sha]
        reason = None
        if flow is None or rule is None or not called_live(flow):
            reason = f"{g.flow} is not a flow `live` calls"
        elif not rule.expected_sign.get(g.instrument):
            reason = f"{g.instrument} is not one of {g.flow}'s links"
        elif at is None:
            reason = "not merged through a pull request"
        elif at >= released:
            reason = (
                f"merged {at.astimezone(NEW_YORK):%Y-%m-%d %H:%M} New York, not before "
                f"{released:%H:%M} on {g.day}"
            )
        elif (g.path, g.flow, g.instrument) in seen:
            reason = f"repeats {g.flow} {g.instrument} in its file"
        seen.add((g.path, g.flow, g.instrument))
        if reason is not None or flow is None:
            graded.append(GradedGuess(g, VOID, reason))
            continue
        if flow.cli_name not in releases:
            releases[flow.cli_name] = {
                release_date(e): e for e in stored_events(flow, con=connection)
            }
        events = releases[flow.cli_name]
        event = events.get(g.day)
        if event is None:
            if any(day > g.day for day in events):
                graded.append(GradedGuess(g, VOID, f"{g.flow} had no release on {g.day}"))
            else:
                graded.append(GradedGuess(g, WAITING, "the release is not loaded"))
            continue
        move = connection.execute(
            "SELECT ret_1d FROM observations WHERE event_id = ? AND instrument = ?",
            [event.event_id, g.instrument],
        ).fetchone()
        if move is None or move[0] is None:
            graded.append(GradedGuess(g, WAITING, "its move is not loaded"))
            continue
        graded.append(GradedGuess(g, RIGHT if g.direction * move[0] > 0 else WRONG))
    return graded


# Step 17 — what follows a Fed decision, over spans (docs/steps/what-follows.md).


SPANS = {"day": 1, "week": 5, "month": 21}
# Step 17, part 2 (docs/steps/what-follows-long.md): `follows --long` alone reads these.
LONG_SPANS = {"quarter": 63, "year": 252}
ONE_CYCLE, TOO_FEW_CYCLES = "one cycle", "too few cycles"
FOLLOW_P_BAR = 0.01
CUT, HOLD, HIKE = "cut", "hold", "hike"
KINDS = (CUT, HOLD, HIKE)
UP, SAME, DOWN = "up", "about the same", "down"
OUTCOMES = (UP, SAME, DOWN)
CANT_SAY = "can't say"
# A release's kinds, from its surprise against the consensus (docs/steps/what-follows-jobs.md).
ABOVE, AS_EXPECTED, BELOW = "above", "as expected", "below"
SURPRISE_KINDS = (ABOVE, AS_EXPECTED, BELOW)
# A placebo decision sits this many closes before, and after, the real one, and never less than
# the span, so the two spans share no move (docs/steps/what-follows.md, amended 2026-11-04).
PLACEBO_SHIFT = 10
# A walk-forward record holds only this far above the mean base rate of its answers.
ABOVE_BASE = 0.10


def fed_kinds(events: Iterable[EventInstance], rates: Mapping[date, float]) -> dict[int, str]:
    """Each decision's kind by event id, from the target rate ``TARGET_EFFECT_DAYS`` after its New
    York day against the day before; a decision with either rate missing has none."""
    kinds = {}
    for event in events:
        day = release_date(event)
        before = rates.get(day - timedelta(days=1))
        after = rates.get(day + timedelta(days=TARGET_EFFECT_DAYS))
        if before is not None and after is not None:
            kinds[event.event_id] = HOLD if after == before else CUT if after < before else HIKE
    return kinds


def fed_cycles(kinds: Sequence[str]) -> list[int]:
    """A cycle number for each decision, in date order: a cut cycle runs from a cut to the last cut
    before the next hike, holds between them not ending it; a hike cycle likewise; a run of holds is
    consecutive holds, ended by any cut or hike."""
    cycles: list[int] = []
    number, previous, last_move, move_cycle = -1, None, None, -1
    for kind in kinds:
        if kind == HOLD:
            if previous != HOLD:
                number += 1
            cycles.append(number)
        else:
            if kind != last_move:
                number += 1
                move_cycle = number
            cycles.append(move_cycle)
            last_move = kind
        previous = kind
    return cycles


# Bank Rate from 2007-12-06, before the first change in data/seed/boe-changes.csv; the Bank of
# Canada's target from 2007-12-04, before the first in data/seed/boc-changes.csv.
BOE_RATE_BEFORE = 5.5
BOC_RATE_BEFORE = 4.25
# The SNB's: the midpoint of its LIBOR target range, 2.25% to 3.25%, from 2007-09-13.
SNB_RATE_BEFORE = 2.75


def boe_kinds(
    events: Iterable[EventInstance],
    changes: Mapping[date, float],
    before: float = BOE_RATE_BEFORE,
) -> dict[int, str]:
    """Each BoE (or BoC) decision's kind by event id, from the Bank's changes (new rate by day),
    the first against ``before``: on a change's day a cut or a hike by it, any other a hold; the
    first decision has none."""
    by_day = {}
    for day, rate in sorted(changes.items()):
        by_day[day] = CUT if rate < before else HIKE
        before = rate
    ordered = sorted(events, key=lambda e: e.event_ts)
    return {e.event_id: by_day.get(release_date(e), HOLD) for e in ordered[1:]}


def ecb_kinds(events: Iterable[EventInstance], rates: Mapping[date, float]) -> dict[int, str]:
    """Each ECB decision's kind by event id, its rate against the last earlier decision's that has
    one; a decision with no rate, or with none before it, has none."""
    kinds = {}
    before = None
    for event in sorted(events, key=lambda e: e.event_ts):
        rate = rates.get(release_date(event))
        if rate is None:
            continue
        if before is not None:
            kinds[event.event_id] = HOLD if rate == before else CUT if rate < before else HIKE
        before = rate
    return kinds


class Span(NamedTuple):
    start: date
    end: date
    move: float


def span_moves(
    closes: Sequence[DailyClosingPrice],
    unit: str,
    c: int,
    gap: int = MAX_CLOSE_GAP_DAYS,
    rolls: frozenset[date] = frozenset(),
) -> dict[date, Span]:
    """Every span of ``c`` closes keyed on its first close: from the close before it to the
    ``c``-th close from it, signed; a span with a hole in the data is skipped, as in
    ``weekly_moves``, and so is one holding the move of a day in ``rolls``
    (docs/steps/softs-after-events.md)."""
    spans = {}
    for i in range(1, len(closes) - c + 1):
        window = closes[i - 1 : i + c]
        if all(
            (after.day - before.day).days <= gap
            for before, after in zip(window, window[1:], strict=False)
        ) and not any(close.day in rolls for close in window[1:]):
            spans[closes[i].day] = Span(
                window[0].day, window[-1].day, release_move(window[0], window[-1], unit)
            )
    return spans


def outcome(move: float, cut: float) -> str:
    """*About the same* at or under the cut: a move of exactly the cut, as a whole basis point
    often is, counts there (step 57, R9, the owner's choice of 2026-11-24)."""
    if abs(move) <= cut:
        return SAME
    return UP if move > 0 else DOWN


@dataclass(frozen=True)
class Base:
    """A market's spans of one length: the cut under which a move is about the same, and each
    outcome's share."""

    cut: float
    rates: dict[str, float]
    # How many spans the shares rest on; none for a base averaged over several (the CEO's).
    n: int | None = None

    @property
    def up_share(self) -> float:
        moved = self.rates[UP] + self.rates[DOWN]
        return self.rates[UP] / moved if moved else math.nan


def base_of(moves: Sequence[float]) -> Base | None:
    """The cut at the lower third of absolute moves and each outcome's share; none under two."""
    if len(moves) < 2:
        return None
    cut = quantiles([abs(move) for move in moves], n=3, method="inclusive")[0]
    counts = {o: 0 for o in OUTCOMES}
    for move in moves:
        counts[outcome(move, cut)] += 1
    return Base(cut, {o: counts[o] / len(moves) for o in OUTCOMES}, len(moves))


class BaseSoFar:
    """``base_of`` over moves added one at a time, for the walk-forward: the moves kept sorted, so
    each base costs a few bisections instead of a sort and a count; the same cut and shares."""

    def __init__(self) -> None:
        self.sizes: list[float] = []
        self.ups: list[float] = []
        self.downs: list[float] = []
        self.flat = 0

    def add(self, move: float) -> None:
        insort(self.sizes, abs(move))
        if move > 0:
            insort(self.ups, move)
        elif move < 0:
            insort(self.downs, -move)
        else:
            self.flat += 1

    def base(self) -> Base | None:
        n = len(self.sizes)
        if n < 2:
            return None
        # statistics.quantiles(n=3, method="inclusive")[0], as base_of takes it.
        j, delta = divmod(n - 1, 3)
        cut = (self.sizes[j] * (3 - delta) + self.sizes[j + 1] * delta) / 3
        up_same = bisect_right(self.ups, cut)
        down_same = bisect_right(self.downs, cut)
        counts = {
            UP: len(self.ups) - up_same,
            SAME: self.flat + up_same + down_same,
            DOWN: len(self.downs) - down_same,
        }
        return Base(cut, {o: counts[o] / n for o in OUTCOMES}, n)


def span_answer(counts: Mapping[str, int], same_rate: float, up_share: float) -> tuple[str, float]:
    """The outcome after a kind of event, with its chance: *about the same* against its rate on all
    events, *up* and *down* only on the events that moved, against the base's share of up among
    its spans that moved, so a market that only moves more reads as no direction."""
    n = sum(counts[o] for o in OUTCOMES)
    if n < MIN_EVENT_DAYS:
        return TOO_FEW, math.nan
    chances = {}
    if 0 < same_rate < 1:
        chances[SAME] = stats.binomial_tail(counts[SAME], n, same_rate)
    moved = counts[UP] + counts[DOWN]
    if moved and 0 < up_share < 1:
        chances[UP] = stats.binomial_tail(counts[UP], moved, up_share)
        chances[DOWN] = stats.binomial_tail(counts[DOWN], moved, 1 - up_share)
    if not chances:
        return CANT_SAY, math.nan
    best = min(chances.values())
    winners = [o for o, chance in chances.items() if chance == best]
    if best < FOLLOW_P_BAR and len(winners) == 1:
        return winners[0], best
    return CANT_SAY, best


def _answer(spans: Iterable[Span], base: Base) -> tuple[str, float, dict[str, int]]:
    counts = {o: 0 for o in OUTCOMES}
    for span in spans:
        counts[outcome(span.move, base.cut)] += 1
    answer, chance = span_answer(counts, base.rates[SAME], base.up_share)
    return answer, chance, counts


@dataclass(frozen=True)
class Follow:
    """One kind's record on one market over one span length."""

    counts: dict[str, int]
    overlapped: int
    holes: int
    base: Base | None
    answer: str
    chance: float
    period: bool
    graded: int
    right: int
    walk_chance: float
    verdict: str
    by_cycle: tuple[int, str] | None = None


class Kept(NamedTuple):
    """A decision in the non-overlap walk: ``status`` kept, left out, a hole, or none when it has
    no reaction close in ``closes``; ``reaction`` the index of its reaction close; ``open`` when its
    span's last close is not in ``closes`` yet; ``overlaps`` when a span with a hole starts before the
    end of the last one kept."""

    status: str
    reaction: int | None = None
    open: bool = False
    overlaps: bool = False


KEPT, LEFT_OUT, HOLE, NO_CLOSE = "kept", "left out", "hole", "none"


def kept_keys(
    decisions: Sequence[tuple[date, str]],
    closes: Sequence[DailyClosingPrice],
    spans: Mapping[date, Span],
    c: int,
    after: bool = False,
    gap: int = MAX_CLOSE_GAP_DAYS,
) -> tuple[list[Kept], set[date]]:
    """Part 1's non-overlap walk over ``decisions``, oldest first: a decision is left out if its
    span starts before the end of the last one kept, whatever its kind; one whose span is still open
    counts as kept, ending ``c`` closes on (docs/steps/trigger-file.md). Also every reaction close,
    and with ``after`` every close after one, for the placebo to skip."""
    index = {close.day: i for i, close in enumerate(closes)}
    walk: list[Kept] = []
    reacted: set[date] = set()
    last_end: int | None = None
    for day, _kind in decisions:
        pair = closing_price_before_after(closes, day, gap)
        if pair == BEFORE_HISTORY or day > closes[-1].day:
            walk.append(Kept(NO_CLOSE))
            continue
        if isinstance(pair, str):
            walk.append(Kept(HOLE))
            continue
        r = index[pair[1].day]
        reacted.add(closes[r].day)
        k = r + 1 if after else r
        if k < len(closes):
            reacted.add(closes[k].day)
        is_open = k + c > len(closes)
        if not is_open and closes[k].day not in spans:
            walk.append(Kept(HOLE, r, overlaps=last_end is not None and k - 1 < last_end))
            continue
        if last_end is not None and k - 1 < last_end:
            walk.append(Kept(LEFT_OUT, r, is_open))
            continue
        walk.append(Kept(KEPT, r, is_open))
        last_end = k + c - 1
    return walk, reacted


def follow_market(
    decisions: Sequence[tuple[date, str]],
    closes: Sequence[DailyClosingPrice],
    unit: str,
    c: int,
    order: Sequence[str] = KINDS,
    after: bool = False,
    cycles: Sequence[int] | None = None,
    gap: int = MAX_CLOSE_GAP_DAYS,
    shift: int = PLACEBO_SHIFT,
    rolls: frozenset[date] = frozenset(),
    skip_events: bool = True,
) -> dict[str, Follow]:
    """Each kind's record on one market over spans of ``c`` closes; with ``cycles``, a cycle
    number per decision, also its answer counting each cycle once (``by_cycle``).

    ``decisions`` are (first reaction day on this market, kind), oldest first. A decision is left
    out if its span starts before the end of the last one kept, whatever its kind, or has a hole.
    With ``after``, a decision's span is keyed on the close after its reaction close, so it starts
    at that close (docs/steps/after-the-day.md). A decision whose span is still open is not counted. A span holding a day in ``rolls`` is skipped, as a hole is.
    Without ``skip_events``, a placebo key landing on another decision's close is kept, for series
    where every reading is an event's (step 93).
    """
    spans = span_moves(closes, unit, c, gap, rolls)
    index = {close.day: i for i, close in enumerate(closes)}
    keys: dict[str, list[date]] = {kind: [] for kind in order}
    overlapped = dict.fromkeys(order, 0)
    holes = dict.fromkeys(order, 0)
    firsts: dict[str, dict[int, date]] = {kind: {} for kind in order}
    walk, reacted = kept_keys(decisions, closes, spans, c, after, gap)
    numbers = cycles if cycles is not None else [0] * len(decisions)
    for (_day, kind), kept, cycle in zip(decisions, walk, numbers, strict=True):
        if kept.status == HOLE:
            holes[kind] += 1
        elif kept.open or kept.reaction is None:
            continue
        elif kept.status == LEFT_OUT:
            overlapped[kind] += 1
        else:
            keys[kind].append(closes[kept.reaction + (1 if after else 0)].day)
            firsts[kind].setdefault(cycle, keys[kind][-1])
    by_end = sorted(spans.items(), key=lambda item: item[1].end)
    follows = {
        kind: _follow(
            keys[kind],
            spans,
            by_end,
            closes,
            index,
            reacted if skip_events else set(),
            overlapped[kind],
            holes[kind],
            max(shift, c + 1 if after else c),
        )
        for kind in order
    }
    if cycles is None:
        return follows
    return {
        kind: _by_cycle(f, [spans[key] for key in firsts[kind].values()])
        for kind, f in follows.items()
    }


def _by_cycle(f: Follow, firsts: Sequence[Span]) -> Follow:
    """``f`` with its answer counting each cycle once, from the first kept decision of each
    (``firsts``), on the same base: the same answer, ``ONE_CYCLE`` where the cell's answer is not
    repeated, ``TOO_FEW_CYCLES`` under ``MIN_EVENT_DAYS``. A cell holds only if its answer stands."""
    if len(firsts) < MIN_EVENT_DAYS or f.base is None:
        said = TOO_FEW_CYCLES
    else:
        said = _answer(firsts, f.base)[0]
        if f.answer in OUTCOMES and said != f.answer:
            said = ONE_CYCLE
    stands = f.answer not in OUTCOMES or said == f.answer
    verdict = f.verdict if stands or f.verdict != HOLDS else DOESNT_HOLD
    return replace(f, verdict=verdict, by_cycle=(len(firsts), said))


def answer_as_of(
    earlier: Sequence[date],
    before: date,
    spans: Mapping[date, Span],
    by_end: Sequence[tuple[date, Span]],
    first: date,
    ends: Sequence[date] | None = None,
) -> tuple[str, float, dict[str, int], Base] | None:
    """The answer from the spans keyed on ``earlier`` that ended on or before ``before``, against the
    base spans keyed on or after ``first`` that ended by then, with its chance, counts and base;
    none under ``MIN_EVENT_DAYS`` such spans."""
    ended = [spans[k] for k in earlier if spans[k].end <= before]
    if len(ended) < MIN_EVENT_DAYS:
        return None
    upto = bisect_right(ends if ends is not None else [span.end for _, span in by_end], before)
    base = base_of([span.move for k, span in by_end[:upto] if k >= first])
    if base is None:
        return None
    answer, chance, counts = _answer(ended, base)
    return answer, chance, counts, base


def answer_before(
    keys: Sequence[date],
    j: int,
    spans: Mapping[date, Span],
    by_end: Sequence[tuple[date, Span]],
    ends: Sequence[date] | None = None,
) -> tuple[str, Base] | None:
    """The walk-forward answer at the ``j``-th decision, and the base it used: from the decisions
    and the base spans that ended on or before its close before, never anything later; none under
    ``MIN_EVENT_DAYS`` earlier decisions."""
    then = answer_as_of(keys[:j], spans[keys[j]].start, spans, by_end, keys[0], ends)
    return None if then is None else (then[0], then[3])


def _follow(
    keys: Sequence[date],
    spans: Mapping[date, Span],
    by_end: Sequence[tuple[date, Span]],
    closes: Sequence[DailyClosingPrice],
    index: Mapping[date, int],
    reacted: set[date],
    overlapped: int,
    holes: int,
    reach: int,
) -> Follow:
    empty = {o: 0 for o in OUTCOMES}
    if not keys:
        return Follow(
            empty, overlapped, holes, None, TOO_FEW, math.nan, False, 0, 0, math.nan, TOO_FEW
        )
    start = keys[0]
    base = base_of([span.move for key, span in spans.items() if key >= start])
    if base is None:
        return Follow(
            empty, overlapped, holes, None, TOO_FEW, math.nan, False, 0, 0, math.nan, TOO_FEW
        )
    answer, chance, counts = _answer((spans[key] for key in keys), base)
    period = False
    if answer in OUTCOMES:
        for shift in (-reach, reach):
            moved = []
            for key in keys:
                i = index[key] + shift
                if 0 <= i < len(closes) and (day := closes[i].day) in spans and day not in reacted:
                    moved.append(spans[day])
            if _answer(moved, base)[0] == answer:
                period = True
    rates: list[float] = []
    right = 0
    ends = [span.end for _, span in by_end]
    so_far, added = BaseSoFar(), 0
    for j, key in enumerate(keys):
        # answer_before's answer, its base grown as the decisions go forward.
        before = spans[key].start
        upto = bisect_right(ends, before)
        if upto < added:
            so_far, added = BaseSoFar(), 0
        for k, span in by_end[added:upto]:
            if k >= start:
                so_far.add(span.move)
        added = upto
        ended = [spans[k] for k in keys[:j] if spans[k].end <= before]
        base_then = so_far.base() if len(ended) >= MIN_EVENT_DAYS else None
        if base_then is None:
            continue
        said = _answer(ended, base_then)[0]
        if said in OUTCOMES:
            rates.append(base_then.rates[said])
            right += outcome(spans[key].move, base_then.cut) == said
    graded = len(rates)
    walk_chance = stats.poisson_binomial_tail(right, rates) if rates else math.nan
    if graded < MIN_PREDICTIONS:
        verdict = TOO_FEW
    elif (
        right / graded >= HIT_RATE_BAR
        and right / graded >= sum(rates) / graded + ABOVE_BASE
        and walk_chance < FOLLOW_P_BAR
    ):
        verdict = HOLDS
    else:
        verdict = DOESNT_HOLD
    return Follow(
        counts, overlapped, holes, base, answer, chance, period, graded, right, walk_chance, verdict
    )


def release_kinds(flow: EventFlow, con: duckdb.DuckDBPyConnection | None = None) -> dict[int, str]:
    """Each stored release's kind by event id: its surprise on the rule's first measure against the
    rule's ``predicted_from``, *above* at ``noticeable`` or more, *below* at minus that or less,
    *as expected* between; a release with no such surprise has none. With the rule's
    ``kind_decimals`` the surprise is the actual rounded half up to its headline, less the
    consensus (docs/steps/what-follows-cpi.md)."""
    rule = flow.surprise_rule
    if rule is None:
        raise ValueError(f"{flow.cli_name} has no surprise rule")
    connection = con if con is not None else db.get_connection()
    rows = connection.execute(
        "SELECT s.event_id, s.surprise, s.actual_mom, s.expected_mom FROM surprises s "
        "JOIN event_instances e ON e.event_id = s.event_id "
        "WHERE e.event_type = ? AND e.country = ? AND s.measure = ? AND s.baseline = ? "
        "AND s.surprise IS NOT NULL",
        [flow.event_type, flow.country, rule.combinations[0][0], rule.predicted_from],
    ).fetchall()
    return {
        event_id: surprise_kind(rule, actual, expected, surprise)
        for event_id, surprise, actual, expected in rows
    }


# Releases followed only in the markets they reach alone (docs/steps/canada.md, step 57's R4).
ALONE_FOLLOWED = (CA_CPI_FLOW, CH_CPI_FLOW, *CHINA_FLOWS, *US_RELEASE_FLOWS)


def lone_release_kinds(
    flow: EventFlow, con: duckdb.DuckDBPyConnection | None = None
) -> dict[int, str]:
    """Each stored release's kind, as ``release_kinds``, less those another flow's event reaches at
    the same close in every market; each market leaves out its own shared ones in
    ``follow_decisions`` (docs/steps/canada.md, step 57's R4)."""
    shared = list(shared_by_market(flow, con=con).values())
    return {
        i: kind
        for i, kind in release_kinds(flow, con=con).items()
        if not shared or not all(i in ids for ids in shared)
    }


def surprise_kind(
    rule: SurpriseRule, actual: float, expected: float, surprise: float | None = None
) -> str:
    """A release's kind by the rule: *above* at ``noticeable`` or more, *below* at minus that or
    less, *as expected* between; the surprise ``surprise`` if given, else the actual less the
    expected, and with the rule's ``kind_decimals`` the actual rounded half up to its headline less
    the expected."""
    if rule.kind_decimals is not None:
        unit = Decimal(1).scaleb(-rule.kind_decimals)
        headline = Decimal(repr(actual)).quantize(unit, ROUND_HALF_UP)
        surprise = round(float(headline) - expected, 6)
    elif surprise is None:
        surprise = round(actual - expected, 9)
    return (
        ABOVE
        if surprise >= rule.noticeable
        else BELOW
        if surprise <= -rule.noticeable
        else AS_EXPECTED
    )


def follow_decisions(
    flow: EventFlow,
    kinds: Mapping[int, str],
    order: Sequence[str],
    con: duckdb.DuckDBPyConnection | None = None,
    after: bool = False,
    long: bool = False,
    before_kind: bool = False,
) -> tuple[list[EventInstance], list[tuple[str, str, str, Follow]]]:
    """The flow's stored events with a kind, oldest first, and a record per kind, span and market,
    in that order; with ``after``, on the spans from each reaction close; with ``long``, over the
    quarter and the year, each cell also answered counting each cycle once. OPEC's spans start at
    each market's close at or after Brent's reaction close, which reads its kind (``opec_start``);
    ``before_kind`` gives its spans from the close before instead, printed but never judged. A flow
    in ``ALONE_FOLLOWED`` leaves out, in each market, the releases it shares there."""
    events = [e for e in stored_events(flow, con=con) if e.event_id in kinds]
    spans = LONG_SPANS if long else SPANS
    cycles = fed_cycles([kinds[e.event_id] for e in events]) if long else None
    judged_opec = flow is OPEC_FLOW and not before_kind
    every_close = {
        instrument: stored_closes(instrument, con=con) for instrument in MVP_PRICE_SERIES
    }
    shared = shared_by_market(flow, con, every_close) if flow in ALONE_FOLLOWED else {}
    by_market = {}
    for instrument, series in MVP_PRICE_SERIES.items():
        closes = every_close[instrument]
        start = opec_start if judged_opec else first_reaction_day
        alone = [e for e in events if e.event_id not in shared.get(instrument, set())]
        decisions = [(start(e, series), kinds[e.event_id]) for e in alone]
        by_market[instrument] = {
            span: follow_market(
                decisions, closes, series.unit, c, order, after or judged_opec, cycles
            )
            for span, c in spans.items()
        }
    cells = [
        (kind, span, instrument, by_market[instrument][span][kind])
        for kind in order
        for span in spans
        for instrument in MVP_PRICE_SERIES
    ]
    return events, cells


# Step 24 — what follows an OPEC+ decision (docs/steps/opec.md): its kind is the sign of the oil
# market's own surprise, copied into the seed's detail; a live one's, Brent's reaction-day move.
OIL_UP, OIL_DOWN = "oil up", "oil down"
OPEC_KINDS = (OIL_UP, OIL_DOWN)
# A live announcement's hour, the seed's rule: 08:00 New York.
OPEC_HOUR = time(8, 0)
# Brent's reaction-day move is the kind: no OPEC span judged starts before that close (step 57,
# R3, docs/steps/technical-fixes.md).
KIND_MARKET = "BRN"
KIND_SERIES = MVP_PRICE_SERIES[KIND_MARKET]


def opec_start(event: EventInstance, series: PriceSeries) -> date:
    """The day of ``series``' first close at or after Brent's reaction close: OPEC's spans start
    there, so none holds the close that reads the kind. Brent's own is its reaction close; a market
    that closes before Brent the same day, Europe's at 11:30 New York or gold at 13:30, starts at
    its next close."""
    brent = datetime.combine(
        first_reaction_day(event, KIND_SERIES), KIND_SERIES.close, tzinfo=KIND_SERIES.zone
    )
    local = brent.astimezone(series.zone)
    return local.date() + timedelta(days=0 if local.time() <= series.close else 1)


# Steps 26 to 28 (docs/steps/war.md, docs/steps/crypto.md, docs/steps/weather.md): one kind
# each, the violent act that set off a crisis, the hack and the landfall; a live trigger's event at
# the war and hack seeds' rule hour, 04:00 UTC.
VIOLENT_ACT = "violent act"
HACK = "hack"
LANDFALL = "landfall"
# Step 30 (docs/steps/floods.md): a flood, measured as history only; it takes no trigger.
FLOOD = "flood"
ONE_KIND = {
    WAR_FLOW.cli_name: VIOLENT_ACT,
    CRYPTO_FLOW.cli_name: HACK,
    WEATHER_FLOW.cli_name: LANDFALL,
    FLOOD_FLOW.cli_name: FLOOD,
}
ONE_KIND_FLOWS: dict[str, DatedShockFlow] = {
    f.cli_name: f for f in (WAR_FLOW, CRYPTO_FLOW, WEATHER_FLOW)
}
SHOCK_HOUR = time(4, 0)


def one_kind(flow: EventFlow, events: Iterable[EventInstance]) -> dict[int, str]:
    """Every event's kind by event id, for a flow of one kind."""
    return dict.fromkeys((e.event_id for e in events), ONE_KIND[flow.cli_name])


def detail_kinds(events: Iterable[EventInstance]) -> dict[int, str]:
    """Each event's kind as its seed's detail names it, by event id."""
    return {e.event_id: e.detail or "" for e in events}


def brent_kind(event: EventInstance, brent: Sequence[DailyClosingPrice]) -> str | None:
    """A live OPEC announcement's kind: *oil up* if Brent closed higher on its reaction day than
    the close before, *oil down* if lower; ``None`` while that close is not in. A flat close is
    neither, and raises."""
    reaction = first_reaction_day(event, KIND_SERIES)
    if not brent or brent[-1].day < reaction:
        return None
    pair = closing_price_before_after(brent, reaction)
    if isinstance(pair, str):
        raise ValueError(f"Brent has no close to read its kind by, around {reaction}")
    before, after = pair
    if after.price == before.price:
        raise ValueError(f"Brent closed flat on {after.day}")
    return OIL_UP if after.price > before.price else OIL_DOWN


# Step 20, part 1 — what follows a CEO's conduct in question (docs/steps/ceo-scandals.md).
SCANDAL = "scandal"
# Step 35 (docs/steps/sp500-additions.md): the one kind of an S&P 500 addition.
ADDED = "added"
# Step 37 (docs/steps/stock-splits.md): a split announced alone, or in an earnings release.
SPLIT_KINDS = ("alone", "with a report")
EXCESS_OVER = "SPY / ES"
EXCESS_MARKET = "vs S&P 500"
# Each event's base: its company's spans in this many closes up to its close before.
BASE_CLOSES = 504
STOCK = PriceSeries("", "pct", time(16, 0), NEW_YORK)


def _shared(
    stock: Sequence[DailyClosingPrice], index: Sequence[DailyClosingPrice]
) -> tuple[list[DailyClosingPrice], list[DailyClosingPrice]]:
    on_index = {close.day: close for close in index}
    shared = [close for close in stock if close.day in on_index]
    return shared, [on_index[close.day] for close in shared]


def excess_spans(
    stock: Sequence[DailyClosingPrice], index: Sequence[DailyClosingPrice], c: int
) -> dict[date, Span]:
    """The stock's spans of ``c`` closes less the index's over the same closes, on the days both
    have, keyed as ``span_moves`` keys them: the excess move, a fraction."""
    shared, on_index = _shared(stock, index)
    index_spans = span_moves(on_index, "pct", c)
    return {
        key: Span(span.start, span.end, span.move - index_spans[key].move)
        for key, span in span_moves(shared, "pct", c).items()
    }


def event_base(
    spans: Mapping[date, Span], closes: Sequence[DailyClosingPrice], r: int
) -> Base | None:
    """The base of an event whose reaction close is ``closes[r]``: its company's spans that lie in
    the ``BASE_CLOSES`` closes ending at its close before; none with fewer closes before it."""
    if r < BASE_CLOSES:
        return None
    first, last = closes[r - BASE_CLOSES].day, closes[r - 1].day
    return base_of([s.move for s in spans.values() if s.start >= first and s.end <= last])


class RatesSoFar:
    """``rates_answer`` over events added one at a time: each chance's distribution grows by the
    new event alone, the same sums in the same order as building it from all of them."""

    def __init__(self) -> None:
        self.counts = {o: 0 for o in OUTCOMES}
        self.same = stats.PoissonBinomial()
        self.up = stats.PoissonBinomial()
        self.down = stats.PoissonBinomial()
        self.moved = 0
        self.unsigned = False

    def add(self, outcome: str, base: Base) -> None:
        self.counts[outcome] += 1
        self.same.add(base.rates[SAME])
        if outcome == SAME:
            return
        self.moved += 1
        if math.isnan(base.up_share):
            self.unsigned = True
        elif not self.unsigned:
            self.up.add(base.up_share)
            self.down.add(1 - base.up_share)

    def answer(self) -> tuple[str, float, dict[str, int]]:
        counts = dict(self.counts)
        if sum(counts.values()) < MIN_EVENT_DAYS:
            return TOO_FEW, math.nan, counts
        chances = {SAME: self.same.tail(counts[SAME])}
        if self.moved and not self.unsigned:
            chances[UP] = self.up.tail(counts[UP])
            chances[DOWN] = self.down.tail(counts[DOWN])
        best = min(chances.values())
        winners = [o for o, chance in chances.items() if chance == best]
        if best < FOLLOW_P_BAR and len(winners) == 1:
            return winners[0], best, counts
        return CANT_SAY, best, counts


def rates_answer(
    outcomes: Sequence[str], bases: Sequence[Base]
) -> tuple[str, float, dict[str, int]]:
    """Part 1's answer with a base per event: *about the same* against each event's rate, *up* and
    *down* on the events that moved against each one's up share, each chance by
    ``stats.poisson_binomial_tail``."""
    so_far = RatesSoFar()
    for o, b in zip(outcomes, bases, strict=True):
        so_far.add(o, b)
    return so_far.answer()


class Scandal(NamedTuple):
    """A kept event: its company's closes and excess spans, its span's key close and its base."""

    closes: Sequence[DailyClosingPrice]
    spans: Mapping[date, Span]
    reacted: set[date]
    k: int
    base: Base

    @property
    def span(self) -> Span:
        return self.spans[self.closes[self.k].day]

    @property
    def outcome(self) -> str:
        return outcome(self.span.move, self.base.cut)


def kept_scandals(
    events: Sequence[tuple[date, str]],
    closes: Mapping[str, Sequence[DailyClosingPrice]],
    index: Sequence[DailyClosingPrice],
    c: int,
    after: bool = False,
) -> tuple[list[Scandal], int, int]:
    """The events of ``events``, (first reaction day, ticker) oldest first, kept on each company's
    excess spans of ``c`` closes with their bases, by their spans' start, with the counts left out
    and holes. A second event at a company inside its first's span is left out; one with a hole,
    no closes or too short a history is a hole; one whose span is open is neither."""
    tickers: dict[str, list[date]] = {}
    for day, ticker in events:
        tickers.setdefault(ticker, []).append(day)
    kept: list[Scandal] = []
    overlapped = holes = 0
    for ticker, days in tickers.items():
        if ticker not in closes:
            holes += len(days)
            continue
        stock = _shared(closes[ticker], index)[0]
        spans = excess_spans(closes[ticker], index, c)
        walk, reacted = kept_keys([(day, SCANDAL) for day in days], stock, spans, c, after)
        for each in walk:
            if each.status == HOLE:
                holes += 1
            elif each.open or each.reaction is None:
                continue
            elif each.status == LEFT_OUT:
                overlapped += 1
            elif (base := event_base(spans, stock, each.reaction)) is None:
                holes += 1
            else:
                kept.append(
                    Scandal(stock, spans, reacted, each.reaction + (1 if after else 0), base)
                )
    kept.sort(key=lambda s: s.span.start)
    return kept, overlapped, holes


def follow_scandals(
    events: Sequence[tuple[date, str]],
    closes: Mapping[str, Sequence[DailyClosingPrice]],
    index: Sequence[DailyClosingPrice],
    c: int,
    after: bool = False,
) -> Follow:
    """The record of ``events``, (first reaction day, ticker) oldest first, on each company's
    excess spans of ``c`` closes, each against its own base, as ``kept_scandals`` keeps them."""
    kept, overlapped, holes = kept_scandals(events, closes, index, c, after)
    return follow_kept(kept, overlapped, holes, max(PLACEBO_SHIFT, c + 1 if after else c))


def follow_kept(
    kept: Sequence[Scandal],
    overlapped: int,
    holes: int,
    reach: int,
    weekday: bool = False,
) -> Follow:
    """The record of ``kept``, each event against its own base: the answer, the placebo moving
    each key ``reach`` closes either way (with ``weekday``, only onto a close of its own weekday),
    and the walk-forward."""
    if not kept:
        empty = {o: 0 for o in OUTCOMES}
        return Follow(
            empty, overlapped, holes, None, TOO_FEW, math.nan, False, 0, 0, math.nan, TOO_FEW
        )
    answer, chance, counts = rates_answer([s.outcome for s in kept], [s.base for s in kept])
    period = False
    if answer in OUTCOMES:
        for shift in (-reach, reach):
            moved = [
                s._replace(k=i)
                for s in kept
                if 0 <= (i := s.k + shift) < len(s.closes)
                and (day := s.closes[i].day) in s.spans
                and day not in s.reacted
                and (not weekday or day.weekday() == s.closes[s.k].day.weekday())
            ]
            if rates_answer([s.outcome for s in moved], [s.base for s in moved])[0] == answer:
                period = True
    rates: list[float] = []
    right = 0
    # Each event's earlier ones are, but for an odd span, the last one's and more: those are
    # added alone, and any other list is built again from its first.
    so_far: RatesSoFar = RatesSoFar()
    added: list[Scandal] = []
    for s in kept:
        earlier = [e for e in kept if e.span.end <= s.span.start]
        if len(earlier) < len(added) or any(a is not b for a, b in zip(earlier, added)):
            so_far, added = RatesSoFar(), []
        for e in earlier[len(added) :]:
            so_far.add(e.outcome, e.base)
        added = earlier
        said = so_far.answer()[0]
        if said in OUTCOMES:
            rates.append(s.base.rates[said])
            right += s.outcome == said
    graded = len(rates)
    walk_chance = stats.poisson_binomial_tail(right, rates) if rates else math.nan
    if graded < MIN_PREDICTIONS:
        verdict = TOO_FEW
    elif (
        right / graded >= HIT_RATE_BAR
        and right / graded >= sum(rates) / graded + ABOVE_BASE
        and walk_chance < FOLLOW_P_BAR
    ):
        verdict = HOLDS
    else:
        verdict = DOESNT_HOLD
    mean = Base(math.nan, {o: sum(s.base.rates[o] for s in kept) / len(kept) for o in OUTCOMES})
    return Follow(
        counts, overlapped, holes, mean, answer, chance, period, graded, right, walk_chance, verdict
    )


def follow_ceo(
    events: Sequence[EventInstance],
    con: duckdb.DuckDBPyConnection | None = None,
    after: bool = False,
) -> list[tuple[str, str, str, Follow]]:
    """The CEO flow's record per span, its events' companies against the S&P 500; a company with
    no closes stored counts as a hole."""
    if any(";" in (e.detail or "") for e in events):
        raise ValueError("two CEO events on one day: give each its own day")
    kinds = dict.fromkeys((e.event_id for e in events), SCANDAL)
    return follow_companies(events, kinds, (SCANDAL,), con, after)


def follow_companies(
    events: Sequence[EventInstance],
    kinds: Mapping[int, str],
    order: Sequence[str],
    con: duckdb.DuckDBPyConnection | None = None,
    after: bool = False,
) -> list[tuple[str, str, str, Follow]]:
    """Each kind's record per span, its events' companies (the detail's first word) against the
    S&P 500, for the CEO flow and the earnings (docs/steps/earnings.md); a company with no closes
    stored counts as a hole."""
    tickers = {e.event_id: (e.detail or "").split(" ")[0] for e in events}
    closes = {}
    for ticker in set(tickers.values()):
        try:
            closes[ticker] = stored_closes(ticker, con=con)
        except ValueError:
            continue
    index = stored_closes(EXCESS_OVER, con=con)
    cells = []
    for kind in order:
        decisions = [
            (first_reaction_day(e, STOCK), tickers[e.event_id])
            for e in events
            if kinds.get(e.event_id) == kind
        ]
        cells += [
            (kind, span, EXCESS_MARKET, follow_scandals(decisions, closes, index, c, after))
            for span, c in SPANS.items()
        ]
    return cells


# Step 31 (docs/steps/earnings.md): a report's kind is the detail's second part.
def earnings_kinds(events: Iterable[EventInstance]) -> dict[int, str]:
    """Every report's kind by event id, from its detail (``MSFT as expected``)."""
    return {e.event_id: (e.detail or "").split(" ", 1)[1] for e in events}


# Step 18, part 2: a trigger arrives (docs/steps/trigger-file.md).
TRIGGER_COLUMNS = ("flow", "day", "kind")
# A CEO scandal's trigger names its company (docs/steps/ceo-scandals.md, step 2b); a file may add
# the column, and it is read for `ceo` alone.
TICKER = "ticker"
TRIGGER_KINDS = {
    "fomc": KINDS,
    "nfp": SURPRISE_KINDS,
    "retail": SURPRISE_KINDS,
    "cpi": SURPRISE_KINDS,
    "claims": SURPRISE_KINDS,
    "ecb": KINDS,
    "ceo": (SCANDAL,),
    "opec": OPEC_KINDS,
    "boe": KINDS,
    "boc": KINDS,
    "snb": KINDS,
    "cacpi": SURPRISE_KINDS,
    "chcpi": SURPRISE_KINDS,
    "ppi": SURPRISE_KINDS,
    "housing": SURPRISE_KINDS,
    "durable": SURPRISE_KINDS,
    "jolts": SURPRISE_KINDS,
    "umich": SURPRISE_KINDS,
    "cncpi": SURPRISE_KINDS,
    "cnpmi": SURPRISE_KINDS,
    "cnip": SURPRISE_KINDS,
    "cntrade": SURPRISE_KINDS,
    "boj": KINDS,
    "war": (VIOLENT_ACT,),
    "crypto": (HACK,),
    "weather": (LANDFALL,),
}
TRIGGER_LOG_COLUMNS = (
    "file",
    "line",
    "flow",
    "day",
    "kind",
    "market",
    "span",
    "merged_at",
    "answer",
    "chance",
    "up",
    "same",
    "down",
    "cut",
    "outcome",
    "result",
)


@dataclass(frozen=True)
class Trigger:
    """One row of a trigger file: ``line`` its line in the file; ``sha`` the commit that added it."""

    path: str
    line: int
    sha: str
    flow: str
    day: date
    kind: str
    ticker: str = ""


def read_triggers(
    files: Sequence[tuple[str, str, bytes | None]],
) -> tuple[list[Trigger], list[str]]:
    """The triggers in ``files``, and a note for each file that cannot be read; its rows are void,
    and no file can stop the others."""
    triggers: list[Trigger] = []
    bad: list[str] = []
    for path, sha, content in files:
        try:
            if not path.endswith(".csv"):
                raise ValueError("its name does not end .csv")
            if content is None:
                raise ValueError("it cannot be read from its commit")
            reader = csv.DictReader(io.StringIO(content.decode("utf-8-sig")))
            header = tuple(reader.fieldnames or ())
            if header not in (TRIGGER_COLUMNS, (*TRIGGER_COLUMNS, TICKER)):
                raise ValueError(f"its header is not {','.join(TRIGGER_COLUMNS)}")
            rows = []
            for r in reader:
                if None in r or None in r.values():
                    width = "three" if header == TRIGGER_COLUMNS else "four"
                    raise ValueError(f"line {reader.line_num}: not {width} columns")
                try:
                    day = date.fromisoformat(r["day"])
                except ValueError:
                    raise ValueError(f"line {reader.line_num}: day {r['day']!r}") from None
                ticker = r.get(TICKER, "") if r["flow"] == "ceo" else ""
                rows.append(Trigger(path, reader.line_num, sha, r["flow"], day, r["kind"], ticker))
        except (ValueError, csv.Error) as exc:
            bad.append(f"{path}: void, {exc}")
            continue
        triggers.extend(rows)
    return triggers, bad


def _span_move(
    spans: Mapping[date, Span], closes: Sequence[DailyClosingPrice], k: int, c: int
) -> float | str | None:
    """The span keyed on close ``k``: its move, ``HOLE`` when it has a hole, none while open."""
    if k + c > len(closes):
        return None
    span = spans.get(closes[k].day)
    return HOLE if span is None else span.move


def answer_triggers(
    triggers: Sequence[Trigger],
    merged: Callable[[str], datetime | None],
    events: Mapping[str, Sequence[EventInstance]],
    kinds: Mapping[str, Mapping[int, str]],
    closes: Mapping[str, Sequence[DailyClosingPrice]],
    log: Sequence[Mapping[str, str]],
    companies: Mapping[str, Sequence[DailyClosingPrice]] | None = None,
) -> tuple[list[dict[str, str]], list[str]]:
    """The log with each trigger's new rows added and empty outcomes filled, and the lines
    ``triggers`` prints. ``events`` and ``kinds`` are by flow name, the events oldest first;
    ``closes`` by market; ``companies`` each company's closes by ticker, for `ceo`."""
    times = {t.sha: merged(t.sha) for t in triggers}
    order = sorted(
        triggers,
        key=lambda t: (times[t.sha] or datetime.max.replace(tzinfo=UTC), t.path, t.line),
    )
    by_key = {(r["file"], r["line"], r["market"], r["span"]): dict(r) for r in log}
    cache: dict[
        tuple[str, str, str, int, date | None],
        tuple[dict[date, Span], list[tuple[date, Span]], list[Kept], list[date]],
    ] = {}
    lines: list[str] = []
    seen: set[tuple[str, date, str]] = set()
    history: dict[int, list[Scandal]] = {}
    filed: dict[str, set[date]] = {}
    for t in order:
        at = times[t.sha]
        head = f"{t.path}:{t.line} {t.flow} {t.day} {t.kind}" + (f" {t.ticker}" if t.ticker else "")
        reason = None
        if t.flow not in TRIGGER_KINDS:
            reason = f"{t.flow} is not one of {', '.join(TRIGGER_KINDS)}"
        elif t.kind not in TRIGGER_KINDS[t.flow]:
            reason = f"{t.kind!r} is not a kind of {t.flow}"
        elif t.flow == "ceo" and not t.ticker:
            reason = "a ceo trigger names its company in a ticker column"
        elif at is None:
            reason = "not merged through a pull request"
        elif (t.flow, t.day, t.ticker) in seen:
            reason = f"repeats {t.flow} {t.day}, filed earlier"
        if reason is not None or at is None:
            lines.append(f"{head}: void, {reason}")
            continue
        seen.add((t.flow, t.day, t.ticker))
        if t.flow == "ceo":
            lines += _ceo_trigger(
                t, at, head, events.get(t.flow, []), companies or {}, closes, by_key, history
            )
            continue
        flow_events = events.get(t.flow, [])
        flow_kinds = kinds.get(t.flow, {})
        event = next((e for e in flow_events if release_date(e) == t.day), None)
        if event is None and t.flow == OPEC_FLOW.cli_name:
            event = OPEC_FLOW.event_instance(
                datetime.combine(t.day, OPEC_HOUR, tzinfo=OPEC_FLOW.zone), t.kind
            )
            try:
                live = brent_kind(event, closes[KIND_MARKET])
            except ValueError as exc:
                lines.append(f"{head}: void, {exc}")
                continue
            if live is None:
                lines.append(f"{head}: waiting, Brent's reaction close is not in")
                continue
            if live != t.kind:
                lines.append(f"{head}: void, Brent's reaction day gives {live}, not {t.kind}")
                continue
            flow_events = sorted([*flow_events, event], key=lambda e: e.event_ts)
            flow_kinds = {**flow_kinds, event.event_id: live}
        if event is None and t.flow in ONE_KIND:
            shock = ONE_KIND_FLOWS[t.flow]
            event = shock.event_instance(
                datetime.combine(t.day, SHOCK_HOUR, tzinfo=shock.zone), "a live trigger"
            )
            flow_events = sorted([*flow_events, event], key=lambda e: e.event_ts)
            flow_kinds = {**flow_kinds, event.event_id: ONE_KIND[t.flow]}
        if event is None:
            if any(release_date(e) > t.day for e in flow_events):
                lines.append(f"{head}: void, {t.flow} had no event on {t.day}")
            else:
                lines.append(f"{head}: waiting, the event is not stored")
            continue
        stored = flow_kinds.get(event.event_id)
        if stored is None:
            lines.append(f"{head}: waiting, its kind is not stored")
            continue
        if stored != t.kind:
            lines.append(f"{head}: void, the stored kind is {stored}, not {t.kind}")
            continue
        lines.append(f"{head}, merged {at.astimezone(NEW_YORK):%Y-%m-%d %H:%M} New York")
        decided = [e for e in flow_events if e.event_id in flow_kinds]
        lone = next((f for f in ALONE_FOLLOWED if f.cli_name == t.flow), None)
        shared = shared_by_market(lone, markets=closes) if lone is not None else {}
        for market, series in MVP_PRICE_SERIES.items():
            if event.event_id in shared.get(market, set()):
                lines.append(f"  {market}: shared, another release reaches the same close")
                continue
            alone = [e for e in decided if e.event_id not in shared.get(market, set())]
            position = alone.index(event)
            deadline = datetime.combine(
                first_reaction_day(event, series), series.close, tzinfo=series.zone
            )
            if at >= deadline:
                lines.append(
                    f"  {market}: late, merged {at.astimezone(deadline.tzinfo):%Y-%m-%d %H:%M}, "
                    f"its reaction close {deadline:%Y-%m-%d %H:%M %Z}"
                )
                continue
            market_closes = closes[market]
            begins = opec_start if t.flow == OPEC_FLOW.cli_name else first_reaction_day
            decisions = [(begins(e, series), flow_kinds[e.event_id]) for e in alone]
            for span, c in SPANS.items():
                # A live OPEC day joins its flow's events for its own trigger alone.
                key_day = t.day if event.event_id not in kinds.get(t.flow, {}) else None
                if (t.flow, t.kind, market, c, key_day) not in cache:
                    spans = span_moves(market_closes, series.unit, c)
                    walk, _ = kept_keys(decisions, market_closes, spans, c, after=True)
                    by_kind = [
                        market_closes[kept.reaction + 1].day
                        for (_, kind), kept in zip(decisions, walk, strict=True)
                        if kind == t.kind
                        and kept.status == KEPT
                        and not kept.open
                        and kept.reaction is not None
                    ]
                    by_end = sorted(spans.items(), key=lambda item: item[1].end)
                    cache[(t.flow, t.kind, market, c, key_day)] = (spans, by_end, walk, by_kind)
                spans, by_end, walk, by_kind = cache[(t.flow, t.kind, market, c, key_day)]
                kept = walk[position]
                if kept.reaction is None:
                    state = "waiting" if kept.status == NO_CLOSE else "a hole before its reaction"
                    lines.append(f"  {market} {span}: {state}")
                    continue
                filed.setdefault(t.flow, set()).add(t.day)
                key = (t.path, str(t.line), market, span)
                row = by_key.get(key)
                if row is None:
                    row = dict.fromkeys(TRIGGER_LOG_COLUMNS, "")
                    row.update(
                        file=t.path,
                        line=str(t.line),
                        flow=t.flow,
                        day=t.day.isoformat(),
                        kind=t.kind,
                        market=market,
                        span=span,
                        merged_at=at.astimezone(UTC).isoformat(timespec="seconds"),
                    )
                    if kept.status == LEFT_OUT or kept.overlaps:
                        row["answer"] = LEFT_OUT
                    else:
                        before = market_closes[kept.reaction].day
                        then = (
                            answer_as_of(by_kind, before, spans, by_end, by_kind[0])
                            if by_kind
                            else None
                        )
                        if then is None:
                            row["answer"] = TOO_FEW
                        else:
                            answer, chance, counts, base = then
                            row.update(
                                answer=answer,
                                chance="" if math.isnan(chance) else repr(chance),
                                up=str(counts[UP]),
                                same=str(counts[SAME]),
                                down=str(counts[DOWN]),
                                cut=repr(base.cut),
                            )
                    by_key[key] = row
                if row["cut"] and not row["outcome"]:
                    move = _span_move(spans, market_closes, kept.reaction + 1, c)
                    if move == HOLE:
                        row["outcome"] = HOLE
                    elif isinstance(move, float):
                        row["outcome"] = outcome(move, float(row["cut"]))
                        if row["answer"] in OUTCOMES:
                            row["result"] = RIGHT if row["outcome"] == row["answer"] else WRONG
                graded = f", {row['outcome']}" + (f", {row['result']}" if row["result"] else "")
                lines.append(
                    f"  {market} {span}: {row['answer']}"
                    + (f" ({row['up']}/{row['same']}/{row['down']})" if row["up"] else "")
                    + (graded if row["outcome"] else "")
                )
    for flow, days in sorted(filed.items()):
        start = min(days)
        for e in events.get(flow, []):
            if (day := release_date(e)) >= start and day not in days:
                lines.append(f"not filed: {flow} {day}")
    markets = list(MVP_PRICE_SERIES)
    spans_order = list(SPANS)
    rows = sorted(
        by_key.values(),
        key=lambda r: (
            r["file"],
            int(r["line"]),
            markets.index(r["market"]) if r["market"] in markets else len(markets),
            spans_order.index(r["span"]) if r["span"] in spans_order else len(spans_order),
        ),
    )
    return rows, lines


# Step 20, part 2 (docs/steps/article-to-trigger.md): a pasted text read into a kind, by rules
# written on the dev set only. A departure is a word of leaving close to a chief executive; it is
# the kind when a word of the CEO's own conduct is close to that departure. Conduct close to a
# chief executive with no departure anywhere is the second kind, read and never answered.
CONDUCT_NO_DEPARTURE = "conduct"
_CHIEF = re.compile(
    r"chief executive|\bCEO\b|\bC\.E\.O\b|\bchief exec\b|president and chief|chairman and chief",
    re.I,
)
_LEAVES = re.compile(
    r"\bresign|\bstep(?:s|ped|ping)? (?:down|aside)|\bterminat|\bfired\b|\bfires\b|\bousts?\b"
    r"|\bousted\b|\bdismiss|\bforced out\b|\bpushed out\b|\bdeparture\b|\bdeparts?\b|\bdeparted\b"
    r"|\bleaves?\b|\bleaving\b|\bleft the company\b|\bis out\b|\bout as\b|\blost (?:his|her) job\b"
    r"|\bseparat(?:ed|ion) from\b|\breplac(?:ed|es|ing)\b|\bsucceed|\bquits?\b",
    re.I,
)
_CONDUCT = re.compile(
    r"personal conduct|personal behavio|code of (?:business )?conduct|code of ethics"
    r"|\b(?:his|her) (?:own |personal )?conduct\b|allegations? (?:of|regarding|about) (?:his|her)"
    r"|\bconsensual\b|\brelationship with (?:a|an) (?:female |male |former |junior )?"
    r"(?:employee|executive|subordinate|colleague|woman|consultant|contractor)"
    r"|improper relationship|personal relationship|romantic|\baffair\b|\bsexual|\bharassment\b"
    r"|\bmisconduct\b|inappropriate|offensive conduct|zero.tolerance|\bdrunk|\bDUI\b"
    r"|personal expenses|expense (?:report|account)s?|\bmisstat\w* (?:his|her) (?:academic|degree)"
    r"|\b(?:academic|educational) (?:record|credentials|background)|(?:his|her) r[ée]sum[ée]\b"
    r"|r\u00e9sum\u00e9|ethics and core values|\bbehavio(?:u)?rs?\b",
    re.I,
)
_TICKER = re.compile(
    r"\((?:NYSE|NASDAQ|Nasdaq|NasdaqGS|NasdaqGM|NYSE American|AMEX|NYSE MKT)\s*:\s*([A-Z]{1,5})"
    r"(?:\.[A-Z])?\)|\b(?:NYSE|NASDAQ|Nasdaq)\s*:\s*([A-Z]{1,5})\b"
)
_MONTHS = {
    m: i + 1
    for i, ms in enumerate(
        [
            ("january", "jan"),
            ("february", "feb"),
            ("march", "mar"),
            ("april", "apr"),
            ("may",),
            ("june", "jun"),
            ("july", "jul"),
            ("august", "aug"),
            ("september", "sept", "sep"),
            ("october", "oct"),
            ("november", "nov"),
            ("december", "dec"),
        ]
    )
    for m in ms
}
_MONTH = "|".join(sorted(_MONTHS, key=len, reverse=True))
_DATE = re.compile(
    rf"\b(?:(?P<m1>{_MONTH})\.? (?P<d1>\d{{1,2}}),? (?P<y1>(?:19|20)\d\d)"
    rf"|(?P<d2>\d{{1,2}}) (?P<m2>{_MONTH})\.?,? (?P<y2>(?:19|20)\d\d)"
    r"|(?P<y3>(?:19|20)\d\d)-(?P<m3>\d\d)-(?P<d3>\d\d))\b",
    re.I,
)
_CLOCK = re.compile(
    r"\b(?P<h>\d{1,2}):(?P<m>\d\d)\s*(?P<ap>a\.?m\.?|p\.?m\.?)?\s*"
    r"(?P<zone>E[SD]?T|Eastern|P[SD]?T|Pacific|C[SD]?T|Central|GMT|UTC)\b",
    re.I,
)
_ZONES = {"e": "America/New_York", "p": "America/Los_Angeles", "c": "America/Chicago"}
_HEDGE = re.compile(
    r"\bcall(?:s|ed|ing)? (?:on \w+ )?for\b|\burg(?:e|es|ed|ing)\b|\bdemand|\bpressure\b"
    r"|\brefus|\bdeclin|\bno plans? to\b|\bwhether\b|\bwill not\b|\bwon't\b|\bwould not\b"
    r"|\bnot (?:going|planning) to\b|\bshould\b|\bmust\b",
    re.I,
)
# How near, in characters, a departure's chief executive is, its conduct, and a hedge before it.
_NEAR_HEDGE = 40
_NEAR_CHIEF = 120
_NEAR_CONDUCT = 300


@dataclass(frozen=True)
class Reading:
    """What a text reports: ``ceo`` (a departure over the CEO's own conduct) or
    ``CONDUCT_NO_DEPARTURE``; its own first date, the time beside it in New York if given, and a
    ticker if the text gives one."""

    kind: str
    day: date | None
    at: time | None
    ticker: str


def _near(text: str, pattern: re.Pattern[str], start: int, end: int, reach: int) -> bool:
    return pattern.search(text, max(0, start - reach), end + reach) is not None


def _departures(text: str) -> list[tuple[int, int]]:
    """Each word of leaving near a chief executive, unless the words before it only ask for one
    or refuse it ("called for him to step down", "has no plans to resign")."""
    return [
        (m.start(), m.end())
        for m in _LEAVES.finditer(text)
        if _near(text, _CHIEF, m.start(), m.end(), _NEAR_CHIEF)
        and not _HEDGE.search(text, max(0, m.start() - _NEAR_HEDGE), m.start())
    ]


def _own_day(text: str) -> tuple[date | None, time | None]:
    """The text's own day: the first date with a clock beside it (a release's or a story's stamp),
    else the first date; with the clock, in New York."""
    first: date | None = None
    for m in _DATE.finditer(text):
        g = m.groupdict()
        try:
            if g["y1"]:
                day = date(int(g["y1"]), _MONTHS[g["m1"].lower()], int(g["d1"]))
            elif g["y2"]:
                day = date(int(g["y2"]), _MONTHS[g["m2"].lower()], int(g["d2"]))
            else:
                day = date(int(g["y3"]), int(g["m3"]), int(g["d3"]))
        except ValueError:
            continue
        first = first or day
        clock = _CLOCK.search(text, max(0, m.start() - 60), m.end() + 60)
        if clock is None:
            continue
        hour, minute = int(clock["h"]) % 12 if clock["ap"] else int(clock["h"]), int(clock["m"])
        if clock["ap"] and clock["ap"].lower().startswith("p"):
            hour += 12
        if hour > 23 or minute > 59:
            continue
        letter = clock["zone"][0].lower()
        zone = ZoneInfo(_ZONES[letter]) if letter in _ZONES else UTC
        seen = datetime.combine(day, time(hour, minute), tzinfo=zone).astimezone(NEW_YORK)
        return seen.date(), seen.time()
    return first, None


def read_article(text: str) -> Reading | None:
    """The kind a text reports, or None for *not a measured kind*
    (docs/steps/article-to-trigger.md). The departure is read first: a text naming a CEO's
    departure is never the second kind."""
    departures = _departures(text)
    if any(_near(text, _CONDUCT, s, e, _NEAR_CONDUCT) for s, e in departures):
        kind = "ceo"
    elif not departures and any(
        _near(text, _CHIEF, m.start(), m.end(), _NEAR_CHIEF) for m in _CONDUCT.finditer(text)
    ):
        kind = CONDUCT_NO_DEPARTURE
    else:
        return None
    ticker = _TICKER.search(text)
    day, at = _own_day(text)
    return Reading(kind, day, at, (ticker[1] or ticker[2]) if ticker else "")


def article_day(reading: Reading, trading_days: Sequence[date]) -> date | None:
    """The day a trigger from this reading is filed under: the first trading day on or after the
    text's own day, or after it when the text's time is at or after the 16:00 close."""
    if reading.day is None:
        return None
    after = reading.at is not None and reading.at >= STOCK.close
    i = (bisect_right if after else bisect_left)(trading_days, reading.day)
    return trading_days[i] if i < len(trading_days) else None


def _ceo_trigger(
    t: Trigger,
    at: datetime,
    head: str,
    events: Sequence[EventInstance],
    companies: Mapping[str, Sequence[DailyClosingPrice]],
    closes: Mapping[str, Sequence[DailyClosingPrice]],
    by_key: dict[tuple[str, str, str, str], dict[str, str]],
    history: dict[int, list[Scandal]],
) -> list[str]:
    """A CEO scandal's trigger, its lines, its rows added to ``by_key``: on its company against
    the S&P 500 from the first close on or after its day, answered from the stored scandals whose
    spans ended by then, each against its own base, and graded against the company's own base
    (docs/steps/ceo-scandals.md, step 2b). A company with no closes gives no answer, and a scandal
    whose company has none is left out of the history; neither waits."""
    stock, index = companies.get(t.ticker), closes[EXCESS_OVER]
    if stock is None:
        return [f"{head}: void, no closes for {t.ticker}, so no answer"]
    missing = {e.detail or "" for e in events} - set(companies)
    shared = _shared(stock, index)[0]
    if not shared or t.day > shared[-1].day:
        return [f"{head}: waiting, no close on or after its day"]
    pair = closing_price_before_after(shared, t.day)
    if isinstance(pair, str):
        why = "no close before its day" if pair == BEFORE_HISTORY else "a hole around its day"
        return [f"{head}: void, {why}"]
    r = shared.index(pair[1])
    deadline = datetime.combine(shared[r].day, STOCK.close, tzinfo=STOCK.zone)
    if at >= deadline:
        return [
            f"{head}: late, merged {at.astimezone(STOCK.zone):%Y-%m-%d %H:%M}, "
            f"its reaction close {deadline:%Y-%m-%d %H:%M %Z}"
        ]
    lines = [f"{head}, merged {at.astimezone(NEW_YORK):%Y-%m-%d %H:%M} New York"]
    if missing:
        lines.append(f"  answered without {', '.join(sorted(missing))}: no closes")
    decisions = [(first_reaction_day(e, STOCK), e.detail or "") for e in events]
    for span, c in SPANS.items():
        spans = excess_spans(stock, index, c)
        key = (t.path, str(t.line), t.ticker, span)
        row = by_key.get(key)
        if row is None:
            row = dict.fromkeys(TRIGGER_LOG_COLUMNS, "")
            row.update(
                file=t.path,
                line=str(t.line),
                flow=t.flow,
                day=t.day.isoformat(),
                kind=t.kind,
                market=t.ticker,
                span=span,
                merged_at=at.astimezone(UTC).isoformat(timespec="seconds"),
                answer=TOO_FEW,
            )
            base = event_base(spans, shared, r)
            if c not in history:
                history[c] = kept_scandals(decisions, companies, index, c, after=True)[0]
            earlier = [s for s in history[c] if s.span.end <= shared[r].day]
            answer, chance, counts = rates_answer(
                [s.outcome for s in earlier], [s.base for s in earlier]
            )
            if base is not None and answer != TOO_FEW:
                row.update(
                    answer=answer,
                    chance="" if math.isnan(chance) else repr(chance),
                    up=str(counts[UP]),
                    same=str(counts[SAME]),
                    down=str(counts[DOWN]),
                    cut=repr(base.cut),
                )
            by_key[key] = row
        if row["cut"] and not row["outcome"]:
            move = _span_move(spans, shared, r + 1, c)
            if move == HOLE:
                row["outcome"] = HOLE
            elif isinstance(move, float):
                row["outcome"] = outcome(move, float(row["cut"]))
                if row["answer"] in OUTCOMES:
                    row["result"] = RIGHT if row["outcome"] == row["answer"] else WRONG
        graded = f", {row['outcome']}" + (f", {row['result']}" if row["result"] else "")
        lines.append(
            f"  {t.ticker} {EXCESS_MARKET} {span}: {row['answer']}"
            + (f" ({row['up']}/{row['same']}/{row['down']})" if row["up"] else "")
            + (graded if row["outcome"] else "")
        )
    return lines


def read_trigger_log(path: Path) -> list[dict[str, str]]:
    """The trigger log at ``path``, none when it does not exist yet."""
    if not path.exists():
        return []
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


def write_trigger_log(path: Path, rows: Sequence[Mapping[str, str]]) -> None:
    with path.open("w", newline="") as f:
        writer = csv.DictWriter(f, TRIGGER_LOG_COLUMNS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


# Step 23 (docs/steps/be-seen.md): a week runs Monday 00:00 to the next Monday 00:00 UTC.
def last_full_week(now: datetime) -> tuple[datetime, datetime]:
    """The last Monday-to-Sunday week in UTC that has ended by ``now``."""
    today = now.astimezone(UTC).date()
    monday = today - timedelta(days=today.weekday() + 7)
    start = datetime.combine(monday, time(0, 0), tzinfo=UTC)
    return start, start + timedelta(days=7)


def week_visitors(
    start: datetime, end: datetime, ask: Callable[[datetime, datetime], int]
) -> tuple[int, bool]:
    """A week's unique visitors, and whether it crosses a month's first. Umami re-salts each month,
    so such a week is asked as its two parts and the larger kept: a returning visitor is never
    counted twice. ``ask`` takes a range whose end is excluded."""
    first = datetime.combine(
        (end - timedelta(microseconds=1)).date().replace(day=1), time(0, 0), tzinfo=UTC
    )
    if start < first < end:
        return max(ask(start, first), ask(first, end)), True
    return ask(start, end), False


# Step 48, stated forecasts (docs/steps/stated-forecasts.md): a market's own past direction over
# spans that do not overlap, tested walk-forward, stated only where it holds as rung 2 fixed.
LONG_RUN_WARMUP = 5
LONG_RUN_SPANS = {"tomorrow": 1, "week": 5, "month": 21, "year": 252}
HOME_SPANS = {"year": 12}
HOME_SERIES = "CSUSHPINSA"


@dataclass(frozen=True)
class LongRun:
    """One market over one span: the forecast now, and its walk-forward record."""

    first: date
    spans: int
    up: int
    down: int
    right: int
    called: int
    p: float
    verdict: str
    now: str | None


def base_rate(
    closes: Sequence[DailyClosingPrice], before: date, n: int, direction: str
) -> float | None:
    """Step 55 (docs/steps/guesses-vs-base-rate.md): the share of every run, overlapping, from one
    close before ``before`` to the close ``n`` later, whose move went ``direction``; an unchanged
    run counts against both. None when there is no such run."""
    prices = [c.price for c in closes if c.day < before]
    moves = [prices[i + n] - prices[i] for i in range(len(prices) - n)] if n > 0 else []
    if not moves:
        return None
    went = sum(m > 0 if direction == "up" else m < 0 for m in moves)
    return went / len(moves)


def long_run(closes: Sequence[DailyClosingPrice], length: int) -> LongRun:
    """Cut ``closes`` forward from the first into spans of ``length`` closes that do not overlap,
    leaving out an unfinished last one; before each, forecast the direction more of the earlier
    spans took (none on a tie or before ``LONG_RUN_WARMUP`` of them), and grade it. ``now`` is
    the forecast for the span ahead."""
    ends = range(length, len(closes), length)
    moves = [closes[e].price - closes[e - length].price for e in ends]
    return _walk(closes[0].day, moves)


# Step 65, the food basket (docs/steps/food-basket.md): BLS's average prices of foods and drinks
# and CPI's three food indexes, monthly from FRED, each tested over the year as home prices are.
FOOD_SERIES = (
    ("APU0000708111", "Eggs, a dozen"),
    ("APU0000717311", "Ground coffee, a pound"),
    ("APU0000702111", "White bread, a pound"),
    ("APU0000706111", "Whole chicken, a pound"),
    ("APU0000701111", "White flour, a pound"),
    ("APU0000712311", "Tomatoes, a pound"),
    ("APU0000711211", "Bananas, a pound"),
    ("APU0000715211", "White sugar, a pound"),
    ("APU0000701312", "White rice, a pound"),
    ("APU0000704111", "Sliced bacon, a pound"),
    ("APU0000718311", "Potato chips, 16 ounces"),
    ("APU0000710411", "Ice cream, a half gallon"),
    ("APU0000702421", "Chocolate chip cookies, a pound"),
    ("APU0000703111", "Ground chuck, a pound"),
    ("APU0000711412", "Lemons, a pound"),
    ("APU0000711311", "Navel oranges, a pound"),
    ("APU0000706212", "Chicken legs, a pound"),
    ("APU0000712211", "Iceberg lettuce, a pound"),
    ("APU0000703511", "Round steak, a pound"),
    ("APU0000711411", "Grapefruit, a pound"),
    ("APU0000703311", "Round roast, a pound"),
    ("APU0000711415", "Strawberries, 12 ounces"),
    ("APU0000703112", "Ground beef, a pound"),
    ("APU0000710212", "Cheddar cheese, a pound"),
    ("APU0000701322", "Spaghetti and macaroni, a pound"),
    ("APU0000710211", "American cheese, a pound"),
    ("APU0000712112", "White potatoes, a pound"),
    ("APU0000703613", "Sirloin steak, a pound"),
    ("APU0000703213", "Chuck roast, a pound"),
    ("APU0000703113", "Lean ground beef, a pound"),
    ("APU0000703432", "Beef for stew, a pound"),
    ("APU0000704312", "Boneless ham, a pound"),
    ("APU0000709112", "Whole milk, a gallon"),
    ("APU0000714233", "Dried beans, a pound"),
    ("APU0000720311", "Table wine, a liter"),
    ("APU0000714221", "Canned corn, a pound"),
    ("APU0000720111", "Beer, 16 ounces"),
    ("APU0000704212", "Boneless pork chops, a pound"),
    ("APU0000FC3101", "Beef steaks, all kinds, a pound"),
    ("APU0000FD4101", "Other pork, a pound"),
    ("APU0000FD3101", "Pork chops, all kinds, a pound"),
    ("APU0000FC1101", "Ground beef, all kinds, a pound"),
    ("APU0000FC2101", "Beef roasts, all kinds, a pound"),
    ("APU0000FD2101", "Ham, all kinds, a pound"),
    ("APU0000FC4101", "Other beef, a pound"),
    ("APU0000FF1101", "Boneless chicken breast, a pound"),
    ("APU0000FL2101", "Romaine lettuce, a pound"),
    ("APU0000FS1101", "Butter, a pound"),
    ("APU0000FN1102", "Soft drinks in cans, 12 ounces"),
    ("APU0000FN1101", "Soft drinks, 2 liters"),
    ("APU0000FJ4101", "Yogurt, 8 ounces"),
    ("APU0000FJ1101", "Low-fat milk, a gallon"),
    ("CPIUFDNS", "Food prices overall (CPI)"),
    ("CUUR0000SAF11", "Food at home (CPI)"),
    ("CUUR0000SEFV", "Food away from home (CPI)"),
)

# Step 67, the UK's food basket (docs/steps/uk-food-basket.md): ONS's average prices, in pence, to
# 2025-01, each with the CPI index that carries it forward, and RPI food's 12-month change.
UK_FOOD_SERIES = (
    ("Bananas, a kilo", "CZMV", "1971-01", "L79G", "Fresh or chilled fruit"),
    ("Oranges, each", "CZMW", "1988-02", "L79G", "Fresh or chilled fruit"),
    ("Dessert pears, a kilo", "CZMX", "1971-01", "L79G", "Fresh or chilled fruit"),
    ("Dessert apples, a kilo", "CZMY", "1971-01", "L79G", "Fresh or chilled fruit"),
    ("Grapes, a kilo", "CZMU", "1988-01", "L79G", "Fresh or chilled fruit"),
    ("Grapefruit, each", "DOHN", "1995-01", "L79G", "Fresh or chilled fruit"),
    ("Avocado, each", "DOHT", "1995-01", "L79G", "Fresh or chilled fruit"),
    (
        "Iceberg lettuce, each",
        "CZNA",
        "1990-02",
        "L79M",
        "Fresh or chilled vegetables other than potatoes",
    ),
    (
        "Cucumber, each",
        "CZNB",
        "1988-01",
        "L79M",
        "Fresh or chilled vegetables other than potatoes",
    ),
    (
        "Mushrooms, a kilo",
        "CZNC",
        "1971-01",
        "L79M",
        "Fresh or chilled vegetables other than potatoes",
    ),
    (
        "Onions, a kilo",
        "CZND",
        "1971-01",
        "L79M",
        "Fresh or chilled vegetables other than potatoes",
    ),
    (
        "Carrots, a kilo",
        "CZNE",
        "1971-01",
        "L79M",
        "Fresh or chilled vegetables other than potatoes",
    ),
    (
        "Cauliflower, each",
        "CZNG",
        "1971-01",
        "L79M",
        "Fresh or chilled vegetables other than potatoes",
    ),
    (
        "Cabbage hearts, a kilo",
        "CZNH",
        "1971-01",
        "L79M",
        "Fresh or chilled vegetables other than potatoes",
    ),
    (
        "Tomatoes, a kilo",
        "CZNJ",
        "1971-01",
        "L79M",
        "Fresh or chilled vegetables other than potatoes",
    ),
    (
        "Broccoli, a kilo",
        "GK8E",
        "2007-01",
        "L79M",
        "Fresh or chilled vegetables other than potatoes",
    ),
    ("New potatoes, a kilo", "CZNK", "1971-05", "L79Q", "Potatoes"),
    ("Granulated sugar, a kilo", "CZNN", "1971-01", "L79U", "Sugar"),
    ("Instant coffee, 100 grams", "CZNP", "1971-01", "L7A6", "Coffee"),
    ("Tea bags, 250 grams", "CZNQ", "1986-02", "L7A8", "Tea"),
    ("Milk, a pint", "CZNT", "1971-01", "L793", "Whole milk"),
    ("Cheddar cheese, a kilo", "CZNW", "1971-01", "L797", "Cheese and curd"),
    ("Self-raising flour, 1.5 kilos", "CZOC", "1971-01", "L78I", "Flours and other cereals"),
    ("White loaf, unwrapped, 800 grams", "CZOG", "1971-01", "L78J", "Bread"),
    ("White loaf, sliced, 800 grams", "CZOH", "1971-01", "L78J", "Bread"),
    ("Wholemeal loaf, sliced, 800 grams", "VKYU", "2003-02", "L78J", "Bread"),
    ("White fish fillets, a kilo", "CZOL", "1971-01", "L78Y", "Fresh or chilled fish"),
    ("Salmon fillets, a kilo", "ZPTX", "2000-01", "L78Y", "Fresh or chilled fish"),
    ("Roasting chicken, a kilo", "CZOM", "1971-01", "L78U", "Poultry"),
    ("Pork sausages, a kilo", "CZOQ", "1971-01", "L78X", "Other meat preparations"),
    ("Ham, 113 grams", "CZOR", "1971-01", "L78W", "Dried, salted or smoked meat"),
    ("Gammon bacon, a kilo", "CZOU", "1971-01", "L78W", "Dried, salted or smoked meat"),
    ("Back bacon, a kilo", "DOIF", "1996-01", "L78W", "Dried, salted or smoked meat"),
    ("Rump steak, a kilo", "CZPF", "1971-01", "L78Q", "Beef and veal"),
    ("Beef mince, a kilo", "CZPI", "1986-01", "L78Q", "Beef and veal"),
    ("Lamb loin chops, a kilo", "N3HS", "2015-02", "L78S", "Lamb and goat"),
    (
        "Margarine or low-fat spread, 400 to 500 grams",
        "DOIB",
        "1996-01",
        "L79D",
        "Margarine and other vegetable fats",
    ),
)
UK_FOOD_CHANGE = ("CCYY", "UK: Food prices overall (RPI)")
UK = "UK: "

# Step 68 (docs/steps/canada-food-basket.md): each food's CPI index (its StatCan vector), and a
# product whose current price is shown beside it as an example ("" where none fits); the list is
# docs/steps/canada-food-items.csv, three names shortened for the page.
CANADA_FOOD = (
    ("Fresh or frozen beef", "v41690978", "Ground beef, per kilogram", "v1353834274"),
    ("Fresh or frozen pork", "v41690979", "Pork loin cuts, per kilogram", "v1353834275"),
    ("Fresh or frozen chicken", "v41690982", "Whole chicken, per kilogram", "v1353834277"),
    ("Ham and bacon", "v41690985", "Bacon, 500 grams", "v1353834280"),
    (
        "Fresh or frozen fish",
        "v41690989",
        "Salmon, per kilogram",
        "v1458869929",
    ),
    ("Canned and other preserved fish", "v41690990", "Canned tuna, 170 grams", "v1353834282"),
    ("Seafood and other marine products", "v41690991", "Shrimp, 300 grams", "v1458869931"),
    ("Fresh milk", "v41690994", "Milk, 2 litres", "v1353834284"),
    ("Butter", "v41690995", "Butter, 454 grams", "v1353834287"),
    ("Cheese", "v41690996", "Block cheese, 500 grams", "v1353834288"),
    ("Ice cream and related products", "v41690997", "", ""),
    ("Eggs", "v41690999", "Eggs, 1 dozen", "v1353834290"),
    ("Bread, rolls and buns", "v41691002", "White bread, 675 grams", "v1353834326"),
    ("Cookies and crackers", "v41691003", "Cookies and sweet biscuits, 300 grams", "v1458869911"),
    ("Rice and rice-based mixes", "v41691006", "White rice, 2 kilograms", "v1458869937"),
    (
        "Breakfast cereal and other cereal products",
        "v41691007",
        "Cereal, 400 grams",
        "v1353834328",
    ),
    ("Pasta products", "v41691008", "Dry or fresh pasta, 500 grams", "v1353834327"),
    ("Flour and flour-based mixes", "v41691009", "Wheat flour, 2.5 kilograms", "v1353834329"),
    ("Apples", "v41691012", "Apples, per kilogram", "v1353834291"),
    ("Oranges", "v41691013", "Oranges, per kilogram", "v1353834292"),
    ("Bananas", "v41691014", "Bananas, per kilogram", "v1353834294"),
    ("Fruit juices", "v41691017", "Orange juice, 2 litres", "v1353834332"),
    ("Nuts and seeds", "v41691019", "Peanuts, 450 grams", "v1458869926"),
    ("Potatoes", "v41691022", "Potatoes, 4.54 kilograms", "v1353834300"),
    ("Tomatoes", "v41691023", "Tomatoes, per kilogram", "v1353834301"),
    ("Lettuce", "v41691024", "Iceberg lettuce, unit", "v1353834318"),
    (
        "Frozen and dried vegetables",
        "v41691027",
        "Frozen mixed vegetables, 750 grams",
        "v1353834324",
    ),
    (
        "Canned vegetables and other vegetable preparations",
        "v41691028",
        "Canned tomatoes, 796 millilitres",
        "v1353834341",
    ),
    ("Sugar and syrup", "v41691031", "White sugar, 2 kilograms", "v1353834330"),
    ("Confectionery", "v41691032", "", ""),
    ("Margarine", "v41691034", "Margarine, 907 grams", "v1458869921"),
    ("Cooking oil and other fats", "v41691035", "Canola oil, 3 litres", "v1458869910"),
    ("Coffee", "v41691037", "Roasted or ground coffee, 340 grams", "v1353834333"),
    ("Tea", "v41691038", "Tea (20 bags)", "v1353834334"),
    ("Condiments, spices and vinegars", "v41691039", "Ketchup, 1 litre", "v1353834335"),
    ("Soup", "v41691041", "Canned soup, 284 millilitres", "v1353834342"),
    ("Baby foods", "v41691042", "Baby food, 128 millilitres", "v1353834337"),
    ("Frozen food preparations", "v41691043", "Frozen pizza, 390 grams", "v1458869915"),
    ("Non-alcoholic beverages", "v41691045", "", ""),
)
CANADA_FOOD_BASKET = ("v41690975", "Canada: Food bought in shops (CPI)")
CANADA = "Canada: "
GERMANY_FOOD = (
    "DEU.M.N.CPI.IX.CP01.N._Z",
    "BBDP1/M.DE.N.VPI.C.C2C011.I20.A",
    "Germany: Food (CPI)",
)
GERMANY_OECD_LAST = date(2018, 5, 1)
GERMANY = "Germany: "
GERMANY_JOIN = (2008, 2018)
# Step 74 (docs/steps/china-food-basket.md): Chinese food and drinks, the OECD's index alone.
CHINA_FOOD = ("CHN.M.N.CPI.IX.CP01.N._Z", "China: Food (CPI)")
# China's own year-on-year figure for the same, as the OECD carries it: China reweights its basket
# every five years, and its published change then differs from the chained index's.
CHINA_FOOD_YEAR = "CHN.M.N.CPI.PA.CP01.N.GY"
CHINA = "China: "
# Step 82 (docs/steps/china-foods.md): China's kinds of food, NBS's national figures of the same month
# a year before = 100, by NBS's name in its catalogue, with their page names.
CHINA_KINDS_CATALOGUE = "全国食品类居民消费价格指数 (上年同月=100)"
CHINA_KINDS = (
    ("粮食类居民消费价格指数 (上年同月=100)", "Grain"),
    ("畜肉类居民消费价格指数 (上年同月=100)", "Meat, not counting poultry"),
    ("蛋类居民消费价格指数 (上年同月=100)", "Eggs"),
    ("水产品类居民消费价格指数 (上年同月=100)", "Fish and seafood"),
    ("鲜菜类居民消费价格指数 (上年同月=100)", "Fresh vegetables"),
    ("鲜果类居民消费价格指数 (上年同月=100)", "Fresh fruit"),
    ("食用油居民消费价格指数 (上年同月=100)", "Cooking oil"),
    ("猪肉居民消费价格指数 (上年同月=100)", "Pork"),
    ("牛肉居民消费价格指数 (上年同月=100)", "Beef"),
    ("羊肉居民消费价格指数 (上年同月=100)", "Lamb"),
    ("奶类居民消费价格指数 (上年同月=100)", "Milk"),
)

# Step 73 (docs/steps/swiss-food-basket.md): Swiss food and drinks, the OECD's index joined forward
# from its last month by Eurostat's HICP of the same scope, on the default join span.
SWISS_FOOD = ("CHE.M.N.CPI.IX.CP01.N._Z", "CP01", "Switzerland: Food and drinks (CPI)")
SWISS_OECD_LAST = date(2025, 12, 1)
SWISS = "Switzerland: "

# Step 72 (docs/steps/germany-foods.md): each kind of food in Eurostat's HICP for Germany, its
# 2018 COICOP code and its page name.
GERMANY_KINDS = (
    ("CP0111", "Bread and cereals"),
    ("CP0112", "Meat"),
    ("CP0113", "Fish and seafood"),
    ("CP0114", "Milk, cheese and eggs"),
    ("CP0115", "Oils and fats"),
    ("CP0116", "Fruit and nuts"),
    ("CP0117", "Vegetables, potatoes, beans and lentils"),
    ("CP0118", "Sugar, sweets and desserts"),
    ("CP0119", "Ready meals and other foods"),
)
JOIN_FROM, JOIN_TO = 2015, 2025
JOIN_AGREE, JOIN_RATIO = 8, (0.75, 4 / 3)


def join_check(
    own: Sequence[DailyClosingPrice],
    index: Sequence[DailyClosingPrice],
    span: tuple[int, int] = (JOIN_FROM, JOIN_TO),
) -> tuple[int, int, float | None, bool]:
    """Step 67's check of an item against its index: the January-to-January years in ``span``
    (2015 to 2025 unless given; step 69's Germany uses 2008 to 2018) that both have, how many went the same way (a change of 0 on either side does not), the
    ratio of the item's rise to the index's over those years, and whether the join passes."""
    a = {c.day.year: c.price for c in own if c.day.month == 1}
    b = {c.day.year: c.price for c in index if c.day.month == 1}
    years = [y for y in range(*span) if {y, y + 1} <= a.keys() & b.keys()]
    same = sum(1 for y in years if (a[y + 1] - a[y]) * (b[y + 1] - b[y]) > 0)
    ratio = None
    if years:
        y0, y1 = years[0], years[-1] + 1
        ratio = (a[y1] / a[y0]) / (b[y1] / b[y0])
    passed = same >= JOIN_AGREE and ratio is not None and JOIN_RATIO[0] <= ratio <= JOIN_RATIO[1]
    return same, len(years), ratio, passed


def join_forward(
    own: Sequence[DailyClosingPrice], index: Sequence[DailyClosingPrice]
) -> list[DailyClosingPrice]:
    """``own`` prices, then each month after the last of them priced by ``index``'s rise since
    that month: the joined price."""
    last = own[-1]
    base = {c.day: c.price for c in index}.get(last.day)
    if base is None:
        return list(own)
    return list(own) + [
        DailyClosingPrice(c.day, last.price * c.price / base) for c in index if c.day > last.day
    ]


def levels_from_changes(
    changes: Sequence[DailyClosingPrice], months: int = 12
) -> list[DailyClosingPrice]:
    """A level per month from ``months``-long changes in percent: each month is its value
    ``months`` earlier times its change, from 100 in the first ``months`` before the first change.
    So a month and the one ``months`` later always differ by that change's sign, which is all the
    test and the grading read. After a month with no change, the chain of its calendar month
    starts again at 100."""
    by = {(c.day.year, c.day.month): c.price for c in changes}
    first = changes[0].day.year * 12 + changes[0].day.month - 1
    last = changes[-1].day.year * 12 + changes[-1].day.month - 1
    level: dict[int, float | None] = dict.fromkeys(range(first - months, first), 100.0)
    for m in range(first, last + 1):
        change, before = by.get((m // 12, m % 12 + 1)), level.get(m - months)
        if change is None:
            level[m] = None
        else:
            level[m] = (100.0 if before is None else before) * (1 + change / 100)
    return [
        DailyClosingPrice(date(m // 12, m % 12 + 1, 1), v)
        for m, v in sorted(level.items())
        if v is not None
    ]


def long_run_months(closes: Sequence[DailyClosingPrice], months: int) -> LongRun:
    """``long_run`` over calendar months, for monthly series with gaps: the spans are cut forward
    from the first month on a fixed grid, and a span with no value at its first or last month is
    left out, as an unchanged one is."""
    price = {(c.day.year, c.day.month): c.price for c in closes}
    start = closes[0].day.year * 12 + closes[0].day.month - 1
    last = closes[-1].day.year * 12 + closes[-1].day.month - 1
    moves: list[float | None] = []
    for end in range(start + months, last + 1, months):
        a = price.get(((end - months) // 12, (end - months) % 12 + 1))
        b = price.get((end // 12, end % 12 + 1))
        moves.append(None if a is None or b is None else b - a)
    return _walk(closes[0].day, moves)


def long_run_changes(figures: Sequence[DailyClosingPrice]) -> LongRun:
    """Step 82: ``long_run_months`` over the year for figures of the same month a year before =
    100: the span ending in a month on the yearly grid went the way its figure lies from 100, and
    a month with no figure leaves its span out."""
    figure = {(c.day.year, c.day.month): c.price for c in figures}
    start = figures[0].day.year * 12 + figures[0].day.month - 1
    last = figures[-1].day.year * 12 + figures[-1].day.month - 1
    moves: list[float | None] = []
    for end in range(start + 12, last + 1, 12):
        got = figure.get((end // 12, end % 12 + 1))
        moves.append(None if got is None else got - 100)
    return _walk(figures[0].day, moves)


def _walk(first: date, moves: Sequence[float | None]) -> LongRun:
    """Step 48's walk-forward over ``moves``, oldest first; a move of none or zero is left out."""
    up = down = right = called = 0

    def ahead() -> str | None:
        if up + down < LONG_RUN_WARMUP or up == down:
            return None
        return "up" if up > down else "down"

    for move in moves:
        if not move:
            continue
        went = "up" if move > 0 else "down"
        said = ahead()
        if said is not None:
            called += 1
            right += said == went
        up, down = up + (went == "up"), down + (went == "down")
    p = stats.binomial_p(right, called)
    if called < 30:
        verdict = "too few"
    elif right >= 0.6 * called and p < 0.01:
        verdict = "holds"
    else:
        verdict = "doesn't hold"
    return LongRun(first, len(moves), up, down, right, called, p, verdict, ahead())


# Step 75 (docs/steps/usda-food-forecasts.md): how often ERS's forecasts made a year ahead held
# the year's change, as first published and by its current method.
USDA_PUBLISHED_YEARS = range(2004, 2024)
USDA_METHOD_YEARS = range(2003, 2026)


@dataclass(frozen=True)
class UsdaRecord:
    """One group's record: ``held`` of ``graded`` year-ahead forecasts held the year's change;
    on the ``differ`` years where the forecast's way and the plain guess's differed, the
    forecast was right ``right``."""

    group: str
    held: int
    graded: int
    right: int
    differ: int


def year_ahead(
    forecasts: Iterable[sources.ErsForecast],
) -> dict[tuple[str, int], sources.ErsForecast]:
    """Each group's first forecast of each year, made in a year before it."""
    first: dict[tuple[str, int], sources.ErsForecast] = {}
    for f in forecasts:
        key = (f.group, f.year)
        if f.made.year < f.year and (key not in first or f.made < first[key].made):
            first[key] = f
    return first


def _way(x: float) -> int:
    return (x > 0) - (x < 0)


def plain_way(changes: Mapping[tuple[str, int], float], group: str, year: int) -> int:
    """The way most of the group's years from 1974 to the year before went: 1 up, -1 down, 0 a
    tie; a year of 0.0 counts for neither."""
    ways = [_way(changes[(group, y)]) for y in range(1974, year) if (group, y) in changes]
    return _way(sum(ways))


def usda_record(
    forecasts: Iterable[sources.ErsForecast],
    changes: Mapping[tuple[str, int], float],
    years: range,
) -> list[UsdaRecord]:
    """Each group's record over ``years``, by group name; a group the changes file does not
    name raises ``ValueError``."""
    first = year_ahead(forecasts)
    known = {g for g, _ in changes}
    out = []
    for group in sorted({g for g, _ in first}):
        if group not in known:
            raise ValueError(f"USDA forecasts: {group!r} is not in the changes file")
        held = graded = right = differ = 0
        for year in years:
            f, change = first.get((group, year)), changes.get((group, year))
            if f is None or change is None:
                continue
            graded += 1
            held += f.low - 1e-9 <= change <= f.high + 1e-9
            middle = f.mid if f.mid is not None else (f.low + f.high) / 2
            mine, plain, went = (
                _way(round(middle, 2)),
                plain_way(changes, group, year),
                _way(change),
            )
            if mine and plain and went and mine != plain:
                differ += 1
                right += mine == went
        out.append(UsdaRecord(group, held, graded, right, differ))
    return out


# Step 83 (docs/steps/market-sayings.md): old market sayings, graded each year on the S&P 500's
# closes against their chance rate.

SAYINGS_MARKET = "SPY / ES"
SAYINGS_FIRST, SAYINGS_LAST = 1970, 2025
# Each Super Bowl by the year it was played, its winner, and whether the winner counts for the
# indicator: an NFC team, or the Steelers, the Colts or the Browns (the old NFL's teams now in the
# AFC); before the 1970 merger, an NFL team. From Pro-Football-Reference's list of Super Bowls.
SUPER_BOWLS = (
    (1967, "Green Bay Packers", True),
    (1968, "Green Bay Packers", True),
    (1969, "New York Jets", False),
    (1970, "Kansas City Chiefs", False),
    (1971, "Baltimore Colts", True),
    (1972, "Dallas Cowboys", True),
    (1973, "Miami Dolphins", False),
    (1974, "Miami Dolphins", False),
    (1975, "Pittsburgh Steelers", True),
    (1976, "Pittsburgh Steelers", True),
    (1977, "Oakland Raiders", False),
    (1978, "Dallas Cowboys", True),
    (1979, "Pittsburgh Steelers", True),
    (1980, "Pittsburgh Steelers", True),
    (1981, "Oakland Raiders", False),
    (1982, "San Francisco 49ers", True),
    (1983, "Washington Redskins", True),
    (1984, "Los Angeles Raiders", False),
    (1985, "San Francisco 49ers", True),
    (1986, "Chicago Bears", True),
    (1987, "New York Giants", True),
    (1988, "Washington Redskins", True),
    (1989, "San Francisco 49ers", True),
    (1990, "San Francisco 49ers", True),
    (1991, "New York Giants", True),
    (1992, "Washington Redskins", True),
    (1993, "Dallas Cowboys", True),
    (1994, "Dallas Cowboys", True),
    (1995, "San Francisco 49ers", True),
    (1996, "Dallas Cowboys", True),
    (1997, "Green Bay Packers", True),
    (1998, "Denver Broncos", False),
    (1999, "Denver Broncos", False),
    (2000, "St. Louis Rams", True),
    (2001, "Baltimore Ravens", False),
    (2002, "New England Patriots", False),
    (2003, "Tampa Bay Buccaneers", True),
    (2004, "New England Patriots", False),
    (2005, "New England Patriots", False),
    (2006, "Pittsburgh Steelers", True),
    (2007, "Indianapolis Colts", True),
    (2008, "New York Giants", True),
    (2009, "Pittsburgh Steelers", True),
    (2010, "New Orleans Saints", True),
    (2011, "Green Bay Packers", True),
    (2012, "New York Giants", True),
    (2013, "Baltimore Ravens", False),
    (2014, "Seattle Seahawks", True),
    (2015, "New England Patriots", False),
    (2016, "Denver Broncos", False),
    (2017, "New England Patriots", False),
    (2018, "Philadelphia Eagles", True),
    (2019, "New England Patriots", False),
    (2020, "Kansas City Chiefs", False),
    (2021, "Tampa Bay Buccaneers", True),
    (2022, "Los Angeles Rams", True),
    (2023, "Kansas City Chiefs", False),
    (2024, "Kansas City Chiefs", False),
    (2025, "Philadelphia Eagles", True),
    (2026, "Seattle Seahawks", True),
)


@dataclass(frozen=True)
class SayingYear:
    """One year of a saying: the closes its window used, the moves in percent, and whether the
    saying came true (None when unchanged, left out)."""

    year: int
    days: tuple[date, ...]
    moves: tuple[float, ...]
    right: bool | None


@dataclass(frozen=True)
class SayingRecord:
    name: str
    years: tuple[SayingYear, ...]
    graded: int
    right: int
    chance: float
    p: float
    verdict: str


def _pct(a: DailyClosingPrice, b: DailyClosingPrice) -> float:
    return (b.price / a.price - 1) * 100


def _month_end(closes: Sequence[DailyClosingPrice], year: int, month: int) -> int:
    """The index of the last close in ``month`` of ``year``."""
    days = [c.day for c in closes]
    i = bisect_left(days, date(year + month // 12, month % 12 + 1, 1)) - 1
    if i < 0 or (days[i].year, days[i].month) != (year, month):
        raise ValueError(f"no close in {year}-{month:02d}")
    return i


def saying_verdict(name: str, years: Sequence[SayingYear], chance: float) -> SayingRecord:
    """A saying's record: holds with at least 30 graded years, 60% right and a one-sided binomial
    p < 0.01 against ``chance``; under 30 graded is too few."""
    graded = [y for y in years if y.right is not None]
    right = sum(bool(y.right) for y in graded)
    p = stats.binomial_tail(right, len(graded), chance) if graded else 1.0
    if len(graded) < 30:
        verdict = "too few"
    elif right >= 0.6 * len(graded) and p < 0.01:
        verdict = "holds"
    else:
        verdict = "does not hold"
    return SayingRecord(name, tuple(years), len(graded), right, chance, p, verdict)


def _match_rate(
    years: Sequence[SayingYear],
    first: Callable[[SayingYear], bool],
    second: Callable[[SayingYear], bool],
) -> float:
    graded = [y for y in years if y.right is not None]
    if not graded:
        return 0.0
    p = sum(first(y) for y in graded) / len(graded)
    q = sum(second(y) for y in graded) / len(graded)
    return p * q + (1 - p) * (1 - q)


def sayings(
    closes: Sequence[DailyClosingPrice], first: int = SAYINGS_FIRST, last: int = SAYINGS_LAST
) -> list[SayingRecord]:
    """Step 83's five sayings, graded each year from ``first`` (or the first it can be) to
    ``last`` on ``closes``, the S&P 500's daily closes in date order."""
    c = list(closes)

    def end(year: int, month: int) -> int:
        return _month_end(c, year, month)

    def has(year: int, month: int) -> bool:
        try:
            end(year, month)
        except ValueError:
            return False
        return True

    def one(
        year: int, idx: Sequence[int], right: bool | None, moves: Sequence[float]
    ) -> SayingYear:
        return SayingYear(year, tuple(c[i].day for i in idx), tuple(moves), right)

    # Santa Claus rally: the close before the last 5 trading days of December to the 2nd of January.
    santa: list[SayingYear] = []
    for y in range(first, last + 1):
        i = end(y, 12)
        if i - 5 < 0 or i + 2 >= len(c) or c[i + 2].day.year != y + 1:
            continue
        move = _pct(c[i - 5], c[i + 2])
        santa.append(one(y, (i - 5, i + 2), None if move == 0 else move > 0, (move,)))
    santa_chance = 0.0
    if santa:
        days = [x.day for x in c]
        lo, hi = days.index(santa[0].days[0]), days.index(santa[-1].days[1])
        runs = [r for k in range(lo, hi - 6) if (r := _pct(c[k], c[k + 7])) != 0]
        santa_chance = sum(r > 0 for r in runs) / len(runs) if runs else 0.0

    # January barometer: February to December goes January's way.
    january: list[SayingYear] = []
    for y in range(first, last + 1):
        if not (has(y - 1, 12) and has(y, 12)):
            continue
        a, b, d = end(y - 1, 12), end(y, 1), end(y, 12)
        jan, rest = _pct(c[a], c[b]), _pct(c[b], c[d])
        right = None if jan == 0 or rest == 0 else (jan > 0) == (rest > 0)
        january.append(one(y, (a, b, d), right, (jan, rest)))
    january_chance = _match_rate(january, lambda y: y.moves[0] > 0, lambda y: y.moves[1] > 0)

    # Sell in May: May to October gains less than the November to April after it.
    may: list[SayingYear] = []
    for y in range(first, last + 1):
        if not (has(y, 4) and has(y + 1, 4)):
            continue
        a, b, d = end(y, 4), end(y, 10), end(y + 1, 4)
        summer, winter = _pct(c[a], c[b]), _pct(c[b], c[d])
        may.append(
            one(y, (a, b, d), None if summer == winter else summer < winter, (summer, winter))
        )

    # Super Bowl indicator and the presidential cycle: the calendar year's close against the last.
    counted = {year: won for year, _, won in SUPER_BOWLS}
    bowl: list[SayingYear] = []
    president: list[SayingYear] = []
    every: list[float] = []
    for y in range(first, last + 1):
        if not (has(y - 1, 12) and has(y, 12)):
            continue
        a, d = end(y - 1, 12), end(y, 12)
        move = _pct(c[a], c[d])
        if move != 0:
            every.append(move)
        if y in counted:
            right = None if move == 0 else (move > 0) == counted[y]
            bowl.append(one(y, (a, d), right, (move, 1.0 if counted[y] else 0.0)))
        if (y + 1) % 4 == 0:
            president.append(one(y, (a, d), None if move == 0 else move > 0, (move,)))
    bowl_chance = _match_rate(bowl, lambda y: y.moves[0] > 0, lambda y: y.moves[1] == 1.0)
    president_chance = sum(m > 0 for m in every) / len(every) if every else 0.0

    return [
        saying_verdict("Santa Claus rally", santa, santa_chance),
        saying_verdict("January barometer", january, january_chance),
        saying_verdict("Sell in May", may, 0.5),
        saying_verdict("Super Bowl indicator", bowl, bowl_chance),
        saying_verdict("Presidential cycle", president, president_chance),
    ]


# Step 84 (docs/steps/mortgage-after-fed.md): Freddie Mac's weekly 30-year mortgage rate after the
# Fed's decisions, by part 1's and part 2's rules counted in weekly readings.

MORTGAGE_SERIES = "MORTGAGE30US"
MORTGAGE = "mortgage 30y"
MORTGAGE_SPANS = {"week": 1, "month": 4, "quarter": 13, "year": 52}
MORTGAGE_LONG = ("quarter", "year")
# On a weekly series (steps 84 and 85): two readings more than this many days apart are a hole, a
# week missed; the placebo moves each key by two readings, two weeks as part 1's 10 closes are.
WEEKLY_GAP_DAYS = 10
WEEKLY_PLACEBO_SHIFT = 2


def key_reading(readings: Sequence[DailyClosingPrice], day: date) -> int | None:
    """The index of an event's key reading: the first dated after ``day``."""
    i = bisect_right(readings, day, key=lambda r: r.day)
    return i if i < len(readings) else None


def decision_day(event: EventInstance) -> date:
    """The day of a decision in New York; ``event_ts`` is naive UTC."""
    assert event.event_ts is not None
    return event.event_ts.replace(tzinfo=UTC).astimezone(NEW_YORK).date()


def follow_weekly(
    afters: Sequence[tuple[date, str]],
    readings: Sequence[DailyClosingPrice],
    unit: str,
    spans: Mapping[str, int],
    order: Sequence[str],
    long: Sequence[str] = (),
) -> dict[str, dict[str, Follow]]:
    """A record per span and kind on a weekly series: each event, given as the day its key reading
    comes after and its kind, oldest first, runs from its key reading to the reading the span's
    length later; an event before the series' first reading is left out, and one whose key reading
    comes after a hole in the readings is a hole. Over the ``long`` spans each Fed cycle is also
    counted once."""
    # follow_market reads a span from the reading before the day it is given to the reading c on
    # from the first on or after it, so it is given the day after the key reading.
    decisions = []
    for after, kind in afters:
        k = key_reading(readings, after)
        if after < readings[0].day:
            day = readings[0].day
        elif k is None:
            day = date.max
        elif k > 0 and (readings[k].day - readings[k - 1].day).days > WEEKLY_GAP_DAYS:
            # Given the key reading's own day, follow_market finds the hole before it.
            day = readings[k].day
        else:
            day = readings[k].day + timedelta(days=1)
        decisions.append((day, kind))
    cycles = fed_cycles([kind for _, kind in decisions]) if long else None
    return {
        span: follow_market(
            decisions,
            readings,
            unit,
            c,
            order,
            cycles=cycles if span in long else None,
            gap=WEEKLY_GAP_DAYS,
            shift=WEEKLY_PLACEBO_SHIFT,
        )
        for span, c in spans.items()
    }


def follow_mortgage(
    events: Sequence[EventInstance],
    kinds: Mapping[int, str],
    order: Sequence[str],
    readings: Sequence[DailyClosingPrice],
) -> list[tuple[str, str, str, Follow]]:
    """A record per kind and span on the mortgage rate: each decision's spans run from its key
    reading, the first after its day, to the reading 1, 4, 13 or 52 later; over the quarter and the
    year each cycle is also counted once."""
    kept = sorted((e for e in events if e.event_id in kinds), key=decision_day)
    afters = [(decision_day(e), kinds[e.event_id]) for e in kept]
    by_span = follow_weekly(afters, readings, "bps", MORTGAGE_SPANS, order, MORTGAGE_LONG)
    return [
        (kind, span, MORTGAGE, by_span[span][kind]) for kind in order for span in MORTGAGE_SPANS
    ]


# Step 85 (docs/steps/pump-after-opec.md): EIA's weekly US pump prices after OPEC+ announcements,
# by part 1's rules counted in weekly readings, from the first reading after Brent's reaction close.

PUMP_SERIES = {"petrol": "GASREGW", "diesel": "GASDESW"}
PUMP_SPANS = {"week": 1, "month": 4, "quarter": 13}


def opec_reaction_day(event: EventInstance, brent: Sequence[DailyClosingPrice]) -> date | None:
    """The day of Brent's reaction close, the close that reads an announcement's kind; before
    Brent's first stored close, the first weekday on or after its reaction day (step 85, amended
    2026-12-06); ``None`` with no close nearby."""
    reaction = first_reaction_day(event, KIND_SERIES)
    if not brent or reaction < brent[0].day:
        while reaction.weekday() >= 5:
            reaction += timedelta(days=1)
        return reaction
    pair = closing_price_before_after(brent, reaction)
    return None if isinstance(pair, str) else pair[1].day


def follow_pump(
    events: Sequence[EventInstance],
    kinds: Mapping[int, str],
    order: Sequence[str],
    brent: Sequence[DailyClosingPrice],
    readings: Mapping[str, Sequence[DailyClosingPrice]],
) -> list[tuple[str, str, str, Follow]]:
    """A record per kind, span and pump price: each announcement's spans run from its key reading,
    the first after its reaction close's day, to the reading 1, 4 or 13 later; an announcement with
    no reaction close is left out."""
    afters = sorted(
        (day, kinds[e.event_id])
        for e in events
        if e.event_id in kinds and (day := opec_reaction_day(e, brent)) is not None
    )
    by_market = {
        market: follow_weekly(afters, series, "pct", PUMP_SPANS, order)
        for market, series in readings.items()
    }
    return [
        (kind, span, market, by_market[market][span][kind])
        for market in readings
        for kind in order
        for span in PUMP_SPANS
    ]


# Step 91 (docs/steps/germany-pump-after-opec.md): Germany's pump prices from the EU's Weekly Oil
# Bulletin, each Monday's average, by step 85's rules.

DE_PUMP = "de_pump.csv"
TAX_STEPS = frozenset(
    {
        date(2007, 1, 1),
        date(2020, 7, 1),
        date(2021, 1, 1),
        date(2022, 1, 1),
        date(2022, 6, 1),
        date(2022, 9, 1),
        date(2024, 1, 1),
        date(2025, 1, 1),
        date(2026, 1, 1),
    }
)


def de_pump_readings(seed_dir: Path, net: bool = False) -> dict[str, list[DailyClosingPrice]]:
    """Germany's petrol and diesel readings from the seed, with taxes or, with ``net``, without."""
    suffix = "_net" if net else ""
    with (seed_dir / DE_PUMP).open() as f:
        rows = list(csv.DictReader(f))
    return {
        fuel: [
            DailyClosingPrice(date.fromisoformat(r["day"]), float(r[fuel + suffix])) for r in rows
        ]
        for fuel in ("petrol", "diesel")
    }


def holds_tax_step(start: date, end: date) -> bool:
    """Whether a span from one reading to a later one holds a German tax step."""
    return any(start < step <= end for step in TAX_STEPS)


# Step 92 (docs/steps/germany-pump-today.md): today's pump prices near five city centres, from
# Tankerkönig. Each centre is the city's own point on OpenStreetMap (Nominatim, 2026-12-08).
PUMP_PLACES = (
    ("Berlin", 52.5173885, 13.3951309),
    ("Hamburg", 53.5501721, 10.0013165),
    ("Munich", 48.1371079, 11.5753822),
    ("Cologne", 50.9383610, 6.9599740),
    ("Frankfurt", 50.1106444, 8.6820917),
)
PUMP_FUELS = ("e5", "e10", "diesel")
PUMP_RADIUS_KM = 5
PUMP_LEAST = 10


def place_prices(reply: Mapping[str, object]) -> dict[str, tuple[Decimal | None, int]]:
    """Each fuel's median over the reply's open stations reporting a price for it, to a tenth of
    a cent (an even count's mean of the two middle prices, half up), and their count; no median
    under PUMP_LEAST stations."""
    stations = reply.get("stations")
    if reply.get("ok") is not True or not isinstance(stations, list):
        raise ValueError(f"not a station list: {reply.get('message', 'no message')}")
    out: dict[str, tuple[Decimal | None, int]] = {}
    for fuel in PUMP_FUELS:
        prices = sorted(
            Decimal(str(s[fuel]))
            for s in stations
            if s.get("isOpen") is True
            and isinstance(s.get(fuel), (int, float))
            and not isinstance(s.get(fuel), bool)
            and s[fuel] > 0
        )
        n = len(prices)
        if n < PUMP_LEAST:
            out[fuel] = (None, n)
            continue
        middle = (prices[(n - 1) // 2] + prices[n // 2]) / 2
        out[fuel] = (middle.quantize(Decimal("0.001"), rounding=ROUND_HALF_UP), n)
    return out


# Step 86 (docs/steps/ofgem-cap.md): the Ofgem cap and our guess of its direction from TTF.
OFGEM_CAPS = "ofgem_cap.csv"
TTF_TICKER = "TTF=F"
CAP_GAP_DAYS = 8
CAP_FIRST_WINDOW_DAYS = 91


class Cap(NamedTuple):
    start: date
    end: date
    announced: date
    bill: float
    change: float | None
    source: str


class CapLine(NamedTuple):
    announced: date
    window: tuple[date, date]
    mean: float
    previous: float
    guess: str
    change: float
    right: bool
    always_up_right: bool


def read_caps(path: Path) -> list[Cap]:
    """The caps of ``data/seed/ofgem_cap.csv``, oldest first; the first has no change."""
    with path.open(newline="") as file:
        caps = [
            Cap(
                date.fromisoformat(row["start"]),
                date.fromisoformat(row["end"]),
                date.fromisoformat(row["announced"]),
                float(row["typical_bill_gbp"]),
                float(row["change_pct"]) if row["change_pct"] else None,
                row["source"],
            )
            for row in csv.DictReader(file)
        ]
    return sorted(caps, key=lambda cap: cap.announced)


def cap_window(announced: date, previous: date | None) -> tuple[date, date]:
    """An announcement's cap window, first and last day: from the day after the previous
    announcement to 8 days before this one; the first's is the 91 days ending 8 days before it."""
    last = announced - timedelta(days=CAP_GAP_DAYS)
    if previous is None:
        return last - timedelta(days=CAP_FIRST_WINDOW_DAYS - 1), last
    return previous + timedelta(days=1), last


def cap_mean(window: tuple[date, date], ttf: Sequence[DailyClosingPrice]) -> float | None:
    """TTF's mean close over the window, or None when it has no close."""
    closes = [c.price for c in ttf if window[0] <= c.day <= window[1]]
    return sum(closes) / len(closes) if closes else None


def cap_guess(mean: float, previous: float) -> str:
    """*up* when the window's mean is above the previous window's, otherwise *down*."""
    return "up" if mean > previous else "down"


def cap_lines(caps: Sequence[Cap], ttf: Sequence[DailyClosingPrice]) -> list[CapLine]:
    """The rule's guess for every announcement after the first, graded on Ofgem's stated change;
    an announcement whose window or previous window has no close is left out."""
    windows = [
        cap_window(cap.announced, caps[i - 1].announced if i else None)
        for i, cap in enumerate(caps)
    ]
    lines = []
    for i in range(1, len(caps)):
        change = caps[i].change
        mean, previous = cap_mean(windows[i], ttf), cap_mean(windows[i - 1], ttf)
        if change is None or mean is None or previous is None:
            continue
        guess = cap_guess(mean, previous)
        right = change > 0 if guess == "up" else change < 0
        lines.append(
            CapLine(caps[i].announced, windows[i], mean, previous, guess, change, right, change > 0)
        )
    return lines


# Step 88 (docs/steps/shop-after-world.md): US shop prices after IMF world prices, year by year.


class ShopPair(NamedTuple):
    name: str
    world: str
    shop: str
    world_title: str
    shop_title: str


SHOP_PAIRS = (
    ShopPair("chocolate", "PCOCOUSDM", "CUUR0000SEFR02", "Cocoa", "Candy and Chewing Gum"),
    ShopPair("sugar", "PSUGAUSAUSDM", "CUUR0000SEFR", "Sugar, No. 16", "Sugar and Sweets"),
    ShopPair("juice", "PORANGUSDM", "APU0000713111", "Orange", "Orange Juice, Frozen Concentrate"),
)
SHOP_MIN_YEARS = 30
SHOP_MARGIN = 3


class ShopYear(NamedTuple):
    month: date
    world: tuple[float, float] | None
    shop: tuple[float, float] | None
    guess: str | None
    right: bool | None
    always_up_right: bool | None


def months_on(day: date, months: int) -> date:
    total = day.year * 12 + day.month - 1 + months
    return date(total // 12, total % 12 + 1, 1)


def shop_years(world: Mapping[date, float], shop: Mapping[date, float]) -> list[ShopYear]:
    """The pair's years, oldest first, counted back in steps of 12 from the shop series' latest
    month: the world change from M − 12 to M, the shop change from M to M + 12. A year one of whose
    four months has no value is kept with no guess, as left out."""
    anchor, world_first, shop_first = max(shop), min(world), min(shop)
    years = []
    month = months_on(anchor, -12)
    while months_on(month, -12) >= world_first and month >= shop_first:
        w0, w1 = world.get(months_on(month, -12)), world.get(month)
        s0, s1 = shop.get(month), shop.get(months_on(month, 12))
        if w0 is None or w1 is None or s0 is None or s1 is None:
            years.append(ShopYear(month, None, None, None, None, None))
        else:
            guess = "up" if w1 > w0 else "down"
            right = s1 > s0 if guess == "up" else s1 < s0
            years.append(ShopYear(month, (w0, w1), (s0, s1), guess, right, s1 > s0))
        month = months_on(month, -12)
    return years[::-1]


def shop_ahead(world: Mapping[date, float], shop: Mapping[date, float]) -> ShopYear | None:
    """The rule's guess for the year after the shop series' latest month, or None when the world
    price lacks that month or the one a year before."""
    anchor = max(shop)
    w0, w1 = world.get(months_on(anchor, -12)), world.get(anchor)
    if w0 is None or w1 is None:
        return None
    return ShopYear(anchor, (w0, w1), None, "up" if w1 > w0 else "down", None, None)


def shop_verdict(years: Sequence[ShopYear]) -> tuple[int, int, int, float, str]:
    """Right, graded, *always up*'s right, the chance against a coin, and the verdict: *too few*
    under 30 graded, *holds* with a chance below 0.01 and 3 more right than *always up*."""
    graded = [y for y in years if y.right is not None]
    right = sum(bool(y.right) for y in graded)
    always = sum(bool(y.always_up_right) for y in graded)
    chance = stats.binomial_p(right, len(graded))
    if len(graded) < SHOP_MIN_YEARS:
        verdict = "too few"
    elif chance < 0.01 and right >= always + SHOP_MARGIN:
        verdict = "holds"
    else:
        verdict = "does not hold"
    return right, len(graded), always, chance, verdict


# Step 90 (docs/steps/softs-after-events.md): Yahoo's cocoa, sugar No. 11 and orange juice front
# months, at each ICE session's close, after Florida's orange forecasts, hurricanes and freezes and
# the world sugar report, over the day and the week; every span holding a roll day left out.
SOFT_SERIES = {
    "CC": PriceSeries("CC=F", "pct", time(13, 30), NEW_YORK),
    "SB": PriceSeries("SB=F", "pct", time(13, 0), NEW_YORK),
    "OJ": PriceSeries("OJ=F", "pct", time(14, 0), NEW_YORK),
}
# ICE's delivery months (docs/steps/soft-seasons.txt), and for cocoa and orange juice how many
# business days before the delivery month's last the last trading day falls: cocoa one before its
# last notice day, itself ten before the month's last; orange juice the 14th before.
SOFT_DELIVERY = {"CC": (3, 5, 7, 9, 12), "SB": (3, 5, 7, 10), "OJ": (1, 3, 5, 7, 9, 11)}
SOFT_LAST_BACK = {"CC": 11, "OJ": 14}
SOFT_SPANS = {"day": 1, "week": 5}
FEWER_ORANGES, MORE_ORANGES = "fewer oranges", "more oranges"
LESS_SUGAR, MORE_SUGAR = "less sugar", "more sugar"
FREEZE = "freeze"
SOFT_KINDS = {
    "OJ": (FEWER_ORANGES, MORE_ORANGES, LANDFALL, FREEZE),
    "SB": (LESS_SUGAR, MORE_SUGAR),
}
# NASS's and USDA's reports at 12:00 New York (the spec's amendments 1 and 2).
REPORT_HOUR = time(12, 0)
# A landfall in Florida: below 31.0°N and east of the Perdido River.
FLORIDA_NORTH, FLORIDA_WEST = 31.0, -87.63
ORANGE_FORECASTS = "florida_oranges.csv"
SUGAR_REPORTS = "sugar_reports.csv"
FLORIDA_FREEZES = "florida_freezes.csv"
HURRICANES = "hurricanes.csv"


def roll_days(future: str, days: Sequence[date]) -> frozenset[date]:
    """The first trading day after each contract's last, by ICE's rule, a business day read as a
    day with a close: sugar's last is the last business day of the month before delivery; cocoa's
    and orange juice's ``SOFT_LAST_BACK`` business days before the delivery month's last. A delivery
    month whose closes do not yet run past its end is left out."""
    months: dict[tuple[int, int], list[date]] = {}
    for day in days:
        months.setdefault((day.year, day.month), []).append(day)
    index = {day: i for i, day in enumerate(days)}
    latest = (days[-1].year, days[-1].month) if days else (0, 0)
    rolls = set()
    for (year, month), in_month in months.items():
        if month not in SOFT_DELIVERY[future]:
            continue
        if future == "SB":
            before = months.get((year - 1, 12) if month == 1 else (year, month - 1))
            if not before:
                continue
            last = before[-1]
        else:
            back = SOFT_LAST_BACK[future]
            if (year, month) >= latest or len(in_month) <= back:
                continue
            last = in_month[-1 - back]
        if index[last] + 1 < len(days):
            rolls.add(days[index[last] + 1])
    return frozenset(rolls)


def forecast_kinds(
    forecasts: Sequence[tuple[date, float]], down: str, up: str
) -> list[tuple[date, str | None]]:
    """Each forecast after the first against the one before it, oldest first: ``down`` below it,
    ``up`` above it, none unchanged."""
    return [
        (day, down if value < before else up if value > before else None)
        for (_, before), (day, value) in zip(forecasts, forecasts[1:], strict=False)
    ]


def sugar_forecasts(rows: Sequence[tuple[date, str, float]]) -> list[tuple[date, float, float]]:
    """Each report's newest marketing year's production against the report before: its figure for
    the same year, or for a year the report before did not give, that report's newest year's."""
    by_day: dict[date, dict[str, float]] = {}
    for day, year, value in rows:
        by_day.setdefault(day, {})[year] = value
    days = sorted(by_day)
    changes = []
    for before, day in zip(days, days[1:], strict=False):
        newest = max(by_day[day])
        earlier = by_day[before]
        then = earlier.get(newest, earlier[max(earlier)])
        changes.append((day, by_day[day][newest], then))
    return changes


def soft_events(seed_dir: Path) -> dict[str, list[tuple[datetime, str | None, str]]]:
    """The events by future, oldest first: each one's moment, its kind (none for an unchanged
    forecast) and a word on where it came from."""
    zone = NEW_YORK
    with (seed_dir / ORANGE_FORECASTS).open(newline="") as f:
        listed = list(csv.DictReader(f))
    oranges = [(date.fromisoformat(r["day"]), float(r["forecast_mboxes"])) for r in listed]
    # The first forecast under a new definition (Temples in from 2006-07, out from 2016-17) is no
    # change from the one before: no kind.
    changed = {
        date.fromisoformat(r["day"])
        for before, r in zip(listed, listed[1:], strict=False)
        if r["definition"] != before["definition"]
    }
    with (seed_dir / SUGAR_REPORTS).open(newline="") as f:
        sugar = [
            (date.fromisoformat(r["day"]), r["marketing_year"], float(r["production_mmt"]))
            for r in csv.DictReader(f)
        ]
    with (seed_dir / FLORIDA_FREEZES).open(newline="") as f:
        freezes = [
            (
                datetime.combine(date.fromisoformat(r["day"]), time.fromisoformat(r["time"]), zone),
                r["counties"],
            )
            for r in csv.DictReader(f)
        ]
    with (seed_dir / HURRICANES).open(newline="") as f:
        landfalls = [
            (
                datetime.combine(date.fromisoformat(r["day"]), time.fromisoformat(r["time"]), UTC),
                r["storm"],
            )
            for r in csv.DictReader(f)
            if float(r["lat"]) < FLORIDA_NORTH and float(r["lon"]) > FLORIDA_WEST
        ]
    noon = REPORT_HOUR
    juice: list[tuple[datetime, str | None, str]] = [
        (datetime.combine(day, noon, zone), None if day in changed else kind, "NASS forecast")
        for day, kind in forecast_kinds(oranges, FEWER_ORANGES, MORE_ORANGES)
    ]
    juice += [(at, LANDFALL, storm) for at, storm in landfalls]
    juice += [(at, FREEZE, counties) for at, counties in freezes]
    sweet = [
        (
            datetime.combine(day, noon, zone),
            LESS_SUGAR if now < then else MORE_SUGAR if now > then else None,
            "USDA sugar report",
        )
        for day, now, then in sugar_forecasts(sugar)
    ]
    return {"OJ": sorted(juice, key=lambda e: e[0]), "SB": sweet}


class SoftCell(NamedTuple):
    """One kind's record on one future over one span, with how many events a roll left out."""

    kind: str
    span: str
    future: str
    follow: Follow
    rolled: int


def follow_softs(
    events: Mapping[str, Sequence[tuple[datetime, str | None, str]]],
    closes: Mapping[str, Sequence[DailyClosingPrice]],
) -> list[SoftCell]:
    """Part 1's record per kind, span and future, from the close before each event's first
    reaction day; a span holding a roll day is left out of the events and the base, and counted
    apart from the holes. An unchanged forecast has no kind and is not followed."""
    cells = []
    for future, kinds in SOFT_KINDS.items():
        series, bars = SOFT_SERIES[future], closes[future]
        rolls = roll_days(future, [bar.day for bar in bars])
        decisions = [
            (first_close_after(at, series), kind)
            for at, kind, _ in events[future]
            if kind is not None
        ]
        for span, c in SOFT_SPANS.items():
            plain = span_moves(bars, series.unit, c)
            rolled = span_moves(bars, series.unit, c, rolls=rolls)
            by_kind = follow_market(decisions, bars, series.unit, c, kinds, rolls=rolls)
            for kind in kinds:
                left = 0
                for day, k in decisions:
                    pair = closing_price_before_after(bars, day, MAX_CLOSE_GAP_DAYS)
                    if k == kind and not isinstance(pair, str):
                        key = pair[1].day
                        left += key in plain and key not in rolled
                f = by_kind[kind]
                cells.append(SoftCell(kind, span, future, replace(f, holes=f.holes - left), left))
    return cells


# Step 93 (docs/steps/unemployment-after-layoffs.md): the US unemployment rate after months of more
# Item 2.05 8-Ks than a year earlier, by part 1's and part 2's rules counted in monthly readings.

LAYOFF_FILINGS = "layoff_filings.csv"
UNEMPLOYMENT_SERIES = "UNRATE"
UNEMPLOYMENT = "unemployment"
LAYOFF_SPANS = {"month": 1, "quarter": 3, "year": 12}
LAYOFF_LONG = ("quarter", "year")
MORE, AS_MANY, FEWER = "more", "as many", "fewer"
LAYOFF_KINDS = (MORE, AS_MANY, FEWER)
LAYOFF_MORE = Decimal("1.25")
LAYOFF_FEWER = Decimal("0.8")
LAYOFF_ITEM = "2.05"
# Monthly readings are dated the 1st: two more than 31 days apart have a month missing between.
MONTHLY_GAP_DAYS = 31
MONTHLY_PLACEBO_SHIFT = 1


def search_total(page: Mapping[str, object]) -> int:
    """The number of hits EDGAR's full-text search reports for a query."""
    hits = cast(Mapping[str, Mapping[str, int]], page["hits"])
    return int(hits["total"]["value"])


def search_hits(page: Mapping[str, object]) -> list[Mapping[str, object]]:
    """The hits on one page of EDGAR's full-text search, each a document's ``_source``."""
    hits = cast(Mapping[str, Sequence[Mapping[str, Mapping[str, object]]]], page["hits"])
    return [hit["_source"] for hit in hits["hits"]]


def layoff_filings(hits: Iterable[Mapping[str, object]]) -> list[dict[str, str]]:
    """One row per 8-K (not 8-K/A) whose own items list 2.05, by accession number: a filing matches
    through each of its documents."""
    rows: dict[str, dict[str, str]] = {}
    for hit in hits:
        items = cast(Sequence[str], hit.get("items") or ())
        if hit.get("form") != "8-K" or LAYOFF_ITEM not in items:
            continue
        accession = str(hit["adsh"])
        ciks = cast(Sequence[str], hit.get("ciks") or ("",))
        rows.setdefault(
            accession,
            {"accession": accession, "file_date": str(hit["file_date"]), "cik": str(int(ciks[0]))},
        )
    return list(rows.values())


def _next_month(month: date) -> date:
    return date(month.year + month.month // 12, month.month % 12 + 1, 1)


def layoff_counts(seed_dir: Path) -> dict[date, int]:
    """Each month's Item 2.05 8-Ks from the seed, by the 1st of the month filed, from the first
    month to the last, a month with none counted 0."""
    with (seed_dir / LAYOFF_FILINGS).open(newline="", encoding="utf-8") as handle:
        days = [date.fromisoformat(row["file_date"]) for row in csv.DictReader(handle)]
    if not days:
        return {}
    counts: dict[date, int] = {}
    month, last = min(days).replace(day=1), max(days).replace(day=1)
    while month <= last:
        counts[month] = 0
        month = _next_month(month)
    for day in days:
        counts[day.replace(day=1)] += 1
    return counts


def layoff_kind(count: int, year_before: int) -> str | None:
    """*More* at 1.25 times the same month a year earlier or over, *fewer* at 0.8 times or under,
    else *as many*; none against a month with no filing."""
    if year_before == 0:
        return None
    if Decimal(count) >= LAYOFF_MORE * year_before:
        return MORE
    if Decimal(count) <= LAYOFF_FEWER * year_before:
        return FEWER
    return AS_MANY


def layoff_kinds(counts: Mapping[date, int]) -> list[tuple[date, str | None]]:
    """Each month with a month a year earlier in ``counts``, oldest first, and its kind."""
    return [
        (month, layoff_kind(n, counts[before]))
        for month, n in sorted(counts.items())
        if (before := month.replace(year=month.year - 1)) in counts
    ]


def kind_runs(kinds: Sequence[str]) -> list[int]:
    """A cycle number per month: a run of consecutive months of one kind is one cycle."""
    cycles: list[int] = []
    for i, kind in enumerate(kinds):
        cycles.append((cycles[-1] if cycles else -1) + (i == 0 or kind != kinds[i - 1]))
    return cycles


def follow_layoffs(
    kinds: Sequence[tuple[date, str | None]], readings: Sequence[DailyClosingPrice]
) -> list[tuple[str, str, str, Follow]]:
    """A record per kind and span on the unemployment rate: month *M*'s spans run from the rate for
    *M* − 1 to the rate 1, 3 or 12 readings later; over the quarter and the year each run of one
    kind is also counted once; a month with no kind is left out."""
    # follow_market reads a span from the reading before the day it is given to the reading c on
    # from the first on or after it, so a month is given the day after its start's reading; with
    # that reading missing, the next reading's own day, where follow_market finds the hole.
    days = [r.day for r in readings]
    decisions = []
    for month, kind in kinds:
        if kind is None:
            continue
        start = (month - timedelta(days=1)).replace(day=1)
        if start < days[0]:
            day = days[0]
        elif start > days[-1]:
            day = date.max
        elif start in days:
            day = start + timedelta(days=1)
        else:
            day = days[bisect_right(days, start)]
        decisions.append((day, kind))
    cycles = kind_runs([kind for _, kind in decisions])
    by_span = {
        span: follow_market(
            decisions,
            readings,
            "pp",
            c,
            LAYOFF_KINDS,
            cycles=cycles if span in LAYOFF_LONG else None,
            gap=MONTHLY_GAP_DAYS,
            shift=MONTHLY_PLACEBO_SHIFT,
            skip_events=False,
        )
        for span, c in LAYOFF_SPANS.items()
    }
    return [
        (kind, span, UNEMPLOYMENT, by_span[span][kind])
        for kind in LAYOFF_KINDS
        for span in LAYOFF_SPANS
    ]


# Step 94 (docs/steps/sports-results.md): a country's main index the day after its team plays.
SPORTS = "sports.csv"
WIN, DRAW, LOSS, TIE, GAME = "win", "draw", "loss", "tie", "game"
SPORT_KINDS = {
    "soccer": (WIN, DRAW, LOSS),
    "hockey": (WIN, LOSS),
    "basketball": (WIN, LOSS),
    "baseball": (WIN, LOSS),
    "canada": (WIN, LOSS),
    "superbowl": (GAME,),
}
# Each country's main index on Yahoo, with its history; England alone stands for the FTSE 100 in
# soccer, Great Britain in the other sports, West Germany for Germany.
SPORT_INDEXES = {
    "Germany": "^GDAXI",
    "West Germany": "^GDAXI",
    "France": "^FCHI",
    "Spain": "^IBEX",
    "Italy": "FTSEMIB.MI",
    "Netherlands": "^AEX",
    "England": "^FTSE",
    "Great Britain": "^FTSE",
    "Brazil": "^BVSP",
    "Portugal": "PSI20.LS",
    "Belgium": "^BFX",
    "Sweden": "^OMX",
    "Denmark": "^OMXC25",
    "Switzerland": "^SSMI",
    "Mexico": "^MXX",
    "Canada": "^GSPTSE",
    "South Korea": "^KS11",
    "Austria": "^ATX",
    "United States": "^GSPC",
    "Turkey": "XU100.IS",
    "Japan": "^N225",
    "Australia": "^AXJO",
    "Finland": "^OMXHPI",
    "Norway": "OSEBX.OL",
    "Greece": "GD.AT",
    "Israel": "TA35.TA",
    "Taiwan": "^TWII",
    "China": "000001.SS",
    "New Zealand": "^NZ50",
}
# Tel Aviv traded Sunday to Thursday: its Sunday closes are real.
SPORT_WEEKENDS = frozenset({"TA35.TA"})
SPORTS_PLACEBO_SHIFT = 5


class SportEvent(NamedTuple):
    day: date
    set: str
    team: str
    against: str
    kind: str


def sport_events(seed_dir: Path) -> list[SportEvent]:
    """The seed's rows, oldest first."""
    with (seed_dir / SPORTS).open(newline="", encoding="utf-8") as handle:
        rows = [
            SportEvent(date.fromisoformat(r["day"]), r["set"], r["team"], r["against"], r["kind"])
            for r in csv.DictReader(handle)
        ]
    return sorted(rows)


def weekday_base(
    spans: Mapping[date, Span], closes: Sequence[DailyClosingPrice], r: int
) -> Base | None:
    """The base of an event whose key close is ``closes[r]``: its index's day spans keyed on the
    same weekday in the ``BASE_CLOSES`` closes up to the one before; none with fewer closes."""
    if r < BASE_CLOSES:
        return None
    first, last = closes[r - BASE_CLOSES].day, closes[r - 1].day
    weekday = closes[r].day.weekday()
    return base_of(
        [
            s.move
            for key, s in spans.items()
            if s.start >= first and s.end <= last and key.weekday() == weekday
        ]
    )


@dataclass(frozen=True)
class SportCell:
    """One set and kind's record, with the events no market could take: a team without an index,
    a game between two teams of one index, an event before its index's history."""

    follow: Follow
    no_index: int
    one_index: int
    before: int


def sport_keys(
    events: Sequence[SportEvent], closes: Mapping[str, Sequence[DailyClosingPrice]]
) -> tuple[list[Scandal], int, int, int, int, int]:
    """``events`` kept on their teams' indexes, each keyed on the first close on a day after its
    own, as ``kept_scandals`` keeps them, with its same-weekday base; and the counts left out:
    overlapped, holes, no index, one index, before the index's history."""
    by_ticker: dict[str, list[date]] = {}
    no_index = one_index = 0
    for e in events:
        ticker = SPORT_INDEXES.get(e.team)
        if ticker is None:
            no_index += 1
        elif SPORT_INDEXES.get(e.against) == ticker:
            one_index += 1
        else:
            by_ticker.setdefault(ticker, []).append(e.day + timedelta(days=1))
    kept: list[Scandal] = []
    overlapped = holes = before = 0
    for ticker, days in by_ticker.items():
        index = closes[ticker]
        spans = span_moves(index, "pct", 1)
        walk, reacted = kept_keys([(day, SCANDAL) for day in sorted(days)], index, spans, 1)
        for day, each in zip(sorted(days), walk, strict=True):
            if each.status == NO_CLOSE:
                before += day <= index[0].day
            elif each.status == HOLE:
                holes += 1
            elif each.open or each.reaction is None:
                continue
            elif each.status == LEFT_OUT:
                overlapped += 1
            elif (base := weekday_base(spans, index, each.reaction)) is None:
                holes += 1
            else:
                kept.append(Scandal(index, spans, reacted, each.reaction, base))
    kept.sort(key=lambda s: s.span.start)
    return kept, overlapped, holes, no_index, one_index, before


def follow_sports(
    events: Sequence[SportEvent], closes: Mapping[str, Sequence[DailyClosingPrice]]
) -> list[tuple[str, str, SportCell]]:
    """Each set and kind's record over the day after, each event on its team's index against that
    index's same weekday; the placebo 5 closes either way, onto the same weekday only."""
    cells = []
    for name, kinds in SPORT_KINDS.items():
        for kind in kinds:
            mine = [e for e in events if e.set == name and e.kind == kind]
            kept, overlapped, holes, no_index, one_index, before = sport_keys(mine, closes)
            follow = follow_kept(kept, overlapped, holes, SPORTS_PLACEBO_SHIFT, weekday=True)
            cells.append((name, kind, SportCell(follow, no_index, one_index, before)))
    return cells


# Step 95 (docs/steps/hosting.md): a host vote and an opening, on the host's own index.
HOSTING = "hosting.csv"
HOST_BASE_CLOSES = 1260
# A holiday closure is no hole in a span of a month or more; one of over ten days is (step 95,
# amended 2026-12-13): the keys, the spans and the bases alike.
HOST_GAP_DAYS = WEEKLY_GAP_DAYS
HOST_SPANS = {
    "chosen": {"month": 21, "quarter": 63, "year": 252},
    "held": {"quarter before": 63, "year after": 252},
}
HOST_GAMES = ("Summer Olympics", "Winter Olympics", "World Cup")
SHORT, OPEN, NO_INDEX = "short", "open", "no index"


class HostEvent(NamedTuple):
    day: date
    games: str
    country: str
    kind: str

    @property
    def type(self) -> str:
        """Summer Olympics, Winter Olympics or World Cup."""
        return self.games.split(" ", 1)[1]


def host_events(seed_dir: Path) -> list[HostEvent]:
    """The seed's rows, oldest first."""
    with (seed_dir / HOSTING).open(newline="", encoding="utf-8") as handle:
        rows = [
            HostEvent(date.fromisoformat(r["day"]), r["games"], r["country"], r["kind"])
            for r in csv.DictReader(handle)
        ]
    return sorted(rows)


class HostLine(NamedTuple):
    """One event over one span: kept, left out, a hole, short of closes before it, open or no
    index; a priced one's close before and end close, and a kept one's record entry."""

    event: HostEvent
    span: str
    ticker: str | None
    status: str
    before: DailyClosingPrice | None = None
    end: DailyClosingPrice | None = None
    kept: Scandal | None = None


def host_key(event: HostEvent, span: str, closes: Sequence[DailyClosingPrice], c: int) -> date:
    """The day ``kept_keys`` keys ``event`` on: the day after a vote, so the first close on a day
    after it; an opening's own day for the year after; for the quarter before, the close ``c`` - 1
    before the last one before the opening (the index's first close when there are too few)."""
    if event.kind == "chosen":
        return event.day + timedelta(days=1)
    if span == "year after":
        return event.day
    last = bisect_left(closes, event.day, key=lambda close: close.day) - 1
    return closes[max(last - c + 1, 0)].day


def host_lines(
    events: Sequence[HostEvent],
    closes: Mapping[str, Sequence[DailyClosingPrice]],
    span: str,
    c: int,
) -> list[HostLine]:
    """``events``, of one kind, over ``span`` of ``c`` closes on each host's index, walked as
    ``kept_keys`` walks them per index; a kept one gets its base from the ``HOST_BASE_CLOSES``
    closes before its key close. In the seed's order, by index."""
    lines: list[HostLine] = []
    by_ticker: dict[str, list[tuple[date, HostEvent]]] = {}
    for e in events:
        ticker = SPORT_INDEXES.get(e.country)
        if ticker is None:
            lines.append(HostLine(e, span, None, NO_INDEX))
        else:
            by_ticker.setdefault(ticker, []).append((host_key(e, span, closes[ticker], c), e))
    for ticker, keyed in sorted(by_ticker.items()):
        index = closes[ticker]
        spans = span_moves(index, "pct", c, HOST_GAP_DAYS)
        keyed.sort()
        walk, reacted = kept_keys(
            [(k, SCANDAL) for k, _ in keyed], index, spans, c, gap=HOST_GAP_DAYS
        )
        for (key, e), each in zip(keyed, walk, strict=True):
            k = each.reaction
            if k is None:
                status = OPEN if key > index[-1].day else SHORT if key <= index[0].day else HOLE
                lines.append(HostLine(e, span, ticker, status))
                continue
            before, end = (index[k - 1], index[k + c - 1]) if k + c <= len(index) else (None, None)
            if each.open:
                lines.append(HostLine(e, span, ticker, OPEN))
            elif each.status == HOLE:
                lines.append(HostLine(e, span, ticker, HOLE))
            elif each.status == LEFT_OUT:
                lines.append(HostLine(e, span, ticker, LEFT_OUT, before, end))
            elif k < HOST_BASE_CLOSES:
                lines.append(HostLine(e, span, ticker, SHORT, before, end))
            elif (base := host_base(spans, index, k)) is None:
                lines.append(HostLine(e, span, ticker, HOLE, before, end))
            else:
                kept = Scandal(index, spans, reacted, k, base)
                lines.append(HostLine(e, span, ticker, KEPT, before, end, kept))
    return lines


def host_base(
    spans: Mapping[date, Span], closes: Sequence[DailyClosingPrice], k: int
) -> Base | None:
    """``event_base`` over the ``HOST_BASE_CLOSES`` closes ending at the close before
    ``closes[k]``, the span's first close."""
    first, last = closes[k - HOST_BASE_CLOSES].day, closes[k - 1].day
    return base_of([s.move for s in spans.values() if s.start >= first and s.end <= last])


@dataclass(frozen=True)
class HostCell:
    """One kind and span's record, its lines, and the calendar years and games each of which,
    left out alone, loses the answer."""

    follow: Follow
    lines: list[HostLine]
    one_year: tuple[int, ...]
    one_games: tuple[str, ...]

    def count(self, status: str) -> int:
        return sum(line.status == status for line in self.lines)


def host_cell(lines: list[HostLine], c: int) -> HostCell:
    """The record of ``lines``' kept events, the placebo ``c`` closes either way (part 1's 10
    if longer), and, for an answer, each year's and each games' events left out in turn."""
    kept = sorted(
        (line for line in lines if line.kept is not None),
        key=lambda line: line.kept.span.start if line.kept else date.min,
    )
    entries = [line.kept for line in kept if line.kept is not None]
    holes = sum(line.status == HOLE for line in lines)
    left_out = sum(line.status == LEFT_OUT for line in lines)
    follow = follow_kept(entries, left_out, holes, max(PLACEBO_SHIFT, c))
    years: tuple[int, ...] = ()
    games: tuple[str, ...] = ()
    if follow.answer in OUTCOMES:

        def loses(keep: Callable[[HostEvent], bool]) -> bool:
            rest = [line.kept for line in kept if line.kept is not None and keep(line.event)]
            outcomes = [s.outcome for s in rest]
            return rates_answer(outcomes, [s.base for s in rest])[0] != follow.answer

        every_year = sorted({line.event.day.year for line in kept})
        years = tuple(y for y in every_year if loses(partial(_not_year, y)))
        games = tuple(g for g in HOST_GAMES if loses(partial(_not_games, g)))
    return HostCell(follow, lines, years, games)


def _not_year(year: int, event: HostEvent) -> bool:
    return event.day.year != year


def _not_games(games: str, event: HostEvent) -> bool:
    return event.type != games


def follow_hosting(
    events: Sequence[HostEvent], closes: Mapping[str, Sequence[DailyClosingPrice]]
) -> list[tuple[str, str, HostCell]]:
    """Each kind and span's record, each event on its host's own index against that index's own
    spans of the length in the five years before."""
    cells = []
    for kind, spans in HOST_SPANS.items():
        mine = [e for e in events if e.kind == kind]
        for span, c in spans.items():
            cells.append((kind, span, host_cell(host_lines(mine, closes, span, c), c)))
    return cells
