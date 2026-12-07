"""Step 91, German pump prices after OPEC+ decisions (docs/steps/germany-pump-after-opec.md)."""

from datetime import date, timedelta
from pathlib import Path

import pytest

import fortuneteller.__main__ as cli
from fortuneteller import study
from fortuneteller.sources import DailyClosingPrice


def test_a_monday_announcements_key_reading_is_the_next_monday() -> None:
    # given Germany's Monday readings, each a whole Monday's average, and Brent's weekday closes
    readings = [DailyClosingPrice(date(2024, 5, 6) + timedelta(weeks=i), 1800.0) for i in range(6)]
    reaction = date(2024, 5, 13)

    # when a reaction close on a Monday finds its key reading
    k = study.key_reading(readings, reaction)

    # then the Monday's own average, which holds hours before the close, is not its key
    assert k is not None
    assert readings[k].day == date(2024, 5, 20)


def test_the_seed_is_read_into_a_petrol_and_a_diesel_series(tmp_path: Path) -> None:
    # given a seed of three Mondays
    (tmp_path / study.DE_PUMP).write_text(
        "day,petrol,diesel,petrol_net,diesel_net\n"
        "2020-06-29,1250,1080,520,490\n"
        "2020-07-06,1220,1050,525,492\n"
        "2020-07-13,1225,1052,527,494\n"
    )

    # when it is read with taxes and without
    taxed = study.de_pump_readings(tmp_path)
    net = study.de_pump_readings(tmp_path, net=True)

    # then each fuel has its three readings, the price people pay or the price before tax
    assert [r.price for r in taxed["petrol"]] == [1250.0, 1220.0, 1225.0]
    assert [r.price for r in taxed["diesel"]] == [1080.0, 1050.0, 1052.0]
    assert [r.price for r in net["diesel"]] == [490.0, 492.0, 494.0]
    assert [r.day for r in net["petrol"]] == [
        date(2020, 6, 29),
        date(2020, 7, 6),
        date(2020, 7, 13),
    ]


def test_a_span_holding_a_tax_step_is_marked() -> None:
    # given week spans either side of VAT's cut on 2020-07-01
    # when they are checked for a tax step
    # then the one holding the 1st is marked, and the one starting on its Monday after is not
    assert study.holds_tax_step(date(2020, 6, 29), date(2020, 7, 6))
    assert not study.holds_tax_step(date(2020, 7, 6), date(2020, 7, 13))
    assert study.holds_tax_step(date(2022, 8, 29), date(2022, 9, 5))


@pytest.mark.parametrize(
    "argv",
    [
        ["follows", "--event", "opec", "--country", "de"],
        ["follows", "--event", "opec", "--pump", "--net"],
        ["follows", "--event", "fomc", "--net"],
    ],
)
def test_country_needs_pump_and_net_needs_germany(
    argv: list[str], capsys: pytest.CaptureFixture[str]
) -> None:
    # given follows asked for Germany without pump prices, or prices without taxes for the US
    # when it runs
    code = cli.main(argv)

    # then it refuses, naming why
    assert code == 1
    assert "--country is for --pump, and --net for --country de" in capsys.readouterr().err
