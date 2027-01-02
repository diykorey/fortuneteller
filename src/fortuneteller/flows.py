"""Event flows (docs/steps/event-flows.md): one per event type, each fetching from its own source,
running its own checks, and returning the common records.

``EventFlow.events`` gives the ``event_instances`` rows (step 1, rung 1); ``EventFlow.actuals``
gives each event's first-published ``Actual`` per measure (step 4, rung 1). A new event type is one
flow and one line in ``EVENT_FLOWS``; prices, raw move and the surprise apply to it from there.
"""

from __future__ import annotations

import csv
import statistics
from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass, field, replace
from datetime import UTC, date, datetime, time, timedelta
from pathlib import Path
from typing import Protocol
from zoneinfo import ZoneInfo

import duckdb

from . import db, sources
from .config import settings
from .expectations import (
    CONSENSUS_ROWS,
    EXPECTATION_SOURCES,
    FED_DECISION_ROW,
    MonthlyChange,
    first_published_payroll_changes,
    first_published_percent_changes,
    NASDAQ_CONSENSUS,
    NOWCAST_BASELINE,
    PREVIOUS_STATEMENT,
    PAYROLL_MODEL,
    TRADINGVIEW_FORECAST,
    TREND_12M,
    Actual,
    build_surprises,
    statement_tone,
    statement_topics,
    event_month,
    previous_month,
)
from .models import EventInstance, Surprise
from .sources import CORE_PCE, FRANKFURT, GDP, NEW_YORK, PAYROLLS, RETAIL_SALES, FirstRelease


# Step 1 — the CPI release history from FRED (docs/steps/step-1-releases.md).


# Exact keys from data/seed/event_types.csv and countries.csv — joins match on these strings.
CPI_EVENT_TYPE = "CPI / inflation surprise"
NFP_EVENT_TYPE = "NFP / labor data"
FOMC_EVENT_TYPE = "Central-bank decision"
RETAIL_EVENT_TYPE = "Retail sales"
PCE_EVENT_TYPE = "PCE inflation"
GDP_EVENT_TYPE = "GDP growth"
MANUFACTURING_EVENT_TYPE = "Manufacturing survey"
CLAIMS_EVENT_TYPE = "Jobless claims"
OTHER_MACRO_EVENT_TYPE = "Other macro data (GDP/PMI/PCE/retail/claims)"
TRADE_EVENT_TYPE = "Trade data"
PPI_EVENT_TYPE = "Producer prices"
HOUSING_EVENT_TYPE = "Real-estate / housing data"
DURABLE_EVENT_TYPE = "Durable goods orders"
JOLTS_EVENT_TYPE = "Job openings"
UMICH_EVENT_TYPE = "Consumer sentiment survey"
INVESTOR_SURVEY_EVENT_TYPE = "Investor sentiment survey"
BUSINESS_SURVEY_EVENT_TYPE = "Business climate survey"
UNITED_STATES = "United States"
# CPI, the jobs report, retail sales, PCE and GDP all come out at 08:30 New York time.
RELEASE_TIME = time(8, 30)
FIRST_RELEASE = "first_release"


def event_id(flow: EventFlow, released: date, n: int = 0) -> int:
    """The ``event_instances`` key: the flow's type code, then the release day (US CPI 2022-09-13 →
    120220913), so ids from different flows never collide. A flow with several events a day (the
    earnings reports, docs/steps/earnings.md) adds each one's place in its day, ``n`` × 10¹⁰."""
    day = released.year * 10_000 + released.month * 100 + released.day
    return n * 10_000_000_000 + flow.type_code * 100_000_000 + day


def event_date(event_id: int) -> date:
    """The release day an ``event_id`` was built from, whatever its place in the day."""
    day = event_id % 100_000_000
    return date(day // 10_000, day // 100 % 100, day % 100)


def to_event_instance(release: FirstRelease, flow: EventFlow) -> EventInstance:
    """Map one release to its ``event_instances`` row, keyed by its flow and release day, at
    ``RELEASE_TIME`` in the flow's time zone.

    ``event_ts`` is naive UTC: DuckDB converts an aware datetime written to a ``TIMESTAMP`` column
    into the session time zone, so the offset is applied here and then dropped.
    """
    published = datetime.combine(release.released, RELEASE_TIME, tzinfo=flow.zone)
    return EventInstance(
        event_id=event_id(flow, release.released),
        event_type=flow.event_type,
        event_ts=published.astimezone(UTC).replace(tzinfo=None),
        country=flow.country,
        detail=release.reference_month.strftime("%Y-%m"),
        scheduled=True,
        consensus=None,
        actual=release.value,
        surprise=None,
        surprise_sd=None,
        surprise_source=None,
        priced_in_prior=None,
        vix_t0=None,
        rate_regime=None,
        quality=FIRST_RELEASE,
    )


def one_release_per_day(
    releases: Sequence[FirstRelease],
) -> tuple[list[FirstRelease], list[FirstRelease]]:
    """The newest month first published on each release day, and the earlier months it carried.

    A release day is one event: the market reacts to it once. When a release carries two months
    for the first time (October 2025's payrolls came out with November's, after the shutdown), the
    event is the newer month.
    """
    newest: dict[date, FirstRelease] = {}
    for release in releases:
        current = newest.get(release.released)
        if current is None or release.reference_month > current.reference_month:
            newest[release.released] = release
    kept = sorted(newest.values(), key=lambda release: release.reference_month)
    carried = [release for release in releases if release not in kept]
    return kept, carried


def store_releases(
    flow: EventFlow,
    releases: Sequence[FirstRelease],
    con: duckdb.DuckDBPyConnection | None = None,
) -> int:
    """Write one flow's releases to ``event_instances``; re-running overwrites by key.

    Two releases on one day would share an ``event_id``; ``one_release_per_day`` merges them first.
    """
    if len({release.released for release in releases}) != len(releases):
        raise ValueError(f"{flow.event_type}: two releases on one day; merge them first")
    return store_events([to_event_instance(release, flow) for release in releases], con=con)


def store_events(
    events: Sequence[EventInstance], con: duckdb.DuckDBPyConnection | None = None
) -> int:
    """Write events to ``event_instances``; re-running overwrites by key."""
    if len({event.event_id for event in events}) != len(events):
        raise ValueError("two events share an event_id; merge them first")
    return db.insert_models("event_instances", events, con=con, replace=True)


# Fed decisions (docs/steps/rung-1-more-events.md). From 1994, the first decision announced the day
# it was made; the year pages run to 2020, the current calendar from 2021.
FED_HISTORY_YEARS = range(1994, 2021)
# When each decision's statement came out, New York time: 14:15 until the first at 14:00, on
# 2013-03-20, and then 14:00. The 1994-2006 times come from Gürkaynak, Sack & Swanson's
# appendix (2005) and Swanson's account of 14:15 through March 2011; 2006-2015 from the minutes
# ("to be released at"); since 2016 from the statements themselves.
FOMC_TIME_UNTIL_2013 = time(14, 15)
FOMC_TIME = time(14, 0)
FOMC_TIME_FROM = date(2013, 3, 20)
FOMC_ANNOUNCED_AT = {
    date(1994, 2, 4): time(11, 5),
    date(1994, 4, 18): time(10, 6),
    date(1994, 8, 16): time(13, 18),
    date(1996, 3, 26): time(11, 39),
    date(1998, 10, 15): time(15, 15),
    date(2001, 1, 3): time(13, 13),
    date(2001, 4, 18): time(10, 54),
    date(2001, 9, 17): time(8, 20),
    # The 2007-08 calls were announced in the morning; the hour is not published. The call on
    # 2007-08-10 began at 08:45; the cut of 2007-08-17 came "before the market opens".
    date(2007, 8, 10): time(9, 15),
    date(2007, 8, 17): time(8, 15),
    date(2008, 1, 22): time(8, 30),
    date(2008, 3, 11): time(8, 30),
    date(2008, 10, 8): time(7, 0),
    date(2010, 5, 9): time(21, 15),
    # 2011-2012 statements on press-conference days.
    date(2011, 4, 27): time(12, 30),
    date(2011, 6, 22): time(12, 30),
    date(2011, 11, 2): time(12, 30),
    date(2012, 1, 25): time(12, 30),
    date(2012, 4, 25): time(12, 30),
    date(2012, 6, 20): time(12, 30),
    date(2012, 9, 13): time(12, 30),
    date(2012, 12, 12): time(12, 30),
    date(2019, 10, 11): time(11, 0),
    date(2020, 3, 3): time(10, 0),
    date(2020, 3, 15): time(17, 0),
}
FED_CALENDAR = "fed_calendar"
# The target rate the Fed sets: one rate until 2008-12-15, the top of a range from 2008-12-16.
TARGET_RATE_SERIES = (
    ("DFEDTAR", date(1994, 1, 1), date(2008, 12, 15)),
    ("DFEDTARU", date(2008, 12, 16), date.max),
)
# A new target takes effect up to a weekend after it is announced (since 2017, the next day).
TARGET_EFFECT_DAYS = 3


def fomc_announced_at(day: date) -> time:
    """The New York time the decision of ``day`` was announced."""
    if day in FOMC_ANNOUNCED_AT:
        return FOMC_ANNOUNCED_AT[day]
    return FOMC_TIME if day >= FOMC_TIME_FROM else FOMC_TIME_UNTIL_2013


def fomc_event_instance(decision: sources.FomcDecision) -> EventInstance:
    """Map one Fed decision to its ``event_instances`` row, at the time it was announced."""
    announced = datetime.combine(
        decision.day, fomc_announced_at(decision.day), tzinfo=FED_FLOW.zone
    )
    return EventInstance(
        event_id=event_id(FED_FLOW, decision.day),
        event_type=FED_FLOW.event_type,
        event_ts=announced.astimezone(UTC).replace(tzinfo=None),
        country=FED_FLOW.country,
        detail="scheduled meeting" if decision.scheduled else "unscheduled",
        scheduled=decision.scheduled,
        consensus=None,
        actual=None,
        surprise=None,
        surprise_sd=None,
        surprise_source=None,
        priced_in_prior=None,
        vix_t0=None,
        rate_regime=None,
        quality=FED_CALENDAR,
    )


def unmatched_target_changes(
    decisions: Iterable[sources.FomcDecision], rates: Sequence[tuple[date, float]]
) -> list[date]:
    """Days the target rate changed with no decision announced that day or shortly before.

    A change with no decision means the calendar is missing a meeting.
    """
    days = {decision.day for decision in decisions}
    changes = [
        day for (_, before), (day, after) in zip(rates, rates[1:], strict=False) if after != before
    ]
    return [
        day
        for day in changes
        if not any(day - timedelta(days=lag) in days for lag in range(TARGET_EFFECT_DAYS + 1))
    ]


def target_rates(api_key: str) -> list[tuple[date, float]]:
    """The Fed's target rate by day from FRED: the rate, then the range's top from 2008-12-16."""
    rates = []
    for series_id, start, end in TARGET_RATE_SERIES:
        series = sources.parse_series(sources.fetch_series(api_key, series_id))
        rates += [(day, value) for day, value in series if start <= day <= end]
    return rates


def load_fomc_decisions(api_key: str) -> list[sources.FomcDecision]:
    """Every Fed decision since 1994, refused if a target-rate change has no decision."""
    pages = [sources.fetch_fed_page(sources.fed_history_url(year)) for year in FED_HISTORY_YEARS]
    calendar = sources.fetch_fed_page(sources.FED_CALENDAR_URL)
    decisions = [d for page in pages for d in sources.parse_fomc_history(page)]
    decisions += sources.parse_fomc_calendar(calendar)
    rates = target_rates(api_key)
    if unmatched := unmatched_target_changes(decisions, rates):
        days = ", ".join(str(day) for day in unmatched)
        raise ValueError(f"the target rate changed with no Fed decision on {days}")
    return sorted(decisions, key=lambda decision: decision.day)


def store_fomc_decisions(
    decisions: Sequence[sources.FomcDecision], con: duckdb.DuckDBPyConnection | None = None
) -> int:
    """Write the Fed's decisions to ``event_instances``; re-running overwrites by key."""
    events = [fomc_event_instance(decision) for decision in decisions]
    return db.insert_models("event_instances", events, con=con, replace=True)


def stored_events(
    flow: EventFlow, con: duckdb.DuckDBPyConnection | None = None
) -> list[EventInstance]:
    """One flow's stored events, its event type in its country, oldest first."""
    return db.fetch_all(
        EventInstance,
        "SELECT * FROM event_instances WHERE event_type = ? AND country = ? "
        "ORDER BY event_ts, event_id",
        [flow.event_type, flow.country],
        con=con,
    )


def flow_of(event: EventInstance) -> EventFlow:
    """The flow an event came from: its event type in its country."""
    for flow in EVENT_FLOWS:
        if (flow.event_type, flow.country) == (event.event_type, event.country):
            return flow
    raise ValueError(f"{event.event_type} in {event.country}: no event flow in EVENT_FLOWS")


def release_date(event: EventInstance) -> date:
    """The calendar date the release came out, in its flow's time zone; ``event_ts`` is naive UTC."""
    return event.event_ts.replace(tzinfo=UTC).astimezone(flow_of(event).zone).date()


# Step 4 — each event's actuals (docs/steps/step-4-surprise.md).


# Core decides step 4's verdicts; headline is context. Each is read from its own FRED series.
MEASURE_SERIES = {sources.CORE: sources.CORE_CPI_SERIES_ID, sources.HEADLINE: sources.CPI_SERIES_ID}


def first_published_changes(
    releases: Sequence[FirstRelease], revised_previous: Mapping[date, float]
) -> list[MonthlyChange]:
    """Each month's change as BLS first published it, oldest first.

    A month is compared with the previous month's first-published level, except January: it comes
    out on the day BLS revises its seasonal factors, so December's level that day comes from
    ``revised_previous``, keyed by the January month. A month whose previous month has no level
    (the first month, or after a month never published, like October 2025) gets no change.
    """
    levels = {release.reference_month: release.value for release in releases}
    changes: list[MonthlyChange] = []
    for release in sorted(releases, key=lambda release: release.reference_month):
        month = release.reference_month
        if previous_month(month) not in levels:
            continue
        if month.month == 1:
            if month not in revised_previous:
                raise ValueError(f"{month:%Y-%m}: no December level as revised on its release day")
            previous = revised_previous[month]
        else:
            previous = levels[previous_month(month)]
        changes.append(MonthlyChange(month, release.released, (release.value / previous - 1) * 100))
    return changes


def level_mismatches(
    vintages: Mapping[date, Mapping[date, float]], events: Iterable[EventInstance]
) -> list[date]:
    """Stored releases whose first-published level or day differs from FRED's revision history.

    The stored ``actual`` comes from FRED's first-release view, the vintages from its
    new-and-revised view; a release on which the two disagree would give a wrong change.
    """
    missed = []
    for event in events:
        month = date.fromisoformat(f"{event.detail}-01")
        levels = vintages.get(month, {})
        first = min(levels, default=None)
        if first != release_date(event) or first is None or levels[first] != event.actual:
            missed.append(month)
    return missed


def load_first_published_changes(api_key: str, series_id: str) -> list[MonthlyChange]:
    """Fetch a CPI series' first releases and each January's revised December, then the changes."""
    releases, _valueless = sources.parse_first_releases(
        sources.fetch_first_releases(api_key, series_id=series_id), series_id
    )
    months = {release.reference_month for release in releases}
    revised_previous = {
        release.reference_month: sources.parse_level(
            sources.fetch_level_as_of(
                api_key, series_id, previous_month(release.reference_month), release.released
            )
        )
        for release in releases
        if release.reference_month.month == 1 and previous_month(release.reference_month) in months
    }
    return first_published_changes(releases, revised_previous)


# Our first-published change and Cleveland's published one may differ by rounding, not by more.
ACTUAL_TOLERANCE_PP = 0.01


def published_actuals(points: Iterable[sources.NowcastPoint]) -> dict[tuple[str, date], float]:
    """Cleveland's record of each month's published change, keyed by (measure, month)."""
    return {
        (point.measure, point.reference_month): point.percent
        for point in points
        if point.kind == sources.ACTUAL
    }


def actual_mismatches(
    changes: Iterable[MonthlyChange], actuals: Mapping[tuple[str, date], float], measure: str
) -> list[date]:
    """Months where our first-published change differs from Cleveland's by more than rounding."""
    return [
        change.reference_month
        for change in changes
        if (measure, change.reference_month) in actuals
        and abs(change.change - actuals[(measure, change.reference_month)]) > ACTUAL_TOLERANCE_PP
    ]


# The unit each measure's actual and expected values are in.
PERCENT = "percent"
THOUSANDS = "thousands"
POINTS = "points"
MILLIONS = "millions"


def to_actuals(
    changes: Iterable[MonthlyChange],
    flow: EventFlow,
    measure: str,
    unit: str,
    events: Sequence[EventInstance],
) -> list[Actual]:
    """Each change as the ``Actual`` of the stored event that first published it.

    A change must come out on a stored release day: its own month's (a month carried into a later
    release, October 2025 payrolls, rides on that one's), or it is refused.
    """
    stored = {event.event_id for event in events}
    by_month = {event_month(event): event for event in events}
    actuals = []
    for change in changes:
        key = event_id(flow, change.released)
        if key not in stored:
            month = change.reference_month
            if (own := by_month.get(month)) is not None:
                raise ValueError(
                    f"{measure} {month:%Y-%m}: released {change.released}, "
                    f"but the stored release is {release_date(own)}"
                )
            raise ValueError(
                f"{measure} {month:%Y-%m}: no release stored for it; "
                "run `fortuneteller load-releases` first"
            )
        actuals.append(Actual(key, measure, change.reference_month, change.change, unit))
    return actuals


def payroll_actuals(api_key: str, jobs: Sequence[EventInstance]) -> list[Actual]:
    """Each stored jobs report's first-published payroll change, checked against FRED's history."""
    vintages = sources.parse_vintages(
        sources.fetch_vintages(api_key, sources.NFP_SERIES_ID), sources.NFP_SERIES_ID
    )
    if missed := level_mismatches(vintages, jobs):
        months = ", ".join(f"{month:%Y-%m}" for month in missed)
        raise ValueError(
            f"{PAYROLLS}: the stored first release differs from FRED's revision history in {months}"
        )
    since = min(event_month(event) for event in jobs)
    changes = first_published_payroll_changes(vintages, since)
    return to_actuals(changes, NFP_FLOW, PAYROLLS, THOUSANDS, jobs)


# CPI surprises smaller than this are noise for the hit rate, in percentage points.
NOTICEABLE_SURPRISE_PP = 0.1


def with_more_outcomes(signs: dict[str, int]) -> dict[str, int]:
    """The nine more outcomes' signs by analogy (docs/steps/more-outcomes.md): the euro the dollar
    index's reversed, the 5-year and the 2-year yields the 10-year's
    (docs/steps/two-year-yield.md), the Nasdaq the S&P 500's, the FTSE 100 and
    the STOXX 600 the DAX's; oil, bitcoin and the two sector ETFs none, nor the markets people feel
    (docs/steps/markets-people-feel.md), coffee (docs/steps/coffee.md) or the breakeven
    (docs/steps/breakeven.md), except utilities, which compete with bonds: the 10-year yield's sign
    reversed (docs/steps/signs.md). The pound, the yen and the Nikkei 225 none: a signed market is a
    live link (docs/steps/other-central-banks.md); nor ether or Coinbase
    (docs/steps/crypto.md), nor Allstate (docs/steps/weather.md), nor the Canadian dollar or
    Toronto's S&P/TSX (docs/steps/canada.md), nor the yuan or the Shanghai Composite
    (docs/steps/china.md), nor the franc or the SMI (docs/steps/switzerland.md)."""
    return {
        **signs,
        "BRN": 0,
        "EURUSD": -signs["DXY"],
        "COMP": signs["SPY / ES"],
        "UST5Y / ZF": signs["UST10Y / ZN"],
        "UKX": signs["DAX"],
        "SXXP": signs["DAX"],
        "BTC": 0,
        "ITA": 0,
        "XLE": 0,
        "CORN": 0,
        "WEAT": 0,
        "SOYB": 0,
        "UGA": 0,
        "UNG": 0,
        "XLU": -signs["UST10Y / ZN"],
        "ITB": 0,
        "KC": 0,
        "T5YIE": 0,
        "GBPUSD": 0,
        "USDJPY": 0,
        "NKY": 0,
        "ETH": 0,
        "COIN": 0,
        "ALL": 0,
        "USDCAD": 0,
        "TSX": 0,
        "USDCNY": 0,
        "SHCOMP": 0,
        "USDCHF": 0,
        "SMI": 0,
        "UST2Y / ZT": signs["UST10Y / ZN"],
    }


# The direction a hotter-than-expected CPI should move each instrument; gold has no agreed one.
# Europe's stock indices take the S&P 500's sign, here and below (docs/steps/cross-country.md).
# Homebuilders only here: dearer mortgages with nothing good to offset them; on growth news higher
# rates and a stronger economy pull opposite ways (docs/steps/signs.md). The breakeven only here
# too: it is expected inflation, and growth news and the Fed pull it both ways
# (docs/steps/breakeven-sign.md).
EXPECTED_SIGN = with_more_outcomes(
    {
        "SPY / ES": -1,
        "UST10Y / ZN": 1,
        "DXY": 1,
        "GC / XAU": 0,
        "VIX": 1,
        "DAX": -1,
        "SX5E": -1,
    }
) | {"ITB": -1, "T5YIE": 1}
# Core against the trend gives the verdict; the other three are context (decided 2026-10-05).
VERDICT_COMBINATION = (sources.CORE, TREND_12M)
COMBINATIONS = (
    VERDICT_COMBINATION,
    (sources.CORE, NOWCAST_BASELINE),
    (sources.HEADLINE, TREND_12M),
    (sources.HEADLINE, NOWCAST_BASELINE),
    (sources.CORE, NASDAQ_CONSENSUS),
    (sources.HEADLINE, NASDAQ_CONSENSUS),
)
# The direction a stronger-than-expected jobs report should move each instrument: rates and the
# dollar up; equities, VIX and gold have no agreed sign ("good news is bad news"). Rung 1 decision.
NFP_EXPECTED_SIGN = with_more_outcomes(
    {
        "SPY / ES": 0,
        "UST10Y / ZN": 1,
        "DXY": 1,
        "GC / XAU": 0,
        "VIX": 0,
        "DAX": 0,
        "SX5E": 0,
    }
)
# Payroll surprises smaller than this are noise for the hit rate, in thousands of jobs.
NOTICEABLE_PAYROLLS_K = 50.0


# Rung 4's log began on this day; a flow that landed later says so in its rule.
LOG_SINCE = date(2026, 10, 13)


@dataclass(frozen=True)
class SurpriseRule:
    """What step 4 measures for one event type. The first combination gives the verdict; the
    hit rate counts surprises of at least ``noticeable``, and the slope is per ``noticeable``,
    which the report names ``step``. Each pair of ``compared`` baselines of the verdict's measure is
    also judged side by side, on the reports both cover. With ``alone``, a release on a day holding
    another flow's release is left out of every table (step 4's shared days). ``predict`` calls
    each release from its surprise against ``predicted_from``. ``missed`` expects the flow's
    releases in the log from ``logged_since``. ``kind_decimals``, read by ``release_kinds`` only,
    rounds the actual to its published headline before a release's kind is read
    (docs/steps/what-follows-cpi.md); step 4 and the live calls keep the unrounded surprise."""

    combinations: tuple[tuple[str, str], ...]
    expected_sign: Mapping[str, int]
    noticeable: float
    step: str
    compared: tuple[tuple[str, str], ...] = ()
    alone: bool = False
    predicted_from: str = NASDAQ_CONSENSUS
    logged_since: date = LOG_SINCE
    kind_decimals: int | None = None


CPI_SURPRISE_RULE = SurpriseRule(
    COMBINATIONS,
    EXPECTED_SIGN,
    NOTICEABLE_SURPRISE_PP,
    "0.1pp",
    compared=((TREND_12M, NASDAQ_CONSENSUS), (NOWCAST_BASELINE, NASDAQ_CONSENSUS)),
    kind_decimals=1,
)
NFP_SURPRISE_RULE = SurpriseRule(
    ((PAYROLLS, TREND_12M), (PAYROLLS, PAYROLL_MODEL), (PAYROLLS, NASDAQ_CONSENSUS)),
    NFP_EXPECTED_SIGN,
    NOTICEABLE_PAYROLLS_K,
    "50k",
    compared=((TREND_12M, PAYROLL_MODEL), (TREND_12M, NASDAQ_CONSENSUS)),
)


def _consensus_rule(
    measure: str, expected_sign: Mapping[str, int], noticeable: float
) -> SurpriseRule:
    """Step 4's rule: the consensus gives the verdict, the trend is context, shared days left out."""
    return SurpriseRule(
        ((measure, NASDAQ_CONSENSUS), (measure, TREND_12M)),
        expected_sign,
        noticeable,
        f"{noticeable:g}pp",
        alone=True,
    )


# Growth news takes the jobs report's signs, inflation news CPI's (docs/steps/step-4-more-events.md).
RETAIL_SURPRISE_RULE = _consensus_rule(RETAIL_SALES, NFP_EXPECTED_SIGN, 0.3)
PCE_SURPRISE_RULE = _consensus_rule(CORE_PCE, EXPECTED_SIGN, 0.1)
GDP_SURPRISE_RULE = _consensus_rule(GDP, NFP_EXPECTED_SIGN, 0.5)
# A hotter euro area: Europe's stocks down, and the euro up, so the dollar index down
# (docs/steps/euro-inflation.md).
EURO_EXPECTED_SIGN = with_more_outcomes(
    {
        "SPY / ES": 0,
        "UST10Y / ZN": 0,
        "DXY": -1,
        "GC / XAU": 0,
        "VIX": 0,
        "DAX": -1,
        "SX5E": -1,
    }
)
HICP_SURPRISE_RULE = SurpriseRule(
    (
        (sources.EURO_CORE, TRADINGVIEW_FORECAST),
        (sources.EURO_HEADLINE, TRADINGVIEW_FORECAST),
    ),
    EURO_EXPECTED_SIGN,
    0.1,
    "0.1pp",
    alone=True,
    predicted_from=TRADINGVIEW_FORECAST,
)
# Growth news, so the jobs report's signs (docs/steps/ism-manufacturing.md).
ISM_SURPRISE_RULE = SurpriseRule(
    ((sources.ISM_PMI, TRADINGVIEW_FORECAST),),
    NFP_EXPECTED_SIGN,
    1.0,
    "1 point",
    alone=True,
    predicted_from=TRADINGVIEW_FORECAST,
)
# More claims is weaker hiring, so the jobs report's signs reversed; noticeable from 5k, two thirds
# of the forecast's median miss (docs/steps/jobless-claims.md).
CLAIMS_EXPECTED_SIGN = {instrument: -sign for instrument, sign in NFP_EXPECTED_SIGN.items()}
CLAIMS_SURPRISE_RULE = SurpriseRule(
    ((sources.INITIAL_CLAIMS, NASDAQ_CONSENSUS), (sources.INITIAL_CLAIMS, TRADINGVIEW_FORECAST)),
    CLAIMS_EXPECTED_SIGN,
    5.0,
    "5k",
    alone=True,
    logged_since=date(2026, 10, 29),
)

# A stronger statement than the previous one: yields and the dollar up, the euro down; stocks
# unsigned. The verdict on holds; noticeable is step 1's median non-zero surprise on holds
# (docs/steps/fed-statement-sentiment.md).
SENTIMENT = "sentiment"
SENTIMENT_HOLDS = "sentiment_holds"
FED_SENTIMENT_RULE = SurpriseRule(
    ((SENTIMENT_HOLDS, PREVIOUS_STATEMENT), (SENTIMENT, PREVIOUS_STATEMENT)),
    with_more_outcomes(
        {
            "SPY / ES": 0,
            "UST10Y / ZN": 1,
            "DXY": 1,
            "GC / XAU": 0,
            "VIX": 0,
            "DAX": 0,
            "SX5E": 0,
        }
    ),
    0.1119,
    "0.11",
    alone=True,
    predicted_from=PREVIOUS_STATEMENT,
)

# A stronger German survey: Europe's stocks up and the euro up, so the dollar index down; a hotter
# German flash, the euro-area flash's signs (docs/steps/germany-calendar.md).
GERMAN_SURVEY_EXPECTED_SIGN = with_more_outcomes(
    {
        "SPY / ES": 0,
        "UST10Y / ZN": 0,
        "DXY": -1,
        "GC / XAU": 0,
        "VIX": 0,
        "DAX": 1,
        "SX5E": 1,
    }
)


def _german_rule(
    measure: str, expected_sign: Mapping[str, int], noticeable: float, step: str
) -> SurpriseRule:
    """TradingView's forecast gives the verdict; noticeable from two thirds of its median miss."""
    return SurpriseRule(
        ((measure, TRADINGVIEW_FORECAST),),
        expected_sign,
        noticeable,
        step,
        alone=True,
        predicted_from=TRADINGVIEW_FORECAST,
    )


ZEW_SURPRISE_RULE = _german_rule(sources.DE_ZEW, GERMAN_SURVEY_EXPECTED_SIGN, 3.5, "3.5 points")
IFO_SURPRISE_RULE = _german_rule(sources.DE_IFO, GERMAN_SURVEY_EXPECTED_SIGN, 0.5, "0.5 points")
DE_CPI_SURPRISE_RULE = _german_rule(sources.DE_CPI, EURO_EXPECTED_SIGN, 0.1, "0.1pp")
# US producer prices: inflation news, so CPI's signs; noticeable from 0.1pp, two thirds of the
# forecast's median miss rounded to the print's step (docs/steps/us-releases.md).
PPI_SURPRISE_RULE = SurpriseRule(
    ((sources.US_PPI, TRADINGVIEW_FORECAST),),
    EXPECTED_SIGN,
    0.1,
    "0.1pp",
    alone=True,
    predicted_from=TRADINGVIEW_FORECAST,
    kind_decimals=1,
)
# US housing starts: growth news, so the jobs report's signs; noticeable from 0.039m, two thirds of
# the forecast's median miss at the print's step of a thousand homes (docs/steps/us-releases.md).
HOUSING_SURPRISE_RULE = SurpriseRule(
    ((sources.US_HOUSING, TRADINGVIEW_FORECAST),),
    NFP_EXPECTED_SIGN,
    0.039,
    "0.039m",
    alone=True,
    predicted_from=TRADINGVIEW_FORECAST,
    kind_decimals=3,
)
# US durable goods orders: growth news, so the jobs report's signs; noticeable from 0.8pp, two
# thirds of the forecast's median miss at the print's step (docs/steps/us-releases.md).
DURABLE_SURPRISE_RULE = SurpriseRule(
    ((sources.US_DURABLE, TRADINGVIEW_FORECAST),),
    NFP_EXPECTED_SIGN,
    0.8,
    "0.8pp",
    alone=True,
    predicted_from=TRADINGVIEW_FORECAST,
    kind_decimals=1,
)
# US job openings: labour news, so the jobs report's signs; noticeable from 0.14m, two thirds of the
# forecast's median miss, the actual read at the print's step of a thousand jobs
# (docs/steps/us-releases.md).
JOLTS_SURPRISE_RULE = SurpriseRule(
    ((sources.US_JOLTS, TRADINGVIEW_FORECAST),),
    NFP_EXPECTED_SIGN,
    0.14,
    "0.14m",
    alone=True,
    predicted_from=TRADINGVIEW_FORECAST,
    kind_decimals=3,
)
# Michigan consumer sentiment, the preliminary reading: growth news, so the jobs report's signs;
# noticeable from 1.5 points, two thirds of the forecast's median miss at the print's step
# (docs/steps/us-releases.md).
UMICH_SURPRISE_RULE = SurpriseRule(
    ((sources.US_UMICH, TRADINGVIEW_FORECAST),),
    NFP_EXPECTED_SIGN,
    1.5,
    "1.5 points",
    alone=True,
    predicted_from=TRADINGVIEW_FORECAST,
    kind_decimals=1,
)
# Canada's CPI: TradingView's forecast, noticeable from 0.1pp, the print's own step and its median
# miss; the actual rounded to that step before its kind is read. No market signed, so no live link
# (docs/steps/canada.md).
CA_CPI_SURPRISE_RULE = SurpriseRule(
    ((sources.CA_CPI, TRADINGVIEW_FORECAST),),
    dict.fromkeys(EURO_EXPECTED_SIGN, 0),
    0.1,
    "0.1pp",
    alone=True,
    predicted_from=TRADINGVIEW_FORECAST,
    kind_decimals=1,
)
# China's CPI: TradingView's forecast, noticeable from 0.1pp, two thirds of its median miss rounded
# to the print's step; no market signed (docs/steps/china.md).
CN_CPI_SURPRISE_RULE = replace(
    CA_CPI_SURPRISE_RULE, combinations=((sources.CN_CPI, TRADINGVIEW_FORECAST),)
)
# China's factory survey from 0.2 points and its industrial production from 0.3pp, each two thirds
# of its median miss; no market signed (docs/steps/china.md).
CN_PMI_SURPRISE_RULE = replace(
    CN_CPI_SURPRISE_RULE,
    combinations=((sources.CN_PMI, TRADINGVIEW_FORECAST),),
    noticeable=0.2,
    step="0.2 points",
)
CN_IP_SURPRISE_RULE = replace(
    CN_CPI_SURPRISE_RULE,
    combinations=((sources.CN_IP, TRADINGVIEW_FORECAST),),
    noticeable=0.3,
    step="0.3pp",
)
# China's exports from 2.3pp, two thirds of their median miss (docs/steps/china.md).
CN_TRADE_SURPRISE_RULE = replace(
    CN_CPI_SURPRISE_RULE,
    combinations=((sources.CN_EXPORTS, TRADINGVIEW_FORECAST),),
    noticeable=2.3,
    step="2.3pp",
)
# Switzerland's CPI: TradingView's forecast, noticeable from 0.1pp, the print's own step and its
# median miss; no market signed (docs/steps/switzerland.md).
CH_CPI_SURPRISE_RULE = replace(
    CA_CPI_SURPRISE_RULE, combinations=((sources.CH_CPI, TRADINGVIEW_FORECAST),)
)


# The flows.


@dataclass(frozen=True)
class EventBatch:
    """A flow's events, checked, and the lines ``load-releases`` prints about them."""

    events: list[EventInstance]
    report: list[str]


class EventFlow(Protocol):
    event_type: str
    country: str
    zone: ZoneInfo
    type_code: int
    cli_name: str
    label: str
    surprise_rule: SurpriseRule | None
    # A lesser release: its days are no other flow's shared or busy days, and its own tables keep
    # only the days it has alone (docs/steps/jobless-claims.md).
    lesser: bool

    def events(self, api_key: str) -> EventBatch: ...

    def actuals(self, events: Sequence[EventInstance], api_key: str) -> list[Actual]: ...


def _months(months: Iterable[date]) -> str:
    return ", ".join(f"{month:%Y-%m}" for month in months)


def _release_batch(flow: EventFlow, series_id: str, api_key: str) -> EventBatch:
    """A FRED first-release history as events: one per release day, the newest month kept."""
    payload = sources.fetch_first_releases(api_key, series_id=series_id)
    releases, valueless = sources.parse_first_releases(payload, series_id)
    if not releases:
        raise ValueError(f"FRED returned no {flow.event_type} releases")
    kept, carried = one_release_per_day(releases)
    released = [release.released for release in kept]
    report = [f"loaded {len(kept)} {flow.label} releases, {min(released)} … {max(released)}"]
    if valueless:
        report.append(f"  skipped {len(valueless)} printed without a value: {_months(valueless)}")
    if carried:
        report.append(
            f"  {len(carried)} first published with a later month: "
            f"{_months(release.reference_month for release in carried)}"
        )
    return EventBatch([to_event_instance(release, flow) for release in kept], report)


class CpiFlow:
    """US CPI from FRED, 1972 on: core and headline month-over-month changes as first published,
    each checked against the Cleveland Fed's published figure."""

    event_type = CPI_EVENT_TYPE
    country = UNITED_STATES
    zone = NEW_YORK
    type_code = 1
    cli_name = "cpi"
    label = "CPI"
    surprise_rule: SurpriseRule | None = CPI_SURPRISE_RULE
    lesser = False

    def events(self, api_key: str) -> EventBatch:
        return _release_batch(self, sources.CPI_SERIES_ID, api_key)

    def actuals(self, events: Sequence[EventInstance], api_key: str) -> list[Actual]:
        changes = {
            measure: load_first_published_changes(api_key, series_id)
            for measure, series_id in MEASURE_SERIES.items()
        }
        published = published_actuals(sources.parse_nowcasts(sources.fetch_nowcasts()))
        for measure, measure_changes in changes.items():
            if missed := actual_mismatches(measure_changes, published, measure):
                raise ValueError(
                    f"{measure}: first-published change differs from the Cleveland Fed's by more "
                    f"than {ACTUAL_TOLERANCE_PP} pp in {_months(missed)}"
                )
        return [
            actual
            for measure, measure_changes in changes.items()
            for actual in to_actuals(measure_changes, self, measure, PERCENT, events)
        ]


class NfpFlow:
    """The US jobs report from FRED, 1955 on: the payroll change as first published, from FRED's
    revision history."""

    event_type = NFP_EVENT_TYPE
    country = UNITED_STATES
    zone = NEW_YORK
    type_code = 2
    cli_name = "nfp"
    label = "NFP"
    surprise_rule: SurpriseRule | None = NFP_SURPRISE_RULE
    lesser = False

    def events(self, api_key: str) -> EventBatch:
        return _release_batch(self, sources.NFP_SERIES_ID, api_key)

    def actuals(self, events: Sequence[EventInstance], api_key: str) -> list[Actual]:
        return payroll_actuals(api_key, events)


class FedFlow:
    """The Fed's rate decisions from its meeting calendars, 1994 on, checked against every change in
    its target rate. No surprise: there is no free record of what the market expected."""

    event_type = FOMC_EVENT_TYPE
    country = UNITED_STATES
    zone = NEW_YORK
    type_code = 3
    cli_name = "fomc"
    label = "Fed"
    surprise_rule: SurpriseRule | None = FED_SENTIMENT_RULE
    lesser: bool = False

    def events(self, api_key: str) -> EventBatch:
        decisions = load_fomc_decisions(api_key)
        unscheduled = sum(not decision.scheduled for decision in decisions)
        first, last = decisions[0].day, decisions[-1].day
        report = [
            f"loaded {len(decisions)} Fed decisions, {first} … {last} ({unscheduled} unscheduled)"
        ]
        return EventBatch([fomc_event_instance(decision) for decision in decisions], report)

    def actuals(self, events: Sequence[EventInstance], api_key: str) -> list[Actual]:
        return []

    def scheduled(self, cache_dir: Path, start: date, end: date) -> list[tuple[datetime, str]]:
        return scheduled_rows(
            "US", self.zone, cache_dir, start, end, lambda day, _, title: title == FED_DECISION_ROW
        )


# The ECB's decisions (docs/steps/ecb-decisions.md): TradingView lists them from 2013-04-04.
EURO_AREA = "Euro area"
GERMANY = "Germany"
UNITED_KINGDOM = "United Kingdom"
JAPAN = "Japan"
ECB_FROM = date(2013, 4, 1)
TRADINGVIEW_CALENDAR = "tradingview_calendar"
HAND_WRITTEN = "hand_written"


def scheduled_rows(
    calendar: str,
    zone: ZoneInfo,
    cache_dir: Path,
    start: date,
    end: date,
    keep: Callable[[date, str, str], bool],
) -> list[tuple[datetime, str]]:
    """The rows of TradingView's ``calendar`` (US, EU or DE) that ``keep`` takes by their day in
    ``zone``, country and title, held or still ahead, from ``start`` to ``end``: one a day, the
    earliest, with its time (UTC) and title (docs/steps/watch-ahead.md)."""
    # A reply holds whole UTC days, so the days either side are read too; a quarter is kept only
    # once over by the day before ``start``.
    rows = []
    quarter = sources.quarter_start(start - timedelta(days=1))
    while quarter <= end + timedelta(days=1):
        payload = sources.fetch_tradingview_quarter(
            quarter, cache_dir, start - timedelta(days=1), country=calendar
        )
        rows += sources.calendar_rows(payload)
        quarter = date(quarter.year + quarter.month // 10, (quarter.month + 2) % 12 + 1, 1)
    by_day: dict[date, tuple[datetime, str]] = {}
    for at, country, title in sorted(rows, key=lambda row: (row[0], row[2])):
        day = at.astimezone(zone).date()
        if start <= day <= end and keep(day, country, title):
            by_day.setdefault(day, (at, title))
    return sorted(by_day.values())


def load_ecb_decisions(cache_dir: Path, today: date | None = None) -> list[datetime]:
    """Every ECB rate decision announced from ``ECB_FROM`` to ``today``, in UTC and in order."""
    today = today if today is not None else datetime.now(FRANKFURT).date()
    payloads = sources.fetch_tradingview_since(ECB_FROM, cache_dir, today, "EU")
    return sorted({d for payload in payloads for d in sources.parse_ecb_decisions(payload)})


def load_ecb_rates(cache_dir: Path, today: date | None = None) -> dict[date, float]:
    """Each ECB decision's rate by its Frankfurt day: the deposit facility rate from the calendar's
    first listing of it (2015-12-03), the main refinancing rate before; a later day with no deposit
    rate has none (docs/steps/what-follows-ecb.md)."""
    today = today if today is not None else datetime.now(FRANKFURT).date()
    refinancing: dict[date, float] = {}
    deposit: dict[date, float] = {}
    for payload in sources.fetch_tradingview_since(ECB_FROM, cache_dir, today, "EU"):
        for at, which, value in sources.parse_ecb_rates(payload):
            day = at.astimezone(FRANKFURT).date()
            (deposit if which == sources.DEPOSIT_RATE else refinancing)[day] = value
    first = min(deposit, default=None)
    rates = {d: v for d, v in refinancing.items() if first is None or d < first}
    return rates | deposit


class EcbFlow:
    """The ECB's rate decisions from TradingView's calendar, at the time each was announced. No
    surprise: the calendar's forecast equals the decision at almost every meeting."""

    event_type = FOMC_EVENT_TYPE
    country = EURO_AREA
    zone = FRANKFURT
    type_code = 7
    cli_name = "ecb"
    label = "ECB"
    surprise_rule: SurpriseRule | None = None
    lesser: bool = False

    def events(self, api_key: str) -> EventBatch:
        decisions = load_ecb_decisions(settings.cache_dir)
        if not decisions:
            raise sources.CalendarError("TradingView listed no ECB decisions")
        first, last = (d.astimezone(FRANKFURT).date() for d in (decisions[0], decisions[-1]))
        report = [f"loaded {len(decisions)} ECB decisions, {first} … {last}"]
        return EventBatch([ecb_event_instance(d) for d in decisions], report)

    def actuals(self, events: Sequence[EventInstance], api_key: str) -> list[Actual]:
        return []

    def scheduled(self, cache_dir: Path, start: date, end: date) -> list[tuple[datetime, str]]:
        return scheduled_rows(
            "EU",
            self.zone,
            cache_dir,
            start,
            end,
            lambda day, _, title: title == sources.ECB_DECISION,
        )


def ecb_event_instance(announced: datetime) -> EventInstance:
    """Map one ECB decision, announced at ``announced`` (aware), to its ``event_instances`` row."""
    return decision_instance(ECB_FLOW, announced)


def decision_instance(
    flow: EventFlow, announced: datetime, detail: str = "scheduled meeting"
) -> EventInstance:
    """Map one of ``flow``'s calendar decisions, announced at ``announced`` (aware), to its
    ``event_instances`` row, dated by the flow's zone."""
    return EventInstance(
        event_id=event_id(flow, announced.astimezone(flow.zone).date()),
        event_type=flow.event_type,
        event_ts=announced.astimezone(UTC).replace(tzinfo=None),
        country=flow.country,
        detail=detail,
        scheduled=True,
        consensus=None,
        actual=None,
        surprise=None,
        surprise_sd=None,
        surprise_source=None,
        priced_in_prior=None,
        vix_t0=None,
        rate_regime=None,
        quality=TRADINGVIEW_CALENDAR,
    )


# The Bank of England's decisions (docs/steps/other-central-banks.md): TradingView lists them from
# 2008-01-10; the Bank's own Bank Rate changes add the two emergency cuts it lacks.
BOE_FROM = date(2008, 1, 1)
BOE_CHANGES = "boe-changes.csv"
UNSCHEDULED = "unscheduled"


def rate_changes(path: Path) -> dict[date, tuple[time, float]]:
    """A bank's rate changes from a seed file: each day's local hour and new rate."""
    with path.open(newline="") as file:
        return {
            date.fromisoformat(row["day"]): (time.fromisoformat(row["time"]), float(row["rate"]))
            for row in csv.DictReader(file)
        }


def boe_changes(seed_dir: Path) -> dict[date, tuple[time, float]]:
    """The Bank's Bank Rate changes from ``seed_dir``: each day's London hour and new rate."""
    return rate_changes(seed_dir / BOE_CHANGES)


def calendar_and_changes(
    start: date,
    country: str,
    zone: ZoneInfo,
    changes: Mapping[date, tuple[time, float]],
    cache_dir: Path,
    today: date,
    rateless_held: bool = False,
    title: str = sources.RATE_DECISION,
) -> tuple[list[datetime], list[datetime]]:
    """A bank's decisions announced from ``start`` to ``today``, in UTC and in order: the
    ``country`` calendar's rows titled ``title``, and apart, each of its ``changes`` on a day the
    calendar lacks, at its hour in ``zone``. With ``rateless_held``, a calendar row with no rate
    before ``today`` is a decision held."""
    payloads = sources.fetch_tradingview_since(start, cache_dir, today, country)
    held_before = datetime.combine(today, time(0), zone) if rateless_held else None
    listed = sorted(
        {
            d
            for payload in payloads
            for d in sources.parse_rate_decisions(payload, title, held_before=held_before)
        }
    )
    days = {d.astimezone(zone).date() for d in listed}
    added = sorted(
        datetime.combine(day, at, zone).astimezone(UTC)
        for day, (at, _) in changes.items()
        if day not in days and start <= day <= today
    )
    return listed, added


def load_boe_decisions(
    cache_dir: Path, seed_dir: Path, today: date | None = None
) -> tuple[list[datetime], list[datetime]]:
    """Every BoE decision announced from ``BOE_FROM`` to ``today``, in UTC and in order: the
    calendar's, and apart, each change of the Bank's on a day the calendar lacks, at its hour."""
    today = today if today is not None else datetime.now(sources.LONDON).date()
    return calendar_and_changes(
        BOE_FROM, "GB", sources.LONDON, boe_changes(seed_dir), cache_dir, today
    )


class BoeFlow:
    """The Bank of England's rate decisions from TradingView's calendar, at the time each was
    announced, and the Bank's changes the calendar lacks. No surprise; a lesser flow."""

    event_type = FOMC_EVENT_TYPE
    country = UNITED_KINGDOM
    zone = sources.LONDON
    type_code = 28
    cli_name = "boe"
    label = "BoE"
    surprise_rule: SurpriseRule | None = None
    lesser: bool = True

    def events(self, api_key: str) -> EventBatch:
        listed, added = load_boe_decisions(settings.cache_dir, settings.seed_dir)
        if not listed:
            raise sources.CalendarError("TradingView listed no BoE decisions")
        events = sorted(
            [decision_instance(self, d) for d in listed]
            + [decision_instance(self, d, UNSCHEDULED) for d in added],
            key=lambda e: e.event_ts,
        )
        first, last = (release_date(e) for e in (events[0], events[-1]))
        report = [f"loaded {len(events)} BoE decisions, {first} … {last}"]
        if added:
            days = ", ".join(str(d.astimezone(self.zone).date()) for d in added)
            report.append(f"  {len(added)} from the Bank's changes the calendar lacks: {days}")
        return EventBatch(events, report)

    def actuals(self, events: Sequence[EventInstance], api_key: str) -> list[Actual]:
        return []

    def scheduled(self, cache_dir: Path, start: date, end: date) -> list[tuple[datetime, str]]:
        return scheduled_rows(
            "GB",
            self.zone,
            cache_dir,
            start,
            end,
            lambda day, _, title: title == sources.RATE_DECISION,
        )


# The Bank of Canada's decisions (docs/steps/canada.md): TradingView lists them from 2008-01-22;
# the Bank's own changes of its target for the overnight rate add the cut of 2008-10-08 it lacks.
BOC_FROM = date(2008, 1, 1)
BOC_CHANGES = "boc-changes.csv"
CANADA = "Canada"
# Toronto keeps New York's clock.
TORONTO = sources.NEW_YORK
CHINA = "China"


def boc_changes(seed_dir: Path) -> dict[date, tuple[time, float]]:
    """The Bank of Canada's changes of its target from ``seed_dir``: each day's Toronto hour and
    new rate."""
    return rate_changes(seed_dir / BOC_CHANGES)


def load_boc_decisions(
    cache_dir: Path, seed_dir: Path, today: date | None = None
) -> tuple[list[datetime], list[datetime]]:
    """Every Bank of Canada decision announced from ``BOC_FROM`` to ``today``, in UTC and in order:
    the calendar's, and apart, each of the Bank's changes on a day the calendar lacks, at its
    hour. The calendar lists the 15 decisions of 2012-01-17 to 2013-10-23 without a rate; each is
    a decision held (docs/steps/canada.md)."""
    today = today if today is not None else datetime.now(TORONTO).date()
    return calendar_and_changes(
        BOC_FROM, "CA", TORONTO, boc_changes(seed_dir), cache_dir, today, rateless_held=True
    )


class BocFlow:
    """The Bank of Canada's rate decisions from TradingView's calendar, at the time each was
    announced, and the Bank's changes the calendar lacks. No surprise; a lesser flow."""

    event_type = FOMC_EVENT_TYPE
    country = CANADA
    zone = TORONTO
    type_code = 38
    cli_name = "boc"
    label = "BoC"
    surprise_rule: SurpriseRule | None = None
    lesser: bool = True

    def events(self, api_key: str) -> EventBatch:
        listed, added = load_boc_decisions(settings.cache_dir, settings.seed_dir)
        if not listed:
            raise sources.CalendarError("TradingView listed no BoC decisions")
        events = sorted(
            [decision_instance(self, d) for d in listed]
            + [decision_instance(self, d, UNSCHEDULED) for d in added],
            key=lambda e: e.event_ts,
        )
        first, last = (release_date(e) for e in (events[0], events[-1]))
        report = [f"loaded {len(events)} BoC decisions, {first} … {last}"]
        if added:
            days = ", ".join(str(d.astimezone(self.zone).date()) for d in added)
            report.append(f"  {len(added)} from the Bank's changes the calendar lacks: {days}")
        return EventBatch(events, report)

    def actuals(self, events: Sequence[EventInstance], api_key: str) -> list[Actual]:
        return []

    def scheduled(self, cache_dir: Path, start: date, end: date) -> list[tuple[datetime, str]]:
        return scheduled_rows(
            "CA",
            self.zone,
            cache_dir,
            start,
            end,
            lambda day, _, title: title == sources.RATE_DECISION,
        )


# The SNB's decisions (docs/steps/switzerland.md): TradingView lists them from 2008-03-13; the
# Bank's own changes add the six unscheduled moves it lacks.
SNB_FROM = date(2008, 1, 1)
SNB_CHANGES = "snb-changes.csv"
SWITZERLAND = "Switzerland"


def snb_changes(seed_dir: Path) -> dict[date, tuple[time, float]]:
    """The SNB's rate changes from ``seed_dir``: each day's Zurich hour and new rate."""
    return rate_changes(seed_dir / SNB_CHANGES)


def load_snb_decisions(
    cache_dir: Path, seed_dir: Path, today: date | None = None
) -> tuple[list[datetime], list[datetime]]:
    """Every SNB decision announced from ``SNB_FROM`` to ``today``, in UTC and in order: the
    calendar's, and apart, each of the Bank's changes on a day the calendar lacks, at its hour.
    The calendar lists the five decisions of 2008-03-13 to 2009-03-12 without a rate; each is a
    decision held (docs/steps/switzerland.md)."""
    today = today if today is not None else datetime.now(sources.ZURICH).date()
    return calendar_and_changes(
        SNB_FROM,
        "CH",
        sources.ZURICH,
        snb_changes(seed_dir),
        cache_dir,
        today,
        rateless_held=True,
        title=sources.SNB_DECISION,
    )


class SnbFlow:
    """The SNB's rate decisions from TradingView's calendar, at the time each was announced, and
    the Bank's changes the calendar lacks. No surprise; a lesser flow."""

    event_type = FOMC_EVENT_TYPE
    country = SWITZERLAND
    zone = sources.ZURICH
    type_code = 44
    cli_name = "snb"
    label = "SNB"
    surprise_rule: SurpriseRule | None = None
    lesser: bool = True

    def events(self, api_key: str) -> EventBatch:
        listed, added = load_snb_decisions(settings.cache_dir, settings.seed_dir)
        if not listed:
            raise sources.CalendarError("TradingView listed no SNB decisions")
        events = sorted(
            [decision_instance(self, d) for d in listed]
            + [decision_instance(self, d, UNSCHEDULED) for d in added],
            key=lambda e: e.event_ts,
        )
        first, last = (release_date(e) for e in (events[0], events[-1]))
        report = [f"loaded {len(events)} SNB decisions, {first} … {last}"]
        if added:
            days = ", ".join(str(d.astimezone(self.zone).date()) for d in added)
            report.append(f"  {len(added)} from the Bank's changes the calendar lacks: {days}")
        return EventBatch(events, report)

    def actuals(self, events: Sequence[EventInstance], api_key: str) -> list[Actual]:
        return []

    def scheduled(self, cache_dir: Path, start: date, end: date) -> list[tuple[datetime, str]]:
        return scheduled_rows(
            "CH",
            self.zone,
            cache_dir,
            start,
            end,
            lambda day, _, title: title == sources.SNB_DECISION,
        )


# The Bank of Japan's decisions (docs/steps/other-central-banks.md): TradingView lists them from
# 2016-04-29, each with the rate it set.
BOJ_FROM = date(2016, 4, 1)


def load_boj_rates(cache_dir: Path, today: date | None = None) -> dict[datetime, float]:
    """Every BoJ decision announced from ``BOJ_FROM`` to ``today``, in UTC, and the rate it set."""
    today = today if today is not None else datetime.now(sources.TOKYO).date()
    payloads = sources.fetch_tradingview_since(BOJ_FROM, cache_dir, today, "JP")
    return dict(sorted(r for payload in payloads for r in sources.parse_rates(payload)))


class BojFlow:
    """The Bank of Japan's rate decisions from TradingView's calendar, at the time each was
    announced. No surprise; a lesser flow."""

    event_type = FOMC_EVENT_TYPE
    country = JAPAN
    zone = sources.TOKYO
    type_code = 29
    cli_name = "boj"
    label = "BoJ"
    surprise_rule: SurpriseRule | None = None
    lesser: bool = True

    def events(self, api_key: str) -> EventBatch:
        decisions = list(load_boj_rates(settings.cache_dir))
        if not decisions:
            raise sources.CalendarError("TradingView listed no BoJ decisions")
        events = [decision_instance(self, d) for d in decisions]
        first, last = (release_date(e) for e in (events[0], events[-1]))
        return EventBatch(events, [f"loaded {len(events)} BoJ decisions, {first} … {last}"])

    def actuals(self, events: Sequence[EventInstance], api_key: str) -> list[Actual]:
        return []

    def scheduled(self, cache_dir: Path, start: date, end: date) -> list[tuple[datetime, str]]:
        return scheduled_rows(
            "JP",
            self.zone,
            cache_dir,
            start,
            end,
            lambda day, _, title: title == sources.RATE_DECISION,
        )


# The Fed chair's and the ECB president's statements (docs/steps/scheduled-statements.md).
STATEMENT_EVENT_TYPE = "Central-bank statement"
STATEMENTS_FROM = date(2013, 1, 1)


@dataclass(eq=False)
class StatementFlow:
    """One office's speeches and testimonies from TradingView's calendar, at their listed time: a
    row counts if the holder it names was in office that day, one a day, the earliest. No number,
    so no surprise; a lesser flow."""

    country: str
    zone: ZoneInfo
    type_code: int
    cli_name: str
    label: str
    calendar: str
    prefix: str
    office: str
    # Each holder and their last day in office, the current one's None.
    holders: tuple[tuple[str, date | None], ...]
    event_type: str = STATEMENT_EVENT_TYPE
    surprise_rule: SurpriseRule | None = None
    lesser: bool = True

    def holder(self, day: date) -> str:
        return next(name for name, last in self.holders if last is None or day <= last)

    def events(self, api_key: str) -> EventBatch:
        return self.load(settings.cache_dir, datetime.now(UTC))

    def load(self, cache_dir: Path, now: datetime) -> EventBatch:
        """The statements given by ``now`` (aware), from every calendar quarter since 2013."""
        payloads = sources.fetch_tradingview_since(
            STATEMENTS_FROM, cache_dir, now.astimezone(self.zone).date(), self.calendar
        )
        given = sorted({s for p in payloads for s in sources.parse_statements(p, self.prefix)})
        by_day: dict[date, list[tuple[datetime, str]]] = {}
        out_of_office = 0
        for at, title in given:
            day = at.astimezone(self.zone).date()
            if at > now:
                continue
            if self.holder(day) in title:
                by_day.setdefault(day, []).append((at, title))
            else:
                out_of_office += any(name in title for name, _ in self.holders)
        if not by_day:
            raise sources.CalendarError(f"TradingView listed no {self.office} statements")
        events = [self.event_instance(*statements[0]) for statements in by_day.values()]
        report = [f"loaded {len(events)} {self.office} statements, {min(by_day)} … {max(by_day)}"]
        if out_of_office:
            report.append(f"  left out {out_of_office} titled with a holder out of office that day")
        if twice := sum(len(statements) > 1 for statements in by_day.values()):
            report.append(f"  {twice} days with two, the earliest kept")
        return EventBatch(events, report)

    def actuals(self, events: Sequence[EventInstance], api_key: str) -> list[Actual]:
        return []

    def scheduled(self, cache_dir: Path, start: date, end: date) -> list[tuple[datetime, str]]:
        """Each day's statement, the earliest given by the holder in office that day."""
        return scheduled_rows(
            self.calendar,
            self.zone,
            cache_dir,
            start,
            end,
            lambda day, _, title: (
                sources.is_statement(title, self.prefix) and self.holder(day) in title
            ),
        )

    def ahead(self, cache_dir: Path, now: datetime) -> tuple[datetime, str] | None:
        """The day's statement, the earliest given in office on ``now``'s day in the office's zone,
        if it is still ahead of ``now`` (aware)."""
        today = now.astimezone(self.zone).date()
        todays = self.scheduled(cache_dir, today, today)
        return todays[0] if todays and todays[0][0] > now else None

    def event_instance(self, given: datetime, title: str) -> EventInstance:
        """Map one statement, given at ``given`` (aware), to its ``event_instances`` row."""
        return EventInstance(
            event_id=event_id(self, given.astimezone(self.zone).date()),
            event_type=self.event_type,
            event_ts=given.astimezone(UTC).replace(tzinfo=None),
            country=self.country,
            detail=title,
            scheduled=True,
            consensus=None,
            actual=None,
            surprise=None,
            surprise_sd=None,
            surprise_source=None,
            priced_in_prior=None,
            vix_t0=None,
            rate_regime=None,
            quality=TRADINGVIEW_CALENDAR,
        )


# Dated shocks, from seed files written by hand or by a script: national elections (docs/steps/elections.md), tariff
# actions (docs/steps/tariffs.md), the debt limit (docs/steps/debt-limit.md), summits
# (docs/steps/summits.md) and the president's trade posts (docs/steps/presidential-posts.md and
# docs/steps/presidential-posts-2.md).
ELECTION_EVENT_TYPE = "National election"
TARIFF_EVENT_TYPE = "Tariff / trade-war / sanctions"
DEBT_LIMIT_EVENT_TYPE = "Fiscal: debt-ceiling / shutdown"
SUMMIT_EVENT_TYPE = "Leaders' summit"
POST_EVENT_TYPE = "Presidential post"
POST_2_EVENT_TYPE = "Presidential post (second term)"
CEO_EVENT_TYPE = "Corporate scandal / fraud / bankruptcy"
FRANCE = "France"
EUROPEAN_UNION = "European Union"
G7_G20 = "G7 / G20"
# Step 24 (docs/steps/opec.md): the producers' group, the origin of its announcements.
OPEC = "OPEC"
OPEC_EVENT_TYPE = "OPEC+ supply decision"
# After every market's close, VIX's 16:15 and bitcoin's midnight UTC among them; the US polls'.
AFTER_EVERY_CLOSE = time(20, 0)
# A seed time a source gives only in words (docs/steps/ceo-scandals.md): *before close* reacts at that
# day's 16:00 close, a minute before it; *after close* and *unknown* at the next.
TIME_WORDS = {
    "before close": time(15, 59),
    "after close": AFTER_EVERY_CLOSE,
    "unknown": AFTER_EVERY_CLOSE,
}


@dataclass(eq=False)
class DatedShockFlow:
    """Dated events read from a seed file, each at its day and time in the flow's zone;
    one not yet past is not an event. Rows on one day are one event. No number, so no surprise; a
    lesser flow whose lone days are judged on the reaction day.

    ``country_column`` keeps the rows naming the flow's country (every row when ``None``);
    ``time_column`` gives each row's time (``fixed_time`` for every row when ``None``); ``scheduled``
    is whether the day was known in advance; ``ordinary_until`` ends the flow's ordinary days."""

    event_type: str
    country: str
    zone: ZoneInfo
    type_code: int
    cli_name: str
    label: str
    seed_file: str
    noun: str
    day_column: str
    detail_column: str
    country_column: str | None = None
    time_column: str | None = None
    fixed_time: time = AFTER_EVERY_CLOSE
    scheduled: bool = True
    surprise_rule: SurpriseRule | None = None
    lesser: bool = True
    ordinary_until: date | None = None

    def events(self, api_key: str) -> EventBatch:
        return self.load(settings.seed_dir / self.seed_file, datetime.now(UTC))

    def load(self, path: Path, now: datetime) -> EventBatch:
        """The events in ``path`` that happened by ``now`` (aware)."""
        with path.open(newline="") as file:
            rows = [
                row
                for row in csv.DictReader(file)
                if self.country_column is None or row[self.country_column] == self.country
            ]
        by_time: dict[datetime, list[str]] = {}
        seen: dict[date, datetime] = {}
        for row in rows:
            at = datetime.combine(
                date.fromisoformat(row[self.day_column]),
                _row_time(row[self.time_column]) if self.time_column else self.fixed_time,
                tzinfo=self.zone,
            )
            if seen.setdefault(at.date(), at) != at:
                raise ValueError(f"{path}: two times on {at.date()} for {self.country}")
            if at <= now:
                by_time.setdefault(at, []).append(row[self.detail_column])
        if not by_time:
            raise ValueError(
                f"{path}: no {self.country} {self.noun} by {now.isoformat(timespec='minutes')}"
            )
        days = [at.date() for at in by_time]
        report = f"loaded {len(by_time)} {self.country} {self.noun}, {min(days)} … {max(days)}"
        events = [self.event_instance(at, "; ".join(details)) for at, details in by_time.items()]
        return EventBatch(events, [report])

    def actuals(self, events: Sequence[EventInstance], api_key: str) -> list[Actual]:
        return []

    def event_instance(self, at: datetime, detail: str) -> EventInstance:
        """Map one dated event at ``at`` (aware) to its ``event_instances`` row."""
        return EventInstance(
            event_id=event_id(self, at.date()),
            event_type=self.event_type,
            event_ts=at.astimezone(UTC).replace(tzinfo=None),
            country=self.country,
            detail=detail,
            scheduled=self.scheduled,
            consensus=None,
            actual=None,
            surprise=None,
            surprise_sd=None,
            surprise_source=None,
            priced_in_prior=None,
            vix_t0=None,
            rate_regime=None,
            quality=HAND_WRITTEN,
        )


def _row_time(text: str) -> time:
    return TIME_WORDS.get(text) or time.fromisoformat(text)


def election_flow(
    country: str, zone: ZoneInfo, type_code: int, cli_name: str, label: str
) -> DatedShockFlow:
    """One electorate's national votes from ``elections.csv``, each at its polls' close."""
    return DatedShockFlow(
        ELECTION_EVENT_TYPE,
        country,
        zone,
        type_code,
        cli_name,
        label,
        seed_file="elections.csv",
        noun="votes",
        day_column="vote_day",
        detail_column="office",
        country_column="electorate",
        time_column="polls_close",
    )


@dataclass(eq=False)
class TradingViewFlow:
    """A release read from TradingView's calendar alone, at the time it was announced, with one
    actual per measure (docs/steps/euro-inflation.md, ism-manufacturing.md)."""

    event_type: str
    country: str
    zone: ZoneInfo
    type_code: int
    cli_name: str
    label: str
    measures: tuple[str, ...]
    unit: str
    noun: str
    surprise_rule: SurpriseRule | None = None
    lesser: bool = False
    # A FRED series of the same releases, as first printed, and its units per the flow's unit:
    # TradingView shows a week's revised figure once the next is out (claims, since 2026-10).
    first_prints: tuple[str, float] | None = None

    @property
    def weekly(self) -> bool:
        return any(sources.TRADINGVIEW_ROWS[m].weekly for m in self.measures)

    def scheduled(self, cache_dir: Path, start: date, end: date) -> list[tuple[datetime, str]]:
        """Each day's release, its measures' rows as one, titled by the earliest row."""
        rows = {
            (sources.TRADINGVIEW_ROWS[m].country, sources.TRADINGVIEW_ROWS[m].title)
            for m in self.measures
        }
        (calendar,) = {country for country, _ in rows}
        return scheduled_rows(
            calendar,
            self.zone,
            cache_dir,
            start,
            end,
            lambda day, country, title: (country, title) in rows,
        )

    def events(self, api_key: str) -> EventBatch:
        releases = sources.tradingview_releases(settings.cache_dir, self.measures)
        if not releases:
            raise sources.CalendarError(f"TradingView listed no {self.noun}")
        by_day: dict[date, set[tuple[datetime, date]]] = {}
        for release in releases:
            day = release.announced.astimezone(self.zone).date()
            by_day.setdefault(day, set()).add((release.announced, release.period))
        # Weeks or months first published together at one time (seven weeks of claims on
        # 2025-11-20 and two months of producer prices on 2026-01-14, after the shutdown) are one
        # event, the newest, as the jobs report's months are.
        carried = {}
        for day, times in by_day.items():
            if len(times) > 1 and len({announced for announced, _ in times}) == 1:
                carried[day] = len(times) - 1
                by_day[day] = {max(times, key=lambda announced_period: announced_period[1])}
        if split := [f"{day}" for day, times in by_day.items() if len(times) != 1]:
            raise ValueError(f"{self.noun} at two times or for two months on {', '.join(split)}")
        events = [self.event_instance(*times.pop()) for times in by_day.values()]
        first, last = min(by_day), max(by_day)
        report = [f"loaded {len(events)} {self.noun}, {first} … {last}"]
        if carried:
            days = ", ".join(f"{day}" for day in sorted(carried))
            report.append(
                f"  {sum(carried.values())} earlier {'weeks' if self.weekly else 'months'}"
                f" first published with a later one: {days}"
            )
        return EventBatch(events, report)

    def actuals(self, events: Sequence[EventInstance], api_key: str) -> list[Actual]:
        """Each event's actual from TradingView, or FRED's first print of the same week where the
        flow has ``first_prints`` and FRED dates one that day or the next (the claims of Wednesday
        2026-12-23 are dated the 24th)."""
        ids = {(release_date(event), event_month(event)): event.event_id for event in events}
        first: dict[tuple[date, date], float] = {}
        if self.first_prints is not None:
            series_id, per_unit = self.first_prints
            releases, _ = sources.parse_first_releases(
                sources.fetch_first_releases(api_key, series_id), series_id
            )
            for late in (1, 0):
                first |= {
                    (r.released - timedelta(days=late), r.reference_month): r.value / per_unit
                    for r in releases
                }
        return [
            Actual(
                event_id,
                release.measure,
                release.period,
                first.get((day, release.period), release.actual),
                self.unit,
            )
            for release in sources.tradingview_releases(settings.cache_dir, self.measures)
            if (
                event_id := ids.get(
                    (day := release.announced.astimezone(self.zone).date(), release.period)
                )
            )
            is not None
        ]

    def event_instance(self, announced: datetime, period: date) -> EventInstance:
        """Map one release of ``period``, announced at ``announced`` (aware), to its row."""
        return EventInstance(
            event_id=event_id(self, announced.astimezone(self.zone).date()),
            event_type=self.event_type,
            event_ts=announced.astimezone(UTC).replace(tzinfo=None),
            country=self.country,
            detail=period.isoformat() if self.weekly else period.strftime("%Y-%m"),
            scheduled=True,
            consensus=None,
            actual=None,
            surprise=None,
            surprise_sd=None,
            surprise_source=None,
            priced_in_prior=None,
            vix_t0=None,
            rate_regime=None,
            quality=TRADINGVIEW_CALENDAR,
        )


@dataclass(eq=False)
class LevelFlow:
    """A US release from FRED whose actual is the change in one level, as first published against
    the previous period's level that same day (docs/steps/step-4-more-events.md)."""

    event_type: str
    type_code: int
    cli_name: str
    label: str
    series_id: str
    measure: str
    power: int = 1
    surprise_rule: SurpriseRule | None = None
    lesser: bool = False
    country: str = UNITED_STATES
    zone: ZoneInfo = NEW_YORK

    def events(self, api_key: str) -> EventBatch:
        return _release_batch(self, self.series_id, api_key)

    def actuals(self, events: Sequence[EventInstance], api_key: str) -> list[Actual]:
        vintages = sources.parse_vintages(
            sources.fetch_vintages(api_key, self.series_id), self.series_id
        )
        if missed := level_mismatches(vintages, events):
            raise ValueError(
                f"{self.measure}: the stored first release differs from FRED's revision history "
                f"in {_months(missed)}"
            )
        since = min(event_month(event) for event in events)
        changes = first_published_percent_changes(vintages, since, self.power)
        return to_actuals(changes, self, self.measure, PERCENT, events)


CPI_FLOW, NFP_FLOW, FED_FLOW, ECB_FLOW = CpiFlow(), NfpFlow(), FedFlow(), EcbFlow()
BOE_FLOW, BOJ_FLOW, BOC_FLOW, SNB_FLOW = BoeFlow(), BojFlow(), BocFlow(), SnbFlow()
HICP_FLOW = TradingViewFlow(
    CPI_EVENT_TYPE,
    EURO_AREA,
    FRANKFURT,
    8,
    "hicp",
    "HICP",
    (sources.EURO_CORE, sources.EURO_HEADLINE),
    PERCENT,
    "euro-area flash estimates",
    surprise_rule=HICP_SURPRISE_RULE,
)
ISM_FLOW = TradingViewFlow(
    MANUFACTURING_EVENT_TYPE,
    UNITED_STATES,
    NEW_YORK,
    9,
    "ism",
    "ISM",
    (sources.ISM_PMI,),
    POINTS,
    "ISM manufacturing surveys",
    surprise_rule=ISM_SURPRISE_RULE,
)
CLAIMS_FLOW = TradingViewFlow(
    CLAIMS_EVENT_TYPE,
    UNITED_STATES,
    NEW_YORK,
    10,
    "claims",
    "CLM",
    (sources.INITIAL_CLAIMS,),
    THOUSANDS,
    "jobless claims reports",
    surprise_rule=CLAIMS_SURPRISE_RULE,
    lesser=True,
    first_prints=(sources.CLAIMS_SERIES_ID, 1000.0),
)
ZEW_FLOW = TradingViewFlow(
    INVESTOR_SURVEY_EVENT_TYPE,
    GERMANY,
    FRANKFURT,
    13,
    "zew",
    "ZEW",
    (sources.DE_ZEW,),
    POINTS,
    "ZEW surveys",
    surprise_rule=ZEW_SURPRISE_RULE,
    lesser=True,
)
IFO_FLOW = TradingViewFlow(
    BUSINESS_SURVEY_EVENT_TYPE,
    GERMANY,
    FRANKFURT,
    14,
    "ifo",
    "IFO",
    (sources.DE_IFO,),
    POINTS,
    "Ifo surveys",
    surprise_rule=IFO_SURPRISE_RULE,
    lesser=True,
)
DE_CPI_FLOW = TradingViewFlow(
    CPI_EVENT_TYPE,
    GERMANY,
    FRANKFURT,
    15,
    "decpi",
    "DCP",
    (sources.DE_CPI,),
    PERCENT,
    "German flash CPI estimates",
    surprise_rule=DE_CPI_SURPRISE_RULE,
    lesser=True,
)
CN_CPI_FLOW = TradingViewFlow(
    CPI_EVENT_TYPE,
    CHINA,
    sources.SHANGHAI,
    40,
    "cncpi",
    "NCP",
    (sources.CN_CPI,),
    PERCENT,
    "Chinese CPI releases",
    surprise_rule=CN_CPI_SURPRISE_RULE,
    lesser=True,
)
CN_PMI_FLOW = TradingViewFlow(
    MANUFACTURING_EVENT_TYPE,
    CHINA,
    sources.SHANGHAI,
    41,
    "cnpmi",
    "NPM",
    (sources.CN_PMI,),
    POINTS,
    "Chinese PMI releases",
    surprise_rule=CN_PMI_SURPRISE_RULE,
    lesser=True,
)
CN_IP_FLOW = TradingViewFlow(
    OTHER_MACRO_EVENT_TYPE,
    CHINA,
    sources.SHANGHAI,
    42,
    "cnip",
    "NIP",
    (sources.CN_IP,),
    PERCENT,
    "Chinese output releases",
    surprise_rule=CN_IP_SURPRISE_RULE,
    lesser=True,
)
CN_TRADE_FLOW = TradingViewFlow(
    TRADE_EVENT_TYPE,
    CHINA,
    sources.SHANGHAI,
    43,
    "cntrade",
    "NTR",
    (sources.CN_EXPORTS,),
    PERCENT,
    "Chinese trade releases",
    surprise_rule=CN_TRADE_SURPRISE_RULE,
    lesser=True,
)
CA_CPI_FLOW = TradingViewFlow(
    CPI_EVENT_TYPE,
    CANADA,
    TORONTO,
    39,
    "cacpi",
    "CCP",
    (sources.CA_CPI,),
    PERCENT,
    "Canadian CPI releases",
    surprise_rule=CA_CPI_SURPRISE_RULE,
    lesser=True,
)
CH_CPI_FLOW = TradingViewFlow(
    CPI_EVENT_TYPE,
    SWITZERLAND,
    sources.ZURICH,
    45,
    "chcpi",
    "SCP",
    (sources.CH_CPI,),
    PERCENT,
    "Swiss CPI releases",
    surprise_rule=CH_CPI_SURPRISE_RULE,
    lesser=True,
)
PPI_FLOW = TradingViewFlow(
    PPI_EVENT_TYPE,
    UNITED_STATES,
    NEW_YORK,
    46,
    "ppi",
    "PPI",
    (sources.US_PPI,),
    PERCENT,
    "producer price releases",
    surprise_rule=PPI_SURPRISE_RULE,
    lesser=True,
)
HOUSING_FLOW = TradingViewFlow(
    HOUSING_EVENT_TYPE,
    UNITED_STATES,
    NEW_YORK,
    47,
    "housing",
    "Housing",
    (sources.US_HOUSING,),
    MILLIONS,
    "housing starts releases",
    surprise_rule=HOUSING_SURPRISE_RULE,
    lesser=True,
)
DURABLE_FLOW = TradingViewFlow(
    DURABLE_EVENT_TYPE,
    UNITED_STATES,
    NEW_YORK,
    48,
    "durable",
    "Durable",
    (sources.US_DURABLE,),
    PERCENT,
    "durable goods releases",
    surprise_rule=DURABLE_SURPRISE_RULE,
    lesser=True,
)
JOLTS_FLOW = TradingViewFlow(
    JOLTS_EVENT_TYPE,
    UNITED_STATES,
    NEW_YORK,
    49,
    "jolts",
    "JOLTS",
    (sources.US_JOLTS,),
    MILLIONS,
    "job openings releases",
    surprise_rule=JOLTS_SURPRISE_RULE,
    lesser=True,
)
UMICH_FLOW = TradingViewFlow(
    UMICH_EVENT_TYPE,
    UNITED_STATES,
    NEW_YORK,
    50,
    "umich",
    "UMich",
    (sources.US_UMICH,),
    POINTS,
    "Michigan sentiment releases",
    surprise_rule=UMICH_SURPRISE_RULE,
    lesser=True,
)
RETAIL_FLOW = LevelFlow(
    RETAIL_EVENT_TYPE,
    4,
    "retail",
    "RET",
    sources.RETAIL_SALES_SERIES_ID,
    RETAIL_SALES,
    surprise_rule=RETAIL_SURPRISE_RULE,
)
PCE_FLOW = LevelFlow(
    PCE_EVENT_TYPE,
    5,
    "pce",
    "PCE",
    sources.CORE_PCE_SERIES_ID,
    CORE_PCE,
    surprise_rule=PCE_SURPRISE_RULE,
)
GDP_FLOW = LevelFlow(
    GDP_EVENT_TYPE,
    6,
    "gdp",
    "GDP",
    sources.GDP_SERIES_ID,
    GDP,
    power=4,
    surprise_rule=GDP_SURPRISE_RULE,
)
# Warsh sworn in 2026-05-22; Powell's later speeches are a governor's.
FED_CHAIR_FLOW = StatementFlow(
    UNITED_STATES,
    NEW_YORK,
    11,
    "fedchair",
    "FCH",
    "US",
    "Fed",
    "Fed chair",
    (
        ("Bernanke", date(2014, 1, 31)),
        ("Yellen", date(2018, 2, 3)),
        ("Powell", date(2026, 5, 21)),
        ("Warsh", None),
    ),
)
ECB_PRESIDENT_FLOW = StatementFlow(
    EURO_AREA,
    FRANKFURT,
    12,
    "ecbchief",
    "ECP",
    "EU",
    "ECB",
    "ECB president",
    (("Draghi", date(2019, 10, 31)), ("Lagarde", None)),
)
# Germany, France and the European Union vote on Central European Time, Frankfurt's.
US_ELECTION_FLOW = election_flow(UNITED_STATES, NEW_YORK, 16, "uselect", "USE")
UK_ELECTION_FLOW = election_flow(UNITED_KINGDOM, sources.LONDON, 17, "ukelect", "UKE")
DE_ELECTION_FLOW = election_flow(GERMANY, FRANKFURT, 18, "deelect", "DEE")
FR_ELECTION_FLOW = election_flow(FRANCE, FRANKFURT, 19, "frelect", "FRE")
EU_ELECTION_FLOW = election_flow(EUROPEAN_UNION, FRANKFURT, 20, "euelect", "EUE")
TARIFF_FLOW = DatedShockFlow(
    TARIFF_EVENT_TYPE,
    UNITED_STATES,
    NEW_YORK,
    21,
    "tariff",
    "TAR",
    seed_file="tariffs.csv",
    noun="tariff actions",
    day_column="signing_day",
    detail_column="title",
    scheduled=False,
)
DEBT_LIMIT_FLOW = DatedShockFlow(
    DEBT_LIMIT_EVENT_TYPE,
    UNITED_STATES,
    NEW_YORK,
    22,
    "debt",
    "DBT",
    seed_file="debt_limit.csv",
    noun="debt-limit laws",
    day_column="cleared",
    detail_column="public_law",
    time_column="time",
    scheduled=False,
)
SUMMIT_FLOW = DatedShockFlow(
    SUMMIT_EVENT_TYPE,
    G7_G20,
    NEW_YORK,
    23,
    "summit",
    "SUM",
    seed_file="summits.csv",
    noun="summits",
    day_column="last_day",
    detail_column="summit",
    time_column="time",
)
POSTS_FLOW = DatedShockFlow(
    POST_EVENT_TYPE,
    UNITED_STATES,
    NEW_YORK,
    24,
    "posts",
    "PST",
    seed_file="presidential_posts.csv",
    noun="tweet days",
    day_column="day",
    detail_column="posts",
    time_column="time",
    scheduled=False,
    ordinary_until=date(2021, 1, 8),
)
POSTS_2_FLOW = DatedShockFlow(
    POST_2_EVENT_TYPE,
    UNITED_STATES,
    NEW_YORK,
    25,
    "posts2",
    "PS2",
    seed_file="presidential_posts_2.csv",
    noun="post days",
    day_column="day",
    detail_column="posts",
    time_column="time",
    scheduled=False,
    ordinary_until=date(2026, 10, 30),
)
# Step 20, part 1 (docs/steps/ceo-scandals.md): each event's detail is its company's ticker.
CEO_FLOW = DatedShockFlow(
    CEO_EVENT_TYPE,
    UNITED_STATES,
    NEW_YORK,
    26,
    "ceo",
    "CEO",
    seed_file="ceo_scandals.csv",
    noun="CEO scandals",
    day_column="day",
    detail_column="ticker",
    time_column="time",
    scheduled=False,
)
# Step 24 (docs/steps/opec.md): Känzig's OPEC announcements, each event's detail its kind, the sign
# of its oil supply surprise; no hour in the source, so 08:00 New York by rule.
OPEC_FLOW = DatedShockFlow(
    OPEC_EVENT_TYPE,
    OPEC,
    NEW_YORK,
    27,
    "opec",
    "OPC",
    seed_file="opec.csv",
    noun="announcements",
    day_column="day",
    detail_column="kind",
    time_column="time",
    scheduled=False,
)
# Step 26 (docs/steps/war.md): every international crisis since 1970 that a violent act set off, by
# ICB's list, at a rule hour; the detail names the crisis.
WAR_EVENT_TYPE = "Geopolitical escalation / terror"
WORLD = "World"
WAR_FLOW = DatedShockFlow(
    WAR_EVENT_TYPE,
    WORLD,
    ZoneInfo("UTC"),
    30,
    "war",
    "WAR",
    seed_file="war.csv",
    noun="violent acts",
    day_column="day",
    detail_column="crisis",
    time_column="time",
    scheduled=False,
)
# Step 27 (docs/steps/crypto.md): every hack of $100 million or more on DefiLlama's list, at the
# rule hour; the detail names the target.
CRYPTO_FLOW = DatedShockFlow(
    "Cyber attack / hack",
    WORLD,
    ZoneInfo("UTC"),
    31,
    "crypto",
    "HCK",
    seed_file="crypto.csv",
    noun="crypto hacks",
    day_column="day",
    detail_column="target",
    time_column="time",
    scheduled=False,
)
# Step 28 (docs/steps/weather.md): each storm's first US landfall as a hurricane since 1970, by
# HURDAT2, at the record's UTC minute; the detail names the storm.
WEATHER_FLOW = DatedShockFlow(
    "Natural disaster",
    UNITED_STATES,
    ZoneInfo("UTC"),
    32,
    "weather",
    "HUR",
    seed_file="hurricanes.csv",
    noun="hurricane landfalls",
    day_column="day",
    detail_column="storm",
    time_column="time",
    scheduled=False,
)


@dataclass(eq=False)
class EarningsFlow:
    """Step 31 (docs/steps/earnings.md): the Dow's members' earnings reports, one event each at its
    8-K's minute, the ticker and the kind in its detail (``MSFT above``). Several a day, so each
    report's id carries its place among the day's tickers. No surprise of its own; a lesser flow."""

    event_type: str = "Earnings release"
    country: str = UNITED_STATES
    zone: ZoneInfo = field(default_factory=lambda: ZoneInfo("UTC"))
    type_code: int = 34
    cli_name: str = "earnings"
    label: str = "ERN"
    seed_file: str = "earnings.csv"
    noun: str = "earnings reports"
    surprise_rule: SurpriseRule | None = None
    lesser: bool = True

    def events(self, api_key: str) -> EventBatch:
        return self.load(settings.seed_dir / self.seed_file, datetime.now(UTC))

    def load(self, path: Path, now: datetime) -> EventBatch:
        """The reports in ``path`` made public by ``now`` (aware)."""
        with path.open(newline="") as file:
            rows = list(csv.DictReader(file))
        by_day: dict[date, list[tuple[str, datetime, str]]] = {}
        for row in rows:
            at = datetime.combine(
                date.fromisoformat(row["day"]), time.fromisoformat(row["time"]), tzinfo=UTC
            )
            if at <= now:
                by_day.setdefault(at.date(), []).append((row["ticker"], at, row["kind"]))
        if not by_day:
            raise ValueError(f"{path}: no {self.noun} by {now.isoformat(timespec='minutes')}")
        events = [
            self.event_instance(at, f"{ticker} {kind}", n)
            for day in sorted(by_day)
            for n, (ticker, at, kind) in enumerate(sorted(by_day[day]))
        ]
        days = sorted(by_day)
        report = f"loaded {len(events)} {self.noun}, {days[0]} … {days[-1]}"
        return EventBatch(events, [report])

    def actuals(self, events: Sequence[EventInstance], api_key: str) -> list[Actual]:
        return []

    def event_instance(self, at: datetime, detail: str, n: int = 0) -> EventInstance:
        """Map one report at ``at`` (aware), ``n``-th of its day, to its ``event_instances`` row."""
        return EventInstance(
            event_id=event_id(self, at.astimezone(self.zone).date(), n),
            event_type=self.event_type,
            event_ts=at.astimezone(UTC).replace(tzinfo=None),
            country=self.country,
            detail=detail,
            scheduled=True,
            consensus=None,
            actual=None,
            surprise=None,
            surprise_sd=None,
            surprise_source=None,
            priced_in_prior=None,
            vix_t0=None,
            rate_regime=None,
            quality=HAND_WRITTEN,
        )


EARNINGS_FLOW = EarningsFlow()
# Step 36 (docs/steps/earnings-sp500.md): the S&P 500's members' reports from 2011, as step 31's.
EARNINGS_500_FLOW = EarningsFlow(
    event_type="Earnings release (S&P 500)",
    type_code=36,
    cli_name="earnings500",
    label="E500",
    seed_file="earnings_sp500.csv",
    noun="S&P 500 earnings reports",
)
# Step 37 (docs/steps/stock-splits.md): S&P 500 members' forward splits from 2011, at their first
# public news, the kind alone or with a report.
SPLITS_FLOW = EarningsFlow(
    event_type="Stock split",
    type_code=37,
    cli_name="splits",
    label="SPL",
    seed_file="stock_splits.csv",
    noun="stock splits",
)
# Step 35 (docs/steps/sp500-additions.md): each company S&P announced would join the S&P 500, one
# event at the announcement's minute, the kind `added`; several are announced on one day, as
# reports are, so it is the earnings' class with its own names and seed.
ADDITIONS_FLOW = EarningsFlow(
    event_type="Stock index inclusion",
    type_code=35,
    cli_name="additions",
    label="ADD",
    seed_file="sp500_additions.csv",
    noun="S&P 500 additions",
)
# Step 30 (docs/steps/floods.md): NOAA's billion-dollar US floods that have a day, at 04:00 UTC.
FLOOD_FLOW = DatedShockFlow(
    "Extreme weather / climate policy",
    UNITED_STATES,
    ZoneInfo("UTC"),
    33,
    "flood",
    "FLD",
    seed_file="floods.csv",
    noun="floods",
    day_column="day",
    detail_column="name",
    fixed_time=time(4, 0),
    scheduled=False,
)
EVENT_FLOWS: list[EventFlow] = [
    CPI_FLOW,
    NFP_FLOW,
    FED_FLOW,
    RETAIL_FLOW,
    PCE_FLOW,
    GDP_FLOW,
    ECB_FLOW,
    HICP_FLOW,
    ISM_FLOW,
    CLAIMS_FLOW,
    FED_CHAIR_FLOW,
    ECB_PRESIDENT_FLOW,
    ZEW_FLOW,
    IFO_FLOW,
    DE_CPI_FLOW,
    US_ELECTION_FLOW,
    UK_ELECTION_FLOW,
    DE_ELECTION_FLOW,
    FR_ELECTION_FLOW,
    EU_ELECTION_FLOW,
    TARIFF_FLOW,
    DEBT_LIMIT_FLOW,
    SUMMIT_FLOW,
    POSTS_FLOW,
    POSTS_2_FLOW,
    CEO_FLOW,
    OPEC_FLOW,
    BOE_FLOW,
    BOJ_FLOW,
    WAR_FLOW,
    CRYPTO_FLOW,
    WEATHER_FLOW,
    FLOOD_FLOW,
    EARNINGS_FLOW,
    ADDITIONS_FLOW,
    EARNINGS_500_FLOW,
    SPLITS_FLOW,
    BOC_FLOW,
    CA_CPI_FLOW,
    CN_CPI_FLOW,
    CN_PMI_FLOW,
    CN_IP_FLOW,
    CN_TRADE_FLOW,
    SNB_FLOW,
    CH_CPI_FLOW,
    PPI_FLOW,
    HOUSING_FLOW,
    DURABLE_FLOW,
    JOLTS_FLOW,
    UMICH_FLOW,
]
# China's flows: each reads its days alone on the weekday it reacts on, without the others' days
# (docs/steps/china.md).
CHINA_FLOWS: tuple[EventFlow, ...] = (CN_CPI_FLOW, CN_PMI_FLOW, CN_IP_FLOW, CN_TRADE_FLOW)
# The US releases with forecasts: lesser, each without the others' days (docs/steps/us-releases.md).
US_RELEASE_FLOWS: tuple[EventFlow, ...] = (
    PPI_FLOW,
    HOUSING_FLOW,
    DURABLE_FLOW,
    JOLTS_FLOW,
    UMICH_FLOW,
)
# Lesser flows that share each other's days, each group within itself.
SHARING_GROUPS = (CHINA_FLOWS, US_RELEASE_FLOWS)


def called_live(flow: EventFlow) -> bool:
    """Whether `live` calls the flow: its verdict's measure has a consensus row the morning job asks
    for before it lands. The others (released before 08:30 New York, or after) are graded
    walk-forward only, and no row of theirs is expected in the log."""
    rule = flow.surprise_rule
    return rule is not None and rule.combinations[0][0] in CONSENSUS_ROWS


def check_flows(event_flows: Sequence[EventFlow]) -> None:
    """Refuse two flows with the same event type and country, type code or command-line name."""
    for what, keys in (
        ("event type and country", [(f.event_type, f.country) for f in event_flows]),
        ("type code", [f.type_code for f in event_flows]),
        ("command-line name", [f.cli_name for f in event_flows]),
    ):
        if len(set(keys)) != len(keys):
            raise ValueError(f"two event flows share a {what}")


check_flows(EVENT_FLOWS)


def flow_named(cli_name: str) -> EventFlow:
    """The flow the command line calls ``cli_name``."""
    return next(flow for flow in EVENT_FLOWS if flow.cli_name == cli_name)


# How far a corrected release date may move and still be the same release (step 57, R2).
MOVED_WITHIN = timedelta(days=7)


def load_releases(api_key: str, con: duckdb.DuckDBPyConnection | None = None) -> list[str]:
    """Run every flow, then store all their events: nothing is stored unless every flow succeeds.

    An event whose date was corrected is removed with its observations and surprises (step 57, R2,
    docs/steps/technical-fixes.md); one a source stops listing is kept. DuckDB refuses
    a row's removal in the transaction that removed the rows referring to it, so those go first, in
    a transaction of their own; they are rebuilt by ``load-prices`` and ``load-surprises``.
    """
    batches = [(flow, flow.events(api_key)) for flow in EVENT_FLOWS]
    connection = con if con is not None else db.get_connection()
    gone = [
        i
        for flow, batch in batches
        if batch.events
        for i in events_not_given(flow, batch, connection)
    ]
    for tables in (("observations", "surprises"), ("event_instances",)):
        connection.begin()
        try:
            for table in tables:
                for event_id in gone:
                    connection.execute(f"DELETE FROM {table} WHERE event_id = ?", [event_id])
            if tables == ("event_instances",):
                for _flow, batch in batches:
                    store_events(batch.events, con=connection)
            connection.commit()
        except BaseException:
            connection.rollback()
            raise
    return [line for _flow, batch in batches for line in batch.report]


def events_not_given(
    flow: EventFlow, batch: EventBatch, con: duckdb.DuckDBPyConnection
) -> list[int]:
    """The ids of ``flow``'s stored events that ``batch`` has moved: no longer given, with an event
    ``batch`` gives that is not stored within ``MOVED_WITHIN`` of it. One the source merely stops
    listing is kept (TradingView's current quarter dropped every speech by 2026-11-24)."""
    given = {event.event_id for event in batch.events}
    stored = {
        row[0]
        for row in con.execute(
            "SELECT event_id FROM event_instances WHERE event_id % 10000000000 // 100000000 = ?",
            [flow.type_code],
        ).fetchall()
    }
    new = [event_date(i) for i in given - stored]
    return sorted(
        i for i in stored - given if any(abs(day - event_date(i)) <= MOVED_WITHIN for day in new)
    )


def load_surprises(api_key: str, con: duckdb.DuckDBPyConnection | None = None) -> list[Surprise]:
    """Rebuild ``surprises``: every flow with a surprise gives its stored events' actuals, every
    expectation source its expectations, and ``build_surprises`` checks and pairs them.

    Nothing is stored unless every flow's own checks pass (CPI's against the Cleveland Fed, NFP's
    against FRED's revision history) and every expectation fits its event. The Fed's sentiment is
    ``load-sentiment``'s, and kept.
    """
    events: list[EventInstance] = []
    actuals: list[Actual] = []
    for flow in EVENT_FLOWS:
        if flow.surprise_rule is None or flow is FED_FLOW:
            continue
        if typed := stored_events(flow, con=con):
            events += typed
            actuals += flow.actuals(typed, api_key)
    if not events:
        raise ValueError("no releases stored; run `fortuneteller load-releases` first")
    expected = [
        expectation
        for source in EXPECTATION_SOURCES
        for expectation in source.expectations(events, actuals, api_key)
    ]
    with_surprise = [
        flow.event_type
        for flow in EVENT_FLOWS
        if flow.surprise_rule is not None and flow is not FED_FLOW
    ]
    rows = build_surprises(events, actuals, expected, with_surprise)
    db.replace_rows("surprises", rows, "measure NOT IN (?, ?)", SENTIMENT_MEASURES, con=con)
    return rows


# The Fed statement's tone (docs/steps/fed-statement-tone.md): every statement since the first of
# 2000, against the one before. Stopped by its rule, so nothing is stored; ``load-tone`` reports.
TONE_FROM = date(2000, 2, 2)
# A signed link under this many holds with a non-zero surprise is too few, not a no.
TONE_MIN_PAIRS = 40
# The links with a sign for a hawkish surprise: yields and the dollar up, stocks and the euro down.
TONE_SIGNED = ("SPY / ES", "UST10Y / ZN", "DXY", "EURUSD", "COMP", "UST5Y / ZF")


def is_hold(day: date, rates: Mapping[date, float]) -> bool:
    """Whether the target rate ``TARGET_EFFECT_DAYS`` after a decision is the one of the day
    before; not a hold while FRED has no rate for the later day."""
    after = rates.get(day + timedelta(days=TARGET_EFFECT_DAYS))
    return after is not None and after == rates.get(day - timedelta(days=1))


def tone_surprises(
    events: Sequence[EventInstance], tones: Mapping[int, float | None]
) -> dict[int, float]:
    """Each decision's tone minus the one of the decision just before, by event id, when both have
    a tone; never reaching further back."""
    surprises = {}
    for before, event in zip(events, events[1:], strict=False):
        now, then = tones.get(event.event_id), tones.get(before.event_id)
        if now is not None and then is not None:
            surprises[event.event_id] = now - then
    return surprises


@dataclass(frozen=True)
class ToneLoad:
    surprises: dict[int, float]
    tones: dict[int, tuple[float | None, list[str]]]
    holds: set[int]


def fed_statements(
    api_key: str, cache_dir: Path, con: duckdb.DuckDBPyConnection | None = None
) -> tuple[list[EventInstance], dict[int, str], set[int]]:
    """Every stored Fed decision, the text of each one's statement since ``TONE_FROM``, and the
    holds among them; refused if a decision has no statement link, or two pages give it different
    ones."""
    events = stored_events(FED_FLOW, con=con)
    if not events:
        raise ValueError("no Fed decisions stored; run `fortuneteller load-releases` first")
    years = [year for year in FED_HISTORY_YEARS if year >= TONE_FROM.year]
    pages = [sources.fetch_fed_page(sources.fed_history_url(year)) for year in years]
    pages.append(sources.fetch_fed_page(sources.FED_CALENDAR_URL))
    links: dict[date, str] = {}
    for page in pages:
        for day, url in sources.parse_fomc_statement_links(page).items():
            if links.setdefault(day, url) != url:
                raise ValueError(f"two statements for the Fed decision of {day}")
    scored = [e for e in events if release_date(e) >= TONE_FROM]
    if missing := [release_date(e) for e in scored if release_date(e) not in links]:
        raise ValueError(f"no statement for the Fed decision of {', '.join(map(str, missing))}")
    texts = {
        e.event_id: sources.statement_text(
            sources.fetch_statement(release_date(e), links[release_date(e)], cache_dir)
        )
        for e in scored
    }
    rates = dict(target_rates(api_key))
    holds = {e.event_id for e in scored if is_hold(release_date(e), rates)}
    return events, texts, holds


def load_tone(
    api_key: str, cache_dir: Path, con: duckdb.DuckDBPyConnection | None = None
) -> ToneLoad:
    """Score every stored Fed decision's statement since ``TONE_FROM``, each against the one
    before."""
    events, texts, holds = fed_statements(api_key, cache_dir, con)
    tones = {i: statement_tone(text) for i, text in texts.items()}
    surprises = tone_surprises(events, {i: tone for i, (tone, _) in tones.items()})
    return ToneLoad(surprises, tones, holds)


# The Fed statement's sentiment (docs/steps/fed-statement-sentiment.md): step 13's question with
# the paper's dictionary built from the FOMC's own statements.
SENTIMENT_SIGNED = ("UST10Y / ZN", "UST5Y / ZF", "DXY", "EURUSD")
# The checks against the paper, each stopping the step when it fails.
PAPER_BELOW_ZERO = date(2008, 12, 16)
PAPER_ABOVE_ZERO = date(2018, 9, 26)
PAPER_SAMPLE = (date(2000, 2, 2), date(2019, 12, 11), 166)
PAPER_SAMPLE_SLACK = 10
PAPER_WORKED_PAIR = "labor -1: labor ... deteriorat"


SENTIMENT_MEASURES = (SENTIMENT, SENTIMENT_HOLDS)


@dataclass(frozen=True)
class SentimentLoad(ToneLoad):
    labor: dict[int, float]
    rows: list[Surprise]


def load_sentiment(
    api_key: str, cache_dir: Path, con: duckdb.DuckDBPyConnection | None = None
) -> SentimentLoad:
    """Score every stored Fed decision's statement since ``TONE_FROM`` with the paper's
    sentiment index, each against the one before."""
    events, texts, holds = fed_statements(api_key, cache_dir, con)
    tones: dict[int, tuple[float | None, list[str]]] = {}
    indexes: dict[int, float] = {}
    labor: dict[int, float] = {}
    for i, text in texts.items():
        topics, pairs = statement_topics(text)
        if topics is not None:
            indexes[i], labor[i] = float(sum(topics.values())), topics["labor"]
        tones[i] = (indexes.get(i), pairs)
    surprises = tone_surprises(events, indexes)
    previous = {after.event_id: before.event_id for before, after in zip(events, events[1:])}
    rows = [
        Surprise(
            event_id=i,
            measure=measure,
            baseline=PREVIOUS_STATEMENT,
            actual_mom=indexes[i],
            expected_mom=indexes[previous[i]],
            surprise=surprise,
        )
        for i, surprise in surprises.items()
        for measure in ((SENTIMENT, SENTIMENT_HOLDS) if i in holds else (SENTIMENT,))
    ]
    return SentimentLoad(surprises, tones, holds, labor, rows)


def store_sentiment(load: SentimentLoad, con: duckdb.DuckDBPyConnection | None = None) -> int:
    """Replace the stored sentiment surprises with the load's."""
    return db.replace_rows("surprises", load.rows, "measure IN (?, ?)", SENTIMENT_MEASURES, con=con)


def sentiment_checks(load: SentimentLoad) -> list[tuple[str, bool]]:
    """The checks against the paper, each with whether it passes."""
    by_day = {event_date(i): index for i, (index, _) in load.tones.items()}
    below, above = by_day.get(PAPER_BELOW_ZERO), by_day.get(PAPER_ABOVE_ZERO)
    indexes = [index for index in by_day.values() if index is not None]
    first, last, count = PAPER_SAMPLE
    sample = sum(first <= day <= last for day in by_day)
    worked = next(
        (pairs for i, (_, pairs) in load.tones.items() if event_date(i) == PAPER_BELOW_ZERO), []
    )
    before = [abs(s) for i, s in load.labor.items() if event_date(i).year < 2010]
    after = [abs(s) for i, s in load.labor.items() if 2010 <= event_date(i).year < 2020]
    labor_quiet = bool(before and after) and (statistics.mean(before) < statistics.mean(after) / 2)
    return [
        (
            f"{PAPER_BELOW_ZERO} below zero and {PAPER_ABOVE_ZERO} above",
            below is not None and above is not None and below < 0 < above,
        ),
        ("every index between -1 and 1", all(-1 <= index <= 1 for index in indexes)),
        (
            f"{sample} statements {first} to {last}, the paper's {count}",
            abs(sample - count) <= PAPER_SAMPLE_SLACK,
        ),
        (f'{PAPER_BELOW_ZERO} has "{PAPER_WORKED_PAIR}"', PAPER_WORKED_PAIR in worked),
        ("labor before 2010 under half of 2010-2019", labor_quiet),
    ]
