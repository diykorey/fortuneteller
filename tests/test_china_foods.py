"""Step 82, China's kinds of food (docs/steps/china-foods.md)."""

import json
from datetime import date

import pytest

import fortuneteller.__main__ as cli
from fortuneteller import sources, study

MONTHS = [f"{y}{m:02d}MM" for y in range(1995, 2027) for m in range(1, 13)][:382]


def _tree(names: list[str]) -> bytes:
    """NBS's monthly tree: the root, a price branch, and the food catalogue holding ``names``."""
    catalogue = {
        "othername": study.CHINA_KINDS_CATALOGUE + " ",
        "_id": "cat",
        "type": "catalog",
        "children": [
            {"name": n + " ", "_id": f"id{i}", "type": "indicator"} for i, n in enumerate(names)
        ],
    }
    root = {
        "othername": "月度数据",
        "_id": "root",
        "children": [{"othername": "价格指数", "_id": "p", "children": [catalogue]}],
    }
    return json.dumps({"success": True, "state": 20000, "data": [root]}).encode()


def _series(figures: dict[str, float], code: str = sources.NBS_NATIONAL) -> bytes:
    points = [
        {"dt": m, "v": "" if m not in figures else str(figures[m]), "code": code} for m in MONTHS
    ]
    return json.dumps({"success": True, "state": 20000, "data": points}).encode()


def _nbs(series: dict[str, bytes]):  # type: ignore[no-untyped-def]
    names = [n for n, _ in study.CHINA_KINDS]

    def ask(path: str, body: dict[str, object] | None) -> bytes:
        if body is None:
            return _tree(names)
        assert body["cid"] == "cat" and body["rootId"] == "root"
        assert body["da"] == sources.NBS_NATIONAL
        return series.get(names[int(str(body["id"])[2:])], _series({}))

    return ask


def _no_oecd(key: str) -> bytes:
    raise sources.OecdError("OECD: TimeoutError")


def test_the_tree_is_read_to_the_catalogues_series_by_their_names() -> None:
    # given a tree holding the food catalogue with two series
    payload = _tree(
        ["粮食类居民消费价格指数 (上年同月=100)", "蛋类居民消费价格指数 (上年同月=100)"]
    )

    # when the catalogue is read
    root, catalogue, ids = sources.parse_nbs_catalogue(payload, study.CHINA_KINDS_CATALOGUE)

    # then the root's and the catalogue's ids, and each series' id by its trimmed name
    assert (root, catalogue) == ("root", "cat")
    assert ids == {
        "粮食类居民消费价格指数 (上年同月=100)": "id0",
        "蛋类居民消费价格指数 (上年同月=100)": "id1",
    }


def test_a_series_is_read_to_its_months_with_figures_oldest_first() -> None:
    # given a reply with figures for two months and none for the rest
    payload = _series({"199501MM": 116.8, "202610MM": 110.1})

    # when it is read
    got = sources.parse_nbs_months(payload)

    # then the two months, with their figures
    assert got == [
        sources.DailyClosingPrice(date(1995, 1, 1), 116.8),
        sources.DailyClosingPrice(date(2026, 10, 1), 110.1),
    ]


def test_a_figure_for_another_place_or_a_page_not_nbss_is_an_error() -> None:
    # given a figure for Hong Kong, and a page that is not NBS's JSON
    # when each is read, then each fails
    with pytest.raises(sources.NbsError, match="810000000000"):
        sources.parse_nbs_months(_series({"202610MM": 101.0}, code="810000000000"))
    with pytest.raises(sources.NbsError):
        sources.parse_nbs_months(b"<html>busy</html>")


def test_a_spans_way_is_its_figure_against_100_and_a_missing_month_leaves_it_out() -> None:
    # given yearly figures from 1995-01: up, up, unchanged, missing, down, then up 26 more years
    figures = {"199501MM": 105.0, "199601MM": 103.0, "199701MM": 101.0, "199801MM": 100.0}
    figures |= {"200001MM": 97.0} | {f"{y}01MM": 102.0 for y in range(2001, 2027)}
    months = sources.parse_nbs_months(_series(figures))

    # when the yearly test runs on them
    run = study.long_run_changes(months)

    # then 1996 and 1997 up, 1998 unchanged and 1999 missing left out, 2000 down, then 26 up:
    # 29 moves, the first 5 only start the count, so 24 called
    assert (run.up, run.down, run.called, run.verdict) == (28, 1, 24, "too few")


def test_the_eleven_kinds_are_too_few_with_nbss_change_and_food_as_a_whole_stays_out() -> None:
    # given NBS sending each kind monthly from 1995-01, 2% dearer than a year before, the
    # OECD failing
    rising = _series({m: 102.0 for m in MONTHS})
    ask = _nbs({n: rising for n, _ in study.CHINA_KINDS})

    # when China's food is built and the grain line written
    food, meta = cli.china_food(_no_oecd, ask)
    name = study.CHINA + "Grain"
    run = study.long_run_changes(food[name])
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

    # then the eleven are there and no whole line; grain too few on 26 called, up 2.0%
    assert sorted(food) == sorted(study.CHINA + n for _, n in study.CHINA_KINDS)
    assert (run.verdict, run.called) == ("too few", 26)
    assert cli.basket_words(line) == (
        "Grain: up 2.0% over the 12 months to October 2026. No forecast: only 26 past years could"
        " be tested, and 30 are needed. Its prices rose in 31 of 31 past years."
    )


def test_a_kind_stopped_more_than_a_year_before_the_newest_is_left_out(
    capsys: pytest.CaptureFixture[str],
) -> None:
    # given grain to 2026-10 and eggs stopping in 2015-12
    ask = _nbs(
        {
            study.CHINA_KINDS[0][0]: _series({m: 102.0 for m in MONTHS}),
            study.CHINA_KINDS[2][0]: _series({m: 102.0 for m in MONTHS if m < "201601MM"}),
        }
    )

    # when China's kinds are built
    food, _ = cli.china_kinds(ask)

    # then grain alone, and eggs named as stopped
    assert list(food) == [study.CHINA + "Grain"]
    assert "China: Eggs: NBS stopped in 2015-12" in capsys.readouterr().err


def test_nbs_failing_leaves_the_kinds_out_and_food_as_a_whole_stays(
    capsys: pytest.CaptureFixture[str],
) -> None:
    # given the OECD answering and NBS refused, as in every test
    rows = "".join(
        f"{y}-{m:02d},{100 + y - 1993}\n" for y in range(1993, 2027) for m in range(1, 13)
    )

    def oecd(key: str) -> bytes:
        if key == study.CHINA_FOOD_YEAR:
            raise sources.OecdError("OECD: TimeoutError")
        return ("TIME_PERIOD,OBS_VALUE\n" + rows).encode()

    # when China's food is built
    food, _ = cli.china_food(oecd)

    # then food as a whole alone, and NBS's failure named
    assert list(food) == [study.CHINA_FOOD[1]]
    assert "China's kinds of food: NBS: not asked in tests" in capsys.readouterr().err
