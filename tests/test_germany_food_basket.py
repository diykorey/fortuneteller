"""Step 69, Germany's food basket (docs/steps/germany-food-basket.md)."""

from datetime import date

import pytest

import fortuneteller.__main__ as cli
from fortuneteller import sources, study

HEAD = (
    '﻿"",BBDP1.M.DE.N.VPI.C.C2C011.I20.A,BBDP1.M.DE.N.VPI.C.C2C011.I20.A_FLAGS\n'
    '"",Consumer price index / Germany / Unadjusted figure 01.1 Food,\n'
    "Decimals,1,\n"
    "unit,2020=100,\n"
)


def _months(first: int, last: int, start: float, step: float) -> list[sources.DailyClosingPrice]:
    out, price = [], start
    for year in range(first, last + 1):
        for month in range(1, 13):
            out.append(sources.DailyClosingPrice(date(year, month, 1), round(price, 3)))
            price *= 1 + step
    return out


def test_bundesbank_months_are_read_oldest_first_and_an_estimated_month_left_out() -> None:
    # given a reply with months out of order, an empty month and an estimated latest month
    payload = (
        HEAD + "1995-02,67.7,\n1995-01,67.0,\n1995-03,,\n2026-10,136.7,\n"
        "2026-11,137.2,Estimated value\n"
    ).encode()

    # when it is read
    got = sources.parse_bundesbank_months(payload)

    # then three months, oldest first, without the empty or the estimated one
    assert [(m.day, m.price) for m in got] == [
        (date(1995, 1, 1), 67.0),
        (date(1995, 2, 1), 67.7),
        (date(2026, 10, 1), 136.7),
    ]


def test_bundesbank_reply_with_no_months_is_an_error() -> None:
    # given a reply with only its header
    payload = HEAD.encode()

    # when it is read, then it fails
    with pytest.raises(sources.BundesbankError):
        sources.parse_bundesbank_months(payload)


def test_oecd_months_are_read_oldest_first_by_their_columns() -> None:
    # given an OECD reply with months out of order and one with no value
    payload = (
        "DATAFLOW,REF_AREA,TIME_PERIOD,OBS_VALUE,BASE_PER\n"
        "X,DEU,2020-01,109.2,2015\nX,DEU,1955-01,28.1,2015\nX,DEU,1955-02,,2015\n"
    ).encode()

    # when it is read
    got = sources.parse_oecd_months(payload)

    # then two months, oldest first
    assert [(m.day, m.price) for m in got] == [(date(1955, 1, 1), 28.1), (date(2020, 1, 1), 109.2)]


def test_germany_food_joins_the_oecd_index_forward_from_2018_05_on_2008_to_2018() -> None:
    # given an OECD index to 2026 and a Bundesbank index from 1995 rising at the same pace
    oecd = _months(1956, 2026, 20.0, 0.002)
    bundesbank = _months(1995, 2026, 60.0, 0.002)
    oecd_reply = "TIME_PERIOD,OBS_VALUE\n" + "".join(
        f"{m.day.isoformat()[:7]},{m.price}\n" for m in oecd
    )
    rows = "".join(f"{m.day.isoformat()[:7]},{m.price},\n" for m in bundesbank)

    # when Germany's food is built
    food, meta = cli.germany_food(
        lambda key: oecd_reply.encode(), lambda key: (HEAD + rows).encode()
    )

    # then the join passes on 10 of 10 years and the OECD index runs on to 2026-12
    months = food[study.GERMANY_FOOD[2]]
    line = meta[study.GERMANY_FOOD[2]]
    assert line["joined"] is True
    assert line["join"] == "10 of 10, ratio 1.00"
    assert months[-1].day == date(2026, 12, 1)
    may = next(m for m in oecd if m.day == date(2018, 5, 1))
    assert months[-1].price == pytest.approx(may.price * 1.002 ** (12 * 8 + 7), rel=1e-3)
    assert line["change"] == pytest.approx(2.4, abs=0.1)


def test_a_source_that_fails_leaves_germany_out_and_names_it(
    capsys: pytest.CaptureFixture[str],
) -> None:
    # given the OECD answering and the Bundesbank failing
    def fail(key: str) -> bytes:
        raise sources.BundesbankError("Bundesbank: TimeoutError")

    # when Germany's food is built
    food, meta = cli.germany_food(lambda key: b"TIME_PERIOD,OBS_VALUE\n2018-01,100.0\n", fail)

    # then Germany is left out, and the failure is named
    assert (food, meta) == ({}, {})
    assert "Bundesbank: TimeoutError" in capsys.readouterr().err
