"""Step 68, Canada's food basket (docs/steps/canada-food-basket.md)."""

import json
from datetime import date

import fortuneteller.__main__ as cli
from fortuneteller import sources, study


def _reply(series: dict[str, list[tuple[str, float | None]]]) -> bytes:
    return json.dumps(
        [
            {
                "status": "SUCCESS",
                "object": {
                    "vectorId": int(v.lstrip("v")),
                    "vectorDataPoint": [{"refPer": d, "value": x} for d, x in months],
                },
            }
            for v, months in series.items()
        ]
        + [{"status": "FAILED", "object": "Vector not found"}]
    ).encode()


def test_statcan_months_are_read_oldest_first_and_an_empty_month_left_out() -> None:
    # given a reply with two series, one month empty, months out of order, and a failed series
    payload = _reply(
        {
            "v1": [("1949-02-01", 12.5), ("1949-01-01", 12.0), ("1949-03-01", None)],
            "v2": [("2026-09-01", 5.5)],
        }
    )

    # when it is read
    got = sources.parse_statcan_vectors(payload)

    # then both series, the first in two months, January first
    assert [(m.day, m.price) for m in got["v1"]] == [
        (date(1949, 1, 1), 12.0),
        (date(1949, 2, 1), 12.5),
    ]
    assert [m.price for m in got["v2"]] == [5.5]
    assert set(got) == {"v1", "v2"}


def test_canada_food_asks_twice_and_names_each_food_with_its_example_or_its_change() -> None:
    # given StatCan's months for milk's index and price, and an index with no product
    milk, _, milk_product, milk_price = next(f for f in study.CANADA_FOOD if f[0] == "Fresh milk")
    _, milk_index, _, _ = next(f for f in study.CANADA_FOOD if f[0] == "Fresh milk")
    ice, ice_index, _, _ = next(f for f in study.CANADA_FOOD if not f[3])
    months = [(f"{2025 + (m >= 12)}-{m % 12 + 1:02d}-01", 100.0 + m) for m in range(22)]
    asked: list[list[tuple[str, int]]] = []

    def fetch(wanted: list[tuple[str, int]]) -> bytes:
        asked.append(wanted)
        return _reply({milk_index: months, ice_index: months, milk_price: [("2026-09-01", 5.5)]})

    # when Canada's foods are read
    food, meta = cli.canada_food(fetch)

    # then two requests, indexes then prices; milk shows its product's price, the other its change
    assert len(asked) == 2
    assert set(food) == {study.CANADA + milk, study.CANADA + ice}
    assert meta[study.CANADA + milk] == {
        "example": milk_product,
        "example_price": 5.5,
        "example_month": "2026-09-01",
    }
    assert meta[study.CANADA + ice] == {"change": round((121 / 109 - 1) * 100, 1)}


def test_a_canada_line_shows_its_example_price_and_the_index_s_forecast() -> None:
    # given fresh milk's index holding up and its example product's price
    run = {
        "market": "Canada: Fresh milk",
        "verdict": "holds",
        "now": "up",
        "up": 60,
        "down": 16,
        "right": 55,
        "called": 71,
        "first": "1949-01-01",
        "latest": "2026-10-01",
        "price": 186.6,
    }
    meta = {
        run["market"]: {
            "example": "Milk, 2 litres",
            "example_price": 5.5,
            "example_month": "2026-09-01",
        }
    }

    # when its line is written
    (line,) = cli.basket([run], [], date(2026, 12, 1), meta)

    # then the product's price, then the forecast over the index's months
    assert cli.line_words("en", line).startswith(
        "Fresh milk: for example milk, 2 litres, $5.50 in September 2026. Likely to cost more in October"
        " 2027 than in October 2026."
    )
    assert "row" in line


def test_canada_food_shows_the_change_when_the_prices_are_not_sent() -> None:
    # given StatCan sending milk's index but refusing the prices, as while it updates their table
    milk, milk_index, _, _ = next(f for f in study.CANADA_FOOD if f[0] == "Fresh milk")
    months = [(f"{2025 + (m >= 12)}-{m % 12 + 1:02d}-01", 100.0 + m) for m in range(22)]

    def fetch(wanted: list[tuple[str, int]]) -> bytes:
        if wanted[0][1] == 3:
            raise sources.StatCanError("StatCan: HTTPError")
        return _reply({milk_index: months})

    # when Canada's foods are read
    food, meta = cli.canada_food(fetch)

    # then milk is kept, with its index's 12-month change in place of a price
    assert set(food) == {study.CANADA + milk}
    assert meta[study.CANADA + milk] == {"change": round((121 / 109 - 1) * 100, 1)}
