"""Step 77 (docs/steps/second-sources.md): second sources read, and checked against Yahoo's closes
by the moves whose way they would flip."""

import json
from datetime import date, datetime

import pytest

from fortuneteller import sources, study
from fortuneteller.models import EventInstance
from fortuneteller.sources import DailyClosingPrice


def _nasdaq(rows: list[tuple[str, str]]) -> bytes:
    return json.dumps(
        {"data": {"tradesTable": {"rows": [{"date": d, "close": c} for d, c in rows]}}}
    ).encode()


def test_nasdaqs_funds_and_companies_are_read_oldest_first() -> None:
    # given a fund's reply and a company's, newest first as Nasdaq sends them
    fund = _nasdaq([("12/02/2026", "63.64"), ("12/01/2026", "63.09")])
    company = _nasdaq([("12/02/2026", "$1,108.10")])

    # when
    closes = sources.parse_nasdaq_history(fund)
    priced = sources.parse_nasdaq_history(company)

    # then
    assert closes == [
        DailyClosingPrice(date(2026, 12, 1), 63.09),
        DailyClosingPrice(date(2026, 12, 2), 63.64),
    ]
    assert priced == [DailyClosingPrice(date(2026, 12, 2), 1108.10)]


def test_krakens_candle_closes_on_its_utc_day() -> None:
    # given two daily candles, opening 00:00 UTC on 2024-12-13 and 2024-12-14
    reply = json.dumps(
        {
            "error": [],
            "result": {
                "XXBTZUSD": [
                    [1734048000, "100050.1", "101905.2", "99250.0", "101483.1", "0", "0", 0],
                    [1734134400, "101483.1", "102000.0", "100000.0", "101400.5", "0", "0", 0],
                ],
                "last": 1734134400,
            },
        }
    ).encode()

    # when
    closes = sources.parse_kraken_daily(reply)

    # then
    assert closes == [
        DailyClosingPrice(date(2024, 12, 13), 101483.1),
        DailyClosingPrice(date(2024, 12, 14), 101400.5),
    ]


def test_an_error_from_kraken_is_its_own() -> None:
    # given
    reply = json.dumps({"error": ["EQuery:Unknown asset pair"], "result": {}}).encode()

    # when, then
    with pytest.raises(sources.SecondSourceError, match="Unknown asset pair"):
        sources.parse_kraken_daily(reply)


def test_frankfurters_rates_are_turned_to_the_pairs_way() -> None:
    # given the ECB's yen and euros per dollar on one day
    yen = json.dumps({"rates": {"2026-11-02": {"JPY": 157.9}}}).encode()
    euro = json.dumps({"rates": {"2026-11-02": {"EUR": 0.8}}}).encode()

    # when
    usdjpy = sources.parse_frankfurter(yen, "USDJPY")
    eurusd = sources.parse_frankfurter(euro, "EURUSD")

    # then yen per dollar as sent, dollars per euro turned over
    assert usdjpy == [DailyClosingPrice(date(2026, 11, 2), 157.9)]
    assert eurusd == [DailyClosingPrice(date(2026, 11, 2), 1.25)]


def _event(event_id: int, at: datetime) -> EventInstance:
    return EventInstance(
        event_id=event_id,
        event_type="CPI / inflation surprise",
        event_ts=at,
        country="US",
        detail=None,
        scheduled=True,
        consensus=None,
        actual=None,
        surprise=None,
        surprise_sd=None,
        surprise_source=None,
        priced_in_prior=None,
        vix_t0=None,
        rate_regime=None,
        quality="first_release",
    )


def _closes(prices: dict[int, float]) -> list[DailyClosingPrice]:
    return [DailyClosingPrice(date(2025, 3, d), p) for d, p in sorted(prices.items())]


def test_a_flip_is_a_sign_changed_and_zero_against_a_move_counts() -> None:
    # given XLE's Yahoo closes from Monday 2025-03-03, and a second source that differs on
    # Wednesday, lacks Thursday and agrees on Friday
    yahoo = _closes({3: 100.0, 4: 101.0, 5: 101.0, 6: 100.0, 7: 100.0})
    second = _closes({3: 100.0, 4: 101.0, 5: 101.5, 7: 100.0})
    # releases at 08:30 New York, each reacting in that day's close; one before the window
    events = [_event(i, datetime(2025, 3, d, 13, 30)) for i, d in enumerate((4, 5, 6, 7))]
    events.append(_event(9, datetime(2024, 12, 11, 13, 30)))

    # when
    check = study.second_source_check("XLE", yahoo, second, events)

    # then Tuesday up in both; Wednesday flat against up, a flip; Thursday missing; Friday flat
    # in both, no flip; the 2024 release outside the window
    assert (check.moves, check.flips, check.missing) == (3, 1, 1)
    assert (check.shared, check.equal) == (4, 3)
    assert check.median_gap == 0.0
    assert check.largest_gap == pytest.approx(0.495, abs=0.001)
    assert check.flips_allowed == 1
