"""Step 92, German pump prices today, from Tankerkönig (docs/steps/germany-pump-today.md)."""

import csv
import json
from datetime import UTC, datetime, timedelta
from decimal import Decimal
from pathlib import Path

import pytest

import fortuneteller.__main__ as cli
from fortuneteller import sources, study
from fortuneteller.config import settings

KEY = "00000000-test-key-0000-000000000000"


def _station(e5: object, e10: object, diesel: object, is_open: bool = True) -> dict[str, object]:
    return {
        "id": "x",
        "name": "A station",
        "lat": 52.5,
        "lng": 13.4,
        "dist": 1.2,
        "isOpen": is_open,
        "e5": e5,
        "e10": e10,
        "diesel": diesel,
    }


def _reply(stations: list[dict[str, object]]) -> dict[str, object]:
    return {"ok": True, "status": "ok", "stations": stations}


def test_the_median_counts_open_stations_with_a_price_only() -> None:
    # given ten open stations, a closed one with an old low price, and gaps in two fuels
    stations = [_station(1.700 + i / 100, 1.650 + i / 100, 1.600 + i / 100) for i in range(10)]
    stations.append(_station(1.099, 1.099, 1.099, is_open=False))
    stations.append(_station(None, False, 1.500))

    # when the place's prices are read
    prices = study.place_prices(_reply(stations))

    # then the closed station and the missing prices are left out; diesel counts its eleventh
    assert prices["e5"] == (Decimal("1.745"), 10)
    assert prices["e10"] == (Decimal("1.695"), 10)
    assert prices["diesel"] == (Decimal("1.640"), 11)


def test_an_even_count_takes_the_mean_of_the_middle_two_half_up() -> None:
    # given ten stations whose two middle prices are 1.799 and 1.800
    e5 = [1.701, 1.702, 1.703, 1.704, 1.799, 1.800, 1.851, 1.852, 1.853, 1.854]
    stations = [_station(p, p, p) for p in e5]

    # when the place's prices are read
    prices = study.place_prices(_reply(stations))

    # then the median is their mean, 1.7995, kept to a tenth of a cent half up
    assert prices["e5"] == (Decimal("1.800"), 10)


def test_nine_stations_give_no_price_and_ten_give_one_each_fuel_apart() -> None:
    # given ten stations selling E5 and diesel, but only nine of them E10
    stations = [_station(1.8, 1.75 if i else None, 1.7) for i in range(10)]

    # when the place's prices are read
    prices = study.place_prices(_reply(stations))

    # then E10 has no price over its nine; E5 and diesel have theirs over ten
    assert prices["e10"] == (None, 9)
    assert prices["e5"] == (Decimal("1.800"), 10)
    assert prices["diesel"] == (Decimal("1.700"), 10)


def test_a_refused_reply_is_an_error() -> None:
    # given Tankerkönig's reply to a bad key
    # when it is read
    # then it is refused, naming Tankerkönig's message
    with pytest.raises(ValueError, match="apikey nicht angegeben"):
        study.place_prices({"ok": False, "status": "error", "message": "apikey nicht angegeben"})


def test_the_places_are_asked_a_minute_apart_and_the_key_is_written_nowhere(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # given a fake clock, Tankerkönig answering every place with twelve open stations, and a key
    clock = [datetime(2026, 12, 9, 13, 31, tzinfo=UTC)]
    waits: list[float] = []
    asked: list[tuple[float, float, int]] = []

    def wait(seconds: float) -> None:
        waits.append(seconds)
        clock[0] += timedelta(seconds=seconds)

    def fetch(lat: float, lng: float, rad: int, key: str, timeout: float = 30.0) -> bytes:
        asked.append((lat, lng, rad))
        reply = _reply([_station(1.8, 1.75, 1.7) for _ in range(12)])
        reply["echo"] = f"list.php?apikey={key}"
        return json.dumps(reply).encode()

    monkeypatch.setattr(cli, "_now", lambda: clock[0])
    monkeypatch.setattr(cli, "_sleep", wait)
    monkeypatch.setattr(sources, "fetch_tankerkoenig", fetch)
    monkeypatch.setattr(settings, "scoreboard_dir", tmp_path / "scoreboard")
    monkeypatch.setenv("FT_TANKERKOENIG_API_KEY", KEY)
    saved = tmp_path / "replies"

    # when today's prices are read
    code = cli.main(["pump-today", "--save", str(saved)])

    # then the five places were asked 61 s apart within 5 km, each read at its own time
    assert code == 0
    assert waits == [61, 61, 61, 61]
    assert [(lat, lng) for lat, lng, _ in asked] == [(p[1], p[2]) for p in study.PUMP_PLACES]
    assert {rad for *_, rad in asked} == {5}
    with (tmp_path / "predicts" / "pump-today.csv").open() as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 15
    assert rows[0] == {
        "place": "Berlin",
        "fuel": "e5",
        "price": "1.800",
        "stations": "12",
        "read": "2026-12-09T14:31+01:00",
    }
    assert rows[-1]["read"] == "2026-12-09T14:35+01:00"
    # and the key is in no file written
    written = [tmp_path / "predicts" / "pump-today.csv", *saved.iterdir()]
    assert len(written) == 6
    assert all(KEY not in p.read_text() for p in written)


def test_saved_replies_are_read_without_the_key_or_the_network(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # given each place's reply saved, eight open stations in Hamburg's
    for place, *_ in study.PUMP_PLACES:
        n = 8 if place == "Hamburg" else 10
        (tmp_path / f"{place}.json").write_text(json.dumps(_reply([_station(1.8, 1.7, 1.6)] * n)))
    monkeypatch.setattr(settings, "scoreboard_dir", tmp_path / "scoreboard")
    monkeypatch.delenv("FT_TANKERKOENIG_API_KEY", raising=False)

    # when they are read in place of asking
    code = cli.main(["pump-today", "--replies", str(tmp_path)])

    # then Hamburg shows no price, the others theirs
    assert code == 0
    with (tmp_path / "predicts" / "pump-today.csv").open() as f:
        rows = {(r["place"], r["fuel"]): r for r in csv.DictReader(f)}
    assert rows[("Hamburg", "diesel")]["price"] == ""
    assert rows[("Munich", "diesel")]["price"] == "1.600"


def test_no_key_is_refused(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    # given no key in the environment
    monkeypatch.delenv("FT_TANKERKOENIG_API_KEY", raising=False)

    # when today's prices are asked for
    code = cli.main(["pump-today"])

    # then nothing is asked, and why is said
    assert code == 1
    assert "FT_TANKERKOENIG_API_KEY is not set" in capsys.readouterr().err
