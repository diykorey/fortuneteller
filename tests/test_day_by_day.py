"""Step 66, day by day (docs/steps/day-by-day.md): each kind counted by the day made and decided."""

from html import escape

import fortuneteller.__main__ as cli


def _row(stated: str, last: str, grade: str) -> dict[str, str]:
    return {"stated": stated, "first": "2026-01-01", "last": last, "grade": grade}


def test_each_day_s_bar_and_points_count_that_day_s_rows() -> None:
    # given rows made on three days and decided on three others, with void, waiting and graded
    # rows; every row's first day is the same, so a count by it would put all on one day
    rows = [
        _row("2026-11-23", "2026-11-30", "came true"),
        _row("2026-11-23", "2026-11-30", "did not"),
        _row("2026-11-23", "2026-12-07", ""),
        _row("2026-11-24", "2026-12-01", "came true"),
        _row("2026-11-24", "2026-12-01", "void"),
        _row("2026-11-25", "2026-12-02", "did not"),
        _row("2026-11-25", "2026-12-02", "did not"),
    ]

    # when they are counted
    bars, points, void = cli.day_by_day(rows)

    # then each day made has its own bar, void left out, and each day decided its two points
    assert bars == [
        ("2026-11-23", 1, 1, 1),
        ("2026-11-24", 1, 0, 0),
        ("2026-11-25", 0, 2, 0),
    ]
    assert points == [
        ("2026-11-30", 1, 2, 1, 2),
        ("2026-12-01", 1, 1, 2, 3),
        ("2026-12-02", 0, 2, 2, 5),
    ]
    assert void == 1


def test_a_kind_with_no_rows_says_none_yet_and_draws_no_chart() -> None:
    # given a kind with no rows, and one with rows but none decided
    empty = cli.day_charts("food", [])
    waiting = cli.day_charts("long_run", [_row("2026-11-23", "2026-12-23", "")])

    # then the first says so with no chart, and the second draws only its bars
    assert "data-t='chart.none_yet'" in empty and "<svg" not in empty
    assert waiting.count("<svg") == 1 and "data-t-html='chart.known_none'" in waiting


def test_the_section_has_a_switch_button_and_charts_per_kind() -> None:
    # given two kinds with a decided row each
    kinds = [
        ("news", [_row("2026-11-23", "2026-11-30", "came true")]),
        ("report_day", [_row("2026-10-15", "2026-10-15", "did not")]),
    ]

    # when the section is written
    html = cli.day_section(kinds)

    # then each kind has a button and two charts, and the point's counts are on hover
    assert html.count("<button") == 2 and html.count("<svg") == 4
    tip = '{"day": "2026-11-30", "right": 1, "decided": 1, "so_far": 1, "total": 1}'
    assert f"data-t='chart.dot_tip' data-t-args='{escape(tip)}'" in html
