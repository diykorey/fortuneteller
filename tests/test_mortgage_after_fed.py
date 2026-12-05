"""Step 84, the 30-year mortgage rate after Fed decisions (docs/steps/mortgage-after-fed.md)."""

from datetime import date, datetime, timedelta
from typing import Any

import pytest

import fortuneteller.__main__ as cli
from fortuneteller import study
from fortuneteller.models import EventInstance
from fortuneteller.sources import DailyClosingPrice


def _thursdays(first: date, n: int, price: float = 6.0) -> list[DailyClosingPrice]:
    return [DailyClosingPrice(first + timedelta(weeks=i), price) for i in range(n)]


def _decision(event_id: int, at: datetime) -> EventInstance:
    return EventInstance(
        event_id=event_id,
        event_type="Central-bank decision",
        event_ts=at,
        country="United States",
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
        quality="ok",
    )


def test_the_key_reading_is_the_first_dated_after_the_decision_on_any_weekday() -> None:
    # given readings every Thursday from 2024-01-04
    readings = _thursdays(date(2024, 1, 4), 10)

    # when a Wednesday, a Tuesday, a Friday and a Thursday decision find their key readings
    keys = {
        d: readings[i].day
        for d in (date(2024, 1, 17), date(2024, 1, 16), date(2024, 1, 19), date(2024, 1, 18))
        if (i := study.key_reading(readings, d)) is not None
    }

    # then each is the first Thursday after it: the Thursday decision's not its own day's
    assert keys == {
        date(2024, 1, 17): date(2024, 1, 18),
        date(2024, 1, 16): date(2024, 1, 18),
        date(2024, 1, 19): date(2024, 1, 25),
        date(2024, 1, 18): date(2024, 1, 25),
    }


def test_a_decisions_day_is_read_in_new_york() -> None:
    # given a decision stored at 01:00 UTC on a Thursday, Wednesday evening in New York
    event = _decision(1, datetime(2024, 1, 18, 1, 0))

    # then its day is the Wednesday
    assert study.decision_day(event) == date(2024, 1, 17)


def _hold_cells(readings: list[DailyClosingPrice], at: datetime) -> dict[str, study.Follow]:
    cells = study.follow_mortgage([_decision(1, at)], {1: "hold"}, study.KINDS, readings)
    return {span: f for kind, span, _, f in cells if kind == "hold"}


def test_the_week_runs_from_the_key_reading_to_the_next_and_the_base_from_the_first_key() -> None:
    # given readings flat at 6% but for a rise of 100 bps every week before 2024-03-07, and a rise
    # of 50 bps from the key reading of a Wednesday 2024-03-13 decision to the next
    readings = []
    for i in range(120):
        day = date(2023, 1, 5) + timedelta(weeks=i)
        if day <= date(2024, 3, 7):
            price = 6.0 + (i - 61) * 1.0 if i < 61 else 6.0
        else:
            price = 6.5 if day >= date(2024, 3, 21) else 6.0
        readings.append(DailyClosingPrice(day, price))

    # when the hold's cells are built
    cells = _hold_cells(readings, datetime(2024, 3, 13, 18, 0))

    # then the week counts the 50 bps from 2024-03-14 to 03-21 as up, and the base, from the first
    # key on, has no up but that one: the rises before it are not in it
    week = cells["week"]
    assert week.counts[study.UP] == 1 and week.base is not None
    assert week.base.rates[study.UP] < 0.05


def test_a_14_day_gap_is_a_hole_and_a_holiday_reading_dated_wednesday_is_not() -> None:
    # given weekly readings with a holiday week dated a Wednesday, and one week missing later
    readings = _thursdays(date(2024, 1, 4), 30)
    readings[3] = DailyClosingPrice(readings[3].day - timedelta(days=1), 6.0)
    del readings[20]

    # when the spans of 1 and 4 readings are found with the weekly gap
    week = study.span_moves(readings, "bps", 1, study.MORTGAGE_GAP_DAYS)
    month = study.span_moves(readings, "bps", 4, study.MORTGAGE_GAP_DAYS)

    # then the holiday reading's spans are kept and those across the missing week are not
    assert readings[3].day in week and readings[4].day in week
    assert readings[20].day not in week
    assert all(
        not (s.start < readings[20].day and s.end >= readings[20].day) for s in month.values()
    )


def test_the_spans_are_1_4_13_and_52_readings_the_gap_10_days_and_the_placebo_2(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # given follow_market watched
    seen: list[dict[str, Any]] = []
    real = study.follow_market

    def watch(*args: Any, **kwargs: Any) -> dict[str, study.Follow]:
        seen.append({"c": args[3], **kwargs})
        return real(*args, **kwargs)

    monkeypatch.setattr(study, "follow_market", watch)

    # when the hold's cells are built on a year and more of readings
    _hold_cells(_thursdays(date(2023, 1, 5), 120), datetime(2024, 3, 13, 18, 0))

    # then four spans, each with the weekly gap and shift, cycles over the quarter and year only
    assert [s["c"] for s in seen] == [1, 4, 13, 52]
    assert all(s["gap"] == 10 and s["shift"] == 2 for s in seen)
    assert [s["cycles"] is not None for s in seen] == [False, False, True, True]


def test_mortgage_is_refused_with_long(capsys: pytest.CaptureFixture[str]) -> None:
    # given follows asked for the mortgage rate over the long spans
    # when it runs
    code = cli.main(["follows", "--mortgage", "--long"])

    # then it refuses, naming why
    assert code == 1
    assert "without --long or --after-the-day" in capsys.readouterr().err
