"""Step 66, day by day (docs/steps/day-by-day.md): each kind counted by the day made and decided."""

import json
import re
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

    # then each kind, and all together before them, has a button and its first chart; with 1
    # known, a kind's second is a sentence
    assert html.count("<button") == 3 and html.count("<svg") == 3
    assert html.count("data-t-html='chart.few_table'") == 2
    assert f"data-t-html-args='{escape(json.dumps({'n': 1}))}'" in html


def test_all_together_counts_every_kind_by_the_day_made_and_gives_no_score() -> None:
    # given 40 decided news guesses, a report-day call, a void and an oil guess of no kind here
    news = [_row("2026-11-23", "2026-11-30", "came true") for _ in range(40)]
    news += [_row("2026-11-24", "2026-12-01", "void")]
    calls = [_row("2026-11-23", "2026-11-23", "did not")]
    oil = [_row("2026-11-24", "2026-12-30", "")]

    # when the section is written
    html = cli.day_section([("news", news), ("report_day", calls)], oil)

    # then all together comes first, its bars adding the kinds and the oil guess, the void left
    # out and named, with no second chart and no share, though a kind's own 40 draw theirs
    first = html[html.index("<section") : html.index("</section>")]
    assert html.index("data-kind='all'") < html.index("data-kind='news'")
    assert "<tr><td>2026-11-23</td><td>40</td><td>1</td><td>0</td></tr>" in first
    assert "<tr><td>2026-11-24</td><td>0</td><td>0</td><td>1</td></tr>" in first
    assert "chart.voided" in first and first.count("<svg") == 1
    assert not re.search(r"chart\.(by_known|few_table|known_none|of|percent|share)", first)
    assert "chart.by_known" in html


def test_the_second_chart_is_drawn_from_30_known_with_its_first_and_last_day_named() -> None:
    # given 29 decided rows over two days, then one more on a third day (step 102)
    rows = [_row("2026-11-23", "2026-11-30", "came true") for _ in range(20)]
    rows += [_row("2026-11-24", "2026-12-01", "did not") for _ in range(9)]
    more = [*rows, _row("2026-11-25", "2026-12-02", "came true")]

    # when the charts are drawn for each
    few, enough = cli.day_charts("news", rows), cli.day_charts("news", more)

    # then 29 draw only the first chart and the sentence, and 30 draw both, naming 11-30 and 12-02
    assert few.count("<svg") == 1 and "chart.few_table" in few
    assert enough.count("<svg") == 2 and "chart.few_table" not in enough
    second = enough[enough.rindex("<svg") :]
    assert ">11-30</text>" in second and ">12-02</text>" in second
    assert few.count("<tr><td>2026-1") == enough.count("<tr><td>2026-1") - 2


def test_one_result_among_many_waiting_still_shows_and_waiting_is_an_outline() -> None:
    # given a day with 1 came true and 200 still waiting (step 102)
    rows = [_row("2026-11-23", "2026-11-30", "came true")]
    rows += [_row("2026-11-23", "2026-12-30", "") for _ in range(200)]

    # when its first chart is drawn
    html = cli.day_charts("news", rows)

    # then the result's part is at least 3.5 units tall, on the baseline, under the waiting part
    shown = re.search(
        r"<rect class='true' x='[\d.]+' y='([\d.]+)' width='[\d.]+' height='([\d.]+)'", html
    )
    wait = re.search(r"<rect class='wait' x='[\d.]+' y='([\d.]+)'", html)
    assert shown and wait
    assert float(shown.group(2)) >= 3.5
    assert float(wait.group(1)) < float(shown.group(1))
    assert float(shown.group(1)) + float(shown.group(2)) == 210 - 32 - 1
