"""Step 88, shop prices after world prices (docs/steps/shop-after-world.md)."""

import json
from datetime import date
from pathlib import Path

import pytest

import fortuneteller.__main__ as cli
from fortuneteller import sources, study


def _months(first: str, values: list[float | None]) -> dict[date, float]:
    start = date.fromisoformat(first + "-01")
    return {study.months_on(start, i): v for i, v in enumerate(values) if v is not None}


def test_the_years_count_back_from_the_shop_series_latest_month_without_overlap() -> None:
    # given a world price from 2001-01 and a shop price from 2002-03 to 2005-10
    world = _months("2001-01", [1.0 + i for i in range(60)])
    shop = _months("2002-03", [10.0 + i for i in range(44)])

    # when the years are counted
    years = study.shop_years(world, shop)

    # then each M is 12 months before the next, back from 2004-10 to the earliest whose four
    # months both series have
    assert [y.month for y in years] == [date(2002, 10, 1), date(2003, 10, 1), date(2004, 10, 1)]
    assert years[0].world == (world[date(2001, 10, 1)], world[date(2002, 10, 1)])
    assert years[0].shop == (shop[date(2002, 10, 1)], shop[date(2003, 10, 1)])


def test_a_year_touching_a_missing_month_is_left_out_and_counted() -> None:
    # given FRED's "." for one shop month, read as FRED's reply is read
    payload = json.dumps(
        {
            "observations": [
                {"date": f"{2000 + i // 12}-{i % 12 + 1:02d}-01", "value": "." if i == 35 else "5"}
                for i in range(48)
            ]
        }
    ).encode()
    shop = dict(sources.parse_series(payload))
    world = _months("1999-01", [1.0 + i for i in range(60)])

    # when the years are counted and graded
    years = study.shop_years(world, shop)
    right, graded, always, _, _ = study.shop_verdict(years)

    # then the two years whose months include 2002-12 are left out, not read as a zero
    assert [y.month for y in years if y.right is None] == [date(2001, 12, 1), date(2002, 12, 1)]
    assert graded == len(years) - 2 == 1 and right == always == 0


def test_an_equal_world_price_guesses_down_and_an_unchanged_shop_price_is_wrong() -> None:
    # given three years: world flat and shop down, world up and shop flat, world down and shop up
    world = _months("2000-01", [5.0] * 13 + [None] * 11 + [6.0] + [None] * 11 + [4.0] + [4.0] * 12)
    shop = _months(
        "2001-01", [9.0] + [None] * 11 + [8.0] + [None] * 11 + [8.0] + [None] * 11 + [9.0]
    )

    # when the years are graded
    years = study.shop_years(world, shop)

    # then down is right on a fall, up is wrong on no change, and down is wrong on a rise
    assert [(y.guess, y.right, y.always_up_right) for y in years] == [
        ("down", True, False),
        ("up", False, False),
        ("down", False, True),
    ]


@pytest.mark.parametrize(
    ("right", "always", "graded", "verdict"),
    [
        (29, 25, 29, "too few"),
        (23, 20, 31, "holds"),
        (23, 21, 31, "does not hold"),
        (22, 10, 31, "does not hold"),
    ],
)
def test_a_pair_holds_with_30_years_a_chance_under_001_and_3_more_than_always_up(
    right: int, always: int, graded: int, verdict: str
) -> None:
    # given graded years with that many right and that many rises
    years = [
        study.ShopYear(date(2000 + i, 10, 1), (1, 2), (1, 2), "up", i < right, i < always)
        for i in range(graded)
    ]

    # when the verdict is given
    got = study.shop_verdict(years)

    # then it follows the three bars
    assert got[0] == right and got[1] == graded and got[2] == always and got[4] == verdict


def test_the_guess_for_the_year_ahead_reads_the_world_price_up_to_the_anchor() -> None:
    # given a world price that fell over the year to the shop series' latest month
    world = _months("2000-01", [10.0 - i * 0.1 for i in range(40)])
    shop = _months("2000-01", [1.0] * 34)

    # when the guess ahead is read
    ahead = study.shop_ahead(world, shop)

    # then it is down, from 2001-10 to 2002-10
    assert ahead is not None and ahead.guess == "down" and ahead.month == date(2002, 10, 1)


def _reply(folder: Path, series_id: str, title: str, adjustment: str = "NSA") -> None:
    info = {
        "seriess": [{"title": title, "units": "Index", "seasonal_adjustment_short": adjustment}]
    }
    (folder / f"{series_id}.info.json").write_text(json.dumps(info))
    observations = [
        {"date": f"{2000 + i // 12}-{i % 12 + 1:02d}-01", "value": str(1 + i)} for i in range(48)
    ]
    (folder / f"{series_id}.json").write_text(json.dumps({"observations": observations}))


def test_a_series_that_is_not_the_one_named_stops_the_run(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    # given saved replies where the candy index is seasonally adjusted
    for pair in study.SHOP_PAIRS:
        _reply(tmp_path, pair.world, f"Global price of {pair.world_title}")
        _reply(tmp_path, pair.shop, pair.shop_title, "SA" if pair.name == "chocolate" else "NSA")

    # when the command reads them
    code = cli.main(["shop-after-world", "--replies", str(tmp_path)])

    # then it stops at the candy index, before printing a year
    out = capsys.readouterr()
    assert code == 1 and "CUUR0000SEFR02 is not Candy and Chewing Gum, NSA" in out.err
    assert "  M " not in out.out
