"""Step 73, Switzerland's food basket (docs/steps/swiss-food-basket.md)."""

import json
from datetime import date

import pytest

import fortuneteller.__main__ as cli
from fortuneteller import sources, study

EU_MONTHS = [f"{y}-{m:02d}" for y in range(2004, 2027) for m in range(1, 13)][11:-2]
OECD_MONTHS = [f"{y}-{m:02d}" for y in range(1955, 2026) for m in range(1, 13)]
NAME = study.SWISS_FOOD[2]


def _level(month: str) -> float:
    """A made-up food index rising 2% a year, falling in the January of each third year."""
    y, m = int(month[:4]), int(month[5:])
    return 100.0 * 1.02 ** (y - 1955 + (m - 1) / 12) * (0.97 if y % 3 == 0 else 1.0)


def _eurostat(codes: list[str], scale: float = 0.94) -> bytes:
    kinds = {c: i for i, c in enumerate(codes)}
    values = {
        str(kinds[c] * len(EU_MONTHS) + t): round(_level(m) * scale, 3)
        for c in codes
        for t, m in enumerate(EU_MONTHS)
    }
    return json.dumps(
        {
            "id": ["freq", "unit", "coicop18", "geo", "time"],
            "size": [1, 1, len(kinds), 1, len(EU_MONTHS)],
            "value": values,
            "dimension": {
                "coicop18": {"category": {"index": kinds}},
                "time": {"category": {"index": {m: i for i, m in enumerate(EU_MONTHS)}}},
            },
        }
    ).encode()


def _oecd(key: str) -> bytes:
    rows = "".join(f"{m},{_level(m):.3f}\n" for m in OECD_MONTHS)
    return ("TIME_PERIOD,OBS_VALUE\n" + rows).encode()


ALL = ["CP01", *(code for code, _ in study.GERMANY_KINDS)]


def test_the_oecd_index_is_carried_on_by_eurostats_and_the_kinds_added() -> None:
    # given the OECD's index to 2025-12 and Eurostat's, 0.94 of it, to 2026-10
    # when Switzerland's food is built
    food, meta = cli.swiss_food(_oecd, lambda geo: _eurostat(ALL))

    # then the line is joined, runs to 2026-10 and is priced on from December 2025
    assert meta[NAME]["joined"] is True and meta[NAME]["join"].startswith("10 of 10")
    assert food[NAME][-1].day == date(2026, 10, 1)
    dec = next(c.price for c in food[NAME] if c.day == date(2025, 12, 1))
    assert food[NAME][-1].price == pytest.approx(dec * _level("2026-10") / _level("2025-12"), 1e-4)
    # and the nine kinds are there, each with its year's change
    kinds = [k for k in food if k != NAME]
    assert len(kinds) == 9 and all(k.startswith(study.SWISS) for k in kinds)
    assert "change" in meta[study.SWISS + "Meat"]


def test_eurostat_failing_leaves_the_kinds_out_and_no_forecast_named(
    capsys: pytest.CaptureFixture[str],
) -> None:
    # given Eurostat not answering
    def fail(geo: str) -> bytes:
        raise sources.EurostatError("Eurostat: TimeoutError")

    # when Switzerland's food is built and its line written
    food, meta = cli.swiss_food(_oecd, fail)
    run = study.long_run_months(food[NAME], 12)
    line = {
        "market": NAME,
        "latest": "2025-12-01",
        "price": food[NAME][-1].price,
        "verdict": run.verdict,
        "up": run.up,
        "down": run.down,
        "right": run.right,
        "called": run.called,
        **meta[NAME],
    }
    words = cli.basket_words(line)

    # then only the whole line, ending 2025-12, saying it has no forecast and why
    assert list(food) == [NAME] and food[NAME][-1].day == date(2025, 12, 1)
    assert "No forecast: the older series stopped in December 2025" in words
    assert "could not be read today" in words
    assert "Switzerland, Eurostat" in capsys.readouterr().err


def test_the_oecd_failing_leaves_the_whole_line_out_and_the_kinds_stay() -> None:
    # given the OECD failing
    def fail(key: str) -> bytes:
        raise sources.OecdError("OECD: TimeoutError")

    # when Switzerland's food is built
    food, _ = cli.swiss_food(fail, lambda geo: _eurostat(ALL))

    # then the nine kinds, and no whole line
    assert NAME not in food and len(food) == 9


def test_a_failed_join_gives_no_forecast_and_says_why() -> None:
    # given Eurostat's whole index going against the OECD's every year
    def against(geo: str) -> bytes:
        payload = json.loads(_eurostat(ALL))
        for t, m in enumerate(EU_MONTHS):
            payload["value"][str(t)] = round(1000.0 / _level(m), 3)
        return json.dumps(payload).encode()

    # when Switzerland's food is built
    food, meta = cli.swiss_food(_oecd, against)

    # then no join, the line ends with the OECD's, and its words say why
    assert meta[NAME]["joined"] is False and food[NAME][-1].day == date(2025, 12, 1)
    line = {
        "market": NAME,
        "latest": "2025-12-01",
        "price": 1.0,
        "verdict": "holds up",
        "up": 1,
        "down": 0,
        "right": 1,
        "called": 1,
        **meta[NAME],
    }
    assert "does not follow it closely enough" in cli.basket_words(line)
