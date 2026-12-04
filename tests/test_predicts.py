"""Step 47, the predictions page (docs/steps/predicts.md): stated forecasts only, since 2026-11-22."""

import functools
import http.server
import json
import re
import shutil
import subprocess
import threading
from datetime import date
from pathlib import Path

import pytest

import fortuneteller.__main__ as cli


def _runs() -> list[dict[str, object]]:
    def run(market: str, span: str, verdict: str = "holds") -> dict[str, object]:
        return {"market": market, "span": span, "right": 37, "called": 49, "verdict": verdict}

    rows = [
        run("SPY / ES", "tomorrow", "doesn't hold"),
        run("SPY / ES", "month"),
        run("SPY / ES", "year"),
        run("COMP", "month"),
        run("COMP", "year"),
        run("GC / XAU", "month", "doesn't hold"),
        run(cli.HOME, "year"),
    ]
    for r in rows:
        r["now"] = "up"
        r["latest"] = "2026-08-01" if r["market"] == cli.HOME else None
    return rows


def test_one_forecast_per_area_that_holds_and_no_other() -> None:
    # given five pairs that hold and two that do not
    data = {"market_names": {}, "ask": [], "forecasts": _runs()}

    # when the page's forecasts are chosen on Friday 2026-11-20
    told = cli.stated(data, date(2026, 11, 20))

    # then each area's first market at its shortest span that holds is stated, the tech stocks
    # left out as a second card on stocks, with no if and no percentage
    assert [t["event"] for t in told] == [
        "The US stock market, over the next month",
        "US home prices, in the 12 months after August 2026",
    ]
    assert all("condition" not in t and "%" not in json.dumps(t) for t in told)


def _render(
    tmp_path: Path,
    width: int,
    stated: list[dict[str, object]],
    front: list[dict[str, str]],
    hash_: str = "",
    open_days: bool = False,
    dark: bool = False,
) -> str:
    """The page with ``stated`` and ``front.csv`` holding ``front``, served over a local server
    without the counter and rendered by headless Chrome in a frame ``width`` pixels wide; its
    title reports the page's scroll width, its width and its cards once the guesses are read."""
    cli._write_rows(tmp_path / "front.csv", cli.FRONT_FIELDS, front)
    page_data = {
        "written": "2026-11-20",
        "stated": stated,
        "tally": None,
        "kept_since": None,
        "regions": cli.REGIONS,
    }
    template = (Path(cli.__file__).parent / "predicts.html").read_text()
    template = re.sub(
        r'<script defer src="https://cloud\.umami\.is.*?</script>', "", template, flags=re.S
    )
    if dark:
        template = template.replace('<html lang="en">', '<html lang="en" data-theme="dark">')
    probe = (
        "<script>setTimeout(() => {"
        + (
            " document.querySelectorAll('details').forEach((d) => { d.open = true });"
            if open_days
            else ""
        )
        + " setTimeout(() => { document.title = [document.documentElement.scrollWidth,"
        " innerWidth, document.querySelectorAll('#predictions li.card').length].join(' ') }, 300) }, 1700)</script></body>"
    )
    (tmp_path / "index.html").write_text(
        template.replace(cli.PREDICTS_DATA_MARK, json.dumps(page_data)).replace("</body>", probe)
    )
    # Chrome's window is 500 pixels wide at least, so a phone's width is a frame of that width
    (tmp_path / "frame.html").write_text(
        f"<iframe id='f' src='index.html{hash_}' style='width:{width}px;height:900px;border:0'></iframe>"
        "<script>setTimeout(() => { const page = document.getElementById('f').contentDocument;"
        " document.title = page.title; document.body.innerHTML = page.body.innerHTML }, 4000)"
        "</script>"
    )
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(tmp_path))
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()

    try:
        return subprocess.run(
            [
                "google-chrome",
                "--headless=new",
                "--disable-gpu",
                "--no-sandbox",
                "--virtual-time-budget=10000",
                "--window-size=1400,1000",
                "--dump-dom",
                f"http://127.0.0.1:{server.server_address[1]}/frame.html",
            ],
            capture_output=True,
            text=True,
            timeout=120,
            check=True,
        ).stdout
    finally:
        server.shutdown()


REGION_NAMES = {
    "World markets": "world",
    "United States": "us",
    "Euro area": "euro",
    "Germany": "germany",
    "United Kingdom": "uk",
    "Canada": "canada",
    "Switzerland": "switzerland",
    "China": "china",
    "Japan": "japan",
}
REPO = Path(__file__).parent.parent


def test_each_market_is_in_the_region_the_spec_gives_it() -> None:
    # given the region table as step 80's spec writes it
    spec = (REPO / "docs/steps/new-page.md").read_text()
    table = " ".join(
        spec[spec.index("**The region table**") : spec.index("The food basket by")].split()
    )
    written = {
        symbol: REGION_NAMES[name]
        for name, symbols in re.findall(
            r"([A-Z][a-z]+(?: [a-z]+| [A-Z][a-z]+)?): ((?:`[^`]+`(?:, )?)+)", table
        )
        for symbol in re.findall(r"`([^`]+)`", symbols)
    }

    # when the page's table is read
    regions = cli.REGIONS

    # then the two agree market by market
    assert len(written) == 39
    assert regions == written


def test_every_market_the_page_can_show_has_a_region() -> None:
    # given every market in the ledger, the approved cards, the forecasts and the scoreboard
    markets = [
        r["market"]
        for name in ("our-guesses.csv", "front.csv", "forecasts.csv")
        for r in cli._read_rows(REPO / "docs/predicts" / name)
    ]
    markets += json.loads((REPO / "docs/scoreboard/data.json").read_text())["markets"]

    # when the ones with no region are listed
    missing = cli.unplaced(markets)

    # then there are none, and a new market would be named
    assert missing == []
    assert cli.unplaced([*markets, "NEW", "ANOTHER"]) == ["ANOTHER", "NEW"]


def _logic(call: str) -> object:
    """Runs the page's logic block (between its logic markers) in Node and returns ``call``'s value."""
    page = (Path(cli.__file__).parent / "predicts.html").read_text()
    block = page[page.index("// logic:start") : page.index("// logic:end")]
    script = block + f"\nprocess.stdout.write(JSON.stringify({call}));"
    out = subprocess.run(["node", "-e", script], capture_output=True, text=True, check=True)
    return json.loads(out.stdout)


def _row(stated: str, market: str, last: str = "2099-01-01", withdrawn: str = "") -> dict[str, str]:
    return {"stated": stated, "market": market, "last": last, "withdrawn": withdrawn}


@pytest.mark.skipif(shutil.which("node") is None, reason="needs node")
def test_today_picks_the_latest_days_open_cards_of_the_region_in_file_order() -> None:
    # given six US guesses of the latest day, one taken back and one ended, a Japan one, and two
    # earlier open ones
    rows = [
        _row("2026-12-03", "SPY / ES"),
        _row("2026-12-04", "COMP"),
        _row("2026-12-04", "VIX"),
        _row("2026-12-04", "DXY", withdrawn="2026-12-04"),
        _row("2026-12-04", "XLE"),
        _row("2026-12-04", "USDJPY"),
        _row("2026-12-04", "XLU"),
        _row("2026-12-04", "ITA"),
        _row("2026-12-04", "UGA", last="2026-12-03"),
        _row("2026-12-04", "UNG"),
        _row("2026-12-02", "VIX"),
    ]
    regions = json.dumps(cli.REGIONS)

    # when the US, Japan, China and All are picked on 2026-12-04
    def pick(region: str) -> dict[str, object]:
        got = _logic(f"pickToday({json.dumps(rows)}, '{region}', {regions}, '2026-12-04')")
        assert isinstance(got, dict)
        return got

    us, japan, china, everything = pick("us"), pick("japan"), pick("china"), pick("all")

    # then the US has four cards in file order and two more, the taken-back and ended left out,
    # and its earlier open guesses by day; Japan one; China none
    def markets(rows: object) -> list[str]:
        assert isinstance(rows, list)
        return [r["market"] for r in rows]

    assert us["day"] == "2026-12-04"
    assert markets(us["cards"]) == ["COMP", "VIX", "XLE", "XLU"]
    assert markets(us["rest"]) == ["ITA", "UNG"]
    assert us["earlier"] == {"2026-12-03": [rows[0]], "2026-12-02": [rows[10]]}
    assert markets(japan["cards"]) == ["USDJPY"] and markets(japan["rest"]) == []
    assert china["cards"] == [] and china["day"] == "2026-12-04"
    assert markets(everything["cards"]) == ["COMP", "VIX", "XLE", "USDJPY"]
    assert markets(everything["rest"]) == ["XLU", "ITA", "UNG"]


@pytest.mark.skipif(shutil.which("node") is None, reason="needs node")
def test_the_address_keeps_the_region_and_tab_and_an_unknown_one_opens_all_today() -> None:
    # given addresses, known and not
    addresses = [
        "#us-today",
        "#uk-history",
        "#japan-stats",
        "#world-today",
        "",
        "#mars-today",
        "#us-news",
        "#us",
    ]

    # when each is read
    got = _logic(f"{json.dumps(addresses)}.map(parseHash)")

    # then the known keep their place and the rest open All, Today
    assert got == [
        {"region": "us", "tab": "today"},
        {"region": "uk", "tab": "history"},
        {"region": "japan", "tab": "stats"},
        {"region": "world", "tab": "today"},
        *[{"region": "all", "tab": "today"}] * 4,
    ]


@pytest.mark.skipif(shutil.which("node") is None, reason="needs node")
def test_the_food_basket_goes_to_its_countrys_region() -> None:
    # given basket lines of each country
    lines = [
        "Eggs, a dozen",
        "UK: Bread",
        "Canada: Milk",
        "Germany: Food",
        "Switzerland: Food",
        "China: Food",
    ]

    # when each is placed
    got = _logic(f"{json.dumps(lines)}.map(basketRegion)")

    # then each is under its country, the US lines carrying no prefix
    assert got == ["us", "uk", "canada", "germany", "switzerland", "china"]


def _front(stated: str, market: str, last: str = "2099-11-25") -> dict[str, str]:
    return {
        "stated": stated,
        "market": market,
        "direction": "down",
        "last": last,
        "statement": f"A guess on {market}, made {stated}.",
        "why": "A reason.",
        "source": "https://example.com/",
    }


def _numbers(dom: str) -> tuple[int, int, int]:
    match = re.search(r"<title>(\d+) (\d+) (\d+)</title>", dom)
    assert match is not None
    scroll, inner, cards = map(int, match.groups())
    return scroll, inner, cards


@pytest.mark.skipif(shutil.which("google-chrome") is None, reason="needs google-chrome")
@pytest.mark.parametrize("dark", [False, True])
@pytest.mark.parametrize("width", [390, 720, 1280])
def test_today_shows_four_cards_and_this_year_without_a_sideways_scroll(
    tmp_path: Path, width: int, dark: bool
) -> None:
    # given two stated forecasts and six approved guesses of the latest day, one worded with a
    # comma and a quote, one ended, and one of an earlier day
    told = cli.stated({"market_names": {}, "ask": [], "forecasts": _runs()}, date(2026, 11, 20))
    stated = [{k: v for k, v in t.items() if k != "row"} for t in told]
    front = [
        _front("2098-12-04", m) for m in ("USDJPY", "BTC", "BRN", "KC", "UST5Y / ZF", "GC / XAU")
    ]
    front[0]["statement"] = 'The yen, we think, will be "lower" on Jan 5.'
    front += [_front("2098-12-04", "DAX", last="2001-01-05"), _front("2098-12-03", "SMI")]

    # when Chrome renders Today under All at the width
    dom = _render(tmp_path, width, stated, front, dark=dark)

    # then four cards, "Show all 6", the date line, This year with both forecasts, the earlier
    # day not on Today, and no sideways scroll
    scroll, inner, cards = _numbers(dom)
    assert cards == 4 and scroll <= inner
    text = re.sub(r"<[^>]+>", "", dom)
    assert "Our guesses of Thu, Dec 4, 2098" in text
    assert "Show all 6 guesses of the day (2 more)" in text
    assert 'The yen, we think, will be "lower" on Jan 5.' in text
    today = dom[dom.index('id="today"') : dom.index('id="history"')]
    assert "made 2098-12-03" not in today and "DAX" not in today
    assert "This year" in today and today.count("The usual way") == 2


@pytest.mark.skipif(shutil.which("google-chrome") is None, reason="needs google-chrome")
def test_a_region_shows_only_its_own_and_an_empty_one_says_so(tmp_path: Path) -> None:
    # given approved guesses on Japan and the US
    front = [
        _front("2098-12-04", "USDJPY"),
        _front("2098-12-04", "COMP"),
        _front("2098-12-04", "NKY"),
    ]

    # when Chrome renders Today under Japan, then under China
    japan = _render(tmp_path, 390, [], front, hash_="#japan-today")
    china = _render(tmp_path, 390, [], front, hash_="#china-today")

    # then Japan has its two cards and not the US one; China says it has none today
    assert _numbers(japan)[2] == 2 and "made 2098-12-04." in japan
    assert "A guess on COMP" not in japan
    assert _numbers(china)[2] == 0
    assert "No new guess for China today." in re.sub(r"<[^>]+>", "", china)


@pytest.mark.skipif(shutil.which("google-chrome") is None, reason="needs google-chrome")
@pytest.mark.parametrize("width", [390, 1280])
def test_history_shows_earlier_open_guesses_by_day_without_a_sideways_scroll(
    tmp_path: Path, width: int
) -> None:
    # given a guess of the latest day and three of two earlier days
    front = [
        _front("2098-12-04", "COMP"),
        _front("2098-12-03", "VIX"),
        _front("2098-12-03", "SPY / ES"),
        _front("2098-12-01", "XLE"),
    ]

    # when Chrome renders History under the US with every day opened
    dom = _render(tmp_path, width, [], front, hash_="#us-history", open_days=True)

    # then two day panels, newest first, each with its guesses, and no sideways scroll
    history = re.sub(r"<[^>]+>", " ", dom[dom.index('id="history"') : dom.index('id="stats"')])
    history = " ".join(history.split())
    assert "Wed, Dec 3, 2098 2 guesses, still open" in history
    assert "Mon, Dec 1, 2098 1 guess, still open" in history
    assert history.index("Dec 3, 2098") < history.index("Dec 1, 2098")
    assert "A guess on VIX" in history and "A guess on XLE" in history
    assert "A guess on COMP" not in history
    scroll, inner, _ = _numbers(dom)
    assert scroll <= inner
