"""Step 74, China's food basket (docs/steps/china-food-basket.md)."""

from datetime import date

import pytest

import fortuneteller.__main__ as cli
from fortuneteller import sources, study

MONTHS = [f"{y}-{m:02d}" for y in range(1993, 2027) for m in range(1, 13)][:406]
NAME = study.CHINA_FOOD[1]


def _oecd(key: str) -> bytes:
    if key == study.CHINA_FOOD_YEAR:
        raise sources.OecdError("OECD: TimeoutError")
    rows = "".join(f"{m},{100 * 1.02 ** (i / 12):.4f}\n" for i, m in enumerate(MONTHS))
    return ("TIME_PERIOD,OBS_VALUE\n" + rows).encode()


def test_the_oecd_index_is_one_line_too_few_with_its_years_change() -> None:
    # given 406 months of the OECD's index from 1993-01, rising 2% a year, and no published figure
    # when China's food is built and its line written
    food, meta = cli.china_food(_oecd)
    run = study.long_run_months(food[NAME], 12)
    line = {
        "market": NAME,
        "latest": "2026-10-01",
        "price": food[NAME][-1].price,
        "verdict": run.verdict,
        "now": run.now,
        "up": run.up,
        "down": run.down,
        "right": run.right,
        "called": run.called,
        **meta[NAME],
    }

    # then one line to 2026-10, too few on 28 called, up 2.0% over the year, no forecast
    assert list(food) == [NAME] and food[NAME][-1].day == date(2026, 10, 1)
    assert (run.verdict, run.called) == ("too few", 28)
    assert cli.basket_words(line) == (
        "Food (CPI): up 2.0% over the 12 months to October 2026. No forecast: only 28 past"
        " years could be tested, and 30 are needed. It rose in 33 of 33 past years."
    )


def test_the_oecd_failing_leaves_china_out_and_names_it(
    capsys: pytest.CaptureFixture[str],
) -> None:
    # given the OECD failing
    def fail(key: str) -> bytes:
        raise sources.OecdError("OECD: TimeoutError")

    # when China's food is built
    food, meta = cli.china_food(fail)

    # then nothing, and China named on stderr
    assert food == {} and meta == {}
    assert "China: Food (CPI): OECD: TimeoutError" in capsys.readouterr().err


def test_the_change_is_chinas_published_one_for_the_same_month() -> None:
    # given the index rising 2% a year and China's published change for 2026-10 at -2.9%
    def fetch(key: str) -> bytes:
        if key == study.CHINA_FOOD_YEAR:
            return b"TIME_PERIOD,OBS_VALUE\n2026-09,-1.7\n2026-10,-2.9\n"
        return _oecd(key)

    # when China's food is built
    _, meta = cli.china_food(fetch)

    # then the line carries China's published figure
    assert meta[NAME] == {"change": -2.9}


def test_a_published_figure_for_another_month_is_not_used() -> None:
    # given China's published change ending a month before the index
    def fetch(key: str) -> bytes:
        if key == study.CHINA_FOOD_YEAR:
            return b"TIME_PERIOD,OBS_VALUE\n2026-09,-1.7\n"
        return _oecd(key)

    # when China's food is built
    _, meta = cli.china_food(fetch)

    # then the index's own change, worked out
    assert meta[NAME]["change"] == pytest.approx(2.0, abs=0.05)
