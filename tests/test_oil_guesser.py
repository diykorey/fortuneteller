"""Step 76 (docs/steps/oil-expert.md): the oil guesser and its brief."""

import json
from datetime import UTC, date, datetime
from pathlib import Path

import pytest

from fortuneteller import __main__ as cli
from fortuneteller import sources

FRIDAY = date(2026, 11, 20)


def _page(weeks: dict[date, int]) -> bytes:
    """A weekly series' history page as EIA writes it: a row a month, each week's end and its
    value in thousands of barrels, the month's empty cells kept."""
    months: dict[tuple[int, int], list[date]] = {}
    for day in sorted(weeks):
        months.setdefault((day.year, day.month), []).append(day)
    rows = []
    for (year, month), days in months.items():
        cells = "".join(
            f"<td class='B5'>{d:%m/%d}&nbsp;</td>\n<td class='B3'>{weeks[d]:,}&nbsp;&nbsp;</td>\n"
            for d in days
        )
        empty = "<td class='B5'>&nbsp;</td>\n<td class='B3'>&nbsp;&nbsp;</td>\n" * (5 - len(days))
        rows.append(
            f"<tr>\n<td class='B6'>&nbsp;&nbsp;{year}-{date(year, month, 1):%b}</td>\n"
            f"{cells}{empty}</tr>"
        )
    return ("<table><tbody>" + "\n".join(rows) + "</tbody></table>").encode()


NOW, BEFORE, YEAR = date(2026, 11, 27), date(2026, 11, 20), date(2025, 11, 28)
SERIES = {
    "WCESTUS1": _page({YEAR: 427_503, BEFORE: 418_906, NOW: 422_194}),
    "WGTSTUS1": _page({YEAR: 214_422, BEFORE: 217_682, NOW: 218_820}),
    "WDISTUS1": _page({YEAR: 114_286, BEFORE: 105_616, NOW: 106_809}),
}


def test_a_weekly_series_page_is_read_into_its_weeks() -> None:
    # given two months, the second with empty cells
    page = _page(
        {date(2026, 11, 20): 418_906, date(2026, 11, 27): 422_194, date(2026, 12, 4): 424_555}
    )

    # when
    weeks = sources.parse_eia_series(page)

    # then
    assert weeks == {
        date(2026, 11, 20): 418.906,
        date(2026, 11, 27): 422.194,
        date(2026, 12, 4): 424.555,
    }


def test_eias_three_series_give_table_1s_rows() -> None:
    # when
    now, before, year, rows = sources.eia_stocks(SERIES.__getitem__)

    # then
    assert (now, before, year) == (NOW, BEFORE, YEAR)
    assert [(r.name, r.now, r.week_before, r.year_before) for r in rows] == [
        ("Commercial (Excluding SPR)", 422.194, 418.906, 427.503),
        ("Total Motor Gasoline", 218.82, 217.682, 214.422),
        ("Distillate Fuel Oil", 106.809, 105.616, 114.286),
    ]


def test_series_ending_on_different_weeks_are_refused() -> None:
    # given petrol a week behind crude
    behind = {**SERIES, "WGTSTUS1": _page({YEAR: 214_422, BEFORE: 217_682})}

    # when, then
    with pytest.raises(sources.EiaError, match="Total Motor Gasoline"):
        sources.eia_stocks(behind.__getitem__)


def test_a_page_with_no_weeks_is_refused() -> None:
    # when, then
    with pytest.raises(sources.EiaError, match="not a weekly series"):
        sources.parse_eia_series(b"<html>Access Restricted</html>")


def test_the_headline_filter_keeps_opec_and_drops_a_bank_and_soil() -> None:
    # given
    lines = "\n".join(
        [
            "2026-11-20 14:00 GMT | Markets | OPEC+ Agrees to Hold Output | Saudi-led group | https://a",
            "2026-11-20 13:00 GMT | Markets | JPMorgan Beats Estimates | Bank profit rises | https://b",
            "2026-11-20 12:00 GMT | Economics | Farmers Test Soil | Crop yields | https://c",
        ]
    )

    # when
    kept = cli.oil_headlines(lines)

    # then
    assert kept.splitlines() == [lines.splitlines()[0]]


def test_a_failed_eia_call_reads_not_available_and_is_named(
    capsys: pytest.CaptureFixture[str],
) -> None:
    # when, with EIA refused as in every test
    brief = cli.oil_brief(FRIDAY, lambda market: [], [], {}, "")

    # then
    assert "US stocks (EIA's weekly report, table 1):\n(not available today)" in brief
    assert "guess: oil: EIA: not asked in tests" in capsys.readouterr().err


def test_the_brief_holds_eias_rows_and_the_closes_before_today() -> None:
    # given closes through the evening's own day, which the brief must not show
    closes = [
        sources.DailyClosingPrice(day=date(2026, 11, d), price=60.0 + d) for d in range(17, 21)
    ]

    # when
    brief = cli.oil_brief(FRIDAY, lambda market: closes, [], {}, "", SERIES.__getitem__)

    # then
    assert "Crude oil, without the government's emergency reserve: 422.194" in brief
    assert "BRN, last 21 closes: 11-17 77.00, 11-18 78.00, 11-19 79.00" in brief
    assert "11-20 80.00" not in brief


def test_the_prompt_holds_the_brief_and_only_the_three_markets() -> None:
    # when
    prompt = cli.oil_prompt(FRIDAY, [], "", "BRN: week 50 in 100\nDAX: week 55 in 100", "BRIEF", "")

    # then
    markets = prompt.split("Markets (use the code before the colon exactly):")[1].split("Guesses")[
        0
    ]
    assert "BRIEF" in prompt and "up to 3 guesses" in prompt
    assert [line.split(":")[0] for line in markets.strip().splitlines()] == ["BRN", "UGA", "XLE"]
    assert "DAX" not in prompt and "BRN: week 50 in 100" in prompt


def _g(market: str, end: str) -> dict[str, str]:
    return {
        "market": market,
        "direction": "up",
        "end": end,
        "statement": f"{market} will be higher on {end} than tonight.",
        "reasoning": "US crude stocks fell by three million barrels last week while refineries ran"
        " hard, and the brief's base rate of 52 in 100 is beaten by that draw.",
        "tag": "oil supply",
        "confidence": "low",
        "source": "https://example.com/oil",
    }


def test_another_market_is_dropped_and_at_most_three_kept() -> None:
    # given five guesses, one on the DAX
    answer = json.dumps(
        [
            _g("DAX", "2026-12-18"),
            _g("BRN", "2026-12-18"),
            _g("UGA", "2026-12-18"),
            _g("XLE", "2026-12-18"),
            _g("BRN", "2027-03-19"),
        ]
    )

    # when
    kept, dropped = cli.keep_guesses(
        answer, [], FRIDAY, "0", "oil", "oil-1", None, cli.OIL_MARKETS, cli.OIL_MOST
    )

    # then
    assert [(r["market"], r["guesser"], r["prompt"]) for r in kept] == [
        ("BRN", "oil", "oil-1"),
        ("UGA", "oil", "oil-1"),
        ("XLE", "oil", "oil-1"),
    ]
    assert "a market not this guesser's" in dropped[0] and "more than 3" in dropped[1]


def test_the_evening_saves_the_oil_prompt_and_keeps_its_guess(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    # given a model that guesses only for the oil prompt
    def model(prompt: str, web: bool) -> str:
        return json.dumps([_g("BRN", "2026-12-18")]) if "oil facts" in prompt else "[]"

    monkeypatch.setattr(cli, "_run_model", model)
    monkeypatch.setattr(cli, "_now", lambda: datetime(2026, 11, 20, 19, tzinfo=UTC))
    monkeypatch.setattr(cli.settings, "scoreboard_dir", tmp_path / "scoreboard")

    # when
    code = cli.main(["guess"])

    # then
    rows = cli._read_rows(tmp_path / "predicts" / "our-guesses.csv")
    assert code == 0
    assert [(r["market"], r["guesser"], r["prompt"]) for r in rows] == [("BRN", "oil", "oil-1")]
    assert "(not available today)" in (tmp_path / "oil-prompts" / "2026-11-20.txt").read_text()


def test_only_the_opec_answers_that_hold_reach_the_brief() -> None:
    # given one OPEC answer that holds and one of another flow
    data = {
        "holds": [
            {"flow": "opec", "kind": "oil up", "say": "After an OPEC+ decision, Brent up."},
            {"flow": "nfp", "kind": "above", "say": "After a jobs report, yields up."},
        ]
    }

    # when
    brief = cli.oil_brief(FRIDAY, lambda market: [], [], data, "")

    # then
    assert "After an OPEC+ decision, Brent up." in brief and "jobs report" not in brief
