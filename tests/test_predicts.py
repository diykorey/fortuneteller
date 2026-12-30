"""Step 47, the predictions page (docs/steps/predicts.md): stated forecasts only, since 2026-11-22."""

import functools
import html
import http.server
import json
import re
import shutil
import subprocess
import threading
from typing import Any
from datetime import UTC, date, datetime, timedelta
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
    assert [(t["shape"], t["market"], t["unit"]) for t in told] == [
        ("run", "SPY / ES", "month"),
        ("home", "US home prices", "year"),
    ]
    assert all("condition" not in t and "%" not in json.dumps(t) for t in told)


# First in a page's head: each fetch is counted until its whole reply is in, and ``settled(then, ms)``
# runs ``then`` after ``ms`` and once none is open, so a slow machine is waited for, not raced.
SETTLED = (
    "<script>(() => { let waiting = 0; const ask = window.fetch;"
    " window.fetch = (...a) => { waiting += 1; return ask(...a)"
    ".then((r) => r.clone().arrayBuffer().then(() => r))"
    ".finally(() => setTimeout(() => { waiting -= 1 }, 0)) };"
    " window.settled = (then, ms) => setTimeout(function look() {"
    " if (waiting) setTimeout(look, 50); else then() }, ms) })()</script>"
)


def _render(
    tmp_path: Path,
    width: int,
    stated: list[dict[str, object]],
    front: list[dict[str, str]],
    hash_: str = "",
    open_days: bool = False,
    dark: bool = False,
    ledger: list[dict[str, str]] | None = None,
    script: str = "",
    kinds: list[tuple[str, list[dict[str, str]]]] | None = None,
    extra: dict[str, object] | None = None,
    query: str = "",
    needs: str = "body",
) -> str:
    """The page with ``stated`` and ``front.csv`` holding ``front``, served over a local server
    without the counter and rendered by headless Chrome in a frame ``width`` pixels wide; its
    title reports the page's scroll width, its width and its cards once the guesses are read,
    and it is taken once ``needs``, an element ``script`` writes late, is there too."""
    cli._write_rows(tmp_path / "front.csv", cli.FRONT_FIELDS, front)
    page_data = {
        "written": "2026-11-20",
        "stated": stated,
        "tally": None,
        "kept_since": None,
        "regions": cli.REGIONS,
        "days": cli.write_days(ledger or [], tmp_path / "days"),
        "kinds": cli.kind_rows(kinds or []),
        "charts": cli.day_section(kinds or []),
        **(extra or {}),
    }
    template = cli.predicts_page(page_data)
    template = re.sub(
        r'<script defer src="https://cloud\.umami\.is.*?</script>', "", template, flags=re.S
    )
    if dark:
        template = template.replace('<html lang="en">', '<html lang="en" data-theme="dark">')
    opener = " document.querySelectorAll('details').forEach((d) => { d.open = true });"
    probe = (
        f"<script>settled(() => {{ {script} settled(() => {{"
        f"{opener if open_days else ''} settled(() => {{ document.title ="
        " [document.documentElement.scrollWidth, innerWidth,"
        " document.querySelectorAll('#predictions li.card').length].join(' ') }, 600) }, 500) },"
        " 1200)</script></body>"
    )
    (tmp_path / "index.html").write_text(
        template.replace("<head>", "<head>" + SETTLED, 1).replace("</body>", probe)
    )
    # Chrome's window is 500 pixels wide at least, so a phone's width is a frame of that width
    (tmp_path / "frame.html").write_text(
        f"<iframe id='f' src='index.html{query}{hash_}' style='width:{width}px;height:900px;border:0'></iframe>"
        "<script>setTimeout(function look() {"
        " const page = document.getElementById('f').contentDocument;"
        " if (!/^\\d+ \\d+ \\d+$/.test(page.title) || !page.querySelector('"
        f"{needs}')) {{ setTimeout(look, 100); return }}"
        " document.title = page.title; document.body.innerHTML = page.body.innerHTML }, 100)"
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
                "--virtual-time-budget=120000",
                "--window-size=1400,1000",
                "--dump-dom",
                f"http://127.0.0.1:{server.server_address[1]}/frame.html",
            ],
            capture_output=True,
            text=True,
            timeout=240,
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
    words = f"globalThis.CATALOGS = {json.dumps(cli.catalogs())};\n"
    script = words + block + f"\nprocess.stdout.write(JSON.stringify({call}));"
    out = subprocess.run(["node", "-"], input=script, capture_output=True, text=True, check=True)
    return json.loads(out.stdout)


def _pick(
    stated: str, market: str, last: str = "2099-01-01", withdrawn: str = ""
) -> dict[str, str]:
    return {
        "stated": stated,
        "market": market,
        "direction": "up",
        "last": last,
        "withdrawn": withdrawn,
    }


@pytest.mark.skipif(shutil.which("node") is None, reason="needs node")
def test_the_days_with_a_forecast_in_the_region_newest_first() -> None:
    # given ledger days, picks and a stated forecast, one day with a Japan guess only
    index = {
        "2098-12-04": [["COMP", ""]],
        "2098-12-03": [["USDJPY", ""]],
        "2098-12-01": [["VIX", "did not"]],
    }
    front = [_pick("2098-12-04", "COMP"), _pick("2098-12-02", "XLE")]
    stated = [{"market": "SPY / ES", "made": "2098-11-21"}]
    regions = json.dumps(cli.REGIONS)

    # when the days are listed under the US and under Japan
    def days(region: str) -> object:
        return _logic(
            f"forecastDays({json.dumps(index)}, {json.dumps(front)}, {json.dumps(stated)},"
            f" '{region}', {regions})"
        )

    # then the US skips Japan's day, and Japan has its one
    assert days("us") == ["2098-12-04", "2098-12-02", "2098-12-01", "2098-11-21"]
    assert days("japan") == ["2098-12-03"]


@pytest.mark.skipif(shutil.which("node") is None, reason="needs node")
def test_a_day_shows_its_picks_then_stated_then_the_ledger_each_once() -> None:
    # given five picks, one taken back, a pick of an older day, two stated forecasts and a ledger
    # holding the picks, a second COMP guess with another last day, an older day's COMP guess and
    # a Japan guess
    day = "2098-12-04"
    front = [_pick(day, m) for m in ("COMP", "VIX", "XLE", "XLU")]
    front += [_pick(day, "ITA", withdrawn="2098-12-04"), _pick("2098-12-03", "UNG")]
    stated = [
        {"market": "SPY / ES", "made": day, "direction": "up", "last": "2099-01-05"},
        {"market": "COMP", "made": "2098-11-21", "direction": "up", "last": "2099-01-05"},
    ]
    ledger = [_pick(day, m) for m in ("XLE", "COMP", "ITA", "VIX", "XLU", "USDJPY")]
    ledger += [_pick(day, "COMP", last="2099-02-01"), _pick(day, "UNG")]
    regions = json.dumps(cli.REGIONS)

    # when the day is laid out under the US
    got = _logic(
        f"dayForecasts('{day}', {json.dumps(front)}, {json.dumps(stated)}, {json.dumps(ledger)},"
        f" 'us', {regions})"
    )
    assert isinstance(got, dict)

    # then four picks, then the day's stated forecast, then the ledger's others in its order, the
    # taken-back pick as its ledger row with its date, no Japan guess and nothing twice
    def shown(items: object) -> list[tuple[str, str, str]]:
        assert isinstance(items, list)
        return [(f["kind"], f["row"]["market"], f["row"]["last"]) for f in items]

    assert shown(got["cards"]) == [
        ("pick", "COMP", "2099-01-01"),
        ("pick", "VIX", "2099-01-01"),
        ("pick", "XLE", "2099-01-01"),
        ("pick", "XLU", "2099-01-01"),
    ]
    assert shown(got["rest"]) == [
        ("stated", "SPY / ES", "2099-01-05"),
        ("ledger", "ITA", "2099-01-01"),
        ("ledger", "COMP", "2099-02-01"),
        ("ledger", "UNG", "2099-01-01"),
    ]
    assert got["rest"][1]["withdrawn"] == "2098-12-04"
    assert all(f["ledger"] for f in got["cards"])


@pytest.mark.skipif(shutil.which("node") is None, reason="needs node")
def test_the_address_keeps_the_region_and_tab_and_an_unknown_one_opens_all_today() -> None:
    # given addresses, known and not
    addresses = [
        "#us-today",
        "#uk-history",
        "#japan-stats",
        "#canada-studies",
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
        {"region": "canada", "tab": "studies"},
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


def _ledger(
    stated: str, market: str, direction: str, grade: str = "", **more: str
) -> dict[str, str]:
    row = dict.fromkeys(cli.GUESS_FIELDS, "")
    row |= {"stated": stated, "market": market, "direction": direction, "horizon": "month"}
    row |= {
        "last": "2099-01-30",
        "statement": f"{market} {direction}, said {stated}.",
        "guesser": "news",
    }
    return row | {"grade": grade} | more


def _today_fixture() -> tuple[list[dict[str, object]], list[dict[str, str]], list[dict[str, str]]]:
    """Step 87's fixture: the newest day with five picks and twelve ledger guesses, four the
    picks; an older day with a graded pick, a pick taken back, a grounded and an oil guess; a day
    of Japan only; the stated forecasts' day; and a day of ledger guesses only."""
    new, older = "2098-12-04", "2098-12-03"
    us = ("COMP", "VIX", "XLE", "XLU", "ITA", "DXY", "SPY / ES", "UST10Y / ZN", "UST2Y / ZT")
    front = [_front(new, m) for m in us[:5]]
    front[0]["statement"] = 'The tech stocks, we think, will be "lower" on Jan 5.'
    ledger = [_ledger(new, m, "down", last="2099-11-25") for m in us[:4]]
    ledger += [_ledger(new, m, "up") for m in (*us[5:], "XLE", "ITB", "UST5Y / ZF", "UGA")]
    front += [
        _front(older, "COMP", last="2001-01-05"),
        _front(older, "VIX") | {"withdrawn": "2098-12-03"},
    ]
    ledger += [
        _ledger(older, "COMP", "down", "came true", last="2001-01-05"),
        _ledger(older, "VIX", "down", last="2099-11-25"),
        _ledger(older, "XLU", "up", "did not", last="2001-01-05"),
        _ledger(older, "UGA", "down", guesser="oil"),
        _ledger(older, "XLE", "up", guesser="grounded"),
        _ledger("2098-12-02", "USDJPY", "down"),
        _ledger("2098-11-20", "UNG", "up"),
        _ledger("2098-11-20", "ITA", "up"),
    ]
    stated: list[dict[str, object]] = [
        {
            "stated": True,
            "market": "SPY / ES",
            "made": "2098-11-21",
            "until": "2099-01-05",
            "direction": "up",
            "shape": "run",
            "base": "2098-11-20",
            "right": 402,
            "called": 666,
            "unit": "month",
        },
        {
            "stated": True,
            "market": "US home prices",
            "made": "2098-11-21",
            "until": "2099-08-01",
            "direction": "up",
            "shape": "home",
            "base": "2098-08-01",
            "right": 29,
            "called": 34,
            "unit": "year",
        },
    ]
    return stated, front, ledger


def _text(dom: str, start: str, end: str) -> str:
    return " ".join(re.sub(r"<[^>]+>", " ", dom[dom.index(start) : dom.index(end)]).split())


@pytest.mark.skipif(shutil.which("google-chrome") is None, reason="needs google-chrome")
@pytest.mark.parametrize("dark", [False, True])
@pytest.mark.parametrize("width", [390, 720, 1280])
def test_today_shows_four_then_the_day_and_older_days_one_click_each(
    tmp_path: Path, width: int, dark: bool
) -> None:
    # given step 87's fixture
    stated, front, ledger = _today_fixture()

    # when Chrome renders Today under the US, then with Show more open and three clicks back
    first = _render(tmp_path, width, stated, front, hash_="#us-today", dark=dark, ledger=ledger)
    click = "document.getElementById('earlier').click();"
    clicks = f"{click} setTimeout(() => {{ {click} setTimeout(() => {{ {click} }}, 150) }}, 150);"
    every = _render(tmp_path, width, stated, front, "#us-today", True, dark, ledger, script=clicks)

    # then four cards, Show more and the link to the next US day, Japan's day skipped
    scroll, inner, cards = _numbers(first)
    assert cards == 4 and scroll <= inner
    today = _text(first, 'id="today"', 'id="history"')
    assert "Thu, Dec 4, 2098 : our picks of the day." in today
    assert "Show more" in today and "Show forecasts from Dec 3, 2098" in today
    assert 'The tech stocks, we think, will be "lower" on Jan 5.' in today
    assert "This year" not in today and "Old market sayings" not in today
    # and after the clicks: 13 on the newest day, four days, the link gone, no guess twice
    scroll, inner, _ = _numbers(every)
    assert scroll <= inner
    today = _text(every, 'id="today"', 'id="history"')
    # a day's heading, not a date inside a card's sentence ("than on Thu, Nov 20, 2098")
    days = re.split(r"(?<!on )(?=\w{3}, \w{3} \d+, 2098)", today)[1:]
    assert [d[:16] for d in days] == [
        "Thu, Dec 4, 2098",
        "Wed, Dec 3, 2098",
        "Fri, Nov 21, 209",
        "Thu, Nov 20, 209",
    ]
    assert days[0].count("made Dec 4, 2098") == 13
    assert days[0].count("XLE up, said") == 1 and "A guess on XLE" in days[0]
    assert "Show forecasts from" not in today and "Japanese yen" not in today
    # the older day: a pick takes its grade, a ledger guess shows its own, the taken-back pick
    # once with its note, each guesser its own line
    assert "✓ Came true" in days[1] and "✗ Did not" in days[1]
    assert days[1].count("A guess on VIX") == 0 and days[1].count("VIX down, said") == 1
    assert "We took this guess back on Dec 3, 2098" in days[1]
    assert "💭 Predicted by our AI oil expert · made" in days[1]
    assert "💭 Our guess from the news and past events · made" in days[1]
    assert days[2].count("📊 The usual way, from the market's history · made Nov 21, 2098") == 2


OVERFLOW = (
    "setTimeout(() => { const over = [...document.querySelectorAll("
    "'#predictions li.card *, #days li.entry *')].filter((e) => e.scrollWidth > e.clientWidth + 1);"
    " document.body.appendChild(Object.assign(document.createElement('i'),"
    " { id: 'over', textContent: 'over ' + over.length })) }, 900);"
)


@pytest.mark.skipif(shutil.which("google-chrome") is None, reason="needs google-chrome")
@pytest.mark.parametrize("dark", [False, True])
@pytest.mark.parametrize("width", [390, 1280])
def test_an_oil_guess_is_signed_by_the_oil_expert_on_its_card_and_its_history_line(
    tmp_path: Path, width: int, dark: bool
) -> None:
    # given the front page's pick of the day an oil guesser's guess on US petrol, in the ledger
    day = "2098-12-04"
    front = [_front(day, "UGA")]
    ledger = [
        _ledger(day, "UGA", "down", guesser="oil", last="2099-11-25", source="https://example.com/")
    ]

    # when Chrome renders Today and History, by day, every day opened
    today = _render(tmp_path, width, [], front, "#us-today", True, dark, ledger, script=OVERFLOW)
    history = _render(tmp_path, width, [], [], "#us-history", True, dark, ledger, script=OVERFLOW)

    # then the card is signed by the oil expert and the History line names it, no element of
    # either wider than its box, and no sideways scroll
    assert "💭 Predicted by our AI oil expert · made" in _text(today, 'id="today"', 'id="history"')
    assert "· From our AI oil expert" in _text(history, 'id="days"', 'id="markets"')
    for dom in (today, history):
        assert 'id="over">over 0<' in dom
        scroll, inner, _ = _numbers(dom)
        assert scroll <= inner


@pytest.mark.skipif(shutil.which("google-chrome") is None, reason="needs google-chrome")
def test_a_region_change_starts_again_from_its_newest_day(tmp_path: Path) -> None:
    # given step 87's fixture and a second Japan day
    stated, front, ledger = _today_fixture()
    ledger.append(_ledger("2098-11-30", "NKY", "up"))

    # when Today under the US loads two older days, then the Japan chip is pressed
    click = "document.getElementById('earlier').click();"
    script = (
        f"{click} setTimeout(() => {{ {click} setTimeout(() =>"
        " document.querySelector('[data-region=japan]').click(), 150) }, 150);"
    )
    dom = _render(tmp_path, 390, stated, front, "#us-today", ledger=ledger, script=script)

    # then Today shows Japan's newest day alone, its link naming Japan's next older day
    today = _text(dom, 'id="today"', 'id="history"')
    assert "Tue, Dec 2, 2098 : our picks of the day." in today
    assert re.findall(r"\w{3}, \w{3} \d+, 2098", today) == ["Tue, Dec 2, 2098"]
    assert "Show forecasts from Nov 30, 2098" in today and "US tech stocks" not in today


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

    # then Japan has its two cards and not the US one; China says it has none
    assert _numbers(japan)[2] == 2 and "made 2098-12-04." in japan
    assert "A guess on COMP" not in japan
    assert _numbers(china)[2] == 0
    assert "No forecast for China yet." in re.sub(r"<[^>]+>", "", china)


def _pump_today(read: datetime) -> dict[str, object]:
    """Step 92's page data: five places read at ``read``, Berlin's E10 short of stations."""
    at = read.isoformat(timespec="minutes")
    others = ["Hamburg", "Munich", "Cologne", "Frankfurt"]
    return {
        "first": at,
        "last": at,
        "places": [{"place": "Berlin", "e5": 1.745, "e10": None, "diesel": 1.999}]
        + [{"place": p, "e5": 1.879, "e10": 1.819, "diesel": 2.054} for p in others],
        "bulletin": {"day": "2026-11-30", "e5": 1.927, "diesel": 2.105},
    }


@pytest.mark.skipif(shutil.which("node") is None, reason="needs node")
def test_german_pump_prices_show_three_days_and_hide_at_five() -> None:
    # given a read on 2026-12-04 at 14:31 German time
    read = "2026-12-04T14:31+01:00"

    # when the page asks whether it is fresh three days and five days later
    three = _logic(f"pumpFresh('{read}', Date.parse('2026-12-07T14:31+01:00'))")
    five = _logic(f"pumpFresh('{read}', Date.parse('2026-12-09T14:31+01:00'))")

    # then it is shown at three and hidden at five
    assert three is True
    assert five is False


def test_the_page_reads_today_s_pump_prices_and_the_bulletin(tmp_path: Path) -> None:
    # given today's file with Hamburg short of E10 stations, and the Bulletin's seed
    (tmp_path / "pump-today.csv").write_text(
        "place,fuel,price,stations,read\n"
        "Berlin,e5,1.779,35,2026-12-08T14:31+01:00\n"
        "Berlin,e10,1.719,35,2026-12-08T14:31+01:00\n"
        "Berlin,diesel,1.999,35,2026-12-08T14:31+01:00\n"
        "Hamburg,e5,1.879,45,2026-12-08T14:32+01:00\n"
        "Hamburg,e10,,9,2026-12-08T14:32+01:00\n"
        "Hamburg,diesel,1.889,45,2026-12-08T14:32+01:00\n"
    )

    # when the page's data is made
    shown = cli.pump_today_shown(tmp_path, REPO / "data" / "seed")

    # then each place has its three prices and counts, the times read, and the Bulletin a litre
    assert shown is not None
    assert shown["first"] == "2026-12-08T14:31+01:00"
    assert shown["last"] == "2026-12-08T14:32+01:00"
    assert shown["places"] == [
        {
            "place": "Berlin",
            "e5": 1.779,
            "e5_n": 35,
            "e10": 1.719,
            "e10_n": 35,
            "diesel": 1.999,
            "diesel_n": 35,
        },
        {
            "place": "Hamburg",
            "e5": 1.879,
            "e5_n": 45,
            "e10": None,
            "e10_n": 9,
            "diesel": 1.889,
            "diesel_n": 45,
        },
    ]
    bulletin = shown["bulletin"]
    assert isinstance(bulletin, dict)
    assert bulletin["day"] >= "2026-11-30"
    assert cli.pump_today_shown(tmp_path / "none", REPO / "data" / "seed") is None


STUDIES = {
    "sayings": "Old market sayings",
    "mortgage": "Mortgage rates after the Fed",
    "pump": "Pump prices after OPEC+",
    "sweets": "Chocolate, sugar and orange juice",
    "softs": "Orange juice and sugar after the news",
    "layoffs": "Unemployment after layoff news",
    "sports": "Stock markets after a national team wins or loses",
    "hosting": "Stock markets in countries that host the Olympics or the World Cup",
    "depumptoday": "German pump prices today",
    "depump": "German pump prices after OPEC+",
    "ofgem": "The UK's energy price cap",
    "basket": "The food basket",
}


def _shown(dom: str, section: str) -> bool:
    tag = re.search(rf'<section id="{section}"[^>]*>', dom)
    assert tag is not None
    return "hidden" not in tag.group(0)


@pytest.mark.skipif(shutil.which("google-chrome") is None, reason="needs google-chrome")
@pytest.mark.parametrize("dark", [False, True])
@pytest.mark.parametrize("width", [390, 720, 1280])
def test_the_studies_tab_holds_the_five_sections_under_their_regions(
    tmp_path: Path, width: int, dark: bool
) -> None:
    # given a saying and US and UK food basket lines
    extra: dict[str, object] = {
        "sayings": [
            {
                "saying": "Santa Claus rally",
                "verdict": "holds",
                "name": "saying.Santa Claus rally",
                "says": [["saying.holds", {}]],
            }
        ],
        "basket": [
            {"market": "Eggs, a dozen", "text": "Eggs: up 3%.", "forecast": True},
            {"market": "UK: Bread", "text": "Bread: up 2%.", "forecast": True},
        ],
        "pump_today": _pump_today(datetime.now(UTC) - timedelta(hours=1)),
    }

    # when Chrome renders Studies under All, the US, the UK, Germany, Japan, China and World markets
    def page(region: str) -> str:
        shown = (
            "const n = document.getElementById('nostudies');"
            " n.dataset.display = getComputedStyle(n).display;"
            " const s = document.getElementById('depumptoday');"
            " s.dataset.fits = String(s.querySelector('table').scrollWidth <= s.clientWidth);"
        )
        return _render(
            tmp_path, width, [], [], f"#{region}-studies", dark=dark, extra=extra, script=shown
        )

    everything, us, uk, japan = page("all"), page("us"), page("uk"), page("japan")
    germany, china, world = page("germany"), page("china"), page("world")

    # then All has the twelve, the US its nine, Germany its pump prices, the UK the cap and its
    # basket, the sports study every country region, the hosting study every host's region, Japan
    # and China with them, World markets none and says so; no Today holds one; and no sideways
    # scroll
    assert all(_shown(everything, s) for s in STUDIES)
    assert [s for s in STUDIES if _shown(us, s)] == [
        "sayings",
        "mortgage",
        "pump",
        "sweets",
        "softs",
        "layoffs",
        "sports",
        "hosting",
        "basket",
    ]
    assert [s for s in STUDIES if _shown(uk, s)] == ["sports", "hosting", "ofgem", "basket"]
    assert [s for s in STUDIES if _shown(germany, s)] == [
        "sports",
        "hosting",
        "depumptoday",
        "depump",
    ]
    pump = _text(germany, 'id="depumptoday"', 'id="depump"')
    assert "€1.75" in pump
    assert all(p in pump for p in ("Berlin", "Hamburg", "Munich", "Cologne", "Frankfurt"))
    assert all('data-fits="true"' in dom for dom in (everything, germany))
    assert [s for s in STUDIES if _shown(japan, s)] == ["sports", "hosting"]
    assert [s for s in STUDIES if _shown(china, s)] == ["sports", "hosting"]
    for region in ("euro", "canada"):
        assert [s for s in STUDIES if _shown(page(region), s)] == ["sports", "hosting"]
    assert [s for s in STUDIES if _shown(page("switzerland"), s)] == ["sports"]
    assert 'data-display="none"' in japan and 'data-display="none"' in china
    assert not any(_shown(world, s) for s in STUDIES)
    assert "No studies for World markets yet." in _text(world, 'id="studies"', 'id="stats"')
    assert 'data-display="none"' in everything and 'data-display="block"' in world
    for dom in (everything, us, uk, japan, china, world):
        today = dom[dom.index('id="today"') : dom.index('id="history"')]
        assert not any(name in today for name in STUDIES.values())
        assert dom.index('id="studies"') < dom.index('id="sayings"') < dom.index('id="stats"')
        scroll, inner, _ = _numbers(dom)
        assert scroll <= inner


def test_a_day_file_holds_exactly_that_days_ledger_rows(tmp_path: Path) -> None:
    # given three guesses on two days
    ledger = [
        _ledger("2026-12-01", "COMP", "up", "came true", move="10.0 to 11.0"),
        _ledger("2026-12-02", "VIX", "down"),
        _ledger("2026-12-01", "USDJPY", "down", "did not"),
    ]

    # when the day files are written
    index = cli.write_days(ledger, tmp_path / "days")

    # then each day's file has its rows and the History fields only, and the index is newest first
    first = json.loads((tmp_path / "days/2026-12-01.json").read_text())
    assert [r["market"] for r in first] == ["COMP", "USDJPY"]
    assert set(first[0]) == set(cli.DAY_FIELDS) and first[0]["move"] == "10.0 to 11.0"
    assert sorted(p.name for p in (tmp_path / "days").iterdir()) == [
        "2026-12-01.json",
        "2026-12-02.json",
    ]
    assert list(index) == ["2026-12-02", "2026-12-01"]
    assert index["2026-12-01"] == [["COMP", "came true"], ["USDJPY", "did not"]]


@pytest.mark.skipif(shutil.which("node") is None, reason="needs node")
def test_a_days_heading_counts_add_up_by_region() -> None:
    # given a day's markets and grades, one not scored
    pairs = [
        ["COMP", "came true"],
        ["VIX", "did not"],
        ["SPY / ES", ""],
        ["USDJPY", ""],
        ["DXY", "void"],
    ]
    regions = json.dumps(cli.REGIONS)

    # when counted under All, the US and Japan
    got = _logic(f"['all', 'us', 'japan'].map((r) => dayCounts({json.dumps(pairs)}, r, {regions}))")

    # then the parts add up to the whole each time
    assert got == [
        {"n": 5, "right": 1, "wrong": 1, "open": 2, "unscored": 1},
        {"n": 4, "right": 1, "wrong": 1, "open": 1, "unscored": 1},
        {"n": 1, "right": 0, "wrong": 0, "open": 1, "unscored": 0},
    ]


@pytest.mark.skipif(shutil.which("node") is None, reason="needs node")
def test_a_thread_marks_said_held_and_changed_whatever_the_span() -> None:
    # given one market's guesses out of order, two on one day of different spans
    rows = [
        {"stated": "2026-12-03", "horizon": "year", "direction": "up"},
        {"stated": "2026-11-22", "horizon": "week", "direction": "down"},
        {"stated": "2026-12-03", "horizon": "month", "direction": "up"},
        {"stated": "2026-11-28", "horizon": "quarter", "direction": "up"},
        {"stated": "2026-12-04", "horizon": "week", "direction": "down"},
    ]

    # when threaded
    got = _logic(f"thread({json.dumps(rows)}).map((r) => [r.stated, r.horizon, r.mark])")

    # then by day, then span, each set against the one just before it
    assert got == [
        ["2026-11-22", "week", "said"],
        ["2026-11-28", "quarter", "changed to"],
        ["2026-12-03", "month", "held"],
        ["2026-12-03", "year", "held"],
        ["2026-12-04", "week", "changed to"],
    ]


@pytest.mark.skipif(shutil.which("node") is None, reason="needs node")
def test_what_happened_is_worded_from_the_stored_closes() -> None:
    # given checked guesses with their closes, one barely moved, one flat, and an open one
    rows = [
        {"grade": "did not", "direction": "down", "move": "24089.6 to 24129.5"},
        {"grade": "came true", "direction": "up", "move": "1.0520 to 1.0521"},
        {"grade": "did not", "direction": "up", "move": "150 to 150"},
        {"grade": "came true", "direction": "down", "move": "4.12 to 3.9"},
        {"grade": "", "direction": "up", "move": ""},
    ]

    # when each is worded
    got = _logic(f"{json.dumps(rows)}.map(whatHappened)")

    # then the change to one decimal, the closes as stored, nothing while open
    assert got == [
        "We said down; it went up 0.2%, from 24,089.6 to 24,129.5.",
        "We said up; it went up less than 0.1%, from 1.0520 to 1.0521.",
        "We said up; it went nowhere, from 150 to 150.",
        "We said down; it went down 5.3%, from 4.12 to 3.9.",
        None,
    ]


@pytest.mark.skipif(shutil.which("google-chrome") is None, reason="needs google-chrome")
@pytest.mark.parametrize("width", [390, 1280])
def test_history_shows_a_wrong_guess_in_its_day_and_its_thread(tmp_path: Path, width: int) -> None:
    # given a ledger where one wrong guess sits among right ones, and a Japan guess
    ledger = [
        _ledger("2026-11-22", "COMP", "down", "did not", move="24089.6 to 24129.5"),
        _ledger("2026-11-22", "VIX", "up", "came true", move="20 to 22"),
        _ledger("2026-11-28", "COMP", "up", "came true", move="24129.5 to 24500.0"),
        _ledger("2026-11-28", "USDJPY", "down"),
    ]

    # when Chrome renders History under the US by day, every day opened, and then by market
    by_day = _render(tmp_path, width, [], [], hash_="#us-history", open_days=True, ledger=ledger)
    by_market = _render(
        tmp_path,
        width,
        [],
        [],
        hash_="#us-history",
        open_days=True,
        ledger=ledger,
        script="document.querySelector('[data-view=market]').click();",
    )

    # then each day's heading counts its US guesses, the wrong one shown in its day and thread
    # with what happened, the Japan guess left out, and no sideways scroll
    day = " ".join(
        re.sub(
            r"<[^>]+>", " ", by_day[by_day.index('id="days"') : by_day.index('id="markets"')]
        ).split()
    )
    assert "Sun, Nov 22, 2026 2 guesses · 1 came true · 1 did not · 0 still open" in day
    assert "Sat, Nov 28, 2026 1 guess · 1 came true · 0 did not · 0 still open" in day
    assert "✗ Did not We said down; it went up 0.2%, from 24,089.6 to 24,129.5." in day
    assert "USDJPY" not in day and "Japanese yen" not in day
    market = " ".join(
        re.sub(
            r"<[^>]+>",
            " ",
            by_market[by_market.index('id="markets"') : by_market.index('id="stats"')],
        ).split()
    )
    assert "US tech stocks 2 guesses · 1 came true · 1 did not" in market
    assert market.index("First said US tech stocks") < market.index("✗ Did not")
    assert market.index("✗ Did not") < market.index("Changed to higher US tech stocks")
    scroll, inner, _ = _numbers(by_day)
    assert scroll <= inner
    scroll, inner, _ = _numbers(by_market)
    assert scroll <= inner


@pytest.mark.skipif(shutil.which("node") is None, reason="needs node")
def test_a_kinds_four_counts_and_base_rate_sum_by_region() -> None:
    # given guesses with base rates (two checked in the US, one open, one in Japan), and basket lines
    guesses = [
        ["COMP", "came true", "0.6"],
        ["VIX", "did not", "0.45"],
        ["SPY / ES", "", ""],
        ["USDJPY", "came true", "0.5"],
    ]
    basket = [["Eggs", "came true", ""], ["UK: Bread", "", ""]]
    regions = json.dumps(cli.REGIONS)

    # when counted under All, the US and the UK
    got = _logic(
        f"[['all', false], ['us', false], ['uk', false]].map(([r]) => kindCounts({json.dumps(guesses)}, r, {regions}, false))"
        f".concat([kindCounts({json.dumps(basket)}, 'us', {regions}, true), kindCounts({json.dumps(basket)}, 'uk', {regions}, true)])"
    )

    # then in all is the other three added, the plain guess sums the checked base rates, and a
    # kind with no base rates has none
    assert got == [
        {
            "all": 4,
            "open": 1,
            "right": 2,
            "wrong": 1,
            "checked": 3,
            "expected": 1.6,
            "tooFew": True,
        },
        {
            "all": 3,
            "open": 1,
            "right": 1,
            "wrong": 1,
            "checked": 2,
            "expected": 1.1,
            "tooFew": True,
        },
        {
            "all": 0,
            "open": 0,
            "right": 0,
            "wrong": 0,
            "checked": 0,
            "expected": None,
            "tooFew": True,
        },
        {
            "all": 1,
            "open": 0,
            "right": 1,
            "wrong": 0,
            "checked": 1,
            "expected": None,
            "tooFew": True,
        },
        {
            "all": 1,
            "open": 1,
            "right": 0,
            "wrong": 0,
            "checked": 0,
            "expected": None,
            "tooFew": True,
        },
    ]


@pytest.mark.skipif(shutil.which("node") is None, reason="needs node")
def test_the_top_score_counts_the_news_guesses_alone_and_halves_up() -> None:
    # given 3 news guesses checked and one open, other kinds beside them, and nothing checked
    news = [["COMP", "came true"], ["VIX", "did not"], ["USDJPY", "came true"], ["DAX", ""]]
    kinds = [{"kind": "grounded", "rows": [["COMP", "came true"]]}, {"kind": "news", "rows": news}]
    unchecked = [{"kind": "news", "rows": [["DAX", ""]]}]

    # when the top line's score is taken
    got = _logic(
        f"[topScore({json.dumps(kinds)}), topScore({json.dumps(unchecked)}), topScore([]), topScore()]"
    )

    # then the news guesses alone are counted, half of 3 is told as 2, and none checked has no score
    assert got == [{"checked": 3, "right": 2, "coin": 2, "luck": "yes"}, None, None, None]


@pytest.mark.skipif(shutil.which("node") is None, reason="needs node")
def test_the_top_score_calls_it_luck_until_a_coin_does_as_well_under_once_in_100() -> None:
    # given 37 checked with 26 and with 27 right, step 49's bar (27), and 2,000 with 1,000 right
    def kinds(right: int, wrong: int) -> str:
        rows = [["COMP", "came true"]] * right + [["COMP", "did not"]] * wrong
        return json.dumps([{"kind": "news", "rows": rows}])

    # when each is scored
    calls = ", ".join(
        f"topScore({kinds(r, w)}).luck" for r, w in ((26, 11), (27, 10), (1000, 1000))
    )
    got = _logic(f"[{calls}]")

    # then only the one at the bar is not put down to luck
    assert got == ["yes", "no", "yes"]


@pytest.mark.skipif(shutil.which("google-chrome") is None, reason="needs google-chrome")
def test_the_score_equals_stats_and_the_menus_open_choose_and_close(tmp_path: Path) -> None:
    # given the page with three checked news guesses, one of them under Japan
    stated, front, ledger = _today_fixture()
    news = [
        {**ledger[0], "market": m, "grade": g, "base_rate": "0.5"}
        for m, g in (
            ("COMP", "came true"),
            ("USDJPY", "did not"),
            ("VIX", "came true"),
            ("DAX", ""),
        )
    ]
    script = (
        "const q = (s) => document.querySelector(s), log = {};"
        " const press = (n) => n.dispatchEvent(new MouseEvent('click', { bubbles: true, cancelable: true }));"
        " const open = () => [...document.querySelectorAll('.menu')].map((m) => m.open);"
        " log.start = open(); log.region = q('#region-now').textContent; log.lang = q('#lang-now').textContent;"
        " log.links = [...document.querySelectorAll('#langs a')].map((a) => a.getAttribute('href'));"
        " q('#lang-now').click(); log.langOpen = open(); q('#region-now').click(); log.regionOpen = open();"
        " document.dispatchEvent(new KeyboardEvent('keydown', { key: 'Escape' })); log.escaped = open();"
        " q('#region-now').click(); press(q('[data-region=japan]')); log.chosen = open();"
        " log.japanScore = q('#score').textContent;"
        " log.after = q('#region-now').textContent; log.address = location.hash; log.focus = document.activeElement.id;"
        " q('#lang-now').click(); press(q('h1').ownerDocument.querySelector('.sub')); log.outside = open();"
        " press(q('[data-region=all]')); press(q('#score a')); log.tab = q('[role=tab][aria-selected=true]').id;"
        " log.score = q('#score').textContent;"
        " log.tiles = [...q('#kinds .kindcard').querySelectorAll('.counts b')].map((b) => b.textContent);"
        " document.body.appendChild(Object.assign(document.createElement('pre'),"
        " { id: 'log', textContent: JSON.stringify(log) }));"
    )

    # when Chrome opens, chooses from and closes the menus, then follows the score
    dom = _render(
        tmp_path,
        390,
        stated,
        front,
        ledger=ledger,
        kinds=[("news", news)],
        script=script,
        needs="#log",
    )

    # then each menu works alone, and the score is the news kind's tiles
    found = re.search(r'<pre id="log">(.*?)</pre>', dom, re.S)
    assert found is not None
    log = json.loads(html.unescape(found.group(1)))
    assert log["start"] == [False, False] and log["langOpen"] == [True, False]
    assert log["regionOpen"] == [False, True] and log["escaped"] == [False, False]
    assert log["chosen"] == [False, False] and log["outside"] == [False, False]
    assert (log["lang"], log["region"], log["after"]) == ("English", "Region: All", "Region: Japan")
    assert log["address"] == "#japan-today" and log["focus"] == "region-now"
    assert [h.split("#")[0] for h in log["links"]] == [
        "./" if code == "en" else f"{code}/" for code in cli.LANGUAGES
    ]
    assert log["tab"] == "tab-stats" and log["tiles"] == ["4", "1", "2", "1"]
    assert (
        log["japanScore"]
        == log["score"]
        == (
            "2 of our 3 checked news guesses came true. A coin toss would get about 2."
            " It may just be luck."
        )
    )


@pytest.mark.skipif(shutil.which("node") is None, reason="needs node")
def test_too_few_to_judge_under_30_checked() -> None:
    # given a kind with 29 checked and one with 30
    def rows(n: int) -> str:
        return json.dumps([["COMP", "came true", "0.5"]] * n)

    # when counted
    got = _logic(
        f"[kindCounts({rows(29)}, 'all', {{}}, false).tooFew, kindCounts({rows(30)}, 'all', {{}}, false).tooFew]"
    )

    # then 29 is too few and 30 is not
    assert got == [True, False]


def test_each_kind_keeps_its_own_rows_and_the_void_is_left_out() -> None:
    # given two kinds, one with a voided row
    kinds = [
        (
            "news",
            [
                {"market": "COMP", "grade": "came true", "base_rate": "0.6"},
                {"market": "VIX", "grade": "void"},
            ],
        ),
        ("report_day", [{"market": "SPY / ES", "grade": "did not"}]),
    ]

    # when written for the page
    got = cli.kind_rows(kinds)

    # then each kind has only its own rows, no kind sums another, and the void is gone
    assert [k["kind"] for k in got] == ["news", "report_day"]
    assert got[0]["rows"] == [["COMP", "came true", "0.6"]]
    assert got[1]["rows"] == [["SPY / ES", "did not", ""]]


@pytest.mark.skipif(shutil.which("google-chrome") is None, reason="needs google-chrome")
@pytest.mark.parametrize("dark", [False, True])
@pytest.mark.parametrize("width", [390, 720, 1280])
def test_stats_shows_each_kinds_counts_apart_without_a_sideways_scroll(
    tmp_path: Path, width: int, dark: bool
) -> None:
    # given news guesses (one right, one wrong, one open) and live calls (two right)
    kinds = [
        (
            "news",
            [
                _ledger(
                    "2026-11-22",
                    "COMP",
                    "down",
                    "did not",
                    base_rate="0.42",
                    first="2026-11-23",
                    last="2026-11-27",
                ),
                _ledger(
                    "2026-11-22",
                    "VIX",
                    "up",
                    "came true",
                    base_rate="0.5",
                    first="2026-11-23",
                    last="2026-11-27",
                ),
                _ledger("2026-11-28", "SPY / ES", "up"),
            ],
        ),
        (
            "report_day",
            [
                {
                    "stated": "2026-10-14",
                    "last": "2026-10-14",
                    "market": "SPY / ES",
                    "grade": "came true",
                },
                {
                    "stated": "2026-11-13",
                    "last": "2026-11-13",
                    "market": "SPY / ES",
                    "grade": "came true",
                },
            ],
        ),
    ]

    # when Chrome renders Stats under All
    dom = _render(tmp_path, width, [], [], hash_="#all-stats", kinds=kinds, dark=dark)

    # then each kind has its own four counts, the guesses their plain-guess line, none a total of
    # both, the charts are there, and no sideways scroll
    stats = " ".join(
        re.sub(r"<[^>]+>", " ", dom[dom.index('id="kinds"') : dom.index('id="charts"')]).split()
    )
    assert (
        "Quick guesses from the news" in stats
        and "3 In all 1 Still open 1 Came true 1 Did not" in stats
    )
    assert "Report-day calls" in stats and "2 In all 0 Still open 2 Came true 0 Did not" in stats
    assert (
        "Of the 2 we could check, we got 1 right. Always guessing the market's usual way would have got about 0.9 right."
        in stats
    )
    assert "5 In all" not in stats and "3 Came true" not in stats
    assert stats.count("Too early to tell") == 2
    assert dom.count("<svg") == 3 + 1  # the first charts (under 30 known, step 102) and the mark
    scroll, inner, _ = _numbers(dom)
    assert scroll <= inner


# Step 96 (docs/steps/languages.md): every block wider than its box by more than a pixel, outside a
# scroller, written into the page for the test to read.
WIDE_PROBE = (
    "setTimeout(() => { const wide = [...document.querySelectorAll('body *')].filter((n) => {"
    " if (n.closest('svg')) return false;"  # a chart scales with its drawing
    " const s = getComputedStyle(n); if (s.display === 'inline' || s.display === 'none') return false;"
    " for (let p = n; p; p = p.parentElement) { const o = getComputedStyle(p).overflowX;"
    " if (o === 'auto' || o === 'scroll') return false; }"
    " return n.scrollWidth > n.clientWidth + 1 && n.clientWidth > 0; })"
    ".map((n) => n.tagName + '.' + n.className + ' ' + n.textContent.slice(0, 40) + ' ' + n.scrollWidth + '>' + n.clientWidth);"
    " const out = document.createElement('pre'); out.id = 'wide'; out.hidden = true; out.textContent = JSON.stringify(wide);"
    " out.dataset.langs = getComputedStyle(document.getElementById('langs')).display;"
    " document.body.appendChild(out); }, 900);"
)


def _width_langs(
    tmp_path: Path, ledger: list[dict[str, str]], front: list[dict[str, str]]
) -> list[str]:
    """Row 4a: a langs/ file for each of the fixture's days, every guess's texts taken from the
    longest written for 2026-12-10, but every third left out, so it shows in English, marked."""
    written = json.loads((REPO / "docs" / "predicts" / "langs" / "2026-12-10.json").read_text())
    texts = [p["texts"] for k in written.values() for p in k.values() if len(p["texts"]) == 9]
    longest = {
        lang: max((t[lang] for t in texts), key=lambda t: len(t["why"])) for lang in cli.LANGUAGES
    }
    (tmp_path / "langs").mkdir(exist_ok=True)
    days = sorted({r["stated"] for r in ledger})
    for day in days:
        pairs = cli.guess_pairs([r for r in ledger if r["stated"] == day], front, day)
        record = {
            key: {
                kind: {
                    "en_hash": cli.en_hash(en),
                    "texts": {"en": en} | ({} if n % 3 == 2 else longest),
                }
                for kind, en in kinds.items()
            }
            for n, (key, kinds) in enumerate(pairs.items())
        }
        (tmp_path / "langs" / f"{day}.json").write_text(json.dumps(record))
    return days


@pytest.mark.skipif(shutil.which("google-chrome") is None, reason="needs google-chrome")
@pytest.mark.parametrize("dark", [False, True])
@pytest.mark.parametrize("width", [390, 720, 1280])
@pytest.mark.parametrize("view", ["", "#all-history", "#all-stats", "#all-studies"])
@pytest.mark.parametrize("lang", cli.LANGUAGES)
def test_each_language_fits_the_width_and_shows_its_own_words(
    tmp_path: Path, lang: str, view: str, width: int, dark: bool
) -> None:
    # given step 87's day of picks and guesses, every section open, on each tab, and the studies'
    # lines the Python writes, every branch of the food basket's among them (step 96, row 3c)
    from test_languages import _basket_lines, _study_lines

    stated, front, ledger = _today_fixture()
    words = cli.catalogs()[lang]
    studied = _study_lines()
    lines = {
        "basket": _basket_lines(),
        "sayings": [line for line in studied if "saying" in line],
        "usda": [line for line in studied if "group" in line],
    }

    # when Chrome renders it with the language in the address
    dom = _render(
        tmp_path,
        width,
        stated,
        front,
        open_days=True,
        dark=dark,
        ledger=ledger,
        hash_=view,
        script=WIDE_PROBE,
        query=f"?lang={lang}",
        kinds=[(k, ledger) for k in cli.KINDS],
        extra=lines | {"langs": _width_langs(tmp_path, ledger, front)},
    )

    # then the page is in that language, its language chips shown, and nothing is wider than its box
    scroll, inner, cards = _numbers(dom)
    assert cards > 0 or view
    assert scroll <= inner
    wide = re.search(r'<pre id="wide" hidden="" data-langs="(\w+)">(.*?)</pre>', dom)
    assert wide is not None
    assert json.loads(html.unescape(wide.group(2))) == [], lang
    assert wide.group(1) == "flex"
    tab = re.search(r'id="tab-today"[^>]*>([^<]*)<', dom)
    assert tab is not None and html.unescape(tab.group(1)) == words["tab.today"]


@pytest.mark.skipif(shutil.which("google-chrome") is None, reason="needs google-chrome")
def test_a_days_translations_are_read_when_the_page_was_written_before_its_file(
    tmp_path: Path,
) -> None:
    # given step 87's day of picks and guesses, its langs/ files written, but the page's list of
    # them empty, as when the evening's front-page pull request brings the newest day's file
    stated, front, ledger = _today_fixture()
    days = _width_langs(tmp_path, ledger, front)
    probe = (
        "const read = document.createElement('pre'); read.id = 'read';"
        " read.dataset.read = performance.getEntriesByType('resource')"
        ".map((e) => e.name.split('/').slice(-2).join('/')).join(' ');"
        " document.body.append(read);"
    )

    # when Chrome renders it in German, and in English
    german = _render(
        tmp_path,
        1280,
        stated,
        front,
        ledger=ledger,
        query="?lang=de",
        extra={"langs": []},
        script=probe,
    )
    english = _render(
        tmp_path,
        1280,
        stated,
        front,
        ledger=ledger,
        query="?lang=en",
        extra={"langs": []},
        script=probe,
    )

    # then German reads the shown day's file though the list lacks it, and English reads none
    read_de = re.search(r'data-read="([^"]*)"', german)
    read_en = re.search(r'data-read="([^"]*)"', english)
    assert read_de and f"langs/{days[-1]}.json" in read_de.group(1).split()
    assert read_en and not any(r.startswith("langs/") for r in read_en.group(1).split())


# Step 97 (docs/steps/page-restyle.md): the page set for reading.
AUDIT = Path(__file__).parent / "page_audit.js"
UMAMI = re.compile(r'<script defer src="https://cloud\.umami\.is.*?</script>', re.S)


def _built(out: Path) -> None:
    """The page and its stats sub-pages under ``out/predicts`` as the evening job writes them,
    from the published data and ledger, the counter left out and the audit put in."""
    shutil.copytree(REPO / "docs" / "predicts", out / "predicts", dirs_exist_ok=True)
    published = (REPO / "docs" / "predicts" / "index.html").read_text()
    data = re.search(r'<script id="data" type="application/json">(.*?)</script>', published, re.S)
    assert data is not None
    probe = f"<script>settled(() => {{ {AUDIT.read_text()} }}, 1500)</script></body>"
    page = cli.predicts_page(json.loads(data.group(1)))
    (out / "predicts" / "index.html").write_text(
        UMAMI.sub("", page).replace("<head>", "<head>" + SETTLED, 1).replace("</body>", probe)
    )
    cli.write_page_files(out / "predicts")
    ledger = cli._read_rows(REPO / "docs" / "predicts" / "our-guesses.csv")
    guesses = [g for g in ledger if g["guesser"] == "news"]
    stats = out / "predicts" / "stats" / "index.html"
    cli.write_stats(stats, guesses, cli.promoted_tags(guesses), ledger)
    for sub in stats.parent.rglob("index.html"):
        text = UMAMI.sub("", sub.read_text()).replace("<head>", "<head>" + SETTLED, 1)
        sub.write_text(text.replace("</body>", probe))


def _audits(out: Path, paths: list[str], width: int, dark: bool) -> list[dict[str, object]]:
    """Each of ``paths`` under ``out`` in a frame ``width`` pixels wide, in Chrome's own light
    or dark preference (so the page's media query is what is read): the audit of each."""
    frames = "".join(
        f"<iframe src='{p}' style='width:{width}px;height:1000px;border:0'></iframe>" for p in paths
    )
    (out / "frame.html").write_text(
        frames + "<script>setTimeout(function look() {"
        " const audits = [...document.querySelectorAll('iframe')].map((f) =>"
        " f.contentDocument.getElementById('audit'));"
        " if (audits.includes(null)) { setTimeout(look, 100); return }"
        " document.body.textContent = 'AUDIT' + JSON.stringify("
        "audits.map((a) => JSON.parse(a.textContent))) + 'END' }, 100)</script>"
    )
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(out))
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        dom = subprocess.run(
            [
                "google-chrome",
                "--headless=new",
                "--disable-gpu",
                "--no-sandbox",
                f"--blink-settings=preferredColorScheme={0 if dark else 1}",
                "--virtual-time-budget=120000",
                "--window-size=1400,1000",
                "--dump-dom",
                f"http://127.0.0.1:{server.server_address[1]}/frame.html",
            ],
            capture_output=True,
            text=True,
            timeout=180,
            check=True,
        ).stdout
    finally:
        server.shutdown()
    found = re.search(r"AUDIT(.*?)END", dom, re.S)
    assert found is not None
    return list(json.loads(html.unescape(found.group(1))))


@pytest.mark.skipif(shutil.which("google-chrome") is None, reason="needs google-chrome")
@pytest.mark.parametrize("dark", [False, True])
@pytest.mark.parametrize("width", [390, 1280])
@pytest.mark.parametrize("lang", cli.LANGUAGES)
def test_the_page_and_its_stats_read_easily(
    tmp_path: Path, lang: str, width: int, dark: bool
) -> None:
    # given the page and the stats sub-page as published, in a language
    _built(tmp_path)
    stats = "stats/index.html" if lang == "en" else f"stats/{lang}/index.html"

    # when Chrome shows each tab with every <details> open
    page, sub = _audits(
        tmp_path, [f"predicts/index.html?lang={lang}", f"predicts/{stats}"], width, dark
    )

    # then every text is dark enough on its background, none is small, no line is cramped or too
    # long, no image lies under text, nothing is loaded from another host, and the body is 18 px
    # on 1.5 lines
    for audit in (page, sub):
        assert audit is not None and int(str(audit["seen"])) > 100
        assert {k: audit[k] for k in ("contrast", "small", "line", "wide", "images", "hosts")} == {
            "contrast": [],
            "small": [],
            "line": [],
            "wide": [],
            "images": [],
            "hosts": [],
        }
        body = dict(audit["body"])  # type: ignore[call-overload]
        assert body["size"] >= 18 and body["height"] >= 1.5


@pytest.mark.skipif(shutil.which("google-chrome") is None, reason="needs google-chrome")
@pytest.mark.parametrize("lang", ["en", "uk"])
def test_the_two_typefaces_load_from_the_site(tmp_path: Path, lang: str) -> None:
    # given the page and the stats sub-page as published
    _built(tmp_path)
    stats = "stats/index.html" if lang == "en" else f"stats/{lang}/index.html"

    # when Chrome shows them in a Latin and a Cyrillic language
    page, sub = _audits(
        tmp_path, [f"predicts/index.html?lang={lang}", f"predicts/{stats}"], 1280, False
    )

    # then both families are loaded and the title, a market's name and a tab are set in them
    for audit in (page, sub):
        assert {"Source Serif 4:loaded", "Source Sans 3:loaded"} <= set(audit["fonts"])  # type: ignore[call-overload]
    assert page["rendered"] == {  # type: ignore[index]
        "h1": "Source Serif 4:true",
        ".market": "Source Serif 4:true",
        ".tabs button": "Source Sans 3:true",
        "body": page["rendered"]["body"],  # type: ignore[index]
    }
    assert sub["rendered"]["h1"] == "Source Serif 4:true"  # type: ignore[index]


@pytest.mark.skipif(shutil.which("google-chrome") is None, reason="needs google-chrome")
@pytest.mark.parametrize("dark", [False, True])
def test_every_kind_of_card_reads_easily(tmp_path: Path, dark: bool) -> None:
    # given step 87's fixture: picks, graded, taken back, each guesser, up and down
    stated, front, ledger = _today_fixture()
    probe = f"setTimeout(() => {{ {AUDIT.read_text()} }}, 300);"
    shutil.copytree(Path(cli.__file__).parent / "fonts", tmp_path / "fonts")

    # when Chrome renders Today with every day shown
    click = "document.getElementById('earlier').click();"
    clicks = f"{click} setTimeout(() => {{ {click} setTimeout(() => {{ {click} {probe} }}, 150) }}, 150);"
    dom = _render(
        tmp_path,
        1280,
        stated,
        front,
        "#us-today",
        True,
        dark,
        ledger,
        script=clicks,
        needs="#audit",
    )

    # then each card's words pass the contrast and size bars
    found = re.search(r'<pre id="audit">(.*?)</pre>', dom, re.S)
    assert found is not None
    audit = json.loads(html.unescape(found.group(1)))
    assert audit["seen"] > 100
    assert (audit["contrast"], audit["small"], audit["images"]) == ([], [], [])


def test_the_fonts_weigh_at_most_400_kb_and_swap() -> None:
    # given the fonts the page serves
    fonts = Path(cli.__file__).parent / "fonts"
    page = cli.predicts_template()

    # when their sizes and faces are read
    total = sum(f.stat().st_size for f in fonts.glob("*.woff2"))
    faces = re.findall(r"@font-face \{.*?\}", page, re.S)

    # then four files of 400 KB or less in all, each face swapping in when it loads
    assert len(list(fonts.glob("*.woff2"))) == 4 and total <= 400_000
    assert len(faces) == 4 and all("font-display: swap" in f for f in faces)
    assert (fonts / "OFL.txt").read_text().count("Reserved Font Name 'Source'") == 2


def test_the_page_names_no_other_host_but_the_counter() -> None:
    # given the page's and the stats sub-page's templates
    templates = [
        cli.predicts_template(),
        (Path(cli.__file__).parent / "stats.html").read_text(),
    ]

    # when every src and stylesheet they name is read
    named = {
        url
        for t in templates
        for url in re.findall(
            r'(?:src=|<link rel="stylesheet" href=|url\()"?(https?://[^"\s)]+)', t
        )
    }

    # then the counter is the only one
    assert named == {"https://cloud.umami.is/script.js"}


def test_dark_mode_reads_the_same_whether_chosen_or_preferred() -> None:
    # given the page's two dark blocks: the reader's preference and a chosen theme
    page = (Path(cli.__file__).parent / "predicts.html").read_text()
    preferred = re.search(r':root:not\(\[data-theme="light"\]\) \{(.*?)\}', page, re.S)
    chosen = re.search(r':root\[data-theme="dark"\] \{(.*?)\}', page, re.S)

    # when their tokens are read
    assert preferred is not None and chosen is not None

    # then they are the same
    assert preferred.group(1).split() == chosen.group(1).split()


def _langs_fixture(tmp_path: Path) -> list[dict[str, str]]:
    """Row 4a's day: COMP on the front page and written in German; VIX written in German and
    Japanese; SPY held back in German; UST10Y's English changed since it was written; and an
    older day with no file."""
    day = "2026-12-10"
    ledger = [
        _ledger(day, m, "down", last="2099-01-30", statement=f"{m} lower.", reasoning=f"{m} why.")
        for m in ("COMP", "VIX", "SPY / ES", "UST10Y / ZN")
    ] + [_ledger("2026-12-09", "ITB", "down", last="2099-01-30", reasoning="ITB why.")]
    front = _front(day, "COMP", last="2099-01-30")

    def pair(en: dict[str, str], **texts: dict[str, str]) -> dict[str, object]:
        return {"en_hash": cli.en_hash(en), "texts": {"en": en, **texts}}

    def en(r: dict[str, str]) -> dict[str, str]:
        return {"statement": r["statement"], "why": r["reasoning"]}

    comp, vix, spy, ust = ledger[:4]
    record = {
        cli.guess_key(comp): {
            "ledger": pair(en(comp), de={"statement": "COMP tiefer.", "why": "COMP weil."}),
            "front": pair(
                {"statement": front["statement"], "why": front["why"]},
                de={"statement": "Vorne tiefer.", "why": "Vorne weil."},
            ),
        },
        cli.guess_key(vix): {
            "ledger": pair(
                en(vix),
                de={"statement": "VIX tiefer.", "why": "VIX weil. Noch ein Satz."},
                ja={"statement": "VIXは下がる。", "why": "最初の文。次の文。"},
            )
        },
        cli.guess_key(spy): {"ledger": pair(en(spy))},
        cli.guess_key(ust): {
            "ledger": pair(
                {"statement": "Old words.", "why": "Old why."},
                de={"statement": "Alt.", "why": "Alt."},
            )
        },
    }
    (tmp_path / "langs").mkdir()
    (tmp_path / "langs" / f"{day}.json").write_text(json.dumps(record))
    cli._write_rows(tmp_path / "front.csv", cli.FRONT_FIELDS, [front])
    return ledger


def _plain(dom: str, start: str, end: str) -> str:
    return " ".join(re.sub(r"<[^>]+>", " ", dom[dom.index(start) : dom.index(end)]).split())


def test_a_guess_shows_in_the_chosen_language_or_in_english_marked(tmp_path: Path) -> None:
    # given a day's guesses written in German but one held back, one stale, an older day with
    # no file, and a front page card
    ledger = _langs_fixture(tmp_path)
    front = cli._read_rows(tmp_path / "front.csv")
    extra = {"langs": ["2026-12-10"]}

    # when Chrome renders Today and History in German, every panel opened, and Today in English
    today = _render(
        tmp_path, 1280, [], front, "#us", True, ledger=ledger, extra=extra, query="?lang=de"
    )
    history = _render(
        tmp_path, 1280, [], front, "#us-history", True, ledger=ledger, extra=extra, query="?lang=de"
    )
    english = _render(tmp_path, 1280, [], front, "#us", True, ledger=ledger, extra=extra)

    # then the front card and VIX show in German, SPY (held back) and UST10Y (stale) in English
    # marked; History shows the ledger's German, and the older day in English, marked
    shown = _plain(today, 'id="predictions"', 'id="history"')
    assert "Vorne tiefer." in shown and "Vorne weil." in shown
    assert "VIX tiefer." in shown and "VIX weil." in shown and "Noch ein Satz." in shown
    assert "SPY / ES lower. (auf Englisch)" in shown
    assert "UST10Y / ZN lower. (auf Englisch)" in shown and "Alt." not in shown
    days = _plain(history, 'id="days"', 'id="markets"')
    assert "COMP tiefer." in days and "VIX tiefer." in days and "Vorne" not in days
    assert "ITB down, said 2026-12-09. (auf Englisch)" in days
    plain = _plain(english, 'id="predictions"', 'id="history"')
    assert "(in English)" not in plain and "A guess on COMP, made 2026-12-10." in plain


def test_a_chinese_or_japanese_reasoning_splits_after_its_first_sentence(tmp_path: Path) -> None:
    # given VIX's reasoning in Japanese, two sentences ended by 。
    ledger = _langs_fixture(tmp_path)
    front = cli._read_rows(tmp_path / "front.csv")

    # when Chrome renders Today in Japanese
    dom = _render(
        tmp_path,
        1280,
        [],
        front,
        "#us",
        ledger=ledger,
        extra={"langs": ["2026-12-10"]},
        query="?lang=ja",
    )

    # then the card's why holds the first sentence and its full reasoning the second
    card = next(
        c
        for c in re.findall(r"<li class=\"card[^\"]*\".*?</li>", dom, re.S)
        if "VIXは下がる。" in c
    )
    why = re.search(r"<p class=\"why\">(.*?)</p>", card, re.S)
    assert why is not None and "最初の文。" in why.group(1) and "次の文。" not in why.group(1)
    assert re.search(r"<details class=\"more\">.*次の文。", card, re.S)


@pytest.mark.skipif(shutil.which("google-chrome") is None, reason="needs google-chrome")
def test_the_logo_and_title_lead_to_the_front_page(tmp_path: Path) -> None:
    # given the page open on the US stats, the logo pressed once
    stated, front, ledger = _today_fixture()
    press = (
        "if (!sessionStorage.getItem('pressed')) { sessionStorage.setItem('pressed', '1');"
        " document.querySelector('#home svg').dispatchEvent(new MouseEvent('click',"
        " { bubbles: true, cancelable: true })); }"
        " else { document.querySelector('main').prepend(Object.assign(document.createElement('i'),"
        " { id: 'at', textContent: location.pathname + ' '"
        " + document.querySelector('[role=tab][aria-selected=true]').id + ' '"
        " + document.querySelector('#regions [aria-pressed=true], #regions [aria-current]').textContent"
        " })) }"
    )

    # when Chrome follows it, and when the page is read in German
    dom = _render(
        tmp_path, 390, stated, front, "#us-stats", ledger=ledger, script=press, needs="#at"
    )
    german = _render(tmp_path, 390, stated, front, "#us-stats", ledger=ledger, query="?lang=de")

    # then All and Today open, and the German link keeps the language
    at = re.search(r'<i id="at">(.*?)</i>', dom)
    assert at is not None and at.group(1) == "/ tab-today All"
    link = re.search(r'<a class="home" id="home" href="(.*?)">(.*?)</a>', german, re.S)
    assert link is not None and link.group(1) == "de/"
    assert "<svg" in link.group(2) and "<h1" in link.group(2)


# Step 99 (docs/steps/theme-switch.md): the light and dark switch.
THEME_PROBE = """<script>
const wait = (ms) => new Promise((r) => setTimeout(r, ms));
const frame = document.querySelector('iframe');
const open = (src) => new Promise((r) => { frame.onload = () => frame.contentWindow.settled(r, 800); frame.src = src; });
const look = () => { const d = frame.contentDocument; const b = d.getElementById('theme');
  return { early: frame.contentWindow.earlyBg, bg: getComputedStyle(d.body).backgroundColor,
    theme: d.documentElement.getAttribute('data-theme'), pressed: b && b.getAttribute('aria-pressed'),
    label: b && b.getAttribute('aria-label'), text: getComputedStyle(d.body).color,
    card: d.querySelector('.card') && getComputedStyle(d.querySelector('.card')).backgroundColor,
    link: d.querySelector('a:not(#langs a, #home)') && getComputedStyle(d.querySelector('a:not(#langs a, #home)')).color }; };
const press = () => frame.contentDocument.getElementById('theme').click();
(async () => {
  const out = {}; localStorage.clear();
  for (const [name, src] of [['page', 'predicts/index.html'], ['en', 'predicts/stats/index.html'],
                             ['uk', 'predicts/stats/uk/index.html']]) {
    localStorage.clear(); await open(src); const start = look();
    press(); const once = look(); press(); const twice = look(); press();
    await open(src); const kept = look();
    out[name] = { start, once, twice, kept };
  }
  await open('predicts/index.html');
  out.moving = [...frame.contentDocument.querySelectorAll('*')].filter((n) =>
    /all|color/.test(getComputedStyle(n).transitionProperty) && getComputedStyle(n).transitionDuration !== '0s').length;
  localStorage.setItem('theme', 'blue'); await open('predicts/index.html'); out.blue = look();
  await open('predicts/blocked.html'); press(); out.blocked = look();
  document.body.textContent = 'THEME' + JSON.stringify(out) + 'END';
})();
</script>"""


def _themes(out: Path, dark: bool) -> dict[str, Any]:
    """The page and two stats sub-pages in Chrome with the device light or dark: each one's
    look at the start, after one press, after two, and reopened after a third; plus the count of
    elements with a colour transition, the page with a nonsense kept theme, and the page pressed
    once with its storage blocked."""
    early = (
        "<body>\n<script>window.earlyBg = getComputedStyle(document.body).backgroundColor</script>"
    )
    for page in (out / "predicts").rglob("index.html"):
        text = page.read_text()
        page.write_text(text.replace("<body>", early, 1))
    blocked = "<head>\n<script>Object.defineProperty(window, 'localStorage', {get() { throw new Error('blocked'); }})</script>"
    page = (out / "predicts" / "index.html").read_text()
    (out / "predicts" / "blocked.html").write_text(page.replace("<head>", blocked, 1))
    (out / "frame.html").write_text(
        "<iframe style='width:1280px;height:900px;border:0'></iframe>" + THEME_PROBE
    )
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(out))
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        dom = subprocess.run(
            [
                "google-chrome",
                "--headless=new",
                "--disable-gpu",
                "--no-sandbox",
                f"--blink-settings=preferredColorScheme={0 if dark else 1}",
                "--virtual-time-budget=120000",
                "--dump-dom",
                f"http://127.0.0.1:{server.server_address[1]}/frame.html",
            ],
            capture_output=True,
            text=True,
            timeout=180,
            check=True,
        ).stdout
    finally:
        server.shutdown()
    found = re.search(r"THEME(.*?)END", dom, re.S)
    assert found is not None
    return dict(json.loads(html.unescape(found.group(1))))


@pytest.mark.skipif(shutil.which("google-chrome") is None, reason="needs google-chrome")
@pytest.mark.parametrize("dark", [False, True])
def test_the_switch_turns_the_theme_and_keeps_it(tmp_path: Path, dark: bool) -> None:
    # given the page and its sub-pages as published, on a device set light or dark
    _built(tmp_path)
    light, charcoal = "rgb(255, 255, 255)", "rgb(25, 25, 25)"
    device, other = (charcoal, light) if dark else (light, charcoal)

    # when each is opened, its switch pressed once, twice, a third time, and it is opened again
    seen = _themes(tmp_path, dark)

    # then it starts in the device's theme, a press turns it, a second turns it back, and the
    # third press is kept: painted before any script of the body runs, the name in its language
    for name in ("page", "en", "uk"):
        start, once, twice, kept = (seen[name][k] for k in ("start", "once", "twice", "kept"))
        assert (start["bg"], start["early"], start["pressed"]) == (
            device,
            device,
            str(dark).lower(),
        )
        assert (once["bg"], once["pressed"]) == (other, str(not dark).lower())
        assert once["theme"] == ("light" if dark else "dark")
        assert (twice["bg"], twice["pressed"]) == (device, str(dark).lower())
        assert (kept["early"], kept["bg"]) == (other, other)
    assert seen["page"]["start"]["label"] == "Dark theme"
    assert seen["uk"]["start"]["label"] == "Темна тема"
    # and nothing fades from one theme to the other, and a nonsense kept value is ignored
    assert seen["moving"] == 0
    # and the dark theme is the owner's soft charcoal: cards, text and links
    night = seen["page"]["start" if dark else "once"]
    assert (night["card"], night["text"], night["link"]) == (
        "rgb(34, 34, 34)",
        "rgb(232, 232, 232)",
        "rgb(154, 180, 216)",
    )
    assert (seen["blue"]["bg"], seen["blue"]["theme"]) == (device, None)
    # and with storage blocked, as in a private window, a press still turns it for the visit
    assert (seen["blocked"]["bg"], seen["blocked"]["pressed"]) == (other, str(not dark).lower())


def test_the_charts_are_written_into_the_page_never_turned_into_html_by_it() -> None:
    # given the page's data with the day-by-day charts' markup
    told = {
        "written": "2026-12-13",
        "charts": '<section class="kind" data-kind="guess">x</section>',
    }

    # when the page is written
    page = cli.predicts_page(told)

    # then the charts sit in their slot as markup, the data no longer holds them, and no script
    # of the page sets innerHTML from the data (CodeQL's js/xss-through-dom held the evening's
    # pages from 2026-12-10 to 2026-12-13)
    assert '<div id="charts"><section class="kind" data-kind="guess">x</section></div>' in page
    data = re.search(r'<script id="data" type="application/json">(.*?)</script>', page, re.S)
    assert data is not None and "charts" not in json.loads(data.group(1))
    assert "innerHTML = data." not in page


def test_headless_chrome_leaves_no_profile_in_the_home_cache() -> None:
    # given the home cache's headless profiles as they are now
    home = Path.home() / ".cache" / "google-chrome-headless"
    before = set(home.iterdir()) if home.exists() else set()

    # when Chrome renders a page as the page tests do
    subprocess.run(
        [
            "google-chrome",
            "--headless=new",
            "--disable-gpu",
            "--no-sandbox",
            "--dump-dom",
            "data:text/html,<p>hi</p>",
        ],
        capture_output=True,
        timeout=60,
        check=True,
    )

    # then it left no profile folder there
    after = set(home.iterdir()) if home.exists() else set()
    assert after - before == set()
