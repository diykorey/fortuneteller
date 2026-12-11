"""Step 83, old market sayings (docs/steps/market-sayings.md)."""

from datetime import date, timedelta

import fortuneteller.__main__ as cli
from fortuneteller import study
from fortuneteller.sources import DailyClosingPrice


def _weekdays(first: date, last: date, skip: set[date] = frozenset()) -> list[date]:  # type: ignore[assignment]
    days, d = [], first
    while d <= last:
        if d.weekday() < 5 and d not in skip:
            days.append(d)
        d += timedelta(days=1)
    return days


def _closes(days: list[date], price: dict[date, float] | None = None) -> list[DailyClosingPrice]:
    price = price or {}
    return [DailyClosingPrice(d, price.get(d, 100.0)) for d in days]


def _record(records: list[study.SayingRecord], name: str) -> study.SayingRecord:
    return next(r for r in records if r.name == name)


def test_the_santa_window_runs_from_the_close_before_decembers_last_five_to_januarys_second() -> (
    None
):
    # given weekdays over 2024-12 to 2025-01, Christmas Day and New Year's Day closed
    days = _weekdays(date(2024, 11, 1), date(2025, 1, 31), {date(2024, 12, 25), date(2025, 1, 1)})
    closes = _closes(days, {date(2024, 12, 23): 100.0, date(2025, 1, 3): 102.0})

    # when the sayings are graded for 2024
    santa = _record(study.sayings(closes, 2024, 2024), "Santa Claus rally")

    # then the window starts at the close of 2024-12-23, the one before the last five (24, 26,
    # 27, 30, 31), ends at 2025-01-03, the second of January, and rose 2%: right
    (year,) = santa.years
    assert year.days == (date(2024, 12, 23), date(2025, 1, 3))
    assert round(year.moves[0], 6) == 2.0 and year.right is True


def test_the_santa_window_when_christmas_falls_on_a_weekend_and_january_starts_on_the_3rd() -> None:
    # given 2021-12, Christmas on a Saturday (24th closed), and 2022's first trading day the 3rd
    days = _weekdays(date(2021, 11, 1), date(2022, 1, 31), {date(2021, 12, 24)})
    closes = _closes(days, {date(2021, 12, 23): 100.0, date(2022, 1, 4): 99.0})

    # when graded for 2021
    santa = _record(study.sayings(closes, 2021, 2021), "Santa Claus rally")

    # then the last five are 27, 28, 29, 30, 31 and the window is the 23rd to 4 January: wrong
    (year,) = santa.years
    assert year.days == (date(2021, 12, 23), date(2022, 1, 4)) and year.right is False


def test_sell_in_may_is_right_when_may_to_october_gains_less_in_percent() -> None:
    # given two years: in 2001 May to October falls and November to April rises; in 2002 May to
    # October rises 10% (100 to 110) and November to April 9.1% (110 to 120), both 10 points
    days = _weekdays(date(2001, 1, 1), date(2003, 12, 31))
    price = {
        date(2001, 4, 30): 100.0,
        date(2001, 10, 31): 90.0,
        date(2002, 4, 30): 100.0,
        date(2002, 10, 31): 110.0,
        date(2003, 4, 30): 120.0,
    }

    # when graded for 2001 and 2002
    may = _record(study.sayings(_closes(days, price), 2001, 2002), "Sell in May")

    # then 2001 right, 2002 wrong
    assert [(y.year, y.right) for y in may.years] == [(2001, True), (2002, False)]


def test_an_unchanged_window_is_left_out_of_the_record_and_the_chance_rate() -> None:
    # given every close at 100 over three years
    days = _weekdays(date(2000, 1, 1), date(2003, 1, 31))

    # when graded
    records = study.sayings(_closes(days), 2001, 2002)

    # then every year is unchanged and none is graded
    assert all(r.graded == 0 and r.right == 0 for r in records)
    assert all(y.right is None for r in records for y in r.years)
    assert _record(records, "Santa Claus rally").chance == 0.0
    assert _record(records, "January barometer").chance == 0.0


def test_the_january_barometers_chance_rate_is_pq_plus_both_misses() -> None:
    # given 4 years: Januaries up, up, up, down; Februaries-to-Decembers up, down, up, up
    days = _weekdays(date(2000, 12, 1), date(2004, 12, 31))
    price: dict[date, float] = {}
    level = 100.0
    for year, (jan, rest) in zip(
        range(2001, 2005), [(1, 1), (1, -1), (1, 1), (-1, 1)], strict=True
    ):
        dec = study._month_end(_closes(days), year - 1, 12)
        price[days[dec]] = level
        level *= 1 + jan / 100
        price[days[study._month_end(_closes(days), year, 1)]] = level
        level *= 1 + rest / 100
    price[days[study._month_end(_closes(days), 2004, 12)]] = level

    # when graded
    january = _record(study.sayings(_closes(days, price), 2001, 2004), "January barometer")

    # then p = 3/4, q = 3/4: chance 0.75 * 0.75 + 0.25 * 0.25 = 0.625; right in 2 of 4
    assert round(january.chance, 6) == 0.625
    assert (january.graded, january.right) == (4, 2)


def test_45_of_56_against_06_holds_and_40_of_56_does_not() -> None:
    # given two made-up records of 56 graded years against a chance rate of 0.6
    def years(right: int) -> list[study.SayingYear]:
        return [study.SayingYear(1970 + i, (), (), i < right) for i in range(56)]

    # when each is judged
    strong = study.saying_verdict("strong", years(45), 0.6)
    weak = study.saying_verdict("weak", years(40), 0.6)

    # then the first holds and the second, right in 71% of years, does not
    assert strong.verdict == "holds" and strong.p < 0.01
    assert weak.verdict == "does not hold" and weak.p >= 0.01


def test_under_30_graded_years_is_too_few() -> None:
    # given 14 years all right against a chance rate of 0.7
    years = [study.SayingYear(1971 + 4 * i, (), (), True) for i in range(14)]

    # when judged, then too few
    assert study.saying_verdict("cycle", years, 0.7).verdict == "too few"


def test_the_old_nfl_teams_now_in_the_afc_count_for_the_super_bowl() -> None:
    # given the list of Super Bowls
    counted = {year: won for year, _, won in study.SUPER_BOWLS}

    # then the Colts' 1971 and 2007 and the Steelers' wins count, the Chiefs' 1970 does not
    assert counted[1971] and counted[2007] and counted[1975] and counted[2009]
    assert not counted[1970] and not counted[2024]
    assert len(study.SUPER_BOWLS) == 60


def test_a_sayings_line_says_what_it_claims_how_often_and_its_verdict() -> None:
    # given the Santa Claus rally right in 41 of 56 years from 1970 against a chance rate of 0.5759
    years = [study.SayingYear(1970 + i, (), (), i < 41) for i in range(56)]
    record = study.saying_verdict("Santa Claus rally", years, 0.5759)

    # when its line is written
    (line,) = cli.saying_lines([record])

    # then it says the claim, the record against chance, and that it does not hold
    assert cli.line_words("en", line) == (
        "Santa Claus rally: the S&P 500 rises over the last 5 days the market is open in December"
        " and the first 2 in January. It came true in 41 of 56 years from 1970; chance alone would give"
        " about 32. It does not hold: more often than chance, but not by enough to rule chance"
        " out."
    )


def test_a_saying_with_too_few_years_says_how_many_are_needed() -> None:
    # given the presidential cycle right in 12 of 14 years
    years = [study.SayingYear(1971 + 4 * i, (), (), i < 12) for i in range(14)]

    # when its line is written
    (line,) = cli.saying_lines([study.saying_verdict("Presidential cycle", years, 0.7455)])

    # then it ends saying too few
    assert cli.line_words("en", line).endswith("Too few years to test: 14 where 30 are needed.")
