import random
from datetime import date, timedelta

from fortuneteller import study
from fortuneteller.sources import DailyClosingPrice


def _weekdays(start: date, n: int) -> list[date]:
    days, day = [], start
    while len(days) < n:
        if day.weekday() < 5:
            days.append(day)
        day += timedelta(days=1)
    return days


def _closes(days: list[date], seed: int = 95) -> list[DailyClosingPrice]:
    """Closes moving at random about 1% a day, the same each run."""
    rng, price, out = random.Random(seed), 100.0, []
    for day in days:
        price *= 1 + rng.gauss(0, 0.01)
        out.append(DailyClosingPrice(day, price))
    return out


def _vote(day: date, country: str = "United States", games: str = "2000 Summer Olympics"):
    return study.HostEvent(day, games, country, "chosen")


def _opening(day: date, country: str = "United States", games: str = "2000 Summer Olympics"):
    return study.HostEvent(day, games, country, "held")


def test_a_vote_on_a_saturday_is_keyed_on_monday_from_friday_s_close() -> None:
    # given six years of weekday closes and a vote on a Saturday in the sixth
    closes = _closes(_weekdays(date(1995, 1, 2), 1600))
    saturday = date(2000, 11, 4)

    # when the vote is measured over the month after
    [line] = study.host_lines([_vote(saturday)], {"^GSPC": closes}, "month", 21)

    # then the span runs from Friday's close, keyed on Monday's, 21 closes on
    assert line.status == study.KEPT
    assert line.before is not None and line.before.day == date(2000, 11, 3)
    assert line.kept is not None and line.kept.closes[line.kept.k].day == date(2000, 11, 6)
    k = line.kept.k
    assert line.end == closes[k + 20]


def test_the_quarter_before_an_opening_ends_on_the_last_close_before_it() -> None:
    # given six years of closes and an opening on a Wednesday
    closes = _closes(_weekdays(date(1995, 1, 2), 1600))
    wednesday = date(2000, 9, 13)
    tuesday = closes.index(next(c for c in closes if c.day == date(2000, 9, 12)))

    # when the opening is measured over the quarter before it
    [line] = study.host_lines([_opening(wednesday)], {"^GSPC": closes}, "quarter before", 63)

    # then the span ends on Tuesday's close and starts 63 closes before it
    assert line.status == study.KEPT
    assert line.end == closes[tuesday]
    assert line.before == closes[tuesday - 63]


def test_an_event_with_under_1260_closes_before_it_is_left_out_and_counted() -> None:
    # given closes from 1995 and two votes: one two years in, one before the first close
    closes = _closes(_weekdays(date(1995, 1, 2), 1600))
    events = [_vote(date(1994, 6, 1)), _vote(date(1997, 1, 7))]

    # when they are measured over the month after
    cell = study.host_cell(study.host_lines(events, {"^GSPC": closes}, "month", 21), 21)

    # then neither is counted, and both are short
    assert sum(cell.follow.counts.values()) == 0
    assert cell.count(study.SHORT) == 2


def test_two_co_hosts_on_two_indexes_are_two_events() -> None:
    # given two indexes and one vote for two hosts
    days = _weekdays(date(1995, 1, 2), 1600)
    closes = {"^GSPC": _closes(days, 1), "^GSPTSE": _closes(days, 2)}
    day = date(2000, 6, 13)
    events = [_vote(day, "Canada", "2026 World Cup"), _vote(day, "United States", "2026 World Cup")]

    # when it is measured over the month after
    lines = study.host_lines(events, closes, "month", 21)

    # then each host is kept on its own index
    assert sorted((line.ticker, line.status) for line in lines) == [
        ("^GSPC", study.KEPT),
        ("^GSPTSE", study.KEPT),
    ]


def test_a_second_vote_on_one_index_within_a_year_is_left_out_of_the_year_alone() -> None:
    # given two votes on one index six months apart
    closes = {"^GSPC": _closes(_weekdays(date(1995, 1, 2), 1900))}
    events = [_vote(date(2000, 3, 7)), _vote(date(2000, 9, 7), games="2002 World Cup")]

    # when they are measured over each span after a vote
    statuses = {
        span: [line.status for line in study.host_lines(events, closes, span, c)]
        for span, c in study.HOST_SPANS["chosen"].items()
    }

    # then both count over the month and the quarter, and the later is left out of the year
    assert statuses == {
        "month": [study.KEPT, study.KEPT],
        "quarter": [study.KEPT, study.KEPT],
        "year": [study.KEPT, study.LEFT_OUT],
    }


def test_a_year_span_past_the_last_close_is_neither_counted_nor_left_out() -> None:
    # given closes ending 100 closes after an opening
    days = _weekdays(date(1995, 1, 2), 1600)
    closes = {"^GSPC": _closes(days)}
    opening = days[1500]

    # when it is measured over the year after
    cell = study.host_cell(study.host_lines([_opening(opening)], closes, "year after", 252), 252)

    # then it is open: not counted, not left out, not a hole, not short
    assert cell.count(study.OPEN) == 1
    assert sum(cell.follow.counts.values()) == 0
    assert (cell.follow.overlapped, cell.follow.holes, cell.count(study.SHORT)) == (0, 0, 0)


def test_a_holiday_closure_is_no_hole_but_one_over_ten_days_is() -> None:
    # given closes missing a week in one place (7 days between closes) and two weeks in another
    days = _weekdays(date(1995, 1, 2), 1900)
    week, fortnight = days.index(date(2000, 12, 25)), days.index(date(2001, 6, 4))
    kept = [d for i, d in enumerate(days) if not (week <= i < week + 4)]
    kept = [d for d in kept if not (fortnight <= days.index(d) < fortnight + 10)]
    closes = {"^GSPC": _closes(kept)}
    events = [_vote(date(2000, 12, 12)), _vote(date(2001, 5, 29), games="2002 World Cup")]

    # when they are measured over the month after
    lines = study.host_lines(events, closes, "month", 21)

    # then the span over the week's closure is kept and the one over the fortnight's is a hole
    assert [line.status for line in lines] == [study.KEPT, study.HOLE]


def _rising(
    closes: list[DailyClosingPrice], years: list[int], start: int = study.HOST_BASE_CLOSES
) -> list[date]:
    """Vote days whose month after is *up* against its own base, one in each of ``years`` (a year
    named twice, twice), each more than a month after the one before."""
    spans = study.span_moves(closes, "pct", 21, study.HOST_GAP_DAYS)
    votes: list[date] = []
    last = -100
    for year in years:
        for k in range(max(start, last + 22), len(closes) - 21):
            day, vote = closes[k].day, closes[k - 1].day
            if vote.year < year or day not in spans:
                continue
            base = study.host_base(spans, closes, k)
            if vote.year == year and base and study.outcome(spans[day].move, base.cut) == study.UP:
                votes.append(vote)
                last = k
                break
    return votes


def test_an_answer_made_by_one_year_s_events_is_printed_one_year() -> None:
    # given eight rising votes in 2010 and one in each of six other years, on one index
    closes = _closes(_weekdays(date(1995, 1, 2), 6400))
    years = [2001, 2003, 2005, 2007, 2009] + [2010] * 8 + [2012]
    events = [_vote(day) for day in _rising(closes, years)]
    assert len(events) == 14

    # when they are measured over the month after
    cell = study.host_cell(study.host_lines(events, {"^GSPC": closes}, "month", 21), 21)

    # then all of them say *up*, and leaving 2010 out alone loses it
    assert cell.follow.answer == study.UP
    assert cell.one_year == (2010,)


def test_an_answer_made_by_one_games_is_printed_one_games() -> None:
    # given eight rising World Cup votes and ten rising Summer Olympics votes, a year each
    closes = _closes(_weekdays(date(1995, 1, 2), 6400))
    days = _rising(closes, list(range(2001, 2019)))
    assert len(days) == 18
    events = [
        _vote(day, games="2030 World Cup" if i % 2 else "2030 Summer Olympics")
        for i, day in enumerate(days[:16])
    ] + [_vote(day, games="2030 Summer Olympics") for day in days[16:]]

    # when they are measured over the month after
    cell = study.host_cell(study.host_lines(events, {"^GSPC": closes}, "month", 21), 21)

    # then leaving the Summer Games out leaves eight, too few; no year alone makes it
    assert cell.follow.answer == study.UP
    assert cell.one_games == ("Summer Olympics",)
    assert cell.one_year == ()
