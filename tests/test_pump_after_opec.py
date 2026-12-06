"""Step 85, US pump prices after OPEC+ decisions (docs/steps/pump-after-opec.md)."""

from datetime import date, datetime, timedelta
from typing import Any

import pytest

import fortuneteller.__main__ as cli
from fortuneteller import study
from fortuneteller.models import EventInstance
from fortuneteller.sources import DailyClosingPrice


def _mondays(first: date, n: int, price: float = 3.0) -> list[DailyClosingPrice]:
    return [DailyClosingPrice(first + timedelta(weeks=i), price) for i in range(n)]


def _weekdays(first: date, last: date) -> list[DailyClosingPrice]:
    days = (first + timedelta(days=i) for i in range((last - first).days + 1))
    return [DailyClosingPrice(d, 80.0) for d in days if d.weekday() < 5]


def _announcement(event_id: int, day: date) -> EventInstance:
    return EventInstance(
        event_id=event_id,
        event_type="OPEC+ supply decision",
        event_ts=datetime(day.year, day.month, day.day, 12, 0),
        country=None,
        detail="oil up",
        scheduled=False,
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


def test_the_key_reading_is_the_first_after_the_reaction_close() -> None:
    # given Mondays' pump readings and Brent's weekday closes through June 2024
    readings = _mondays(date(2024, 5, 6), 10)
    brent = _weekdays(date(2024, 5, 1), date(2024, 6, 28))

    # when a Wednesday, a Monday and a Sunday announcement find their key readings
    keys = {}
    for day in (date(2024, 5, 15), date(2024, 5, 20), date(2024, 5, 26)):
        reaction = study.opec_reaction_day(_announcement(1, day), brent)
        assert reaction is not None
        k = study.key_reading(readings, reaction)
        assert k is not None
        keys[day] = (reaction, readings[k].day)

    # then the Monday's own 8 a.m. reading is not its key, and the Sunday's reacts on Monday
    assert keys == {
        date(2024, 5, 15): (date(2024, 5, 15), date(2024, 5, 20)),
        date(2024, 5, 20): (date(2024, 5, 20), date(2024, 5, 27)),
        date(2024, 5, 26): (date(2024, 5, 27), date(2024, 6, 3)),
    }


def test_before_brents_first_close_the_reaction_day_is_the_first_weekday() -> None:
    # given Brent's closes starting in 2007
    brent = _weekdays(date(2007, 7, 30), date(2007, 8, 31))

    # when a Saturday announcement of 1994 finds its reaction day
    reaction = study.opec_reaction_day(_announcement(1, date(1994, 3, 26)), brent)

    # then it is the Monday after
    assert reaction == date(1994, 3, 28)


def test_the_spans_are_1_4_and_13_readings_in_percent_with_the_weekly_gap_and_shift(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # given follow_market watched
    seen: list[dict[str, Any]] = []
    real = study.follow_market

    def watch(*args: Any, **kwargs: Any) -> dict[str, study.Follow]:
        seen.append({"c": args[3], "unit": args[2], **kwargs})
        return real(*args, **kwargs)

    monkeypatch.setattr(study, "follow_market", watch)
    readings = _mondays(date(2024, 1, 1), 40)
    brent = _weekdays(date(2024, 1, 1), date(2024, 12, 31))

    # when one announcement's cells are built on one fuel
    study.follow_pump(
        [_announcement(1, date(2024, 3, 13))],
        {1: "oil up"},
        ("oil up", "oil down"),
        brent,
        {"petrol": readings},
    )

    # then three spans, in percent, with the weekly gap and shift and no cycles
    assert [(s["c"], s["unit"]) for s in seen] == [(1, "pct"), (4, "pct"), (13, "pct")]
    assert all(s["gap"] == 10 and s["shift"] == 2 and s["cycles"] is None for s in seen)


def test_the_base_starts_at_the_first_kept_key_and_an_overlap_is_left_out() -> None:
    # given readings that rose 10% every week until 2024-03-04, flat after but for a 5% rise from
    # the key reading of a 2024-03-13 announcement to the next, and a second announcement a week on
    readings = []
    for i in range(60):
        day = date(2023, 6, 5) + timedelta(weeks=i)
        if day <= date(2024, 3, 4):
            price = 3.0 * 1.1 ** min(i, 39)
        else:
            price = 3.0 * 1.1**39 * (1.05 if day >= date(2024, 3, 25) else 1.0)
        readings.append(DailyClosingPrice(day, price))
    brent = _weekdays(date(2023, 6, 1), date(2024, 12, 31))
    events = [_announcement(1, date(2024, 3, 13)), _announcement(2, date(2024, 3, 20))]

    # when the cells are built
    cells = study.follow_pump(
        events, {1: "oil up", 2: "oil up"}, ("oil up", "oil down"), brent, {"petrol": readings}
    )
    up = {span: f for kind, span, _, f in cells if kind == "oil up"}

    # then the week counts the 5% rise as up, its base holds none of the rises before the key, and
    # on the month the second announcement, inside the first's span, is left out
    assert up["week"].counts[study.UP] == 1 and up["week"].base is not None
    assert up["week"].base.rates[study.UP] < 0.1
    assert sum(up["month"].counts.values()) == 1 and up["month"].overlapped == 1


def test_an_announcement_in_a_gap_of_the_readings_is_a_hole() -> None:
    # given Mondays' readings with seven weeks missing after 2024-03-04
    readings = [
        r
        for r in _mondays(date(2024, 1, 1), 40)
        if not date(2024, 3, 4) < r.day < date(2024, 4, 22)
    ]
    brent = _weekdays(date(2024, 1, 1), date(2024, 12, 31))

    # when an announcement inside the gap is followed
    cells = study.follow_pump(
        [_announcement(1, date(2024, 3, 13))],
        {1: "oil up"},
        ("oil up", "oil down"),
        brent,
        {"petrol": readings},
    )

    # then it is a hole on every span, not keyed to the reading after the gap
    assert all(f.holes == 1 and not sum(f.counts.values()) for k, _, _, f in cells if k == "oil up")


@pytest.mark.parametrize(
    "argv",
    [
        ["follows", "--pump", "--event", "fomc"],
        ["follows", "--pump", "--event", "opec", "--long"],
        ["follows", "--pump", "--event", "opec", "--after-the-day"],
    ],
)
def test_pump_is_refused_off_opec_or_with_long_spans(
    argv: list[str], capsys: pytest.CaptureFixture[str]
) -> None:
    # given follows asked for pump prices with another event or another mode
    # when it runs
    code = cli.main(argv)

    # then it refuses, naming why
    assert code == 1
    assert "pump prices are measured on OPEC's announcements alone" in capsys.readouterr().err
