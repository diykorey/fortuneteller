"""Step 75 (docs/steps/usda-food-forecasts.md): ERS's food forecasts graded a year ahead."""

from datetime import date
from pathlib import Path

import pytest

from fortuneteller import __main__ as cli
from fortuneteller import sources, study

HEAD = (
    "Consumer Price Index item,Month of forecast,Year of forecast,Year being forecast,"
    "Attribute,Forecast percent change\n"
)


def _forecast_rows(rows: list[tuple[str, int, int, int, str, float]]) -> bytes:
    lines = [f'"{g}",{m},{y},{yf},{a},{v}' for g, m, y, yf, a, v in rows]
    return ("﻿" + HEAD + "\n".join(lines) + "\n").encode()


def _changes(rows: list[tuple[str, int, float]]) -> bytes:
    lines = [f'"{g}","{y}",{v}' for g, y, v in rows]
    return ('"Consumer Price Index item","Year","Percent change"\n' + "\n".join(lines)).encode()


def test_a_published_file_is_read_by_its_ranges_and_names_matched() -> None:
    # given a range of 2010, made July 2009, and a prediction interval left aside
    payload = _forecast_rows(
        [
            ("Fresh fruits & vegetables", 7, 2009, 2010, "Lower bound of forecast range", 1.0),
            ("Fresh fruits & vegetables", 7, 2009, 2010, "Upper bound of forecast range", 2.0),
            ("Eggs", 7, 2022, 2023, "Lower bound of prediction interval", -5.0),
            ("Eggs", 7, 2022, 2023, "Upper bound of prediction interval", 9.0),
        ]
    )

    # when
    forecasts = sources.parse_ers_forecasts(payload, "range")

    # then
    assert forecasts == [
        sources.ErsForecast("Fresh fruits and vegetables", date(2009, 7, 1), 2010, 1.0, 2.0, None)
    ]


def test_a_method_file_keeps_its_midpoint() -> None:
    # given
    payload = _forecast_rows(
        [
            ("All food", 11, 2026, 2027, "Lower bound of forecast interval", -0.7),
            ("All food", 11, 2026, 2027, "Midpoint of forecast interval", 3.0),
            ("All food", 11, 2026, 2027, "Upper bound of forecast interval", 6.9),
        ]
    )

    # when
    forecasts = sources.parse_ers_forecasts(payload, "interval")

    # then
    assert forecasts == [sources.ErsForecast("All food", date(2026, 11, 1), 2027, -0.7, 6.9, 3.0)]


def test_the_changes_file_is_read_and_another_file_refused() -> None:
    # given
    payload = _changes([("All food", 2024, 2.3), ("Eggs", 2024, 8.5)])

    # when
    changes = sources.parse_ers_changes(payload)

    # then
    assert changes == {("All food", 2024): 2.3, ("Eggs", 2024): 8.5}
    with pytest.raises(sources.ErsError):
        sources.parse_ers_changes(b"a,b\n1,2\n")


def _f(made: date, year: int, low: float, high: float, mid: float | None = None):
    return sources.ErsForecast("Eggs", made, year, low, high, mid)


def test_the_first_forecast_made_a_year_ahead_is_picked() -> None:
    # given forecasts of 2011 made in July and August 2010 and in January 2011
    forecasts = [
        _f(date(2010, 8, 1), 2011, 0.0, 1.0),
        _f(date(2010, 7, 1), 2011, 2.0, 3.0),
        _f(date(2011, 1, 1), 2011, 4.0, 5.0),
    ]

    # when
    first = study.year_ahead(forecasts)

    # then
    assert first == {("Eggs", 2011): forecasts[1]}


def test_held_counts_both_ends_and_the_way_only_where_it_differs() -> None:
    # given years that mostly rose, so the plain guess is up
    changes = {("Eggs", y): 1.0 for y in range(1974, 2010)}
    changes |= {("Eggs", 2010): 2.0, ("Eggs", 2011): 3.0, ("Eggs", 2012): -1.0, ("Eggs", 2013): 0.0}
    forecasts = [
        _f(date(2009, 7, 1), 2010, 2.0, 3.0),  # held at its low end, way up as the plain guess
        _f(date(2010, 7, 1), 2011, 1.0, 3.0),  # held at its high end
        _f(date(2011, 7, 1), 2012, -2.0, -1.5),  # missed; down where the plain guess said up: right
        _f(date(2012, 7, 1), 2013, -1.0, 0.5, -0.5),  # held; a 0.0 year counts for neither way
    ]

    # when
    (record,) = study.usda_record(forecasts, changes, range(2010, 2014))

    # then
    assert record == study.UsdaRecord("Eggs", held=3, graded=4, right=1, differ=1)


def test_a_group_the_changes_file_does_not_name_is_refused() -> None:
    # given
    forecasts = [sources.ErsForecast("Caviar", date(2009, 7, 1), 2010, 1.0, 2.0, None)]

    # when, then
    with pytest.raises(ValueError, match="Caviar"):
        study.usda_record(forecasts, {("Eggs", 2010): 1.0}, range(2010, 2011))


def test_a_failed_download_leaves_its_record_out_and_names_it(
    capsys: pytest.CaptureFixture[str],
) -> None:
    # given the changes and the published file answering, the method file failing
    published = _forecast_rows(
        [
            ("Eggs", 7, 2009, 2010, "Lower bound of forecast range", 1.0),
            ("Eggs", 7, 2009, 2010, "Upper bound of forecast range", 2.0),
        ]
    )
    replies = {
        sources.ERS_CHANGES: _changes([("Eggs", 2010, 1.5)]),
        sources.ERS_PUBLISHED: published,
    }

    def fetch(path: str) -> bytes:
        if path not in replies:
            raise sources.ErsError("ERS: TimeoutError")
        return replies[path]

    # when
    records = cli.usda_records(fetch)

    # then
    assert records == {"published": [study.UsdaRecord("Eggs", 1, 1, 0, 0)]}
    assert "USDA forecasts: method: ERS: TimeoutError" in capsys.readouterr().err


def _page_files() -> dict[str, bytes]:
    published = _forecast_rows(
        [
            ("All food", 7, 2009, 2010, "Lower bound of forecast range", 1.0),
            ("All food", 7, 2009, 2010, "Upper bound of forecast range", 2.0),
            ("Eggs", 7, 2009, 2010, "Lower bound of forecast range", 1.0),
            ("Eggs", 7, 2009, 2010, "Upper bound of forecast range", 2.0),
        ]
    )
    method = _forecast_rows(
        [
            (g, m, 2026, y, f"{a} of forecast interval", v)
            for g in ("Eggs", "All food")
            for m, y in ((10, 2027), (11, 2026), (11, 2027))
            for a, v in (("Lower bound", -0.7), ("Midpoint", 3.0 + m / 10), ("Upper bound", 6.9))
        ]
        + [
            ("Eggs", 7, 2009, 2010, "Lower bound of forecast interval", 0.0),
            ("Eggs", 7, 2009, 2010, "Upper bound of forecast interval", 3.0),
        ]
    )
    return {
        sources.ERS_CHANGES: _changes([("All food", 2010, 1.5), ("Eggs", 2010, 1.5)]),
        sources.ERS_PUBLISHED: published,
        sources.ERS_METHOD: method,
    }


def test_the_page_shows_next_years_latest_forecast_all_food_first() -> None:
    # given forecasts of 2027 made in October and November 2026, and one of 2026
    files = _page_files()

    # when
    lines = cli.usda_lines(files.__getitem__)

    # then the November forecast of 2027 is shown, all food first, with both records
    assert [cli.line_words("en", line) for line in lines] == [
        "All food: best guess +4.1% in 2027 (range −0.7% to +6.9%)."
        " Narrow range right 1 of 1 years; wide range right 0 of 0.",
        "Eggs: best guess +4.1% in 2027 (range −0.7% to +6.9%)."
        " Narrow range right 1 of 1 years; wide range right 1 of 1.",
    ]


def test_a_failed_file_gives_no_lines_and_names_it(
    capsys: pytest.CaptureFixture[str],
) -> None:
    # given the method file failing
    files = _page_files()
    del files[sources.ERS_METHOD]

    def fetch(path: str) -> bytes:
        if path not in files:
            raise sources.ErsError("ERS: TimeoutError")
        return files[path]

    # when
    lines = cli.usda_lines(fetch)

    # then
    assert lines == []
    assert "USDA forecasts: method: ERS: TimeoutError" in capsys.readouterr().err


def test_the_lines_of_the_last_page_are_kept(tmp_path: Path) -> None:
    # given a page written with one line, one written with none, and no page
    line = {"group": "Eggs", "name": "usda.group.Eggs", "says": [["usda.guess", {"mid": 1}]]}
    (tmp_path / "with.html").write_text(cli.predicts_page({"usda": [line]}))
    (tmp_path / "none.html").write_text(cli.predicts_page({"usda": []}))

    # when
    kept = [cli.kept_usda(tmp_path / f"{name}.html") for name in ("with", "none", "missing")]

    # then
    assert kept == [[line], [], []]
