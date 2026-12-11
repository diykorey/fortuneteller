"""Step 67, the UK's food basket (docs/steps/uk-food-basket.md)."""

import json
from datetime import date

import pytest

import fortuneteller.__main__ as cli
from fortuneteller import sources, study


def _jan(values: dict[int, float]) -> list[sources.DailyClosingPrice]:
    return [sources.DailyClosingPrice(date(y, 1, 1), v) for y, v in sorted(values.items())]


def test_a_price_is_joined_forward_by_its_index_and_its_own_prices_are_kept() -> None:
    # given an item's own prices to 2025-01 and an index from 2015 that goes on to 2026-01
    own = _jan({2014: 90.0, 2024: 95.0, 2025: 100.0})
    index = _jan({2015: 50.0, 2024: 55.0, 2025: 60.0, 2026: 66.0})

    # when it is joined
    joined = study.join_forward(own, index)

    # then its own prices are unchanged and 2026 is 100 times the index's rise of a tenth
    assert joined[:3] == own
    assert joined[3].day == date(2026, 1, 1) and abs(joined[3].price - 110.0) < 1e-9
    assert len(joined) == 4


def test_the_join_check_counts_the_same_way_and_a_zero_is_not_the_same() -> None:
    # given ten years where the item and the index agree in 8: one with no change, one apart
    own = {2015 + i: 100.0 + i for i in range(11)}
    own[2017] = own[2016]
    own[2020] = 102.0
    index = {2015 + i: 50.0 + i / 2 for i in range(11)}

    # when it is checked
    same, years, ratio, passed = study.join_check(_jan(own), _jan(index))

    # then the zero year and the fall are not the same: 8 of 10 and the same size pass, at the bar
    assert (same, years) == (8, 10)
    assert ratio is not None and abs(ratio - 1.0) < 1e-9
    assert passed

    # when one more year has no change
    own[2023] = own[2022]
    same, years, ratio, passed = study.join_check(_jan(own), _jan(index))

    # then 7 of 10 fail
    assert (same, years) == (7, 10) and not passed


def test_a_join_too_far_apart_in_size_fails_though_every_year_agrees() -> None:
    # given an item that doubled while its index rose a tenth, each year the same way
    own = _jan({2015 + i: 100.0 * 2 ** (i / 10) for i in range(11)})
    index = _jan({2015 + i: 100.0 + i for i in range(11)})

    # when it is checked
    same, years, ratio, passed = study.join_check(own, index)

    # then all ten agree but the ratio is past 4/3
    assert (same, years) == (10, 10) and ratio is not None and ratio > 4 / 3 and not passed


def test_rpi_food_s_spans_take_the_sign_of_their_12_month_change_and_zero_is_left_out() -> None:
    # given 12-month changes each June: up, up, 0.0, down, then up
    changes = [
        sources.DailyClosingPrice(date(2000 + i, 6, 1), c)
        for i, c in enumerate((2.0, 1.0, 0.0, -1.5, 3.0))
    ]

    # when they are made levels and cut into 12-month spans
    levels = study.levels_from_changes(changes)
    spans = study.long_run_months(levels, 12)

    # then four spans move (the 0.0 one is left out): 3 up and 1 down
    assert (spans.up, spans.down) == (3, 1)


def test_a_uk_line_says_pounds_and_where_its_price_was_carried_forward_from() -> None:
    # given milk joined forward to October 2026 and lamb whose join failed
    base = {
        "verdict": "doesn't hold",
        "now": "up",
        "up": 30,
        "down": 16,
        "right": 22,
        "called": 37,
        "first": "1971-01-01",
    }
    milk = base | {"market": "UK: Milk, a pint", "latest": "2026-10-01", "price": 68.0}
    lamb = base | {
        "market": "UK: Lamb loin chops, a kilo",
        "latest": "2025-01-01",
        "price": 1650.0,
        "verdict": "too few",
    }
    meta = {
        "UK: Milk, a pint": {
            "currency": "£",
            "joined_by": "Whole milk",
            "joined": True,
            "own_last": "2025-01-01",
        },
        "UK: Lamb loin chops, a kilo": {
            "currency": "£",
            "joined_by": "Lamb and goat",
            "joined": False,
            "own_last": "2025-01-01",
        },
    }

    # when their lines are written
    milk_line, lamb_line = cli.basket([milk, lamb], [], date(2026, 12, 1), meta)

    # then milk is in pounds and carried forward; lamb has no forecast and says why
    assert cli.line_words("en", milk_line).startswith(
        "Milk, a pint: £0.68 in October 2026, carried forward from January 2025 by ONS's index"
        " for whole milk. No forecast:"
    )
    assert cli.line_words("en", lamb_line).startswith(
        "Lamb loin chops, a kilo: £16.50 in January 2025. No forecast: ONS stopped publishing"
    )
    assert "row" not in lamb_line


def test_a_failed_join_never_states_a_forecast_even_where_its_own_past_holds() -> None:
    # given an item whose own prices hold up but whose join failed
    run = {
        "market": "UK: Bananas, a kilo",
        "verdict": "holds",
        "now": "up",
        "up": 40,
        "down": 10,
        "right": 35,
        "called": 45,
        "first": "1971-01-01",
        "latest": "2025-01-01",
        "price": 110.0,
    }
    meta = {
        run["market"]: {
            "currency": "£",
            "joined_by": "Fresh or chilled fruit",
            "joined": False,
            "own_last": "2025-01-01",
        }
    }

    # when its line is written
    (line,) = cli.basket([run], [], date(2026, 12, 1), meta)

    # then it keeps nothing
    assert "row" not in line and "No forecast" in cli.line_words("en", line)


def test_ons_months_are_read_oldest_first_and_an_empty_month_left_out() -> None:
    # given ONS's page with an empty month
    payload = json.dumps(
        {
            "months": [
                {"date": "1971 FEB", "value": "12.5"},
                {"date": "1971 JAN", "value": "12.0"},
                {"date": "1971 MAR", "value": ""},
            ]
        }
    ).encode()

    # when it is read
    months = sources.parse_ons_months(payload)

    # then two months, January first
    assert [(m.day, m.price) for m in months] == [
        (date(1971, 1, 1), 12.0),
        (date(1971, 2, 1), 12.5),
    ]


def test_a_series_ons_does_not_answer_leaves_out_only_its_items(
    capsys: pytest.CaptureFixture[str],
) -> None:
    # given ONS answering every series but the bananas' price
    page = json.dumps(
        {"months": [{"date": f"{y} JAN", "value": str(100 + y - 2000)} for y in range(2000, 2026)]}
    ).encode()

    def fetch(cdid: str) -> bytes:
        if cdid == "CZMV":
            raise sources.OnsError("ONS CZMV: HTTPError")
        return page

    # when the UK's food is built
    food, _ = cli.uk_food(fetch)

    # then bananas alone are left out and named, and every other item and RPI food stay
    assert "UK: Bananas, a kilo" not in food
    assert len(food) == len(study.UK_FOOD_SERIES)
    assert "food basket: UK: Bananas, a kilo: ONS CZMV: HTTPError" in capsys.readouterr().err
