"""Step 72, Germany's kinds of food (docs/steps/germany-foods.md)."""

import json
from datetime import date

import pytest

import fortuneteller.__main__ as cli
from fortuneteller import sources, study

MONTHS = [f"{y}-{m:02d}" for y in range(1996, 2027) for m in range(1, 13)][:370]


def _reply(codes: dict[str, float]) -> bytes:
    """A reply in Eurostat's JSON shape: one country, one unit, ``codes`` rising 0.2% a month
    from their start, and a code with no values."""
    kinds = {"CP011": 0, **{c: i + 1 for i, c in enumerate(codes)}, "CP0199": len(codes) + 1}
    values = {}
    for code, start in codes.items():
        for t in range(len(MONTHS)):
            values[str(kinds[code] * len(MONTHS) + t)] = round(start * 1.002**t, 3)
    return json.dumps(
        {
            "id": ["freq", "unit", "coicop18", "geo", "time"],
            "size": [1, 1, len(kinds), 1, len(MONTHS)],
            "value": values,
            "dimension": {
                "coicop18": {"category": {"index": kinds}},
                "time": {"category": {"index": {m: i for i, m in enumerate(MONTHS)}}},
            },
        }
    ).encode()


def test_eurostat_months_are_read_by_code_oldest_first() -> None:
    # given a reply holding two kinds of food and a code with no values
    payload = _reply({"CP0111": 50.0, "CP0117": 40.0})

    # when the kinds asked for are read
    got = sources.parse_eurostat_months(payload, ["CP0111", "CP0117", "CP0199", "CP0113"])

    # then the two with values, each its 370 months from 1996-01, and none for the rest
    assert sorted(got) == ["CP0111", "CP0117"]
    assert got["CP0117"][0] == sources.DailyClosingPrice(date(1996, 1, 1), 40.0)
    assert got["CP0117"][-1].day == date(2026, 10, 1) and len(got["CP0117"]) == 370


def test_a_reply_that_is_not_eurostats_is_an_error() -> None:
    # given a page that is not Eurostat's JSON
    # when it is read, then it fails
    with pytest.raises(sources.EurostatError):
        sources.parse_eurostat_months(b"<html>busy</html>", ["CP0111"])


def test_the_nine_kinds_are_too_few_with_the_years_change_and_food_as_a_whole_stays() -> None:
    # given Eurostat answering for all nine kinds and the whole-food sources failing
    payload = _reply({code: 50.0 for code, _ in study.GERMANY_KINDS})

    def fail(key: str) -> bytes:
        raise sources.OecdError("OECD: TimeoutError")

    # when Germany's food is built and the vegetables' line written
    food, meta = cli.germany_food(fail, fail, lambda geo: payload)
    name = study.GERMANY + "Vegetables, potatoes, beans and lentils"
    run = study.long_run_months(food[name], 12)
    line = {
        "market": name,
        "latest": "2026-10-01",
        "price": food[name][-1].price,
        "verdict": run.verdict,
        "up": run.up,
        "down": run.down,
        "right": run.right,
        "called": run.called,
        **meta[name],
    }

    # then all nine are there, each too few on 25 called, and the line says so with its change
    assert sorted(food) == sorted(study.GERMANY + n for _, n in study.GERMANY_KINDS)
    assert (run.verdict, run.called) == ("too few", 25)
    assert cli.basket_words(line) == (
        "Vegetables, potatoes, beans and lentils: up 2.4% over the 12 months to October 2026. No"
        " forecast: only 25 past years could be tested, and 30 are needed. Its prices rose in"
        " 30 of 30 past years."
    )


def test_eurostat_failing_leaves_the_kinds_out_and_names_it(
    capsys: pytest.CaptureFixture[str],
) -> None:
    # given the whole-food sources failing and Eurostat refused, as in every test
    def fail(key: str) -> bytes:
        raise sources.OecdError("OECD: TimeoutError")

    # when Germany's food is built
    food, _ = cli.germany_food(fail, fail)

    # then no kind is there, and Eurostat's failure is named
    assert food == {}
    assert "Germany's kinds of food: Eurostat: not asked in tests" in capsys.readouterr().err
