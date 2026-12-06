"""Step 86, the UK's Ofgem price cap (docs/steps/ofgem-cap.md)."""

from datetime import date, timedelta
from pathlib import Path

import pytest

import fortuneteller.__main__ as cli
from fortuneteller import study
from fortuneteller.sources import DailyClosingPrice


def _closes(first: date, last: date, price: float) -> list[DailyClosingPrice]:
    days = (first + timedelta(days=i) for i in range((last - first).days + 1))
    return [DailyClosingPrice(d, price) for d in days if d.weekday() < 5]


def _cap(announced: date, change: float | None) -> study.Cap:
    return study.Cap(announced, announced, announced, 1000.0, change, "https://www.ofgem.gov.uk/x")


def test_a_window_runs_from_the_day_after_the_previous_announcement_to_8_days_before() -> None:
    # given two announcements
    # when the second's window is taken
    window = study.cap_window(date(2025, 5, 23), date(2025, 2, 25))

    # then it starts the day after the first and ends 8 days before the second
    assert window == (date(2025, 2, 26), date(2025, 5, 15))


def test_the_first_window_is_the_91_days_ending_8_days_before() -> None:
    # given the first announcement, with none before it
    # when its window is taken
    first, last = study.cap_window(date(2018, 11, 6), None)

    # then it holds 91 days, the last 8 days before the announcement
    assert last == date(2018, 10, 29)
    assert (last - first).days + 1 == 91


def test_the_guess_is_up_when_the_mean_rises_and_down_when_it_falls_or_is_equal() -> None:
    # given window means above, below and equal to the previous
    # when the rule guesses
    # then a rise is up, a fall and an equal mean down
    assert study.cap_guess(31.0, 30.0) == "up"
    assert study.cap_guess(29.0, 30.0) == "down"
    assert study.cap_guess(30.0, 30.0) == "down"


def test_a_close_on_the_8th_day_before_is_read_and_one_after_it_is_not() -> None:
    # given gas at 10 to 8 days before the second announcement, and at 100 just after
    a, b = date(2025, 2, 25), date(2025, 5, 23)
    ttf = _closes(date(2024, 11, 1), date(2025, 2, 17), 50.0)
    ttf += _closes(date(2025, 2, 26), date(2025, 5, 15), 10.0)
    ttf += _closes(date(2025, 5, 16), date(2025, 5, 22), 100.0)

    # when the rule reads the second announcement
    [line] = study.cap_lines([_cap(a, None), _cap(b, -7.0)], ttf)

    # then its window's mean holds the 10s alone
    assert line.mean == 10.0
    assert line.guess == "down"
    assert line.right


def test_an_unchanged_cap_is_wrong_for_the_rule_and_for_always_up() -> None:
    # given gas rising into an announcement that leaves the cap unchanged
    a, b = date(2025, 2, 25), date(2025, 5, 23)
    ttf = _closes(date(2024, 11, 1), date(2025, 2, 17), 10.0)
    ttf += _closes(date(2025, 2, 26), date(2025, 5, 15), 20.0)

    # when it is graded
    [line] = study.cap_lines([_cap(a, None), _cap(b, 0.0)], ttf)

    # then neither the rule's up nor always up counts as right
    assert line.guess == "up"
    assert not line.right
    assert not line.always_up_right


def test_a_window_with_no_close_leaves_its_announcement_out() -> None:
    # given no gas price in the second window
    a, b = date(2025, 2, 25), date(2025, 5, 23)
    ttf = _closes(date(2024, 11, 1), date(2025, 2, 17), 10.0)

    # when the rule reads it
    lines = study.cap_lines([_cap(a, None), _cap(b, 5.0)], ttf)

    # then nothing is graded
    assert lines == []


@pytest.mark.parametrize("today", [date(2027, 2, 23), date(2027, 2, 24), date(2027, 2, 15)])
def test_next_is_refused_on_or_after_the_announcement_or_before_its_window_closes(
    today: date, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # given the last cap announced 2026-11-25 and the next due 2027-02-23
    monkeypatch.setattr(cli.settings, "scoreboard_dir", tmp_path / "scoreboard")
    (tmp_path / "predicts").mkdir()
    caps = [_cap(date(2026, 8, 26), 4.0), _cap(date(2026, 11, 25), 26.0)]
    ttf = _closes(date(2026, 5, 1), date(2027, 2, 22), 50.0)

    # when our guess is asked for on that day
    code = cli._ofgem_next(date(2027, 2, 23), caps, ttf, today)

    # then nothing is written
    assert code == 1
    assert not (tmp_path / "predicts" / "ofgem-guesses.csv").exists()


def test_next_writes_one_guess_and_a_second_run_writes_nothing_new(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # given gas higher in the next window than in the last
    monkeypatch.setattr(cli.settings, "scoreboard_dir", tmp_path / "scoreboard")
    (tmp_path / "predicts").mkdir()
    caps = [_cap(date(2026, 8, 26), 4.0), _cap(date(2026, 11, 25), 26.0)]
    ttf = _closes(date(2026, 8, 27), date(2026, 11, 17), 40.0)
    ttf += _closes(date(2026, 11, 26), date(2027, 2, 15), 60.0)

    # when it runs twice after the window closes
    cli._ofgem_next(date(2027, 2, 23), caps, ttf, date(2027, 2, 16))
    cli._ofgem_next(date(2027, 2, 23), caps, ttf, date(2027, 2, 16))

    # then one row is kept, guessing up
    lines = (tmp_path / "predicts" / "ofgem-guesses.csv").read_text().splitlines()
    assert lines == [
        ",".join(cli.OFGEM_GUESS_COLUMNS),
        "2027-02-16,2027-02-23,60.00,40.00,up,,",
    ]


def test_the_seed_holds_every_cap_from_2019_with_ofgems_addresses() -> None:
    # given the committed seed
    # when it is read
    caps = study.read_caps(cli.settings.seed_dir / study.OFGEM_CAPS)

    # then it runs from 2019-01-01 to 2027-03-31, 26 caps, each from Ofgem, only the first unchanged
    assert len(caps) == 26
    assert caps[0].start == date(2019, 1, 1) and caps[-1].end == date(2027, 3, 31)
    assert all(c.source.startswith("https://www.ofgem.gov.uk/") for c in caps)
    assert [c.change is None for c in caps] == [True] + [False] * 25
    assert all(a.end + timedelta(days=1) == b.start for a, b in zip(caps, caps[1:]))
