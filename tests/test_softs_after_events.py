"""Step 90, the softs after events (docs/steps/softs-after-events.md)."""

from datetime import UTC, date, datetime, time, timedelta

from fortuneteller import study
from fortuneteller.sources import DailyClosingPrice


def _weekdays(first: date, last: date) -> list[date]:
    days, day = [], first
    while day <= last:
        if day.weekday() < 5:
            days.append(day)
        day += timedelta(days=1)
    return days


def test_the_roll_days_follow_ices_last_trading_day_rules() -> None:
    # given every weekday of 2021
    days = _weekdays(date(2021, 1, 1), date(2021, 12, 31))

    # when the roll days are found
    sugar = study.roll_days("SB", days)
    juice = study.roll_days("OJ", days)

    # then sugar rolls on the first business day of March, May, July and October, the day after
    # the last of the month before; orange juice on the day after the 14th business day before
    # its delivery month's last (March 2021's last is the 31st, its 14th before is the 11th)
    assert sorted(sugar) == [
        date(2021, 3, 1),
        date(2021, 5, 3),
        date(2021, 7, 1),
        date(2021, 10, 1),
    ]
    assert date(2021, 3, 12) in juice and len(juice) == 6


def test_a_delivery_month_not_yet_over_has_no_roll_day() -> None:
    # given closes that stop on 2021-12-10, inside cocoa's December delivery month
    days = _weekdays(date(2021, 11, 1), date(2021, 12, 10))

    # when cocoa's roll days are found
    rolls = study.roll_days("CC", days)

    # then December's is not guessed from a month half seen
    assert rolls == frozenset()


def test_a_span_holding_a_roll_day_is_left_out_of_the_week_and_kept_on_the_day() -> None:
    # given steady closes with a roll on 2021-03-05, and a forecast at noon on 2021-03-01
    days = _weekdays(date(2021, 1, 4), date(2021, 6, 30))
    bars = [DailyClosingPrice(d, 100.0 + (i % 3)) for i, d in enumerate(days)]
    rolls = frozenset({date(2021, 3, 5)})
    decisions = [(date(2021, 3, 1), study.FEWER_ORANGES)]

    # when the day and the week are followed with that roll
    day = study.follow_market(decisions, bars, "pct", 1, (study.FEWER_ORANGES,), rolls=rolls)
    week = study.follow_market(decisions, bars, "pct", 5, (study.FEWER_ORANGES,), rolls=rolls)

    # then the day's span (02-26 to 03-01) is counted and the week's (02-26 to 03-05) is a hole
    assert sum(day[study.FEWER_ORANGES].counts.values()) == 1
    assert sum(week[study.FEWER_ORANGES].counts.values()) == 0
    assert week[study.FEWER_ORANGES].holes == 1


def test_an_event_after_the_settlement_reacts_on_the_next_day() -> None:
    # given a freeze reported at 15:00 New York, after orange juice's 14:00 close, and a forecast
    # at noon
    series = study.SOFT_SERIES["OJ"]
    late = datetime(2021, 1, 6, 15, 0, tzinfo=study.NEW_YORK)
    noon = datetime(2021, 1, 6, 12, 0, tzinfo=study.NEW_YORK)

    # when their first reaction days are read
    # then the late one reacts on the next day, the noon one on its own
    assert study.first_close_after(late, series) == date(2021, 1, 7)
    assert study.first_close_after(noon, series) == date(2021, 1, 6)


def test_fewer_oranges_is_read_from_two_forecasts_and_an_unchanged_one_has_no_kind() -> None:
    # given July's last forecast of a season, then October's first of the next, November's
    # unchanged and December's higher
    forecasts = [
        (date(2020, 7, 10), 52.0),
        (date(2020, 10, 9), 47.0),
        (date(2020, 11, 10), 47.0),
        (date(2020, 12, 10), 49.0),
    ]

    # when their kinds are read
    kinds = study.forecast_kinds(forecasts, study.FEWER_ORANGES, study.MORE_ORANGES)

    # then October is compared with the July before, November is neither, December more
    assert kinds == [
        (date(2020, 10, 9), study.FEWER_ORANGES),
        (date(2020, 11, 10), None),
        (date(2020, 12, 10), study.MORE_ORANGES),
    ]


def test_a_sugar_reports_new_year_is_compared_with_the_report_befores_newest() -> None:
    # given a November report on 2020/21, and a May report adding 2021/22 and revising 2020/21
    rows = [
        (date(2020, 11, 19), "2020/21", 188.0),
        (date(2021, 5, 20), "2020/21", 186.0),
        (date(2021, 5, 20), "2021/22", 184.0),
        (date(2021, 11, 18), "2021/22", 185.5),
    ]

    # when each report's forecast is set against the one before
    changes = study.sugar_forecasts(rows)

    # then May's new year is read against November's 2020/21, and November's against May's 2021/22
    assert changes == [(date(2021, 5, 20), 184.0, 188.0), (date(2021, 11, 18), 185.5, 184.0)]


def test_only_landfalls_in_florida_are_kept(tmp_path) -> None:  # type: ignore[no-untyped-def]
    # given one landfall in Florida's panhandle and one in Alabama, west of the Perdido
    (tmp_path / study.HURRICANES).write_text(
        "day,time,kind,storm,knots,lat,lon\n"
        "2018-10-10,17:30,landfall,Michael,140,30.0,-85.5\n"
        "2020-09-16,09:45,landfall,Sally,90,30.3,-87.7\n"
    )
    (tmp_path / study.ORANGE_FORECASTS).write_text("day,season,forecast_mboxes,definition\n")
    (tmp_path / study.SUGAR_REPORTS).write_text("day,marketing_year,production_mmt\n")
    (tmp_path / study.FLORIDA_FREEZES).write_text("day,time,kind,counties\n")

    # when the events are read
    events = study.soft_events(tmp_path)

    # then only Michael is orange juice's, at its UTC minute
    assert [(at, kind, word) for at, kind, word in events["OJ"]] == [
        (datetime(2018, 10, 10, 17, 30, tzinfo=UTC), study.LANDFALL, "Michael")
    ]
    assert time(12, 0) == study.REPORT_HOUR


def test_the_first_forecast_under_a_new_definition_has_no_kind(tmp_path) -> None:  # type: ignore[no-untyped-def]
    # given July 2006 without Temples, October 2006 with them (higher) and November lower
    (tmp_path / study.ORANGE_FORECASTS).write_text(
        "day,season,forecast_mboxes,definition\n"
        "2006-07-12,2005-06,147.0,without Temples\n"
        "2006-10-12,2006-07,135.0,with Temples\n"
        "2006-11-09,2006-07,130.0,with Temples\n"
    )
    (tmp_path / study.HURRICANES).write_text("day,time,kind,storm,knots,lat,lon\n")
    (tmp_path / study.SUGAR_REPORTS).write_text("day,marketing_year,production_mmt\n")
    (tmp_path / study.FLORIDA_FREEZES).write_text("day,time,kind,counties\n")

    # when the events are read
    events = study.soft_events(tmp_path)

    # then October is not read against a July counted another way; November is fewer oranges
    assert [kind for _, kind, _ in events["OJ"]] == [None, study.FEWER_ORANGES]
