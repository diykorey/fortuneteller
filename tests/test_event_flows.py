"""Plugging in: a new event flow and a new expectation source need only one line in a list each."""

import json
from collections.abc import Iterator, Sequence
from dataclasses import replace
from datetime import UTC, date, datetime, time, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

import duckdb
import pytest
from pydantic import SecretStr

from fortuneteller import db, expectations, flows, sources, study
import fortuneteller.__main__ as cli
from fortuneteller.__main__ import main
from fortuneteller.config import settings
from fortuneteller.expectations import Actual, Expectation, event_month, own_actuals
from fortuneteller.flows import EventBatch, SurpriseRule
from fortuneteller.models import EventInstance
from fortuneteller.sources import NEW_YORK, FirstRelease

STARTS = "starts"


class HousingFlow:
    # A made-up monthly release: housing starts, 14 months, rising 10k a month through each year.
    event_type = "Real-estate / housing data"
    country = "United States"
    zone = NEW_YORK
    type_code = 98
    cli_name = "housing"
    label = "Hou"
    per_month = 10.0
    surprise_rule = SurpriseRule(
        ((STARTS, "toy_consensus"), (STARTS, expectations.TREND_12M)),
        {instrument: 1 for instrument in study.MVP_PRICE_SERIES},
        10.0,
        "10k",
    )

    def events(self, api_key: str) -> EventBatch:
        events = []
        for i in range(14):
            month = date(2024 + i // 12, i % 12 + 1, 1)
            released = date(month.year + month.month // 12, month.month % 12 + 1, 17)
            announced = datetime.combine(released, time(8, 30), tzinfo=self.zone)
            events.append(
                EventInstance(
                    event_id=flows.event_id(self, released),
                    event_type=self.event_type,
                    event_ts=announced.astimezone(UTC).replace(tzinfo=None),
                    country=self.country,
                    detail=f"{month:%Y-%m}",
                    scheduled=True,
                    consensus=None,
                    actual=1000.0 + 100 * i,
                    surprise=None,
                    surprise_sd=None,
                    surprise_source=None,
                    priced_in_prior=None,
                    vix_t0=None,
                    rate_regime=None,
                    quality="first_release",
                )
            )
        return EventBatch(events, [f"loaded {len(events)} {self.label} releases"])

    def actuals(self, events: Sequence[EventInstance], api_key: str) -> list[Actual]:
        return [
            Actual(
                e.event_id,
                STARTS,
                event_month(e),
                self.per_month * event_month(e).month,
                "thousands",
            )
            for e in events
        ]


class ToyConsensus:
    # A made-up forecaster: below the number by the month's number in thousands, known the day before.
    name = "toy_consensus"
    label = "the toy consensus"

    def __init__(self, known_before: timedelta = timedelta(days=1)) -> None:
        self.known_before = known_before

    def expectations(
        self, events: Sequence[EventInstance], actuals: Sequence[Actual], api_key: str
    ) -> list[Expectation]:
        when = {event.event_id: event.event_ts for event in events}
        return [
            Expectation(
                a.event_id,
                a.measure,
                self.name,
                a.value - a.period.month,
                a.unit,
                when[a.event_id] - self.known_before,
            )
            for a in own_actuals(events, actuals)
        ]


@pytest.fixture
def plugged(monkeypatch: pytest.MonkeyPatch) -> Iterator[ToyConsensus]:
    # Registering is one line in each list; the real flows are taken out so nothing is fetched.
    monkeypatch.setattr(settings, "fred_api_key", SecretStr("key"))
    saved_flows, saved_sources = list(flows.EVENT_FLOWS), list(expectations.EXPECTATION_SOURCES)
    source = ToyConsensus()
    flows.EVENT_FLOWS[:] = [HousingFlow()]
    expectations.EXPECTATION_SOURCES[:] = [expectations.Trend12m(), source]
    yield source
    flows.EVENT_FLOWS[:] = saved_flows
    expectations.EXPECTATION_SOURCES[:] = saved_sources


def test_a_new_flow_and_source_run_through_every_command(
    tmp_db: Path, plugged: ToyConsensus, capsys: pytest.CaptureFixture[str]
) -> None:
    # given the housing flow and the toy consensus registered, and every move equal to the surprise
    assert main(["load-releases"]) == 0
    assert main(["load-surprises"]) == 0
    loaded = capsys.readouterr().out.splitlines()
    con = db.get_connection()
    rows = con.execute("SELECT event_id, surprise FROM surprises WHERE baseline = 'toy_consensus'")
    con.executemany(
        "INSERT INTO observations (event_id, instrument, ret_unit, ret_1d) VALUES (?, ?, 'pct', ?)",
        [
            (event, instrument, s / 1000)
            for event, s in rows.fetchall()
            for instrument in study.MVP_PRICE_SERIES
        ],
    )

    # when the surprise is measured for it
    code = main(["surprise", "--event", "housing"])

    # then every command took it in: releases, both sources' surprises, and its own report
    out = capsys.readouterr().out.splitlines()
    assert loaded[0] == "loaded 14 Hou releases"
    assert loaded[1].startswith("starts    toy_consensus  14 surprises")
    assert loaded[2].startswith("starts    trend_12m    2 surprises")
    assert code == 0
    assert out[0] == "starts against the toy consensus"
    assert "per 10k" in out[1]


def test_a_new_source_is_checked_like_the_others(
    tmp_db: Path, plugged: ToyConsensus, capsys: pytest.CaptureFixture[str]
) -> None:
    # given the toy consensus claiming to know each number an hour after it came out
    plugged.known_before = timedelta(hours=-1)
    assert main(["load-releases"]) == 0

    # when the surprises are loaded
    code = main(["load-surprises"])

    # then the shared check refuses it, and nothing is stored
    assert code == 1
    assert "not before the event" in capsys.readouterr().err
    assert db.count_rows("surprises", con=db.get_connection()) == 0


class ForeignCpiFlow:
    # US CPI's event type released in another country: only its identity differs.
    event_type = flows.CPI_EVENT_TYPE
    label = "CPI"
    surprise_rule = flows.CPI_FLOW.surprise_rule

    def __init__(self, country: str, zone: str, type_code: int, cli_name: str) -> None:
        self.country, self.zone = country, ZoneInfo(zone)
        self.type_code, self.cli_name = type_code, cli_name

    def events(self, api_key: str) -> EventBatch:
        return EventBatch([], [])

    def actuals(self, events: Sequence[EventInstance], api_key: str) -> list[Actual]:
        return []


UK_CPI = ForeignCpiFlow("United Kingdom", "Europe/London", 96, "uk-cpi")
JAPAN_CPI = ForeignCpiFlow("Japan", "Asia/Tokyo", 97, "jp-cpi")


@pytest.fixture
def abroad() -> Iterator[None]:
    saved = list(flows.EVENT_FLOWS)
    flows.EVENT_FLOWS[:] = [*saved, UK_CPI, JAPAN_CPI]
    yield
    flows.EVENT_FLOWS[:] = saved


def test_one_event_type_in_two_countries_is_stored_and_read_apart(
    tmp_db: Path, abroad: None
) -> None:
    # given US and UK CPI for August 2022, both released on 2022-09-13
    con = db.get_connection()
    release = FirstRelease(date(2022, 8, 1), date(2022, 9, 13), 100.0)
    flows.store_releases(flows.CPI_FLOW, [release], con=con)
    flows.store_releases(UK_CPI, [release], con=con)

    # when each flow's events are read back
    us, uk = flows.stored_events(flows.CPI_FLOW, con=con), flows.stored_events(UK_CPI, con=con)

    # then each holds only its own, under its own id and at its own country's 08:30
    assert [e.country for e in us] == ["United States"]
    assert [e.country for e in uk] == ["United Kingdom"]
    assert us[0].event_id != uk[0].event_id
    assert us[0].event_ts == datetime(2022, 9, 13, 12, 30)
    assert uk[0].event_ts == datetime(2022, 9, 13, 7, 30)
    assert [flows.flow_of(e) for e in us + uk] == [flows.CPI_FLOW, UK_CPI]


def test_the_release_date_is_the_day_in_the_events_own_country(abroad: None) -> None:
    # given Japan's CPI at 08:30 in Tokyo on 2022-09-20: still the 19th in New York
    event = flows.to_event_instance(
        FirstRelease(date(2022, 8, 1), date(2022, 9, 20), 100.0), JAPAN_CPI
    )

    # when its release date is read
    released = flows.release_date(event)

    # then it is Tokyo's date
    assert event.event_ts == datetime(2022, 9, 19, 23, 30)
    assert released == date(2022, 9, 20)


@pytest.mark.parametrize(
    "duplicate",
    [
        ForeignCpiFlow("United States", "America/New_York", 96, "uk-cpi"),
        ForeignCpiFlow("United Kingdom", "Europe/London", flows.CpiFlow.type_code, "uk-cpi"),
        ForeignCpiFlow("United Kingdom", "Europe/London", 96, flows.CpiFlow.cli_name),
    ],
)
def test_two_flows_with_one_identity_are_refused(duplicate: ForeignCpiFlow) -> None:
    # given a flow sharing US CPI's event type and country, its type code or its command-line name
    registered = [*flows.EVENT_FLOWS, duplicate]

    # when / then the check refuses them, though it takes a flow that differs in all three
    with pytest.raises(ValueError, match="two event flows share"):
        flows.check_flows(registered)
    flows.check_flows([*flows.EVENT_FLOWS, UK_CPI])


class UkHousingFlow(HousingFlow):
    # The same release from the UK: same event type and measure, ten times the numbers.
    country = "United Kingdom"
    zone = ZoneInfo("Europe/London")
    type_code = 99
    cli_name = "uk-housing"
    label = "UKH"
    per_month = 100.0


def _moves(con: duckdb.DuckDBPyConnection, country: str, sign: int) -> None:
    # Every instrument moves with the toy surprise of the country's events, times ``sign``.
    rows = con.execute(
        "SELECT s.event_id, s.surprise FROM surprises s JOIN event_instances e USING (event_id) "
        "WHERE s.baseline = 'toy_consensus' AND e.country = ?",
        [country],
    )
    con.executemany(
        "INSERT INTO observations (event_id, instrument, ret_unit, ret_1d) VALUES (?, ?, 'pct', ?)",
        [
            (event, instrument, sign * s / 1000)
            for event, s in rows.fetchall()
            for instrument in study.MVP_PRICE_SERIES
        ],
    )


def _us_surprises(con: duckdb.DuckDBPyConnection) -> list[tuple[object, ...]]:
    return con.execute(
        "SELECT s.* FROM surprises s JOIN event_instances e USING (event_id) "
        "WHERE e.country = 'United States' ORDER BY ALL"
    ).fetchall()


def test_a_second_country_leaves_the_firsts_trend_and_report_untouched(
    tmp_db: Path, plugged: ToyConsensus, capsys: pytest.CaptureFixture[str]
) -> None:
    # given US housing loaded, measured and reported on its own
    con = db.get_connection()
    assert main(["load-releases"]) == 0
    assert main(["load-surprises"]) == 0
    _moves(con, "United States", 1)
    capsys.readouterr()
    assert main(["surprise", "--event", "housing"]) == 0
    alone, us_rows = capsys.readouterr().out, _us_surprises(con)

    # when UK housing, same type and measure, ten times the numbers and moving the other way, joins
    flows.EVENT_FLOWS.append(UkHousingFlow())
    assert main(["load-releases"]) == 0
    assert main(["load-surprises"]) == 0
    _moves(con, "United Kingdom", -1)
    capsys.readouterr()
    assert main(["surprise", "--event", "housing"]) == 0
    beside = capsys.readouterr().out
    assert main(["surprise", "--event", "uk-housing"]) == 0
    uk = capsys.readouterr().out

    # then the US trend, surprises and report are as before, and the UK has its own
    assert _us_surprises(con) == us_rows
    assert beside == alone
    assert uk != alone
    uk_trend = con.execute(
        "SELECT s.expected_mom FROM surprises s JOIN event_instances e USING (event_id) "
        "WHERE e.country = 'United Kingdom' AND s.baseline = 'trend_12m' ORDER BY s.event_id"
    ).fetchall()
    assert uk_trend == [(650.0,), (650.0,)]


def test_a_markets_close_is_read_in_its_own_zone() -> None:
    # given a Fed decision at 14:00 New York, and a London market closing at 16:30 London
    london = study.PriceSeries("^FTSE", "pct", time(16, 30), ZoneInfo("Europe/London"))
    in_new_york = london._replace(zone=NEW_YORK)
    decision = flows.fomc_event_instance(sources.FomcDecision(date(2022, 9, 21), True))

    # when its first reaction day is found
    day = study.first_reaction_day(decision, london)

    # then it is the next day: 19:00 in London is after the close, 14:00 in New York is not
    assert day == date(2022, 9, 22)
    assert study.first_reaction_day(decision, in_new_york) == date(2022, 9, 21)


@pytest.mark.parametrize(
    "released",
    # Europe and the US on the same time, then the weeks in March and October when New York has
    # changed its clocks and Frankfurt not yet, or the other way round.
    [date(2026, 6, 10), date(2026, 3, 11), date(2026, 10, 28)],
)
@pytest.mark.parametrize("instrument", ["DAX", "SX5E"])
def test_an_08_30_release_in_new_york_reacts_in_frankfurt_the_same_day(
    released: date, instrument: str
) -> None:
    # given a CPI release at 08:30 New York
    event = flows.to_event_instance(FirstRelease(date(2026, 1, 1), released, 100.0), flows.CPI_FLOW)

    # when its first reaction day on a European market is found
    day = study.first_reaction_day(event, study.MVP_PRICE_SERIES[instrument])

    # then it is the release's own day: 13:30 or 14:30 in Frankfurt, before its 17:30 close
    assert day == released


@pytest.mark.parametrize("released", [date(2026, 6, 10), date(2026, 3, 11), date(2026, 10, 28)])
@pytest.mark.parametrize(
    "instrument",
    [
        "UKX",
        "SXXP",
        "BTC",
        "BRN",
        "UST5Y / ZF",
        "CORN",
        "WEAT",
        "SOYB",
        "UGA",
        "UNG",
        "XLU",
        "ITB",
        "KC",
        "T5YIE",
    ],
)
def test_an_08_30_release_in_new_york_reacts_the_same_day_in_london_zurich_and_utc(
    released: date, instrument: str
) -> None:
    # given a CPI release at 08:30 New York
    event = flows.to_event_instance(FirstRelease(date(2026, 1, 1), released, 100.0), flows.CPI_FLOW)

    # when its first reaction day is found on a market closing in London, Zurich, UTC or New York
    day = study.first_reaction_day(event, study.MVP_PRICE_SERIES[instrument])

    # then it is the release's own day: every one of these closes comes after 08:30 New York
    assert day == released


@pytest.mark.parametrize("released", [date(2026, 6, 10), date(2026, 3, 11), date(2026, 10, 28)])
def test_an_08_30_release_reacts_in_the_euro_s_next_london_day(released: date) -> None:
    # given a CPI release at 08:30 New York, and Yahoo's euro bar closing at 00:00 London of its day
    event = flows.to_event_instance(FirstRelease(date(2026, 1, 1), released, 100.0), flows.CPI_FLOW)

    # when its first reaction day is found
    day = study.first_reaction_day(event, study.MVP_PRICE_SERIES["EURUSD"])

    # then it is the next London day's bar, the first whose price follows the release
    assert day == released + timedelta(days=1)


def test_a_14_00_fed_decision_reacts_next_day_in_london_and_coffee_same_day_in_brent_and_breakeven() -> (
    None
):
    # given a Fed decision at 14:00 New York
    decision = flows.fomc_event_instance(sources.FomcDecision(date(2022, 9, 21), True))

    # when its first reaction day is found on the FTSE 100, bitcoin, Brent, coffee and the breakeven
    days = {
        instrument: study.first_reaction_day(decision, study.MVP_PRICE_SERIES[instrument])
        for instrument in ("UKX", "BTC", "BRN", "KC", "T5YIE")
    }

    # then London (19:00 there) and coffee's 13:30 settlement have passed; bitcoin's UTC day,
    # Brent's 14:30 settlement and the breakeven's 15:30 curve have not
    assert days == {
        "UKX": date(2022, 9, 22),
        "BTC": date(2022, 9, 21),
        "BRN": date(2022, 9, 21),
        "KC": date(2022, 9, 22),
        "T5YIE": date(2022, 9, 21),
    }


def test_the_more_outcomes_take_their_signs_by_analogy() -> None:
    # given a rule's signs for the seven markets measured first
    seven = {
        "SPY / ES": -1,
        "UST10Y / ZN": 1,
        "DXY": 1,
        "GC / XAU": 0,
        "VIX": 1,
        "DAX": -1,
        "SX5E": -1,
    }

    # when the more outcomes are added
    signs = flows.with_more_outcomes(seven)

    # then the euro mirrors the dollar index, the 5-year yield follows the 10-year's, the Nasdaq the
    # S&P 500's, the FTSE 100 and the STOXX 600 the DAX's, utilities the 10-year's reversed, the
    # others have none, in the markets' order
    assert {k: v for k, v in signs.items() if k not in seven} == {
        "BRN": 0,
        "EURUSD": -1,
        "COMP": -1,
        "UST5Y / ZF": 1,
        "UKX": -1,
        "SXXP": -1,
        "BTC": 0,
        "ITA": 0,
        "XLE": 0,
        "CORN": 0,
        "WEAT": 0,
        "SOYB": 0,
        "UGA": 0,
        "UNG": 0,
        "XLU": -1,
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
        "UST2Y / ZT": 1,
    }
    assert list(signs) == list(study.MVP_PRICE_SERIES)


def test_utilities_and_homebuilders_take_their_signs_on_each_rule() -> None:
    # given every rule's signs
    fed = flows.FED_SENTIMENT_RULE.expected_sign
    rules = {
        "cpi": flows.EXPECTED_SIGN,
        "jobs": flows.NFP_EXPECTED_SIGN,
        "claims": flows.CLAIMS_EXPECTED_SIGN,
        "fed": fed,
        "euro": flows.EURO_EXPECTED_SIGN,
        "german": flows.GERMAN_SURVEY_EXPECTED_SIGN,
    }

    # when utilities', homebuilders' and the breakeven's are read
    signs = {name: (r["XLU"], r["ITB"], r["T5YIE"]) for name, r in rules.items()}

    # then utilities reverse the yield, and homebuilders and the breakeven are signed on inflation
    # news only
    assert signs == {
        "cpi": (-1, -1, 1),
        "jobs": (-1, 0, 0),
        "claims": (1, 0, 0),
        "fed": (-1, 0, 0),
        "euro": (0, 0, 0),
        "german": (0, 0, 0),
    }
    assert flows.PCE_SURPRISE_RULE.expected_sign is flows.EXPECTED_SIGN
    assert flows.RETAIL_SURPRISE_RULE.expected_sign is flows.NFP_EXPECTED_SIGN
    assert flows.GDP_SURPRISE_RULE.expected_sign is flows.NFP_EXPECTED_SIGN
    assert flows.ISM_SURPRISE_RULE.expected_sign is flows.NFP_EXPECTED_SIGN


def test_a_day_only_value_is_known_at_the_end_of_its_own_zones_day() -> None:
    # given a value dated 2022-09-12 in Tokyo
    # when its end of day is found
    known = expectations.end_of_day(date(2022, 9, 12), ZoneInfo("Asia/Tokyo"))

    # then it is Tokyo's midnight, in naive UTC
    assert known == datetime(2022, 9, 12, 14, 59, 59)


def _euro_quarter(*rows: tuple[str, str, float | None]) -> bytes:
    # A TradingView euro-area calendar reply holding ``rows`` of (title, UTC time, actual).
    return json.dumps(
        {
            "status": "ok",
            "result": [
                {"title": t, "country": "EU", "date": when, "actual": a, "forecast": a}
                for t, when, a in rows
            ],
        }
    ).encode()


def test_ecb_decisions_are_read_quarter_by_quarter_at_their_time(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    # given two quarters of the euro-area calendar: one with a decision, other news and a meeting
    # not yet held, and one with no decision at all
    replies = {
        date(2025, 1, 1): _euro_quarter(
            (sources.ECB_DECISION, "2025-01-30T13:15:00.000Z", 2.9),
            ("Deposit Facility Rate", "2025-01-30T13:15:00.000Z", 2.75),
            ("CPI", "2025-02-03T10:00:00.000Z", 2.5),
        ),
        date(2025, 4, 1): _euro_quarter((sources.ECB_DECISION, "2025-06-05T12:15:00.000Z", None)),
    }
    asked: list[str] = []

    def fetch(
        start: date, cache_dir: Path, today: date | None = None, country: str = "US"
    ) -> bytes:
        asked.append(country)
        return replies.get(start, b'{"status": "no_data"}')

    monkeypatch.setattr(sources, "fetch_tradingview_quarter", fetch)
    monkeypatch.setattr(flows, "ECB_FROM", date(2025, 1, 1))

    # when the decisions up to a day in the second quarter are loaded and mapped to events
    decisions = flows.load_ecb_decisions(tmp_path, today=date(2025, 6, 4))
    events = [flows.ecb_event_instance(d) for d in decisions]

    # then only the one held decision is an event, at 14:15 Frankfurt, from the euro-area calendar
    assert asked == ["EU", "EU"]
    assert [(e.event_id, e.country) for e in events] == [(720250130, "Euro area")]
    assert events[0].event_ts == datetime(2025, 1, 30, 13, 15)
    assert events[0].event_ts.replace(tzinfo=UTC).astimezone(sources.FRANKFURT).time() == time(
        14, 15
    )


def _us_quarter(*rows: tuple[str, str]) -> bytes:
    # A TradingView US calendar reply holding ``rows`` of (title, UTC time), with no values.
    return json.dumps(
        {
            "status": "ok",
            "result": [
                {"title": t, "country": "US", "date": when, "actual": None} for t, when in rows
            ],
        }
    ).encode()


def test_the_fed_chair_s_statements_are_the_ones_given_in_office_one_a_day(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    # given a quarter of the US calendar across the 2014 handover: the chair's speeches and
    # testimonies, his successor's speech before her term, two on one day, a press conference,
    # another speaker, and a speech still ahead
    reply = _us_quarter(
        ("Fed Yellen Speech", "2014-01-15T15:00:00.000Z"),
        ("Fed Bernanke testifies", "2014-01-16T15:00:00.000Z"),
        ("Fed Yellen Testimony", "2014-02-11T20:00:00.000Z"),
        ("Fed Chair Yellen Speaks", "2014-02-11T15:00:00.000Z"),
        ("Fed Press Conference", "2014-03-19T18:30:00.000Z"),
        ("Fed Williams Speech", "2014-03-20T16:00:00.000Z"),
        ("FOMC Member Yellen Speech", "2014-03-21T16:00:00.000Z"),
        ("Fed Chair Yellen Speaks", "2014-03-31T16:00:00.000Z"),
    )
    monkeypatch.setattr(
        sources, "fetch_tradingview_quarter", lambda start, *_args, **_kwargs: reply
    )
    monkeypatch.setattr(flows, "STATEMENTS_FROM", date(2014, 1, 1))

    # when the statements given by noon UTC on 2014-03-31 are loaded
    batch = flows.FED_CHAIR_FLOW.load(tmp_path, datetime(2014, 3, 31, 12, 0, tzinfo=UTC))

    # then Bernanke's testimony and Yellen's earliest statement as chair are the events, at their
    # times, and the report counts what was left out
    assert [(e.event_id, e.detail) for e in batch.events] == [
        (1120140116, "Fed Bernanke testifies"),
        (1120140211, "Fed Chair Yellen Speaks"),
    ]
    assert batch.events[1].event_ts == datetime(2014, 2, 11, 15, 0)
    assert batch.report == [
        "loaded 2 Fed chair statements, 2014-01-16 … 2014-02-11",
        "  left out 1 titled with a holder out of office that day",
        "  1 days with two, the earliest kept",
    ]


def test_an_ecb_president_s_late_speech_is_on_its_frankfurt_day(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    # given a Lagarde speech at 23:30 UTC, already the next day in Frankfurt
    reply = _euro_quarter(("ECB President Lagarde Speech", "2025-03-03T23:30:00.000Z", None))
    monkeypatch.setattr(
        sources, "fetch_tradingview_quarter", lambda start, *_args, **_kwargs: reply
    )
    monkeypatch.setattr(flows, "STATEMENTS_FROM", date(2025, 1, 1))

    # when the president's statements are loaded
    batch = flows.ECB_PRESIDENT_FLOW.load(tmp_path, datetime(2025, 3, 31, tzinfo=UTC))

    # then the event is a euro-area statement of 2025-03-04
    assert [(e.event_id, e.event_type, e.country) for e in batch.events] == [
        (1220250304, "Central-bank statement", "Euro area")
    ]


# The real method; the shared fixture makes every other test's day statement-free.
STATEMENT_AHEAD = flows.StatementFlow.ahead
PREVIEW_DAY = date(2026, 11, 12)
AT_0830 = datetime.combine(PREVIEW_DAY, time(8, 30), tzinfo=NEW_YORK)


def _statements_on_the_preview_day(
    monkeypatch: pytest.MonkeyPatch, us: Sequence[tuple[str, str]]
) -> None:
    monkeypatch.setattr(flows.StatementFlow, "ahead", STATEMENT_AHEAD)
    replies = {"US": _us_quarter(*us), "EU": b'{"status": "no_data"}'}
    monkeypatch.setattr(
        sources,
        "fetch_tradingview_quarter",
        lambda start, cache_dir, today, country: replies[country],
    )


@pytest.mark.parametrize(
    ("rows", "ahead"),
    [
        ([("Fed Chair Warsh Speech", "2026-11-12T15:00:00.000Z")], "Fed Chair Warsh Speech"),
        (
            [
                ("Fed Chair Warsh Speech", "2026-11-12T08:00:00.000Z"),
                ("Fed Chair Warsh Testimony", "2026-11-12T15:00:00.000Z"),
            ],
            None,
        ),
        ([("Fed Powell Speech", "2026-11-12T15:00:00.000Z")], None),
        ([("Fed Chair Warsh Speech", "2026-11-13T15:00:00.000Z")], None),
    ],
    ids=["at-10:00", "earliest-at-03:00", "out-of-office", "tomorrow"],
)
def test_a_statement_is_ahead_only_if_the_day_s_earliest_is_still_to_come(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    rows: list[tuple[str, str]],
    ahead: str | None,
) -> None:
    # given the US calendar on the preview day
    _statements_on_the_preview_day(monkeypatch, rows)

    # when the chair's statement ahead is asked at 08:30 New York
    found = flows.FED_CHAIR_FLOW.ahead(tmp_path, AT_0830)

    # then only a statement given in office today, the day's earliest and still to come, is ahead
    assert (found[1] if found else None) == ahead


def test_live_previews_a_statement_ahead_with_its_flow_s_movers(
    tmp_db: Path,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    # given no release today, a chair's speech at 10:00 New York, and the scoreboard's data in which
    # the chair's lone days moved the 10-year yield and no other market
    monkeypatch.setattr(expectations, "next_consensus", lambda measure, today, cache_dir: None)
    _statements_on_the_preview_day(
        monkeypatch, [("Fed Chair Warsh Speech", "2026-11-12T15:00:00.000Z")]
    )
    monkeypatch.setattr(cli, "_now", lambda: AT_0830)
    cell = {"days": 176, "ratio": 1.0, "verdict": "doesn't"}
    data = {
        "events": [
            {
                "name": "fedchair",
                "raw_move": {
                    "SPY / ES": cell,
                    "UST10Y / ZN": {"days": 177, "ratio": 1.234, "verdict": "moves"},
                },
            },
            {"name": "ecbchief", "raw_move": {"SPY / ES": cell}},
        ]
    }
    monkeypatch.setattr(settings, "scoreboard_dir", tmp_path)
    (tmp_path / "data.json").write_text(json.dumps(data))

    # when the release-day job's command runs at 08:30
    code = main(["live"])

    # then it says there is no release and previews the speech with its record, no direction
    assert code == 0
    assert capsys.readouterr().out.splitlines() == [
        "live: no release today (2026-11-12)",
        "preview: Fed Chair Warsh Speech at 10:00 New York; on the Fed chair's 177 days alone "
        "before, moved more than on ordinary days: UST10Y / ZN 1.23",
    ]


class _GivenFlow:
    """CPI's flow, giving the releases it is handed."""

    def __init__(self, releases: list[FirstRelease]) -> None:
        self.releases = releases

    def __getattr__(self, name: str) -> object:
        return getattr(flows.CPI_FLOW, name)

    def events(self, api_key: str) -> EventBatch:
        return EventBatch([flows.to_event_instance(r, flows.CPI_FLOW) for r in self.releases], [])


def test_a_release_whose_date_moved_leaves_one_event_and_its_rows_follow_it(
    tmp_db: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # given CPI's August release stored on the 13th, with an observation and a surprise, and the
    # source now dating it the 14th; NFP stored beside it
    con = db.get_connection()
    db.init_db(con=con)
    month = date(2022, 8, 1)
    flows.store_releases(flows.CPI_FLOW, [FirstRelease(month, date(2022, 9, 13), 1.0)], con=con)
    flows.store_releases(flows.NFP_FLOW, [FirstRelease(month, date(2022, 9, 2), 1.0)], con=con)
    old = flows.event_id(flows.CPI_FLOW, date(2022, 9, 13))
    con.execute("INSERT INTO observations (event_id, instrument) VALUES (?, 'SPY / ES')", [old])
    con.execute("INSERT INTO surprises (event_id, measure, baseline) VALUES (?, 'm', 'b')", [old])
    moved = _GivenFlow([FirstRelease(month, date(2022, 9, 14), 1.0)])
    monkeypatch.setattr(flows, "EVENT_FLOWS", [moved])

    # when the releases are loaded
    flows.load_releases("key", con=con)

    # then CPI has the one event, on the 14th, the old one's rows are gone, and NFP's is kept
    ids = [r[0] for r in con.execute("SELECT event_id FROM event_instances ORDER BY 1").fetchall()]
    new = flows.event_id(flows.CPI_FLOW, date(2022, 9, 14))
    assert ids == sorted([new, flows.event_id(flows.NFP_FLOW, date(2022, 9, 2))])
    assert con.execute("SELECT count(*) FROM observations").fetchone() == (0,)
    assert con.execute("SELECT count(*) FROM surprises").fetchone() == (0,)


def test_an_event_the_source_stops_listing_is_kept(
    tmp_db: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # given CPI's August and September releases stored, and the source now giving August alone
    con = db.get_connection()
    db.init_db(con=con)
    august = FirstRelease(date(2022, 8, 1), date(2022, 9, 13), 1.0)
    september = FirstRelease(date(2022, 9, 1), date(2022, 10, 13), 1.0)
    flows.store_releases(flows.CPI_FLOW, [august, september], con=con)
    monkeypatch.setattr(flows, "EVENT_FLOWS", [_GivenFlow([august])])

    # when the releases are loaded
    flows.load_releases("key", con=con)

    # then September's stays: nothing new was given near it
    assert db.count_rows("event_instances", con=con) == 2


def test_a_flow_that_gives_no_events_keeps_its_stored_ones(
    tmp_db: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # given CPI's release stored, and the flow now giving nothing
    con = db.get_connection()
    db.init_db(con=con)
    flows.store_releases(
        flows.CPI_FLOW, [FirstRelease(date(2022, 8, 1), date(2022, 9, 13), 1.0)], con=con
    )
    monkeypatch.setattr(flows, "EVENT_FLOWS", [_GivenFlow([])])

    # when the releases are loaded
    flows.load_releases("key", con=con)

    # then the stored event stays
    assert db.count_rows("event_instances", con=con) == 1


def test_load_releases_reports_a_calendar_failure(
    tmp_db: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    # given every flow but the ECB's answering, and TradingView listing no ECB decision
    monkeypatch.setattr(settings, "fred_api_key", SecretStr("test-key"))
    monkeypatch.setattr(flows, "EVENT_FLOWS", [flows.ECB_FLOW])
    monkeypatch.setattr(flows, "load_ecb_decisions", lambda _cache_dir: [])

    # when the command runs
    code = main(["load-releases"])

    # then it fails with one line and stores nothing
    assert code == 1
    assert capsys.readouterr().err == "load-releases: TradingView listed no ECB decisions\n"
    assert db.count_rows("event_instances", con=db.get_connection()) == 0


def _flash_row(
    title: str, when: str, actual: float | None, forecast: float | None, country: str = "EU"
) -> dict[str, object]:
    return {
        "title": title,
        "country": country,
        "date": when,
        "referenceDate": "2025-01-31T00:00:00Z",
        "actual": actual,
        "forecast": forecast,
    }


def _tradingview_quarter(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, calendar: str, rows: list[dict[str, object]]
) -> None:
    """TradingView answering ``rows`` for ``calendar``'s 2025 first quarter, and listing every
    TradingView-only measure from then on."""
    reply = json.dumps({"status": "ok", "result": rows}).encode()

    def fetch(
        start: date, cache_dir: Path, today: date | None = None, country: str = "US"
    ) -> bytes:
        return (
            reply if (start, country) == (date(2025, 1, 1), calendar) else b'{"status": "no_data"}'
        )

    monkeypatch.setattr(sources, "fetch_tradingview_quarter", fetch)
    for measure, row in sources.TRADINGVIEW_ROWS.items():
        monkeypatch.setitem(sources.TRADINGVIEW_ROWS, measure, replace(row, since=date(2025, 1, 1)))
    monkeypatch.setattr(settings, "cache_dir", tmp_path)


def _stored_with_surprises(
    flow: flows.TradingViewFlow,
) -> tuple[list[EventInstance], list[Actual], list[expectations.Surprise]]:
    events = flow.events("unused").events
    flows.store_events(events)
    stored = flows.stored_events(flow)
    actuals = flow.actuals(stored, "unused")
    expected = expectations.TradingViewForecast().expectations(stored, actuals, "unused")
    return (
        stored,
        actuals,
        expectations.build_surprises(stored, actuals, expected, [flow.event_type]),
    )


def test_a_flash_estimate_is_stored_at_its_time_with_both_surprises(
    tmp_db: Path, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    # given a quarter of the euro-area calendar with one flash, its month-on-month row, Germany's
    # row of the same name and a flash not yet out
    core, headline = (
        sources.TRADINGVIEW_ROWS[sources.EURO_CORE].title,
        sources.TRADINGVIEW_ROWS[sources.EURO_HEADLINE].title,
    )
    rows = [
        _flash_row(core, "2025-02-03T10:00:00.000Z", 2.7, 2.6),
        _flash_row(headline, "2025-02-03T10:00:00.000Z", 2.5, 2.4),
        _flash_row("Inflation Rate MoM Flash", "2025-02-03T10:00:00.000Z", -0.3, None),
        _flash_row(headline, "2025-02-03T13:00:00.000Z", 2.3, 2.6, country="DE"),
        _flash_row(core, "2025-03-03T10:00:00.000Z", None, 2.6),
    ]
    _tradingview_quarter(monkeypatch, tmp_path, "EU", rows)

    # when the flow's events are stored and its actuals paired with TradingView's forecast
    stored, actuals, rows_out = _stored_with_surprises(flows.HICP_FLOW)

    # then the one flash is an event at 11:00 Frankfurt, with a core and a headline surprise
    assert [(e.event_id, e.country, e.detail) for e in stored] == [
        (820250203, "Euro area", "2025-01")
    ]
    at = stored[0].event_ts.replace(tzinfo=UTC).astimezone(sources.FRANKFURT)
    assert at.time() == time(11, 0)
    assert {(r.measure, r.baseline, round(r.surprise, 2)) for r in rows_out} == {
        (sources.EURO_CORE, expectations.TRADINGVIEW_FORECAST, 0.1),
        (sources.EURO_HEADLINE, expectations.TRADINGVIEW_FORECAST, 0.1),
    }
    assert expectations.Trend12m().expectations(stored, actuals, "unused") == []


def test_an_ism_release_is_stored_at_its_new_york_time_with_its_surprise(
    tmp_db: Path, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    # given a quarter of the US calendar with one ISM release, a row of the same name abroad, the
    # services survey and a release not yet out
    title = sources.TRADINGVIEW_ROWS[sources.ISM_PMI].title
    rows = [
        _flash_row(title, "2025-02-03T15:00:00.000Z", 50.9, 49.8, country="US"),
        _flash_row(title, "2025-02-03T09:00:00.000Z", 46.6, 46.1, country="EU"),
        _flash_row("ISM Services PMI", "2025-02-05T15:00:00.000Z", 52.8, 54.3, country="US"),
        _flash_row(title, "2025-03-03T15:00:00.000Z", None, 50.5, country="US"),
    ]
    _tradingview_quarter(monkeypatch, tmp_path, "US", rows)

    # when the flow's events are stored and its actual paired with TradingView's forecast
    stored, actuals, rows_out = _stored_with_surprises(flows.ISM_FLOW)

    # then the one release is an event at 10:00 New York, a point and a tenth stronger than expected
    assert [(e.event_id, e.country, e.detail) for e in stored] == [
        (920250203, "United States", "2025-01")
    ]
    assert stored[0].event_ts.replace(tzinfo=UTC).astimezone(NEW_YORK).time() == time(10, 0)
    assert [(a.value, a.unit) for a in actuals] == [(50.9, flows.POINTS)]
    assert [(r.measure, r.baseline, round(r.surprise, 2)) for r in rows_out] == [
        (sources.ISM_PMI, expectations.TRADINGVIEW_FORECAST, 1.1)
    ]
    assert expectations.Trend12m().expectations(stored, actuals, "unused") == []


@pytest.mark.parametrize(
    ("flow", "when", "at", "actual", "forecast", "event_id", "unit"),
    [
        (flows.ZEW_FLOW, "2025-02-18T10:00:00.000Z", time(11, 0), 26.0, 20.0, 1320250218, "points"),
        (flows.IFO_FLOW, "2025-02-24T09:00:00.000Z", time(10, 0), 85.2, 85.8, 1420250224, "points"),
        (
            flows.DE_CPI_FLOW,
            "2025-02-14T13:00:00.000Z",
            time(14, 0),
            2.3,
            2.2,
            1520250214,
            "percent",
        ),
    ],
    ids=["zew", "ifo", "decpi"],
)
def test_a_german_release_is_stored_at_its_frankfurt_time_with_its_surprise(
    tmp_db: Path,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    flow: flows.TradingViewFlow,
    when: str,
    at: time,
    actual: float,
    forecast: float,
    event_id: int,
    unit: str,
) -> None:
    # given a quarter of the German calendar with the flow's release, a row of its name on the
    # euro-area calendar and its next release not yet out
    title = sources.TRADINGVIEW_ROWS[flow.measures[0]].title
    rows = [
        _flash_row(title, when, actual, forecast, country="DE"),
        _flash_row(title, when, actual + 5, forecast, country="EU"),
        _flash_row(title, "2025-03-20T10:00:00.000Z", None, forecast, country="DE"),
    ]
    _tradingview_quarter(monkeypatch, tmp_path, "DE", rows)

    # when the flow's events are stored and its actual paired with TradingView's forecast
    stored, actuals, rows_out = _stored_with_surprises(flow)

    # then the one release is a German event at its Frankfurt time, a lesser one, with its surprise
    assert flow.lesser
    assert [(e.event_id, e.country, e.detail) for e in stored] == [(event_id, "Germany", "2025-01")]
    assert stored[0].event_ts.replace(tzinfo=UTC).astimezone(sources.FRANKFURT).time() == at
    assert [(a.value, a.unit) for a in actuals] == [(actual, unit)]
    assert [(r.measure, r.baseline, round(r.surprise, 2)) for r in rows_out] == [
        (flow.measures[0], expectations.TRADINGVIEW_FORECAST, round(actual - forecast, 2))
    ]


def test_a_canadian_cpi_release_s_surprise_is_its_actual_less_the_forecast_above_from_0_1(
    tmp_db: Path, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    # given a quarter of Canada's calendar: a print 0.1 over its forecast and one 0.1 under, both
    # a float's hair inside 0.1 unrounded, one on its forecast, one with no forecast, a row of the
    # same name on the US calendar and a release not yet out
    title = sources.TRADINGVIEW_ROWS[sources.CA_CPI].title
    rows = [
        _flash_row(title, "2025-01-21T13:30:00.000Z", 2.3, 2.2, country="CA"),
        _flash_row(title, "2025-02-18T13:30:00.000Z", 2.2, 2.3, country="CA"),
        _flash_row(title, "2025-03-11T12:30:00.000Z", 2.6, 2.6, country="CA"),
        _flash_row(title, "2025-03-18T12:30:00.000Z", 2.0, None, country="CA"),
        _flash_row(title, "2025-01-21T13:30:00.000Z", 9.9, 2.2, country="US"),
        _flash_row(title, "2025-03-25T12:30:00.000Z", None, 2.4, country="CA"),
    ]
    for row, month in zip(rows, ["2024-12", "2025-01", "2025-02", "2025-03"], strict=False):
        row["referenceDate"] = f"{month}-28T00:00:00Z"
    _tradingview_quarter(monkeypatch, tmp_path, "CA", rows)

    # when the flow's events are stored, its surprises built and stored, and the kinds read
    stored, _actuals, surprises = _stored_with_surprises(flows.CA_CPI_FLOW)
    db.insert_models("surprises", surprises)
    kinds = study.release_kinds(flows.CA_CPI_FLOW)

    # then four Canadian releases at 08:30 Toronto, a lesser flow; each surprise is the actual less
    # TradingView's forecast, and the kind is above from 0.1, below from -0.1, as expected between
    assert flows.CA_CPI_FLOW.lesser
    assert [(e.event_id, e.country) for e in stored] == [
        (3920250121, "Canada"),
        (3920250218, "Canada"),
        (3920250311, "Canada"),
        (3920250318, "Canada"),
    ]
    assert {e.event_ts.replace(tzinfo=UTC).astimezone(flows.TORONTO).time() for e in stored} == {
        time(8, 30)
    }
    assert [(r.event_id, r.baseline, round(r.surprise, 6)) for r in surprises] == [
        (3920250121, expectations.TRADINGVIEW_FORECAST, 0.1),
        (3920250218, expectations.TRADINGVIEW_FORECAST, -0.1),
        (3920250311, expectations.TRADINGVIEW_FORECAST, 0.0),
    ]
    assert kinds == {
        3920250121: study.ABOVE,
        3920250218: study.BELOW,
        3920250311: study.AS_EXPECTED,
    }


def test_a_swiss_cpi_release_s_surprise_is_its_actual_less_the_forecast_above_from_0_1(
    tmp_db: Path, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    # given a quarter of Switzerland's calendar: a print 0.1 over its forecast and one 0.1 under,
    # one on its forecast, one with no forecast, a row of the same name on the Canadian calendar
    # and a release not yet out
    title = sources.TRADINGVIEW_ROWS[sources.CH_CPI].title
    rows = [
        _flash_row(title, "2025-01-13T07:30:00.000Z", 0.6, 0.5, country="CH"),
        _flash_row(title, "2025-02-13T07:30:00.000Z", 0.4, 0.5, country="CH"),
        _flash_row(title, "2025-03-05T07:30:00.000Z", 0.3, 0.3, country="CH"),
        _flash_row(title, "2025-03-06T07:30:00.000Z", 0.3, None, country="CH"),
        _flash_row(title, "2025-01-13T07:30:00.000Z", 9.9, 0.5, country="CA"),
        _flash_row(title, "2025-04-03T06:30:00.000Z", None, 0.3, country="CH"),
    ]
    for row, month in zip(rows, ["2024-12", "2025-01", "2025-02", "2025-03"], strict=False):
        row["referenceDate"] = f"{month}-28T00:00:00Z"
    _tradingview_quarter(monkeypatch, tmp_path, "CH", rows)

    # when the flow's events are stored, its surprises built and stored, and the kinds read
    stored, _actuals, surprises = _stored_with_surprises(flows.CH_CPI_FLOW)
    db.insert_models("surprises", surprises)
    kinds = study.release_kinds(flows.CH_CPI_FLOW)

    # then four Swiss releases at 08:30 Zurich, a lesser flow; each surprise is the actual less
    # TradingView's forecast, and the kind is above from 0.1, below from -0.1, as expected between
    assert flows.CH_CPI_FLOW.lesser
    assert [(e.event_id, e.country) for e in stored] == [
        (4520250113, "Switzerland"),
        (4520250213, "Switzerland"),
        (4520250305, "Switzerland"),
        (4520250306, "Switzerland"),
    ]
    assert {e.event_ts.replace(tzinfo=UTC).astimezone(sources.ZURICH).time() for e in stored} == {
        time(8, 30)
    }
    assert [(r.event_id, r.baseline, round(r.surprise, 6)) for r in surprises] == [
        (4520250113, expectations.TRADINGVIEW_FORECAST, 0.1),
        (4520250213, expectations.TRADINGVIEW_FORECAST, -0.1),
        (4520250305, expectations.TRADINGVIEW_FORECAST, 0.0),
    ]
    assert kinds == {
        4520250113: study.ABOVE,
        4520250213: study.BELOW,
        4520250305: study.AS_EXPECTED,
    }


def test_a_winter_swiss_release_at_09_15_falls_on_zurich_s_close_and_the_next_day_s_tokyo() -> None:
    # given a Swiss CPI release at 09:15 Zurich, Tuesday 2026-11-03 (08:15 UTC), after Tokyo's close
    event = flows.CH_CPI_FLOW.event_instance(
        datetime(2026, 11, 3, 9, 15, tzinfo=sources.ZURICH), date(2026, 11, 3)
    )

    # when its first reaction day is found on each market
    markets = ("SMI", "NKY", "USDCHF")
    days = {m: study.first_reaction_day(event, study.MVP_PRICE_SERIES[m]) for m in markets}

    # then Zurich reacts that Tuesday, Tokyo and the franc on Wednesday
    assert days == {
        "SMI": date(2026, 11, 3),
        "NKY": date(2026, 11, 4),
        "USDCHF": date(2026, 11, 4),
    }


def test_a_chinese_cpi_release_s_kind_is_its_cpi_against_the_forecast_not_its_ppi(
    tmp_db: Path, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    # given a quarter of China's calendar: CPI 0.1 over its forecast, 0.1 under and on it, each at
    # 09:30 Beijing, and the PPI of the same minutes, which misses the other way
    cpi = sources.TRADINGVIEW_ROWS[sources.CN_CPI].title
    rows = [
        _flash_row(cpi, "2025-01-09T01:30:00.000Z", 0.1, 0.0, country="CN"),
        _flash_row(cpi, "2025-02-09T01:30:00.000Z", 0.4, 0.5, country="CN"),
        _flash_row(cpi, "2025-03-09T01:30:00.000Z", -0.7, -0.7, country="CN"),
        _flash_row("PPI YoY", "2025-01-09T01:30:00.000Z", -2.3, -2.1, country="CN"),
        _flash_row("PPI YoY", "2025-02-09T01:30:00.000Z", -2.3, -2.6, country="CN"),
    ]
    for row, month in zip(rows, ["2024-12", "2025-01", "2025-02"], strict=False):
        row["referenceDate"] = f"{month}-28T00:00:00Z"
    _tradingview_quarter(monkeypatch, tmp_path, "CN", rows)

    # when the flow's events are stored, its surprises built and stored, and the kinds read
    stored, _actuals, surprises = _stored_with_surprises(flows.CN_CPI_FLOW)
    db.insert_models("surprises", surprises)
    kinds = study.release_kinds(flows.CN_CPI_FLOW)

    # then three Chinese releases on Beijing's day at 09:30, a lesser flow, each kind its CPI's:
    # above, below and as expected, whatever the PPI did
    assert flows.CN_CPI_FLOW.lesser
    assert [(e.event_id, e.country) for e in stored] == [
        (4020250109, "China"),
        (4020250209, "China"),
        (4020250309, "China"),
    ]
    assert {e.event_ts.replace(tzinfo=UTC).astimezone(sources.SHANGHAI).time() for e in stored} == {
        time(9, 30)
    }
    assert list(kinds.values()) == [study.ABOVE, study.BELOW, study.AS_EXPECTED]


@pytest.mark.parametrize(
    ("measure", "flow", "companion", "prints", "code"),
    [
        # the NBS factory survey 0.2 points over, on, and 0.2 under its forecast; the services PMI
        # of the same minute the other way
        (
            sources.CN_PMI,
            flows.CN_PMI_FLOW,
            "NBS Non Manufacturing PMI",
            ((50.4, 50.2), (49.9, 49.9), (49.0, 49.2)),
            41,
        ),
        # output 0.3pp over, 0.2 over (as expected), and 0.3 under; retail sales the other way
        (
            sources.CN_IP,
            flows.CN_IP_FLOW,
            "Retail Sales YoY",
            ((5.9, 5.6), (5.8, 5.6), (5.3, 5.6)),
            42,
        ),
        # exports 2.3pp over, 2.2 over (as expected), and 2.3 under; imports the other way
        (
            sources.CN_EXPORTS,
            flows.CN_TRADE_FLOW,
            "Imports YoY",
            ((8.3, 6.0), (8.2, 6.0), (3.7, 6.0)),
            43,
        ),
    ],
)
def test_a_chinese_release_s_kind_is_its_named_report_s_not_its_companion_s(
    tmp_db: Path,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    measure: str,
    flow: flows.TradingViewFlow,
    companion: str,
    prints: tuple[tuple[float, float], ...],
    code: int,
) -> None:
    # given a quarter of China's calendar: the named report's three releases at 09:30 Beijing on
    # the 9th, and its companion's of the same minutes, which misses the other way
    title = sources.TRADINGVIEW_ROWS[measure].title
    stamps = ["2025-01-09T01:30:00.000Z", "2025-02-09T01:30:00.000Z", "2025-03-09T01:30:00.000Z"]
    rows = [
        _flash_row(title, stamp, actual, forecast, country="CN")
        for stamp, (actual, forecast) in zip(stamps, prints, strict=True)
    ]
    rows += [
        _flash_row(companion, stamps[0], 1.0, 2.0, country="CN"),
        _flash_row(companion, stamps[2], 3.0, 2.0, country="CN"),
    ]
    for row, month in zip(rows, ["2024-12", "2025-01", "2025-02"], strict=False):
        row["referenceDate"] = f"{month}-28T00:00:00Z"
    _tradingview_quarter(monkeypatch, tmp_path, "CN", rows)

    # when the flow's events are stored, its surprises built and stored, and the kinds read
    stored, _actuals, surprises = _stored_with_surprises(flow)
    db.insert_models("surprises", surprises)
    kinds = study.release_kinds(flow)

    # then three lesser Chinese releases of the flow's event type, each kind the named report's:
    # above, as expected, below
    assert flow.lesser
    assert {e.event_type for e in stored} == {flow.event_type}
    assert [(e.event_id, e.country) for e in stored] == [
        (code * 10**8 + 20250109, "China"),
        (code * 10**8 + 20250209, "China"),
        (code * 10**8 + 20250309, "China"),
    ]
    assert list(kinds.values()) == [study.ABOVE, study.AS_EXPECTED, study.BELOW]


def _claims_first_prints(
    monkeypatch: pytest.MonkeyPatch, prints: list[tuple[str, str, str]]
) -> None:
    """FRED answering ``prints`` (week, release day, people) for the claims' first prints."""
    observations = [
        {"date": week, "realtime_start": day, "realtime_end": day, "value": value}
        for week, day, value in prints
    ]
    reply = json.dumps({"count": len(observations), "observations": observations}).encode()

    def fetch(api_key: str, series_id: str = sources.CPI_SERIES_ID) -> bytes:
        assert series_id == sources.CLAIMS_SERIES_ID
        return reply

    monkeypatch.setattr(sources, "fetch_first_releases", fetch)


def test_a_claims_actual_is_freds_first_print_of_its_week_not_tradingviews_revision(
    tmp_db: Path, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    # given TradingView showing two Thursdays' weeks as revised, 199k and 198k, and FRED the first
    # print of the first on its day, 197k, and of the second only for another week
    title = sources.TRADINGVIEW_ROWS[sources.INITIAL_CLAIMS].title
    rows = [
        _flash_row(title, "2025-02-06T13:30:00.000Z", 199.0, 200.0, country="US"),
        _flash_row(title, "2025-02-13T13:30:00.000Z", 198.0, 200.0, country="US"),
    ]
    for row, week in zip(rows, ("2025-02-01", "2025-02-08"), strict=True):
        row["referenceDate"] = f"{week}T00:00:00Z"
    _tradingview_quarter(monkeypatch, tmp_path, "US", rows)
    _claims_first_prints(
        monkeypatch,
        [("2025-02-01", "2025-02-06", "197000"), ("2025-02-01", "2025-02-13", "205000")],
    )

    # when the flow's events are stored and their actuals read
    _, actuals, _ = _stored_with_surprises(flows.CLAIMS_FLOW)

    # then the first week's actual is FRED's first print, the second TradingView's
    assert [(a.period, a.value) for a in actuals] == [
        (date(2025, 2, 1), 197.0),
        (date(2025, 2, 8), 198.0),
    ]


def test_a_claims_first_print_fred_dates_a_day_late_is_still_its_actual(
    tmp_db: Path, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    # given two Wednesdays' reports TradingView shows as revised, 182k: FRED dates the first print of
    # one the next day, as it did 2026-12-23's, and of the other two days later
    title = sources.TRADINGVIEW_ROWS[sources.INITIAL_CLAIMS].title
    rows = [
        _flash_row(title, "2025-02-05T13:30:00.000Z", 182.0, 190.0, country="US"),
        _flash_row(title, "2025-02-12T13:30:00.000Z", 182.0, 190.0, country="US"),
    ]
    for row, week in zip(rows, ("2025-02-01", "2025-02-08"), strict=True):
        row["referenceDate"] = f"{week}T00:00:00Z"
    _tradingview_quarter(monkeypatch, tmp_path, "US", rows)
    _claims_first_prints(
        monkeypatch,
        [("2025-02-01", "2025-02-06", "181000"), ("2025-02-08", "2025-02-14", "181000")],
    )

    # when the flow's events are stored and their actuals read
    _, actuals, _ = _stored_with_surprises(flows.CLAIMS_FLOW)

    # then the day-late first print is taken, the later one is not
    assert [a.value for a in actuals] == [181.0, 182.0]


def test_a_claims_report_is_stored_on_its_thursday_with_its_week_and_surprise(
    tmp_db: Path, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    # given a quarter of the US calendar with one Thursday publishing two weeks at once, continuing
    # claims beside them and the next week's report not yet out
    title = sources.TRADINGVIEW_ROWS[sources.INITIAL_CLAIMS].title
    rows = [
        _flash_row(title, "2025-02-06T13:30:00.000Z", 219.0, 213.0, country="US"),
        _flash_row(title, "2025-02-06T13:30:00.000Z", 224.0, 210.0, country="US"),
        _flash_row("Continuing Jobless Claims", "2025-02-06T13:30:00.000Z", 1886.0, 1870.0, "US"),
        _flash_row(title, "2025-02-13T13:30:00.000Z", None, 215.0, country="US"),
    ]
    weeks = ("2025-02-01", "2025-01-25", "2025-01-25", "2025-02-08")
    for row, week in zip(rows, weeks, strict=True):
        row["referenceDate"] = f"{week}T00:00:00Z"
    _tradingview_quarter(monkeypatch, tmp_path, "US", rows)
    _claims_first_prints(monkeypatch, [])

    # when the flow's events are stored and its actual paired with TradingView's forecast
    report = flows.CLAIMS_FLOW.events("unused").report
    stored, actuals, rows_out = _stored_with_surprises(flows.CLAIMS_FLOW)

    # then the Thursday is one event at 08:30 New York, the newer week its detail and its actual,
    # 6k above the forecast, and the week carried with it is reported
    assert report == [
        "loaded 1 jobless claims reports, 2025-02-06 … 2025-02-06",
        "  1 earlier weeks first published with a later one: 2025-02-06",
    ]
    assert [(e.event_id, e.country, e.detail) for e in stored] == [
        (1020250206, "United States", "2025-02-01")
    ]
    assert stored[0].event_ts.replace(tzinfo=UTC).astimezone(NEW_YORK).time() == time(8, 30)
    assert [(a.period, a.value, a.unit) for a in actuals] == [
        (date(2025, 2, 1), 219.0, flows.THOUSANDS)
    ]
    assert [(r.measure, r.baseline, round(r.surprise, 2)) for r in rows_out] == [
        (sources.INITIAL_CLAIMS, expectations.TRADINGVIEW_FORECAST, 6.0)
    ]


def test_an_ecb_decision_s_rate_is_the_deposit_rate_from_its_first_listing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # given decisions with only the refinancing rate, then with the deposit rate under both of the
    # calendar's spellings, and one held later with no deposit row
    replies = {
        date(2015, 10, 1): _euro_quarter(
            (sources.ECB_DECISION, "2015-10-22T11:45:00.000Z", 0.05),
            (sources.ECB_DECISION, "2015-12-03T12:45:00.000Z", 0.05),
            ("Deposit Facilty Rate", "2015-12-03T12:45:00.000Z", -0.3),
        ),
        date(2016, 1, 1): _euro_quarter(
            (sources.ECB_DECISION, "2016-03-10T12:45:00.000Z", 0.0),
            ("Deposit Facility Rate", "2016-03-10T12:45:00.000Z", -0.4),
            (sources.ECB_DECISION, "2016-03-31T11:45:00.000Z", 0.0),
            ("Deposit Facility Rate", "2016-04-21T11:45:00.000Z", None),
        ),
    }
    monkeypatch.setattr(
        sources,
        "fetch_tradingview_quarter",
        lambda start, cache_dir, today=None, country="US": replies.get(
            start, b'{"status": "no_data"}'
        ),
    )
    monkeypatch.setattr(flows, "ECB_FROM", date(2015, 10, 1))

    # when the rates are loaded
    rates = flows.load_ecb_rates(tmp_path, today=date(2016, 6, 30))

    # then the refinancing rate stands before the deposit rate's first listing, the deposit rate
    # after it, and a day with no deposit rate after it has none
    assert rates == {date(2015, 10, 22): 0.05, date(2015, 12, 3): -0.3, date(2016, 3, 10): -0.4}


def _at(utc: datetime) -> flows.EventInstance:
    # an event at ``utc``; only its time matters to its reaction day
    return flows.ecb_event_instance(utc)


@pytest.mark.parametrize(
    ("at", "expected"),
    [
        # an 08:30 New York release: the next day for the pound, the yen and the Nikkei
        (
            datetime(2026, 6, 10, 12, 30, tzinfo=UTC),
            {"GBPUSD": date(2026, 6, 11), "USDJPY": date(2026, 6, 11), "NKY": date(2026, 6, 11)},
        ),
        # a BoJ decision at 02:30 UTC: the Nikkei the same day, the pound and the yen the next
        (
            datetime(2025, 1, 24, 2, 30, tzinfo=UTC),
            {"GBPUSD": date(2025, 1, 25), "USDJPY": date(2025, 1, 25), "NKY": date(2025, 1, 24)},
        ),
        # a BoE decision at 12:00 London: past Tokyo's close, so the Nikkei the next day too
        (
            datetime(2025, 2, 6, 12, 0, tzinfo=UTC),
            {"GBPUSD": date(2025, 2, 7), "USDJPY": date(2025, 2, 7), "NKY": date(2025, 2, 7)},
        ),
        # 07:00 London in 2020 is 15:00 Tokyo: read on the same day's Nikkei close, the known miss,
        # since Tokyo closed at 15:00 then; after 2024-11-05 the same day rightly
        (datetime(2020, 5, 7, 6, 0, tzinfo=UTC), {"NKY": date(2020, 5, 7)}),
        (datetime(2025, 5, 8, 6, 0, tzinfo=UTC), {"NKY": date(2025, 5, 8)}),
    ],
)
def test_the_pound_the_yen_and_the_nikkei_react_by_their_own_close(
    at: datetime, expected: dict[str, date]
) -> None:
    # given an event at ``at``
    event = _at(at)

    # when its first reaction day is found on each market
    days = {m: study.first_reaction_day(event, study.MVP_PRICE_SERIES[m]) for m in expected}

    # then each falls on its market's own close
    assert days == expected


def _gb_quarter(*rows: tuple[str, str, float | None]) -> bytes:
    # A TradingView UK calendar reply holding ``rows`` of (title, UTC time, actual).
    return json.dumps(
        {
            "status": "ok",
            "result": [
                {"title": t, "country": "GB", "date": when, "actual": a, "forecast": a}
                for t, when, a in rows
            ],
        }
    ).encode()


def test_boe_decisions_are_the_calendar_s_and_the_bank_s_changes_it_lacks(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    # given a quarter of the UK calendar with two decisions, other news and one not yet held, and
    # the Bank's changes: one on a listed day, one the calendar lacks, one after today
    replies = {
        date(2020, 1, 1): _gb_quarter(
            (sources.RATE_DECISION, "2020-01-30T12:00:00.000Z", 0.75),
            ("GDP", "2020-02-11T09:30:00.000Z", 0.1),
            (sources.RATE_DECISION, "2020-03-26T12:00:00.000Z", 0.1),
            (sources.RATE_DECISION, "2020-05-07T06:00:00.000Z", None),
        ),
    }
    asked: list[str] = []

    def fetch(
        start: date, cache_dir: Path, today: date | None = None, country: str = "US"
    ) -> bytes:
        asked.append(country)
        return replies.get(start, b'{"status": "no_data"}')

    monkeypatch.setattr(sources, "fetch_tradingview_quarter", fetch)
    monkeypatch.setattr(flows, "BOE_FROM", date(2020, 1, 1))
    (tmp_path / flows.BOE_CHANGES).write_text(
        "day,time,rate\n2020-03-11,07:00,0.25\n2020-03-26,12:00,0.1\n2020-05-07,07:00,0.05\n"
    )

    # when the decisions up to a day before the third change are loaded
    listed, added = flows.load_boe_decisions(tmp_path, tmp_path, today=date(2020, 4, 1))

    # then the calendar's two held ones are at their UTC time, from the UK calendar, and the change
    # it lacks is added at the file's London hour
    assert set(asked) == {"GB"}
    assert listed == [
        datetime(2020, 1, 30, 12, 0, tzinfo=UTC),
        datetime(2020, 3, 26, 12, 0, tzinfo=UTC),
    ]
    assert added == [datetime(2020, 3, 11, 7, 0, tzinfo=UTC)]
    events = [flows.decision_instance(flows.BOE_FLOW, d) for d in listed]
    assert [(e.event_id, e.country) for e in events][0] == (2820200130, "United Kingdom")


def test_boj_decisions_are_read_from_the_japanese_calendar_with_their_rates(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    # given a quarter of the Japanese calendar with two held decisions, other news and one not yet
    # held
    reply = json.dumps(
        {
            "status": "ok",
            "result": [
                {"title": t, "country": "JP", "date": when, "actual": a}
                for t, when, a in (
                    (sources.RATE_DECISION, "2024-03-19T03:30:00.000Z", 0.1),
                    ("CPI", "2024-03-22T23:30:00.000Z", 2.8),
                    (sources.RATE_DECISION, "2024-01-23T03:00:00.000Z", -0.1),
                    (sources.RATE_DECISION, "2024-04-26T03:00:00.000Z", None),
                )
            ],
        }
    ).encode()
    asked: list[str] = []

    def fetch(
        start: date, cache_dir: Path, today: date | None = None, country: str = "US"
    ) -> bytes:
        asked.append(country)
        return reply if start == date(2024, 1, 1) else b'{"status": "no_data"}'

    monkeypatch.setattr(sources, "fetch_tradingview_quarter", fetch)
    monkeypatch.setattr(flows, "BOJ_FROM", date(2024, 1, 1))

    # when the decisions to a day in the second quarter are loaded and mapped to events
    rates = flows.load_boj_rates(tmp_path, today=date(2024, 4, 25))
    events = [flows.decision_instance(flows.BOJ_FLOW, d) for d in rates]

    # then the two held ones are there in order with their rates, dated by Tokyo's day
    assert set(asked) == {"JP"}
    assert list(rates.values()) == [-0.1, 0.1]
    assert [(e.event_id, e.country) for e in events] == [
        (2920240123, "Japan"),
        (2920240319, "Japan"),
    ]


@pytest.mark.parametrize(
    ("at", "expected"),
    [
        # a Bank of Canada decision at 10:00 Toronto (14:00 UTC): Toronto's close the same day, the
        # Canadian dollar's 00:00 London close the next
        (
            datetime(2019, 10, 30, 14, 0, tzinfo=UTC),
            {"TSX": date(2019, 10, 30), "USDCAD": date(2019, 10, 31)},
        ),
        # in winter, 10:00 Toronto is 15:00 UTC: the same days
        (
            datetime(2019, 12, 4, 15, 0, tzinfo=UTC),
            {"TSX": date(2019, 12, 4), "USDCAD": date(2019, 12, 5)},
        ),
    ],
)
def test_a_bank_of_canada_decision_falls_on_toronto_s_close_and_the_next_canadian_dollar_close(
    at: datetime, expected: dict[str, date]
) -> None:
    # given a decision announced at 10:00 Toronto
    event = _at(at)

    # when its first reaction day is found on each new market
    days = {m: study.first_reaction_day(event, study.MVP_PRICE_SERIES[m]) for m in expected}

    # then Toronto's stocks react the same day and the Canadian dollar the next
    assert days == expected


def test_boc_decisions_are_the_calendar_s_at_their_utc_time_and_the_bank_s_cut_it_lacks(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    # given a quarter of the Canadian calendar with two decisions, one listed without its rate (as
    # the 15 of 2012 and 2013 are), other news and one not yet held, and the Bank's changes from
    # the seed, among them the unscheduled cut of 2008-10-08
    replies = {
        date(2008, 10, 1): json.dumps(
            {
                "status": "ok",
                "result": [
                    {"title": t, "country": "CA", "date": when, "actual": a, "forecast": None}
                    for t, when, a in (
                        (sources.RATE_DECISION, "2008-10-21T13:00:00.000Z", 2.25),
                        ("GDP Growth Rate", "2008-11-28T13:30:00.000Z", 0.3),
                        (sources.RATE_DECISION, "2008-12-02T14:00:00.000Z", None),
                        (sources.RATE_DECISION, "2008-12-09T14:00:00.000Z", 1.5),
                        (sources.RATE_DECISION, "2009-01-20T14:00:00.000Z", None),
                    )
                ],
            }
        ).encode(),
    }
    asked: list[str] = []

    def fetch(
        start: date, cache_dir: Path, today: date | None = None, country: str = "US"
    ) -> bytes:
        asked.append(country)
        return replies.get(start, b'{"status": "no_data"}')

    monkeypatch.setattr(sources, "fetch_tradingview_quarter", fetch)
    monkeypatch.setattr(flows, "BOC_FROM", date(2008, 10, 1))

    # when the decisions up to the year's end are loaded
    listed, added = flows.load_boc_decisions(tmp_path, settings.seed_dir, today=date(2008, 12, 31))

    # then the calendar's three held ones, the one without a rate among them, are at their UTC
    # time, from the Canadian calendar, the one after today is not, and the cut it lacks is added at
    # the file's 07:00 Toronto; each is dated by Toronto's day
    assert set(asked) == {"CA"}
    assert listed == [
        datetime(2008, 10, 21, 13, 0, tzinfo=UTC),
        datetime(2008, 12, 2, 14, 0, tzinfo=UTC),
        datetime(2008, 12, 9, 14, 0, tzinfo=UTC),
    ]
    assert added == [datetime(2008, 10, 8, 11, 0, tzinfo=UTC)]
    event = flows.decision_instance(flows.BOC_FLOW, added[0], flows.UNSCHEDULED)
    assert (event.event_id, event.country, event.event_type) == (
        3820081008,
        "Canada",
        "Central-bank decision",
    )


def test_snb_decisions_are_the_calendar_s_at_their_utc_time_and_the_bank_s_cut_it_lacks(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    # given a quarter of the Swiss calendar with the decision of 2015-03-19, one listed without its
    # rate (as the five of 2008 and 2009 are), the LIBOR range's own rows, other news and one not
    # yet held, and the Bank's changes from the seed, among them the unscheduled cut of 2015-01-15
    replies = {
        date(2015, 1, 1): json.dumps(
            {
                "status": "ok",
                "result": [
                    {"title": t, "country": "CH", "date": when, "actual": a, "forecast": None}
                    for t, when, a in (
                        ("Inflation Rate YoY", "2015-02-05T08:15:00.000Z", -0.5),
                        (sources.SNB_DECISION, "2015-02-26T08:30:00.000Z", None),
                        (
                            "Switzerland-Interest Rate-3M Target LIBOR Rate-High",
                            "2015-03-19T08:30:00.000Z",
                            -0.25,
                        ),
                        (sources.SNB_DECISION, "2015-03-19T08:30:00.000Z", -0.75),
                        (sources.SNB_DECISION, "2015-06-18T07:30:00.000Z", None),
                    )
                ],
            }
        ).encode(),
    }
    asked: list[str] = []

    def fetch(
        start: date, cache_dir: Path, today: date | None = None, country: str = "US"
    ) -> bytes:
        asked.append(country)
        return replies.get(start, b'{"status": "no_data"}')

    monkeypatch.setattr(sources, "fetch_tradingview_quarter", fetch)
    monkeypatch.setattr(flows, "SNB_FROM", date(2015, 1, 1))

    # when the decisions up to the quarter's end are loaded
    listed, added = flows.load_snb_decisions(tmp_path, settings.seed_dir, today=date(2015, 3, 31))

    # then the calendar's two held ones, the one without a rate among them, are at their UTC time,
    # from the Swiss calendar, the range's rows and the one after today are not, and the cut it
    # lacks is added at the file's 10:30 Zurich, reacting in the SMI that day and in the franc the
    # next
    assert set(asked) == {"CH"}
    assert listed == [
        datetime(2015, 2, 26, 8, 30, tzinfo=UTC),
        datetime(2015, 3, 19, 8, 30, tzinfo=UTC),
    ]
    assert added == [datetime(2015, 1, 15, 9, 30, tzinfo=UTC)]
    event = flows.decision_instance(flows.SNB_FLOW, added[0], flows.UNSCHEDULED)
    assert (event.event_id, event.country, event.event_type) == (
        4420150115,
        "Switzerland",
        "Central-bank decision",
    )
    days = {
        m: study.first_reaction_day(event, study.MVP_PRICE_SERIES[m]) for m in ("SMI", "USDCHF")
    }
    assert days == {"SMI": date(2015, 1, 15), "USDCHF": date(2015, 1, 16)}


@pytest.mark.parametrize(
    ("at", "expected"),
    [
        # 09:30 Beijing, Wednesday 2026-11-11: 20:30 the evening before in New York; Shanghai, Tokyo,
        # New York and the yuan's noon New York rate all react that Wednesday
        (
            datetime(2026, 11, 11, 1, 30, tzinfo=UTC),
            {
                "SHCOMP": date(2026, 11, 11),
                "NKY": date(2026, 11, 11),
                "SPY / ES": date(2026, 11, 11),
                "USDCNY": date(2026, 11, 11),
            },
        ),
        # a Fed decision at 14:00 New York comes after the noon rate: the yuan's next day
        (datetime(2026, 10, 28, 18, 0, tzinfo=UTC), {"USDCNY": date(2026, 10, 29)}),
        # an output release at 15:30 Beijing, after Shanghai's close: Shanghai's next day, the yuan's
        # noon New York rate the same day
        (
            datetime(2026, 11, 11, 7, 30, tzinfo=UTC),
            {"SHCOMP": date(2026, 11, 12), "USDCNY": date(2026, 11, 11)},
        ),
    ],
)
def test_a_chinese_release_falls_on_shanghai_s_close_and_the_yuan_s_noon_rate(
    at: datetime, expected: dict[str, date]
) -> None:
    # given a release at 09:30 Beijing
    event = _at(at)

    # when its first reaction day is found on each market
    days = {m: study.first_reaction_day(event, study.MVP_PRICE_SERIES[m]) for m in expected}

    # then Shanghai, Tokyo, New York and the yuan react the same day; the yuan after a Fed decision
    # the next
    assert days == expected


def test_a_swiss_decision_falls_on_zurich_s_close_and_the_next_day_s_franc_and_tokyo() -> None:
    # given an SNB decision at 09:30 Zurich, Thursday 2026-09-24 (07:30 UTC), after Tokyo's close
    event = _at(datetime(2026, 9, 24, 7, 30, tzinfo=UTC))

    # when its first reaction day is found on each market
    markets = ("SMI", "DAX", "SPY / ES", "USDCHF", "NKY")
    days = {m: study.first_reaction_day(event, study.MVP_PRICE_SERIES[m]) for m in markets}

    # then Zurich, Frankfurt and New York react that Thursday, the franc and Tokyo on Friday
    assert days == {
        "SMI": date(2026, 9, 24),
        "DAX": date(2026, 9, 24),
        "SPY / ES": date(2026, 9, 24),
        "USDCHF": date(2026, 9, 25),
        "NKY": date(2026, 9, 25),
    }


def test_a_saturday_chinese_release_is_paired_with_monday_s_shanghai_close() -> None:
    # given a release at 09:30 Beijing on Saturday 2026-11-07 and Shanghai's Friday and Monday closes
    event = _at(datetime(2026, 11, 7, 1, 30, tzinfo=UTC))
    closes = [
        sources.DailyClosingPrice(date(2026, 11, 6), 3600.0),
        sources.DailyClosingPrice(date(2026, 11, 9), 3660.8),
    ]

    # when its closes before and after are found
    day = study.first_reaction_day(event, study.MVP_PRICE_SERIES["SHCOMP"])
    pair = study.closing_price_before_after(closes, day)

    # then Friday's close is before it and Monday's carries it
    assert pair == (closes[0], closes[1])


def test_two_months_of_producer_prices_published_at_once_are_one_event_the_newer_month(
    tmp_db: Path, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    # given a quarter of the US calendar with October's and November's producer prices both out at
    # 08:30 New York on 2026-01-14, only November's with a forecast, and December's on 2026-01-30
    title = sources.TRADINGVIEW_ROWS[sources.US_PPI].title
    rows = [
        _flash_row(title, "2026-01-14T13:30:00.000Z", 0.1, None, country="US"),
        _flash_row(title, "2026-01-14T13:30:00.000Z", 0.2, 0.2, country="US"),
        _flash_row(title, "2026-01-30T13:30:00.000Z", 0.5, 0.2, country="US"),
    ]
    for row, month in zip(rows, ("2025-10-31", "2025-11-30", "2025-12-31"), strict=True):
        row["referenceDate"] = f"{month}T00:00:00Z"
    _tradingview_quarter(monkeypatch, tmp_path, "US", rows)

    # when the flow's events are stored and their actuals paired with TradingView's forecast
    report = flows.PPI_FLOW.events("unused").report
    stored, _, rows_out = _stored_with_surprises(flows.PPI_FLOW)

    # then 2026-01-14 is one event, November's, the month carried with it is reported, and each
    # surprise is the actual less the forecast, of the flow's own event type
    assert report == [
        "loaded 2 producer price releases, 2026-01-14 … 2026-01-30",
        "  1 earlier months first published with a later one: 2026-01-14",
    ]
    assert [(e.detail, e.event_type) for e in stored] == [
        ("2025-11", flows.PPI_EVENT_TYPE),
        ("2025-12", flows.PPI_EVENT_TYPE),
    ]
    assert [round(r.surprise, 2) for r in rows_out] == [0.0, 0.3]


def test_housing_starts_are_stored_at_their_hour_in_millions_of_its_own_event_type(
    tmp_db: Path, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    # given a quarter of the US calendar with two housing starts releases at 08:30 New York, in
    # millions of homes a year, and a third not yet out
    title = sources.TRADINGVIEW_ROWS[sources.US_HOUSING].title
    rows = [
        _flash_row(title, "2026-07-17T12:30:00.000Z", 1.427, 1.31, country="US"),
        _flash_row(title, "2026-08-18T12:30:00.000Z", 1.239, 1.35, country="US"),
        _flash_row(title, "2026-09-17T12:30:00.000Z", None, 1.31, country="US"),
    ]
    _tradingview_quarter(monkeypatch, tmp_path, "US", rows)

    # when the flow's events are stored and their actuals paired with TradingView's forecast
    stored, actuals, surprises = _stored_with_surprises(flows.HOUSING_FLOW)

    # then the two out are stored at 08:30 New York under housing's event type, in millions, each
    # surprise the actual less the forecast
    assert [e.event_ts.replace(tzinfo=UTC).astimezone(sources.NEW_YORK).time() for e in stored] == [
        time(8, 30)
    ] * 2
    assert {e.event_type for e in stored} == {flows.HOUSING_EVENT_TYPE}
    assert {a.unit for a in actuals} == {flows.MILLIONS}
    assert [round(s.surprise, 3) for s in surprises] == [0.117, -0.111]


def test_durable_goods_are_stored_at_their_hour_in_percent_of_their_own_event_type(
    tmp_db: Path, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    # given a quarter of the US calendar with two durable goods releases at 08:30 New York, month on
    # month in percent, one a Boeing month's 22.6, and a third not yet out
    title = sources.TRADINGVIEW_ROWS[sources.US_DURABLE].title
    rows = [
        _flash_row(title, "2026-07-27T12:30:00.000Z", 22.6, 1.0, country="US"),
        _flash_row(title, "2026-08-26T12:30:00.000Z", -0.5, 0.3, country="US"),
        _flash_row(title, "2026-09-25T12:30:00.000Z", None, 0.3, country="US"),
    ]
    _tradingview_quarter(monkeypatch, tmp_path, "US", rows)

    # when the flow's events are stored and their actuals paired with TradingView's forecast
    stored, actuals, surprises = _stored_with_surprises(flows.DURABLE_FLOW)

    # then the two out are stored at 08:30 New York under durable goods' event type, in percent,
    # each surprise the actual less the forecast
    assert [e.event_ts.replace(tzinfo=UTC).astimezone(sources.NEW_YORK).time() for e in stored] == [
        time(8, 30)
    ] * 2
    assert {e.event_type for e in stored} == {flows.DURABLE_EVENT_TYPE}
    assert {a.unit for a in actuals} == {flows.PERCENT}
    assert [round(s.surprise, 1) for s in surprises] == [21.6, -0.8]


def test_job_openings_are_stored_at_10_in_millions_of_their_own_event_type(
    tmp_db: Path, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    # given a quarter of the US calendar with two job openings releases at 10:00 New York, in
    # millions, and a third not yet out
    title = sources.TRADINGVIEW_ROWS[sources.US_JOLTS].title
    rows = [
        _flash_row(title, "2026-07-07T14:00:00.000Z", 7.437, 7.5, country="US"),
        _flash_row(title, "2026-08-04T14:00:00.000Z", 7.181, 7.4, country="US"),
        _flash_row(title, "2026-09-01T14:00:00.000Z", None, 7.2, country="US"),
    ]
    _tradingview_quarter(monkeypatch, tmp_path, "US", rows)

    # when the flow's events are stored and their actuals paired with TradingView's forecast
    stored, actuals, surprises = _stored_with_surprises(flows.JOLTS_FLOW)

    # then the two out are stored at 10:00 New York under job openings' event type, in millions,
    # each surprise the actual less the forecast
    assert [e.event_ts.replace(tzinfo=UTC).astimezone(sources.NEW_YORK).time() for e in stored] == [
        time(10, 0)
    ] * 2
    assert {e.event_type for e in stored} == {flows.JOLTS_EVENT_TYPE}
    assert {a.unit for a in actuals} == {flows.MILLIONS}
    assert [round(s.surprise, 3) for s in surprises] == [-0.063, -0.219]


def test_michigan_sentiment_is_stored_at_10_in_points_of_its_own_event_type(
    tmp_db: Path, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    # given a quarter of the US calendar with two preliminary Michigan readings at 10:00 New York,
    # in index points, and a third not yet out
    title = sources.TRADINGVIEW_ROWS[sources.US_UMICH].title
    rows = [
        _flash_row(title, "2026-07-10T14:00:00.000Z", 61.8, 61.5, country="US"),
        _flash_row(title, "2026-08-14T14:00:00.000Z", 58.6, 62.0, country="US"),
        _flash_row(title, "2026-09-11T14:00:00.000Z", None, 58.0, country="US"),
    ]
    _tradingview_quarter(monkeypatch, tmp_path, "US", rows)

    # when the flow's events are stored and their actuals paired with TradingView's forecast
    stored, actuals, surprises = _stored_with_surprises(flows.UMICH_FLOW)

    # then the two out are stored at 10:00 New York under Michigan's event type, in points, each
    # surprise the actual less the forecast
    assert [e.event_ts.replace(tzinfo=UTC).astimezone(sources.NEW_YORK).time() for e in stored] == [
        time(10, 0)
    ] * 2
    assert {e.event_type for e in stored} == {flows.UMICH_EVENT_TYPE}
    assert {a.unit for a in actuals} == {flows.POINTS}
    assert [round(s.surprise, 1) for s in surprises] == [0.3, -3.4]


def test_housing_starts_are_read_in_millions_whatever_the_scale_label_and_raw_counts_say(
    tmp_db: Path, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    # given a US quarter with four housing starts releases, as TradingView gives them: one shown in
    # thousands, one in millions, one in thousands though labelled millions, and one whose raw
    # forecast count is a thousand times too big
    title = sources.TRADINGVIEW_ROWS[sources.US_HOUSING].title
    shown = [
        ("2013-03-19T12:30:00.000Z", 917, 880, "K", 917_000, 880_000),
        ("2014-01-17T13:30:00.000Z", 0.999, 0.99, "M", 999_000, 990_000),
        ("2014-10-17T12:30:00.000Z", 1017, 1010, "K", 1_017_000, 1_010_000_000),
        ("2015-07-17T13:30:00.000Z", 1174, 1110, "M", 1_174_000, 1_110_000),
    ]
    rows = [
        _flash_row(title, when, actual, forecast, country="US")
        | {"scale": scale, "actualRaw": actual_raw, "forecastRaw": forecast_raw}
        for when, actual, forecast, scale, actual_raw, forecast_raw in shown
    ]
    _tradingview_quarter(monkeypatch, tmp_path, "US", rows)

    # when the flow's events are stored and their actuals paired with TradingView's forecast
    _, actuals, surprises = _stored_with_surprises(flows.HOUSING_FLOW)

    # then each is in millions
    assert [a.value for a in actuals] == [0.917, 0.999, 1.017, 1.174]
    assert [round(s.surprise, 3) for s in surprises] == [0.037, 0.009, 0.007, 0.064]
