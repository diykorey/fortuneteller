"""Step 96 (docs/steps/languages.md): the page's nine catalogs."""

import json
import re
import shutil
import subprocess
from datetime import date
from html.parser import HTMLParser
from pathlib import Path

import pytest

import fortuneteller.__main__ as cli

PAGE = Path(cli.__file__).parent / "predicts.html"
CATALOG = Path(cli.__file__).parent / "catalog"
# Values the script compares with data, never shows: grades and marks from the ledger, market and
# kind keys, time zones, link and CSS words. The basket prefixes and the kind's name are data the
# Python still writes in English (row 2).
NOT_SHOWN = {
    ".menu summary",  # step 105: a selector, and a key's name
    "Escape",
    "came true",
    "did not",
    "changed to",
    "US home prices",
    "America/New_York",
    "Europe/Berlin",
    "noopener nofollow",
    "entries thread",
    ".switch button",
    "Canada: ",
    "Germany: ",
    "Switzerland: ",
    "China: ",
}

# Strings whose English gives a fixed count of the page's own parts in words ("the two kinds"), not
# a fact from data, so its versions may too: the two kinds, the two charts.
IN_WORDS = {"how.scored", "kind.report_day.words", "chart.intro"}
# Row 3a: a study's English writes some counts in words ("twelve cases", "eight meetings"); each
# study string that does may do so in every language, its digits still matched; row 3c: a food's
# name too ("a dozen").
IN_WORDS |= {
    key
    for key, message in json.loads((CATALOG / "en.json").read_text()).items()
    if key.startswith(("study.", "food."))
    and re.search(
        r"\b("
        + "|".join(json.loads((CATALOG / "en.json").read_text())["check.number_words"])
        + r")\b",
        re.sub(r"<[^>]+>", "", str(message)).lower(),
    )
}


def _arguments(message: str) -> list[str]:
    """The ICU MessageFormat arguments a message uses, each select with its options' keys and each
    plural with "other", each once; the words inside options are not arguments, and an argument
    repeated in each option, as a language's counter words need, counts once."""
    found: list[str] = []
    at = 0

    def body() -> None:
        nonlocal at
        while at < len(message) and message[at] != "}":
            if message[at] != "{":
                at += 1
                continue
            at += 1
            name = re.match(r"\s*(\w+)\s*", message[at:])
            assert name is not None, message
            at += name.end()
            if message[at] == "}":
                found.append(name.group(1))
                at += 1
                continue
            kind = re.match(r",\s*(\w+)\s*,", message[at:])
            assert kind is not None, message
            at += kind.end()
            keys = []
            while True:
                key = re.match(r"\s*([=\w]+)\s*\{", message[at:])
                if key is None:
                    break
                keys.append(key.group(1))
                at += key.end()
                body()
                at += 1
            at += re.match(r"\s*\}", message[at:]).end()  # type: ignore[union-attr]
            shown = sorted(keys) if kind.group(1) == "select" else ["other" in keys]
            found.append(f"{name.group(1)} {kind.group(1)} {shown}")

    body()
    return sorted(set(found))


def _number_words(message: str, words: list[str]) -> list[str]:
    """The language's number words in a message, as whole words, or anywhere for a CJK numeral; a
    CJK month's name (五月, May) is a name, not a count, and left out, as ``_digits`` leaves 5月;
    so is salmon's (三文鱼), whose 三 is a sound (row 3c), and Wikipedia's (维基百科)."""
    plain = re.sub(r"\{\s*\w+\s*\}", " ", message)
    plain = re.sub(r"[一二三四五六七八九十]+月|三文鱼|维基百科", " ", plain)
    return [
        w
        for w in words
        if (
            w in plain
            if re.match(r"[\u3000-\u9fff]", w)
            else re.search(rf"(?<!\w){w}(?!\w)", plain, re.I)
        )
    ]


def _tags(message: str) -> list[str]:
    return sorted(re.findall(r"<[^>]+>", message))


def _digits(message: str) -> list[str]:
    """The numbers written in digits, a thousands separator of any language joined (7,755, 7.755,
    7 755 and 7755 alike) and a Chinese or Japanese month (11月, 10〜12月), a month's name elsewhere, left
    out (row 3a)."""
    text = re.sub(r"<[^>]+>|\{[^{}]*\}", "", message)
    text = re.sub(r"(?<=\d)[,.\u00a0\u202f\u2009 ](?=\d{3}(?!\d))", "", text)
    return sorted(re.findall(r"\d+", re.sub(r"\d+(?=(?:\s*[〜~～\-–]\s*\d+)?\s*月)", "", text)))


def test_every_language_has_every_key_with_the_same_placeholders_tags_and_digits() -> None:
    # given the nine catalogs
    catalogs = cli.catalogs()
    english = catalogs["en"]

    # when each is compared with the English, key by key (part 1 of the fact check)
    problems = [
        f"{code} {key}: {what}"
        for code, catalog in catalogs.items()
        for key in sorted(english.keys() | catalog.keys())
        if key not in ("lang.name", "check.number_words")
        for words in [[] if key in IN_WORDS else catalog["check.number_words"]]
        for what, a, b in (
            ("key", key in catalog, key in english),
            ("arguments", _arguments(str(catalog.get(key))), _arguments(str(english.get(key)))),
            ("number words", _number_words(str(catalog.get(key)), words), []),
            ("tags", _tags(str(catalog.get(key))), _tags(str(english.get(key)))),
            ("digits", _digits(str(catalog.get(key))), _digits(str(english.get(key)))),
            ("links", str(catalog.get(key)).count("://"), str(english.get(key)).count("://")),
        )
        if a != b
    ]

    # then all nine are there and none differs
    assert list(catalogs) == list(cli.LANGUAGES)
    assert all(isinstance(c["check.number_words"], list) for c in catalogs.values())
    assert all(c["lang.name"] for c in catalogs.values())
    assert problems == []


class _Text(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.found: list[str] = []
        self.scripts: list[str] = []  # the kept theme's, in <head> (step 99): read as script
        self.tag = ""

    def handle_data(self, data: str) -> None:
        if self.tag == "script":
            self.scripts.append(data)
        elif re.search(r"[^\W\d_]{2}", data):
            self.found.append(data.strip())

    def handle_endtag(self, tag: str) -> None:
        self.tag = ""

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self.tag = tag
        for name, value in attrs:
            if name in ("aria-label", "title", "alt", "placeholder") and value:
                self.found.append(value)


def test_no_words_are_left_in_the_page_outside_the_catalogs() -> None:
    # given the page, its study sections included (row 3a)
    page = PAGE.read_text()
    markup = page[: page.index('<script id="data"')]
    markup = re.sub(r"<style>.*?</style>", "", markup, flags=re.S)
    markup = markup.replace(
        "__LOGO__", ""
    )  # the mark, filled in as an unlabelled drawing (step 97)
    script = page[page.index("<script>\n", page.index('<script id="data"')) :]

    # when its text and the script's string literals that read as words are listed
    text = _Text()
    text.feed(markup)
    script = re.sub(r"(^|\s)//.*$", "", "".join(text.scripts) + script, flags=re.M)
    literals = [
        next(g for g in m.groups() if g is not None)
        for m in re.finditer(r"'((?:[^'\\\n]|\\.)*)'|\"((?:[^\"\\\n]|\\.)*)\"", script)
    ]
    words = [
        s
        for s in literals
        if (re.search(r"[A-Za-z]{3,}\s+[A-Za-z]{2,}", s) or re.match(r"[A-Z][a-z]+", s))
        and s not in NOT_SHOWN
    ]

    # then there are none
    assert text.found == []
    assert words == []


def _logic(call: str) -> object:
    page = PAGE.read_text()
    block = page[page.index("// logic:start") : page.index("// logic:end")]
    words = f"globalThis.CATALOGS = {json.dumps(cli.catalogs())};\n"
    script = words + block + f"\nprocess.stdout.write(JSON.stringify({call}));"
    out = subprocess.run(["node", "-"], input=script, capture_output=True, text=True, check=True)
    return json.loads(out.stdout)


@pytest.mark.skipif(shutil.which("node") is None, reason="needs node")
def test_the_language_is_the_address_then_the_kept_then_the_browsers_then_english() -> None:
    # given an address, a kept choice and a browser's languages in turn
    cases = [
        ["de", "fr", ["ja"]],
        [None, "fr", ["ja"]],
        [None, None, ["de-CH", "fr"]],
        [None, None, ["zh-TW"]],
        [None, None, ["pt-BR", "uk-UA"]],
        ["xx", None, ["pt"]],
        [None, None, []],
    ]

    # when the page picks one for each
    got = _logic(f"{json.dumps(cases)}.map((c) => pickLanguage(...c))")

    # then the first it offers wins, on the base language, and English when none is offered
    assert got == ["de", "fr", "de", "zh-Hans", "uk", "en", "en"]


@pytest.mark.skipif(shutil.which("node") is None, reason="needs node")
def test_what_happened_takes_the_chosen_languages_numbers() -> None:
    # given a checked guess
    row = {"grade": "did not", "direction": "down", "move": "24089.6 to 24129.5"}

    # when it is worded in English and in German
    got = _logic(
        f"['en', 'de'].map((l) => {{ LANG = l; return whatHappened({json.dumps(row)}); }})"
    )

    # then each writes the closes and the change in its own way
    assert got[0] == "We said down; it went up 0.2%, from 24,089.6 to 24,129.5."
    assert "24.089,6" in got[1] and "24.129,5" in got[1] and "0,2" in got[1]


def test_the_cards_kinds_and_charts_carry_no_english_sentence() -> None:
    # given a stated forecast of each shape, and every kind with rows to chart
    data = {
        "ask": [
            {
                "name": "cpi",
                "latest": {"day": "2026-12-08", "kind": "above"},
                "cells": [
                    {
                        "kind": "above",
                        "span": "week",
                        "market": "UGA",
                        "market_name": "Gasoline",
                        "answer": "up",
                        "right": 20,
                        "graded": 31,
                        "verdict": "holds",
                        "period": False,
                        "open_until": "2026-12-15",
                    }
                ],
            }
        ],
        "forecasts": [
            {
                "market": m,
                "span": s,
                "right": 402,
                "called": 666,
                "verdict": "holds",
                "now": "up",
                "latest": "2026-09-01" if m == cli.HOME else None,
            }
            for m, s in (("SPY / ES", "month"), (cli.HOME, "year"))
        ],
    }
    rows = [
        {"stated": "2026-11-23", "last": "2026-11-30", "market": "COMP", "grade": g}
        for g in ("came true", "did not", "", "void")
    ]
    kinds = [(k, rows) for k in cli.KINDS]

    # when the page's data is written
    told = [{k: v for k, v in t.items() if k != "row"} for t in cli.stated(data, date(2026, 12, 9))]
    written = json.dumps({"stated": told, "kinds": cli.kind_rows(kinds)})
    for code in (cli.HOME, cli.CAME_TRUE, cli.DID_NOT):  # a market's key and the grades
        written = written.replace(code, "")
    charts = re.sub(r"<[^>]+>", " ", cli.day_section(kinds))

    # then no value reads as English words: each is a key, a code, a number or a date
    assert [t["shape"] for t in told] == ["news", "run", "home"]
    assert re.findall(r"[A-Za-z]{3,} [A-Za-z]{2,}", written) == []
    assert re.findall(r"[A-Za-z]{2,}", charts) == []


def test_the_plain_market_names_are_the_ones_the_python_uses() -> None:
    # given the English catalog
    english = cli.catalogs()["en"]

    # when its plain market names are read
    plain = {k.removeprefix("plain."): v for k, v in english.items() if k.startswith("plain.")}

    # then they are the Python's, so prompts and the page name a market alike
    assert plain == cli.PLAIN_MARKETS


def _cases(message: str) -> list[dict[str, object]]:
    """Arguments to fill ``message`` with: each select's every option, each plural at 0, 1, 2, 5,
    21 and 1.5, and each plain argument as a number, then as a word."""
    found = _arguments(message)
    base: dict[str, object] = {}
    varied: list[tuple[str, list[object]]] = []
    for a in found:
        name, *rest = a.split(" ", 1)
        if rest and rest[0].startswith("select"):
            keys = [k for k in re.findall(r"'([^']+)'", rest[0])]
            base[name] = keys[0]
            varied.append((name, keys))
        elif rest:
            base[name] = 2
            varied.append((name, [0, 1, 2, 5, 21, 1.5]))
        else:
            base[name] = 1234.5
            varied.append((name, ["Xy"]))
    return [base] + [{**base, name: v} for name, values in varied for v in values]


@pytest.mark.skipif(shutil.which("node") is None, reason="needs node")
def test_python_words_every_message_as_the_page_does() -> None:
    # given every key of all nine catalogs, with arguments for each option, plural and number
    catalogs = cli.catalogs()
    jobs = [
        (lang, key, args)
        for lang, catalog in catalogs.items()
        for key, message in catalog.items()
        if isinstance(message, str)
        for args in _cases(message)
    ]
    numbers = [
        (lang, n, d)
        for lang in catalogs
        for n in (0, 0.25, 1.005, -0.35, 2.5, 24089.6, 12345.678, 1234567)
        for d in (None, 1, 2)
    ]

    # when the page's script and the Python each word them
    page = _logic(
        f"(() => {{ const out = {json.dumps(jobs)}.map(([l, k, a]) => {{ LANG = l; return say(k, a); }});"
        f" return out.concat({json.dumps(numbers)}.map(([l, n, d]) => {{ LANG = l;"
        " return num(n, d === null ? undefined : d); })); })()"
    )
    python = [cli.say(lang, key, **args) for lang, key, args in jobs] + [
        cli.num(lang, n, d) for lang, n, d in numbers
    ]

    # then every text is the same, any space character counting as one
    def same(s: str) -> str:
        return re.sub(r"\s", " ", s)

    differ = [
        (job, a, b)
        for job, a, b in zip([*jobs, *numbers], page, python)  # type: ignore[list-item]
        if same(str(a)) != same(b)
    ]
    print(f"{len(jobs)} messages, {len(numbers)} numbers, {len(differ)} differ")
    assert len(page) == len(python) > 3000
    assert differ == []


def _guess(market: str, tag: str, grade: str, **more: str) -> dict[str, str]:
    row = dict.fromkeys(cli.GUESS_FIELDS, "")
    row.update(
        stated="2026-11-23",
        market=market,
        horizon="month",
        direction="up",
        first="2026-11-24",
        last="2026-12-21",
        statement="§",
        reasoning="§§",
        tag=tag,
        confidence="low",
        source="https://example.com/news",
        guesser="news",
        grade=grade,
        base_rate="0.5",
        lessons="0",
    )
    row.update(more)
    return row


def _write_stats(tmp_path: Path) -> Path:
    ledger = [
        _guess("SPY / ES", "interest rates", "came true", move="24089.6 to 24129.5", review="§§§"),
        _guess("KC", "other", "did not", move="3639.6 to 3783.3"),
        _guess("GC / XAU", "", ""),
        _guess("UGA", "oil supply", "", guesser="grounded", confidence="medium"),
    ]
    path = tmp_path / "stats" / "index.html"
    cli.write_stats(path, [g for g in ledger if g["guesser"] == "news"], {"other"}, ledger)
    return path


def test_the_stats_page_is_written_in_each_language_at_its_own_address(tmp_path: Path) -> None:
    # given a small ledger
    # when the stats page is written
    path = _write_stats(tmp_path)

    # then English keeps its address and each other language has its own, linking back to the
    # main page in that language
    english = path.read_text()
    german = (path.parent / "de" / "index.html").read_text()
    assert '<html lang="en">' in english and "href='../'" in english
    assert "<title>Our guesses: the record</title>" in english
    assert all((path.parent / code / "index.html").is_file() for code in cli.LANGUAGES[1:])
    assert '<html lang="de">' in german and "href='../../?lang=de'" in german
    assert "href='../../?lang=de#all-stats'" in german
    assert "(24.089,6 " in german and "(24,089.6 to 24,129.5)" in english


def test_every_value_of_a_closed_list_has_its_words() -> None:
    # given the closed lists the stats page shows
    lists = {
        "sub.tag": [*cli.GUESS_TAGS, ""],
        "sub.confidence_value": list(cli.GUESS_CONFIDENCE),
        "sub.horizon": [h for h, _ in cli.HORIZONS],
        "sub.verdict": [
            "too few",
            "holds",
            "doesn't hold",
            "beats its base rate",
            "does not beat its base rate",
        ],
        "sub.grade": ["open", "came true", "did not", "void"],
    }

    # when each value is worded as the page words it
    selector = {"sub.tag": "tag", "sub.confidence_value": "c", "sub.horizon": "h"}
    worded = {
        key: [cli.say("en", key, **{selector.get(key, key[4]): cli._slug(v)}) for v in values]
        for key, values in lists.items()
    }

    # then each reads as its value, so a new value cannot fall through to another's words
    assert worded == {key: [v for v in values] for key, values in lists.items()}


def test_a_stats_page_in_another_language_holds_no_english_word(tmp_path: Path) -> None:
    # given the stats page written from a ledger whose own texts carry no letters
    path = _write_stats(tmp_path)

    # when each other language's text is read, the codes it shows set aside
    english = set(re.findall(r"[a-z]{4,}", re.sub(r"<[^>]+>", " ", path.read_text()).lower())) - {
        "news",
        "https",
        "example",
    }
    found = {}
    for code in cli.LANGUAGES[1:]:
        page = (path.parent / code / "index.html").read_text()
        body = re.sub(r"<style>.*?</style>|<script.*?</script>|<[^>]+>", " ", page, flags=re.S)
        # a word the language's own catalog uses is its own (Dutch "week", the page's name)
        own = set(
            re.findall(r"[a-z]{4,}", json.dumps(cli.catalogs()[code], ensure_ascii=False).lower())
        )
        found[code] = sorted(english & set(re.findall(r"[a-z]{4,}", body.lower())) - own)

    # then no English word is left in any that the language does not use itself
    assert found == {code: [] for code in cli.LANGUAGES[1:]}


@pytest.mark.skipif(shutil.which("google-chrome") is None, reason="needs google-chrome")
@pytest.mark.parametrize("width", [390, 720, 1280])
@pytest.mark.parametrize("dark", [False, True])
def test_each_stats_page_fits_the_width(tmp_path: Path, width: int, dark: bool) -> None:
    # given the stats page in every language, each in a frame of the width
    import functools
    import http.server
    import threading

    path = _write_stats(tmp_path)
    frames = "".join(
        f"<iframe src='stats/{'' if code == 'en' else code + '/'}index.html'"
        f" style='width:{width}px;height:600px;border:0'></iframe>"
        for code in cli.LANGUAGES
    )
    (tmp_path / "frames.html").write_text(
        frames
        + "<script>addEventListener('load', () => { document.title = [...document.querySelectorAll"
        "('iframe')].map((f) => f.contentDocument.documentElement.scrollWidth + '/'"
        " + f.contentDocument.documentElement.clientWidth).join(' ') + ' '"
        " + getComputedStyle(document.querySelector('iframe').contentDocument.body)"
        ".backgroundColor.replace(/ /g, ''); })</script>"
    )
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(tmp_path))
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()

    # when Chrome renders them
    try:
        dom = subprocess.run(
            [
                "google-chrome",
                "--headless=new",
                f"--blink-settings=preferredColorScheme={0 if dark else 1}",
                "--disable-gpu",
                "--no-sandbox",
                "--virtual-time-budget=60000",
                "--window-size=1400,1000",
                "--dump-dom",
                f"http://127.0.0.1:{server.server_address[1]}/frames.html",
            ],
            capture_output=True,
            text=True,
            timeout=120,
            check=True,
        ).stdout
    finally:
        server.shutdown()

    # then none scrolls sideways
    title = re.search(r"<title>([^<]*)</title>", dom)
    assert path.is_file() and title is not None
    *sizes, background = title.group(1).split()
    assert (background == "rgb(25,25,25)") is dark  # soft charcoal (step 99)
    pairs = [p.split("/") for p in sizes]
    assert len(pairs) == len(cli.LANGUAGES)
    assert [code for code, (s, c) in zip(cli.LANGUAGES, pairs) if int(s) > int(c)] == []


def _study_lines() -> list[dict[str, object]]:
    """Row 3b's lines: a saying of each verdict, and USDA lines with and without the record of
    ERS's published ranges, one with a falling forecast."""
    from fortuneteller import study

    def saying(name: str, right: int, graded: int, chance: float) -> study.SayingRecord:
        years = [study.SayingYear(1970 + i, (), (), i < right) for i in range(graded)]
        return study.saying_verdict(name, years, chance)

    sayings = cli.saying_lines(
        [
            saying("Santa Claus rally", 41, 56, 0.5759),
            saying("Sell in May", 50, 56, 0.5),
            saying("Presidential cycle", 12, 14, 0.7455),
        ]
    )
    guess = {
        "mid": {"sign": "minus", "n": 1.5},
        "year": "2027",
        "low": {"sign": "minus", "n": 4.2},
        "high": {"sign": "plus", "n": 1234.5},
    }
    usda: list[dict[str, object]] = [
        {
            "group": "Eggs",
            "name": "usda.group.Eggs",
            "says": [["usda.guess", guess], ["usda.wide", {"held": 21, "graded": 23}]],
        },
        {
            "group": "All food",
            "name": "usda.group.All food",
            "says": [
                ["usda.guess", guess],
                ["usda.both", {"old_held": 1, "old_graded": 1, "held": 0, "graded": 2}],
            ],
        },
    ]
    return sayings + usda


def test_the_sayings_and_usda_lines_carry_no_english_sentence() -> None:
    # given a saying of each verdict and USDA lines
    lines = _study_lines()

    # when every value is read but the codes and the catalog keys
    def values(v: object, key: bool = False) -> list[str]:
        if isinstance(v, dict):
            return [
                s
                for k, x in v.items()
                if k not in ("saying", "verdict", "group", "name")
                for s in values(x)
            ]
        if isinstance(v, list):
            return [
                s for i, x in enumerate(v) for s in values(x, key=i == 0 and isinstance(x, str))
            ]
        return [] if key or not isinstance(v, str) else [v]

    read = [s for line in lines for s in values(line)]

    # then each is a code, a number or a year: no English words, and the verdicts all appear
    assert {line.get("verdict") for line in lines} >= {"holds", "does not hold", "too few"}
    assert [s for s in read if re.search(r"[A-Za-z]{2,}", s) and s not in ("plus", "minus")] == []
    assert "2027" in read


@pytest.mark.skipif(shutil.which("node") is None, reason="needs node")
def test_the_page_and_python_word_each_study_line_alike_in_every_language() -> None:
    # given row 3b's lines
    lines = _study_lines()
    jobs = [(lang, line) for lang in cli.LANGUAGES for line in lines]

    # when the page's script and the Python each word them
    page = _logic(f"{json.dumps(jobs)}.map(([l, line]) => {{ LANG = l; return lineWords(line); }})")
    python = [cli.line_words(lang, line) for lang, line in jobs]

    # then every line is the same, any space character counting as one
    assert len(page) == len(python) == 9 * len(lines)  # type: ignore[arg-type]
    assert [re.sub(r"\s", " ", str(p)) for p in page] == [re.sub(r"\s", " ", p) for p in python]  # type: ignore[union-attr]


def _basket_facts() -> list[dict[str, object]]:
    """Row 3c's added basket lines: the thirteen branches and plural forms the published lines of
    2026-12-10 do not reach, each a published market with its facts changed."""
    us = {"verdict": "doesn't hold", "now": "up", "first": "1980-01-01", "latest": "2026-11-01"}
    held = {"verdict": "holds", "now": "down", "up": 30, "down": 16, "right": 33, "called": 41}

    def row(direction: str, last: str) -> dict[str, str]:
        return {"direction": direction, "first": "2026-11-01", "last": last}

    abroad = {"first": "1996-01-01", "latest": "2026-10-01", "price": 101.6}
    stopped = {"joined": False, "own_last": "2025-12-01", "change": 0.2, "up": 51, "down": 20}
    stopped |= {"verdict": "holds", "right": 47, "called": 65, "now": "up"}
    return [
        us
        | abroad
        | {"market": "Germany: Meat", "change": 0.0, "verdict": "too few"}
        | {"up": 27, "down": 3, "right": 23, "called": 25},
        us
        | {"market": "Eggs, a dozen", "price": None, "up": 23, "down": 23, "right": 14}
        | {"called": 35},
        us
        | {"market": "Food at home (CPI)", "price": 312.345, "up": 60, "down": 14}
        | {"right": 40, "called": 70},
        us
        | held
        | {"market": "White bread, a pound", "price": 1.875}
        | {"row": row("down", "2027-10-01")},
        us
        | held
        | {"market": "Food away from home (CPI)", "price": 290.123}
        | {"row": row("down", "2027-10-01")},
        us
        | held
        | {"market": "Food prices overall (CPI)", "price": 352.359, "change": -0.4}
        | {"change_month": "2026-09-01", "latest": "2026-10-01"}
        | {"row": row("down", "2027-09-01")},
        abroad
        | {"market": "Germany: Food (CPI)", "joined": False, "change": 0.8}
        | {"verdict": "holds", "now": "up", "up": 60, "down": 11, "right": 56, "called": 66},
        abroad | stopped | {"market": "Switzerland: Food and drinks (CPI)"},
        abroad | stopped | {"market": "Switzerland: Food and drinks (CPI)", "unanswered": True},
        us
        | {"market": "Ground coffee, a pound", "price": 9.329, "verdict": "too few"}
        | {"up": 1, "down": 1, "right": 1, "called": 1},
        us
        | {"market": "Tomatoes, a pound", "price": 2.104, "up": 22, "down": 19, "right": 2}
        | {"called": 23},
        abroad
        | {"market": "China: Lamb", "change": 5.5, "verdict": "too few", "up": 1}
        | {"down": 4, "right": 0, "called": 0, "latest": "2026-11-01"},
        abroad
        | {"market": "Canada: Fresh or frozen pork", "example": "Pork loin cuts, per kilogram"}
        | {"example_price": 9.39, "example_month": "2026-10-01", "up": 32, "down": 16}
        | {"right": 1, "called": 2, "verdict": "doesn't hold", "now": "up"},
    ]


def _basket_lines() -> list[dict[str, object]]:
    """The added lines and one of each branch the published lines reach, as the data block holds
    them."""
    reached = [
        {"market": "Food at home (CPI)", "verdict": "holds", "now": "up", "up": 60, "down": 14}
        | {"right": 60, "called": 70, "latest": "2026-10-01", "price": 312.3, "change": 2.5}
        | {"row": {"direction": "up", "first": "2026-11-01", "last": "2027-10-01"}},
        {"market": "Potato chips, 16 ounces", "verdict": "holds", "now": "up", "up": 34}
        | {"down": 12, "right": 29, "called": 41, "latest": "2026-11-01", "price": 6.728}
        | {"row": {"direction": "up", "first": "2026-12-01", "last": "2027-11-01"}},
        {"market": "UK: Cheddar cheese, a kilo", "verdict": "holds", "now": "up", "up": 41}
        | {"down": 13, "right": 36, "called": 49, "latest": "2026-10-01", "price": 838.124}
        | {"currency": "£", "joined_by": "Cheese and curd", "joined": True}
        | {"own_last": "2025-01-01", "join": "8 of 10, ratio 0.83"},
        {"market": "UK: Bananas, a kilo", "verdict": "doesn't hold", "up": 37, "down": 16}
        | {"right": 32, "called": 48, "latest": "2025-01-01", "price": 102.0, "currency": "£"}
        | {"joined_by": "Fresh or chilled fruit", "joined": False, "own_last": "2025-01-01"},
    ]
    lines = []
    for facts in [*_basket_facts(), *reached]:
        line = {k: v for k, v in facts.items() if k not in ("example", "joined_by", "join", "row")}
        lines.append(line | cli.basket_parts(facts))
    return lines


def test_the_basket_lines_carry_no_english_sentence() -> None:
    # given the basket's lines as the data block holds them, every branch among them
    lines = _basket_lines()
    codes = ("market", "verdict", "now", "name", "after")

    # when every value is read but the codes and the catalog keys
    def values(v: object, key: bool = False) -> list[str]:
        if isinstance(v, dict):
            return [s for k, x in v.items() if k not in codes for s in values(x)]
        if isinstance(v, list):
            return [
                s for i, x in enumerate(v) for s in values(x, key=i == 0 and isinstance(x, str))
            ]
        return [] if key or not isinstance(v, str) else [v]

    read = [s for line in lines for s in values(line)]
    keys = {k for line in lines for k, _ in line["says"]}  # type: ignore[attr-defined]

    # then each is a catalog key, a date or a sign: no English words, and every sentence is used
    english = cli.catalogs()["en"]
    assert [s for s in read if re.search(r"[A-Za-z]{2,}", s) and s not in english] == []
    assert keys == {k for k in english if k.startswith("basket.") and k != "basket.others"}


@pytest.mark.skipif(shutil.which("node") is None, reason="needs node")
def test_the_page_and_python_word_each_basket_line_alike_in_every_language() -> None:
    # given the basket's lines, every branch among them
    lines = _basket_lines()
    jobs = [(lang, line) for lang in cli.LANGUAGES for line in lines]

    # when the page's script and the Python each word them
    page = _logic(f"{json.dumps(jobs)}.map(([l, line]) => {{ LANG = l; return lineWords(line); }})")
    python = [cli.line_words(lang, line) for lang, line in jobs]

    # then every line is the same, any space character counting as one
    assert len(page) == len(python) == 9 * len(lines)  # type: ignore[arg-type]
    assert [re.sub(r"\s", " ", str(p)) for p in page] == [re.sub(r"\s", " ", p) for p in python]  # type: ignore[union-attr]


@pytest.mark.skipif(shutil.which("node") is None, reason="needs node")
def test_python_words_every_month_as_the_page_does() -> None:
    # given each month of a year in every language
    jobs = [(lang, f"2026-{m:02d}") for lang in cli.LANGUAGES for m in range(1, 13)]

    # when the page's script and the Python each word it
    page = _logic(
        f"{json.dumps(jobs)}.map(([l, m]) => {{ LANG = l; return lineArg({{ month: m }}); }})"
    )
    python = [cli.month_name(lang, m) for lang, m in jobs]

    # then every month is the same, any space character counting as one
    assert [re.sub(r"\s", " ", str(p)) for p in page] == [re.sub(r"\s", " ", p) for p in python]  # type: ignore[union-attr]


# Row 4a: a day's guesses in nine languages, the model stubbed.
GUESS_ROWS = [
    {
        "stated": "2026-12-10",
        "market": "BTC",
        "direction": "down",
        "first": "2026-12-11",
        "last": "2027-02-12",
        "statement": "Bitcoin will be cheaper on February 12, 2027 than on December 10, 2026.",
        "reasoning": "It fell about 5.5 in 100 today. Rates rose two times this year.",
        "confidence": "low",
        "guesser": "news",
    },
    {
        "stated": "2026-12-10",
        "market": "ITB",
        "direction": "down",
        "first": "2026-12-11",
        "last": "2027-02-12",
        "statement": "US homebuilder stocks will close lower on February 12, 2027 than on December 10, 2026.",
        "reasoning": "Rates rose.",
        "confidence": "",
        "guesser": "news",
    },
]
FRONT_ROW = {
    "stated": "2026-12-10",
    "market": "ITB",
    "direction": "down",
    "last": "2027-02-12",
    "statement": "Homebuilder shares will be lower on February 12, 2027 than on December 10, 2026.",
    "why": "Interest rates went up.",
    "withdrawn": "",
}
POINTS = {
    "BTC": [
        {"note": "Bitcoin's move today, 5.5 in 100", "way": "down"},
        {"note": "rate moves this year, 2 times", "way": "up"},
    ],
    "ITB": [{"note": "interest rates", "way": "up"}],
}


def _written(lang: str, market: str, again: bool) -> dict[str, str]:
    """A stub's text: the sheet's numbers in ``lang``'s way, German's Bitcoin a wrong number."""
    dec = "," if lang in cli.DECIMAL_COMMA else "."
    if lang in ("zh-Hans", "ja"):
        dates = "2027年2月12日 / 2026年12月10日"
    else:
        dates = "12 / 2027 / 10 / 2026"
    if market == "BTC":
        n = "5,7" if lang == "de" else f"5{dec}5"
        return {"statement": f"{lang} {market} {dates}", "why": f"{n} / 100, 2 ×."}
    return {"statement": f"{lang} {market} {dates}", "why": f"{lang} {'again' if again else ''}"}


def _stub(prompt: str, calls: list[str]) -> str:
    """The model's answers: points, texts and forms read from the prompt's ids and sheets; French
    reads ITB as a tested forecast and Japanese finds an extra line in Bitcoin, each every time."""
    ids = re.findall(r"^(\d+):", prompt, re.M)
    if prompt.startswith("Below are texts"):
        calls.append("points")
        markets = re.findall(r"^\d+:\n(\w+)", prompt, re.M)
        return json.dumps(
            {i: POINTS["BTC" if m == "Bitcoin" else "ITB"] for i, m in zip(ids, markets)}
        )
    if prompt.startswith(("You write in", "You wrote the")):
        lang = next(
            c
            for c, n in cli.LANG_NAMES.items()
            if f" in {n} " in prompt[:60] or f"the {n} texts" in prompt[:60]
        )
        again = prompt.startswith("You wrote")
        calls.append(("rewrite " if again else "write ") + lang)
        markets = re.findall(r'^(\d+): (?:sheet )?\{"market": "([^"]+)"', prompt, re.M)
        return json.dumps({i: _written(lang, m, again) for i, m in markets})
    lang = next(c for c, n in cli.LANG_NAMES.items() if f"from a {n} web page" in prompt)
    calls.append("read " + lang)
    forms = {}
    for i in ids:
        block = prompt.split(f"\n{i}:\n", 1)[1].split("\n\n", 1)[0]
        market = "BTC" if "Bitcoin" in block or "BTC" in block else "ITB"
        forms[i] = {
            "market": market,
            "direction": "down",
            "from": "2026-12-10",
            "last": "2027-02-12",
            "label": "tested forecast" if lang == "fr" and market == "ITB" else "our guess",
            "hedge": "none",
            "language": cli.LANG_NAMES[lang],
            "points": [p["way"] for p in POINTS[market]],
            "effects": [p.get("effect", "none") for p in POINTS[market]],
            "extra": lang == "ja" and market == "BTC",
        }
    return json.dumps(forms)


def test_a_days_guesses_are_written_checked_and_held_back_per_language() -> None:
    # given a day of two guesses, one on the front page, and a model whose German changes a
    # number, whose French reader loses a label and whose Japanese reader finds an extra line
    calls: list[str] = []

    # when the day's languages are run
    done = cli.languages_day(GUESS_ROWS, [FRONT_ROW], "2026-12-10", run=lambda p: _stub(p, calls))

    # then one extraction, one English reading, eight writes, eight readings, and one rewrite and
    # reading for each language that failed: German, French and Japanese
    assert calls.count("points") == 1 and calls.count("read en") == 1
    assert sorted(c for c in calls if c.startswith("rewrite")) == [
        "rewrite de",
        "rewrite fr",
        "rewrite ja",
    ]
    assert done.calls == 1 + 1 + 8 + 8 + 3 + 3 == len(calls)
    # and German's and Japanese's Bitcoin and French's ITB pairs are held back in that language
    # only, each for its planted fault, the other languages shown
    assert sorted(h.split(" ")[3] for h in done.held) == ["de", "fr", "fr", "ja"]
    assert any(h.startswith("held: BTC 2027-02-12 de numbers") for h in done.held)
    assert all("label" in h for h in done.held if " fr " in h)
    assert any(h.startswith("held: BTC 2027-02-12 ja extra") for h in done.held)
    btc = done.record["BTC|down|2027-02-12|news"]["ledger"]
    assert set(btc["texts"]) == set(cli.LANGUAGES) - {"de", "ja"}
    assert btc["en_hash"] == cli.en_hash(
        {"statement": GUESS_ROWS[0]["statement"], "why": GUESS_ROWS[0]["reasoning"]}
    )
    itb = done.record["ITB|down|2027-02-12|news"]
    assert set(itb) == {"ledger", "front"}
    assert set(itb["front"]["texts"]) == set(cli.LANGUAGES) - {"fr"}
    assert itb["front"]["texts"]["en"] == {
        "statement": FRONT_ROW["statement"],
        "why": FRONT_ROW["why"],
    }
    assert done.held_keys == {"BTC|down|2027-02-12|news", "ITB|down|2027-02-12|news"}


def test_a_kept_pair_with_its_english_unchanged_is_not_redone() -> None:
    # given a day already written, then its front page's ITB reworded
    first = cli.languages_day(GUESS_ROWS, [FRONT_ROW], "2026-12-10", run=lambda p: _stub(p, []))
    reworded = dict(FRONT_ROW, why="Interest rates went up again.")
    calls: list[str] = []

    # when the day is run again
    done = cli.languages_day(
        GUESS_ROWS, [reworded], "2026-12-10", first.record, run=lambda p: _stub(p, calls)
    )

    # then only the reworded pair is redone, and the others are kept as they were
    assert done.record["BTC|down|2027-02-12|news"] == first.record["BTC|down|2027-02-12|news"]
    assert (
        done.record["ITB|down|2027-02-12|news"]["ledger"]
        == first.record["ITB|down|2027-02-12|news"]["ledger"]
    )
    assert (
        done.record["ITB|down|2027-02-12|news"]["front"]["texts"]["en"]["why"]
        == "Interest rates went up again."
    )
    assert calls.count("points") == 1


def test_a_kept_pair_that_lacks_a_language_is_written_again_and_its_texts_stay() -> None:
    # given a day whose Bitcoin guess lacks German and Japanese
    first = cli.languages_day(GUESS_ROWS, [FRONT_ROW], "2026-12-10", run=lambda p: _stub(p, []))
    key = "BTC|down|2027-02-12|news"
    before = first.record[key]["ledger"]["texts"]
    assert set(before) == set(cli.LANGUAGES) - {"de", "ja"}

    def mended(prompt: str) -> str:
        answer = (
            _stub(prompt, []).replace("5,7 / 100", "5,5 / 100").replace("2 \\u00d7.", "2 \\u00d7!")
        )
        return answer.replace('"extra": true', '"extra": false')

    # when the day is run again and the model's German and Japanese are right
    done = cli.languages_day(GUESS_ROWS, [FRONT_ROW], "2026-12-10", first.record, run=mended)

    # then the two are filled, and the languages already shown keep their words
    after = done.record[key]["ledger"]["texts"]
    assert set(after) == set(cli.LANGUAGES)
    assert {lang: after[lang] for lang in before} == before
    assert after["de"]["why"].endswith("!")


@pytest.mark.parametrize(
    ("lang", "text"),
    [
        ("en", "about 1.858 billion bushels, 60,000 dollars, two more, on 2027-03-05; 1.6 in 100"),
        (
            "de",
            "etwa 1,858 Milliarden Scheffel, 60.000 Dollar, 2 weitere, am 5. März 2027; 1,6 von 100",
        ),
        ("fr", "environ 1,858 milliard, 60 000 dollars, 2 autres, le 5 mars 2027 ; 1,6 sur 100"),
        ("zh-Hans", "约18.58亿蒲式耳，6万美元，再2次，2027年3月5日；每100下跌1.6"),
        ("ja", "約18億5800万ブッシェル、6万ドル、あと2回、2027年3月5日、100のうち1.6"),
        ("uk", "близько 1,858 млрд бушелів, 60 000 доларів, ще 2, 5 березня 2027; 1,6 зі 100"),
    ],
)
def test_a_guess_number_reads_the_same_in_every_language(lang: str, text: str) -> None:
    # given the same numbers written in a language's way, a scale word after digits

    # when part 1 reads them
    found = cli.guess_numbers(text, lang)

    # then they are the English's values
    assert found == [1.6, 2.0, 5.0, 100.0, 2027.0, 60000.0, 1858000000.0]


def test_part_1_on_a_guess_fails_a_number_word_a_wrong_number_and_a_link() -> None:
    # given texts with a spelled number, a changed number and a link
    numbers = cli.guess_numbers("It fell 5.5 in 100.", "en")

    # when part 1 reads each
    word = cli.guess_part1(
        {"statement": "Er fiel um 5,5 von 100.", "why": "zwei Mal."}, numbers, "de"
    )
    wrong = cli.guess_part1({"statement": "Il a chuté de 5,7 sur 100.", "why": "x"}, numbers, "fr")
    link = cli.guess_part1({"statement": "5.5 / 100", "why": "https://example.com"}, numbers, "en")

    # then each fails for its reason
    assert word == ["number words ['zwei']"]
    assert wrong and wrong[0].startswith("numbers: [5.7]")
    assert link == ["a link"]


def test_two_guessers_on_one_market_keep_two_keys_and_the_front_row_pairs_the_first() -> None:
    # given two guessers' EURUSD guesses with one end, and a front row for it
    rows = [
        dict(GUESS_ROWS[0], market="EURUSD", guesser=g, reasoning=g) for g in ("news", "grounded")
    ]
    front = [dict(FRONT_ROW, market="EURUSD", direction="down", last=rows[0]["last"])]

    # when the day's English pairs are built
    pairs = cli.guess_pairs(rows, front, "2026-12-10")

    # then each guesser has its key, and only the first, as the page pairs, has the front pair
    assert set(pairs) == {"EURUSD|down|2027-02-12|news", "EURUSD|down|2027-02-12|grounded"}
    assert set(pairs["EURUSD|down|2027-02-12|news"]) == {"ledger", "front"}
    assert set(pairs["EURUSD|down|2027-02-12|grounded"]) == {"ledger"}


def test_the_stats_page_shows_a_guess_in_its_language_and_marks_english_otherwise(
    tmp_path: Path,
) -> None:
    # given two guesses of one day, the first written in German, the second's German held back,
    # and a third guess of a day with no file
    one = _guess("SPY / ES", "", "", stated="2026-12-10", statement="Up.", reasoning="Because.")
    two = _guess("KC", "", "", stated="2026-12-10", statement="Down.", reasoning="Since.")
    three = _guess("GC / XAU", "", "", stated="2026-12-09", statement="Gold.", reasoning="So.")
    record = {
        cli.guess_key(r): {
            "ledger": {
                "en_hash": cli.en_hash({"statement": r["statement"], "why": r["reasoning"]}),
                "texts": {"de": {"statement": "Höher.", "why": "Weil."}} if r is one else {},
            }
        }
        for r in (one, two)
    }
    (tmp_path / "langs").mkdir()
    (tmp_path / "langs" / "2026-12-10.json").write_text(json.dumps(record))
    path = tmp_path / "stats" / "index.html"

    # when the stats page is written, and again after the first guess is reworded in English
    cli.write_stats(path, [one, two, three], set(), [one, two, three])
    german = (path.parent / "de" / "index.html").read_text()
    reworded = [dict(one, statement="Up, reworded."), two, three]
    cli.write_stats(path, reworded, set(), reworded)
    stale = (path.parent / "de" / "index.html").read_text()

    # then German shows the first in German, and the others, and the reworded one, in English,
    # marked; English is unmarked
    assert "Höher." in german and "Weil." in german and "Up." not in german
    assert "Down. (auf Englisch)" in german and "Gold. (auf Englisch)" in german
    assert "Up, reworded. (auf Englisch)" in stale and "Höher." not in stale
    assert "(in English)" not in path.read_text()


def test_every_written_day_holds_the_english_it_was_written_from() -> None:
    # given every day with a langs/ file, and the ledger and front page as they stand
    predicts = Path(__file__).parent.parent / "docs" / "predicts"
    ledger = cli._read_rows(predicts / "our-guesses.csv")
    front = cli._read_rows(predicts / "front.csv")

    for path in sorted((predicts / "langs").glob("*.json")):
        # when the day's English pairs are built again
        day = path.stem
        pairs = cli.guess_pairs([r for r in ledger if r["stated"] == day], front, day)
        record = json.loads(path.read_text())

        # then each record is a guess of the day, each ledger pair's English and hash the English
        # it shows; a front pair reworded or deleted since stands (row 4b: English never waits, the
        # page shows its English, marked); every text in one of the nine languages with both its parts
        assert set(record) <= set(pairs), day
        for key, kinds in record.items():
            for kind, pair in kinds.items():
                english = pairs[key].get(kind)
                if kind == "ledger":
                    assert english is not None, (day, key, kind)
                    assert pair["en_hash"] == cli.en_hash(english), (day, key, kind)
                    assert pair["texts"]["en"] == english, (day, key, kind)
                assert pair["en_hash"] == cli.en_hash(pair["texts"]["en"]), (day, key, kind)
                assert set(pair["texts"]) <= set(cli.LANGUAGES)
                # the ledger's first two rows (2026-11-22) have no reasoning: no "why" in any
                assert all(
                    t["statement"].strip()
                    and (t["why"].strip() or not pair["texts"]["en"]["why"].strip())
                    for t in pair["texts"].values()
                )


def test_an_extraction_that_drops_a_number_is_redone_with_its_reason() -> None:
    # given an extractor whose first notes for Bitcoin drop the English's "two times"
    calls: list[str] = []
    prompts: list[str] = []

    def run(prompt: str) -> str:
        prompts.append(prompt)
        if prompt.startswith("Below are texts") and calls.count("points") == 0:
            calls.append("points")
            return json.dumps({"0": POINTS["BTC"][:1], "1": POINTS["ITB"], "2": POINTS["ITB"]})
        return _stub(prompt, calls)

    # when the day's languages are run
    done = cli.languages_day(GUESS_ROWS, [FRONT_ROW], "2026-12-10", run=run)

    # then the English fails part 1 on the missing 2, the extraction is redone for it alone with
    # that reason, and Bitcoin is written from the second notes
    assert calls.count("points") == 2 and calls.count("read en") == 2
    again = next(p for p in prompts[1:] if p.startswith("Below are texts"))
    assert "A first try at 0 failed a check: numbers: [2.0] not on the sheet, [] missing" in again
    assert "ITB" not in again.split("\n\n", 1)[1]
    assert "fr" in done.record["BTC|down|2027-02-12|news"]["ledger"]["texts"]


@pytest.mark.parametrize(("said", "written"), [("two times", True), ("2 times", False)])
def test_a_small_number_word_left_out_twice_passes_and_digits_do_not(
    said: str, written: bool
) -> None:
    # given an extractor that drops Bitcoin's "two times" from its notes both times
    rows = [r | {"reasoning": r["reasoning"].replace("two times", said)} for r in GUESS_ROWS]
    assert any(said in r["reasoning"] for r in rows)
    calls: list[str] = []

    def run(prompt: str) -> str:
        if prompt.startswith("Below are texts"):
            calls.append("points")
            unsaid = [POINTS["BTC"][0], {"note": "rate moves this year", "way": "up"}]
            return json.dumps({"0": unsaid, "1": POINTS["ITB"], "2": POINTS["ITB"]})
        return _stub(prompt, calls).replace(", 2 \\u00d7", "")

    # when the day's languages are run
    done = cli.languages_day(rows, [FRONT_ROW], "2026-12-10", run=run)

    # then it was asked twice, and the English passes only where the number was a word
    assert calls.count("points") == 2
    assert (
        any(h.startswith("held: BTC 2027-02-12 all numbers: [2.0]") for h in done.held) != written
    )


def test_a_half_in_words_is_read_as_its_number() -> None:
    # given texts with a fraction in words
    years = {"statement": "It will fall.", "why": "The strongest in four and a half years."}
    point = {"statement": "It will fall.", "why": "Rates rise by another half a point."}

    # when part 1 reads them, then the half is part of the number, or may be on the sheet or not
    assert cli.guess_part1(years, [4.5], "en") == []
    assert cli.guess_part1(years, [4.0], "en")
    assert cli.guess_part1(point, [0.5], "en") == cli.guess_part1(point, [], "en") == []


def test_only_a_small_number_word_may_be_missing_from_the_sheet() -> None:
    # given English texts whose number is on no note after two tries
    def bad(why: str) -> list[str]:
        return cli.guess_part1({"statement": "It will fall.", "why": why}, [], "en", True)

    # when part 1 reads them, then a small word passes, and digits, zero and a scale word fail
    assert bad("Two things could prove us wrong in eleven months.") == []
    assert bad("Two things, and 2 more.") and bad("It is at zero.") and bad("A hundred ships.")


def test_a_market_read_by_its_codes_first_part_passes_and_zero_is_a_number() -> None:
    # given a sheet for SPY / ES, a form naming SPY, and an English rate "at zero"
    sheet = {"market": "SPY / ES", "direction": "up", "from": "2026-12-10", "last": "2027-01-22"}
    sheet |= {"label": "our guess", "hedge": "low", "points": []}
    form = {k: v for k, v in sheet.items() if k != "points"} | {"market": "SPY", "points": []}

    # when part 2 compares the form and part 1 reads the English
    bad = cli.guess_form_bad(form | {"language": "German"}, sheet, "de")
    zero = cli.guess_numbers("Switzerland left its rate at zero.", "en")

    # then both pass
    assert bad == [] and zero == [0.0]


@pytest.mark.parametrize(
    ("language", "points", "passes"),
    [
        ("Chinese", ["up", "none"], True),
        ("Simplified Chinese", ["none", "down"], True),
        ("English", ["up", "down"], False),
        ("Chinese", ["down", "down"], False),
        ("Chinese", ["up", "missing"], False),
        ("Chinese", ["up"], False),
    ],
)
def test_part_2_passes_a_languages_base_name_and_none_but_not_a_turned_or_lost_point(
    language: str, points: list[str], passes: bool
) -> None:
    # given a Chinese text's sheet with an up point and a down point, and a reader's form
    sheet = {"market": "BTC", "direction": "down", "from": "2026-12-10", "last": "2027-02-12"}
    sheet |= {"label": "our guess", "hedge": "low"}
    sheet["points"] = [{"note": "a", "way": "up"}, {"note": "b", "way": "down"}]  # type: ignore[assignment]
    form = {k: v for k, v in sheet.items() if k != "points"} | {"effects": ["none", "none"]}

    # when part 2 compares the form naming the language and the points
    bad = cli.guess_form_bad(form | {"language": language, "points": points}, sheet, "zh-Hans")

    # then the base name and a point read "none" pass, English, a turned point, a lost one and a short list fail
    assert (bad == []) is passes, bad


@pytest.mark.parametrize(
    ("lang", "sheet_hedge", "read", "passes"),
    [
        ("de", "low", "none", False),
        ("de", "none", "high", False),
        ("de", "low", "low", True),
        ("de", "none", "none", True),
        ("en", "low", "none", True),
        ("en", "low", "high", False),
    ],
)
def test_part_2_holds_a_translation_to_the_confidence_its_english_states(
    lang: str, sheet_hedge: str, read: str, passes: bool
) -> None:
    # given a sheet whose hedge is the English's stated confidence (for English, the ledger's)
    sheet = {"market": "GC / XAU", "direction": "down", "from": "2026-12-11", "last": "2027-04-30"}
    sheet |= {"label": "our guess", "hedge": sheet_hedge, "points": []}
    form = {k: v for k, v in sheet.items() if k != "points"} | {"points": []}
    form |= {"hedge": read, "language": cli.LANG_NAMES[lang]}

    # when part 2 compares the reader's confidence
    bad = cli.guess_form_bad(form, sheet, lang)

    # then a dropped or added confidence fails in a translation; English may state none
    assert (bad == []) is passes, bad


OIL = {"market": "BRN", "direction": "down", "from": "2026-12-22", "last": "2027-03-19"}
OIL |= {"label": "our guess", "hedge": "low"}


@pytest.mark.parametrize(
    ("effect", "level", "fault"),
    [
        ("up", "88", ""),
        ("none", "88 dollars", ""),
        ("down", "88", "effects ['down'] not ['up']"),
        ("up", "none", "level none not 88"),
        ("up", "90", "level 90 not 88"),
    ],
)
def test_part_2_fails_a_risk_turned_the_other_way_and_a_lost_end_level(
    effect: str, level: str, fault: str
) -> None:
    # given oil guessed below 88 dollars, wrong if attacks cut shipments and so lift the price
    note = {"note": "attacks and shipments", "way": "down", "effect": "up"}
    sheet = OIL | {"level": "88", "points": [note]}
    form = OIL | {"language": "German", "points": ["down"], "effects": [effect], "level": level}

    # when part 2 compares a German text's form
    bad = cli.guess_form_bad(form, sheet, "de")

    # then the risk said to push oil down fails, and so does an end level lost or changed
    assert bad == ([fault] if fault else [])


@pytest.mark.parametrize(
    ("effect", "way", "passes"),
    [("up", "up", True), ("up", "missing", False), ("none", "up", False), ("none", "down", True)],
)
def test_a_way_read_the_other_way_passes_only_where_the_effect_is_agreed(
    effect: str, way: str, passes: bool
) -> None:
    # given a sheet whose risk of cut shipments goes down and pushes oil up
    sheet = OIL | {"points": [{"note": "attacks and shipments", "way": "down", "effect": "up"}]}
    form = OIL | {"language": "German", "points": [way], "effects": [effect]}

    # when a reader takes the attacks, not the shipments, as what goes up
    bad = cli.guess_form_bad(form, sheet, "de")

    # then it passes while the effect on the market is the sheet's, and never on a lost point
    assert (bad == []) is passes, bad


def test_chinese_may_price_each_1_pound_but_not_add_a_1() -> None:
    # given a Chinese text pricing the pound "each 1 pound", and one with a 1 of its own
    pound = {"statement": "每1英镑能换到的美元将更少。", "why": "5比4。"}
    added = {"statement": "英镑将下跌1%。", "why": "5比4。"}

    # when part 1 reads them against a sheet of 4 and 5
    found = [cli.guess_part1(t, [4.0, 5.0], "zh-Hans") for t in (pound, added)]

    # then only the added 1 fails
    assert found == [[], ["numbers: [1.0] not on the sheet, [] missing"]]


def test_a_prompt_longer_than_one_argument_may_be_reaches_the_model(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # given a model command that answers how much it was sent
    fake = tmp_path / "claude"
    fake.write_text('#!/bin/sh\necho "{\\"result\\": \\"$(wc -c | tr -d " ")\\"}"\n')
    fake.chmod(0o755)
    monkeypatch.setenv("PATH", f"{tmp_path}:/usr/bin:/bin")

    # when it is sent 200,000 bytes, over Linux's 131,072 for one argument
    answer = cli._run_model("x" * 200_000, web=False)

    # then all of them arrive
    assert answer == "200000"


def test_the_sheets_numbers_are_its_points_facts_too() -> None:
    # given an extractor that leaves Bitcoin's numbers out of its notes and in its facts
    def run(prompt: str) -> str:
        if prompt.startswith("Below are texts"):
            facts = ["It fell 5.5 in 100.", "Rates rose 2 times."]
            points = [
                {"note": "a move", "way": p["way"], "fact": f} for p, f in zip(POINTS["BTC"], facts)
            ]
            return json.dumps({"0": points, "1": POINTS["ITB"]})
        return _stub(prompt, [])

    # when the day's languages are run
    done = cli.languages_day(GUESS_ROWS, [], "2026-12-10", run=run)

    # then the English passes and French is written
    assert "fr" in done.record["BTC|down|2027-02-12|news"]["ledger"]["texts"]


def test_an_english_ordinal_may_be_on_the_sheet_or_not() -> None:
    # given an English that says "a fourth straight day"
    text = {"statement": "It will be higher.", "why": "It rose for a fourth straight day."}

    # when part 1 reads it against a sheet that notes the 4, one that does not, and one with a 5
    found = [cli.guess_part1(text, n, "en") for n in ([4.0], [], [5.0])]

    # then only the number it never says fails; "twice" and "a quarter" count alike, and a
    # translation must still write the sheet's 4
    twice = {"statement": "It will fall.", "why": "They bought twice, and it fell over a quarter."}
    assert cli.guess_part1(twice, [2.0, 3.0], "en") == []
    assert found == [[], [], ["numbers: [] not on the sheet, [5.0] missing"]]
    assert cli.guess_part1({"statement": "Es steigt.", "why": "x"}, [4.0], "de")


def test_the_writers_get_the_claim_and_what_each_point_does_to_the_market() -> None:
    # given a day whose Bitcoin points carry a fact and an effect
    prompts: list[str] = []

    def run(prompt: str) -> str:
        prompts.append(prompt)
        if prompt.startswith("Below are texts"):
            points = [p | {"fact": "Bitcoin fell.", "effect": "none"} for p in POINTS["BTC"]]
            return json.dumps({"0": points, "1": POINTS["ITB"]})
        return _stub(prompt, [])

    # when the day's languages are run
    cli.languages_day(GUESS_ROWS, [], "2026-12-10", run=run)

    # then every writer's and rewriter's sheet holds the statement's claim and the point's fact
    wrote = [p for p in prompts if p.startswith("You w")]
    assert len(wrote) > 8
    assert all('"claim"' in p and '"effect"' in p for p in wrote)
    assert all(GUESS_ROWS[0]["statement"] in p for p in wrote if '"market": "BTC"' in p)
    assert all("Bitcoin fell." in p for p in wrote if '"market": "BTC"' in p)
    # and no reader is told the facts or effects it is asked for
    assert not any("Bitcoin fell." in p for p in prompts if p.startswith("Each text below"))


def test_the_writers_are_asked_for_the_sheets_confidence() -> None:
    # given the two writer prompts
    prompts = (cli.GUESS_WRITE, cli.GUESS_REWRITE)

    # when they are read
    joined = " ".join(" ".join(p.split()) for p in prompts)

    # then neither forbids a confidence, and both ask for the sheet's where it is not none
    assert "no confidence;" not in joined and "state no confidence," not in joined
    assert all('"hedge"' in p and '"none"' in p for p in prompts)


@pytest.mark.parametrize(
    ("statement", "want"),
    [
        (
            "VIX will be lower on December 4, 2026 than at its November 25, 2026 close.",
            "2026-11-25",
        ),
        ("TSX will close higher on February 26, 2027 than on November 27, 2026.", "2026-11-27"),
        (
            "On 2027-02-26, XLE will close below 58.82 dollars, its close on 2026-11-25.",
            "2026-11-25",
        ),
        ("Gold fell to its lowest since September 2025 and traders expect a hike.", "2026-11-26"),
        ("Tech shares had their worst week since 2020.", "2026-11-26"),
    ],
)
def test_a_guesss_from_day_is_the_one_its_english_names(statement: str, want: str) -> None:
    # given a guess stated on Thanksgiving, 2026-11-26, first closing 2026-11-27
    row = {"stated": "2026-11-26", "first": "2026-11-27", "last": "2027-02-26"}

    # when its from-day is read from the English statement
    got = cli.guess_from(row, statement)

    # then a named close wins; a month without a day, or no date, falls back to the weekday rule
    assert got == want


REVIEW_ROW = {
    "stated": "2026-11-23",
    "market": "DXY",
    "direction": "up",
    "last": "2026-12-11",
    "guesser": "news",
    "grade": "came true",
    "review": "The dollar rose about 1.1, as the rate argument said. Right direction, partly for its reasons.",
}


def _review_stub(prompt: str, calls: list[str]) -> str:
    """The model's answers for reviews: German writes a wrong number, French's reader loses the
    grade, Spanish's flips the reasons, Japanese's finds an extra line, each every time."""
    ids = re.findall(r"^(\d+):", prompt, re.M)
    if prompt.startswith("Below are short reviews"):
        calls.append("points")
        return json.dumps({i: [{"note": "the dollar's rise, 1.1", "way": "up"}] for i in ids})
    if prompt.startswith(("You write in", "You wrote the")):
        lang = next(
            c
            for c, n in cli.LANG_NAMES.items()
            if f" in {n} " in prompt[:60] or f"the {n} reviews" in prompt[:60]
        )
        calls.append(("rewrite " if prompt.startswith("You wrote") else "write ") + lang)
        dec = "," if lang in cli.DECIMAL_COMMA else "."
        n = "1,4" if lang == "de" else f"1{dec}1"
        return json.dumps({i: f"{lang} {n}" for i in ids})
    lang = next(c for c, n in cli.LANG_NAMES.items() if f"from a {n} web page" in prompt)
    calls.append("read " + lang)
    return json.dumps(
        {
            i: {
                "market": "DXY",
                "grade": "did not" if lang == "fr" else "came true",
                "reasons": "held" if lang == "es" else "partly",
                "language": cli.LANG_NAMES[lang],
                "points": ["up"],
                "extra": lang == "ja",
            }
            for i in ids
        }
    )


def test_a_review_is_written_checked_and_held_back_per_language() -> None:
    # given one graded guess with a review, and a model planting four faults in four languages
    calls: list[str] = []

    # when the reviews are run
    done = cli.languages_reviews([REVIEW_ROW], run=lambda p: _review_stub(p, calls))

    # then one extraction, one English reading, eight writes and readings, four rewrites and readings
    assert calls.count("points") == 1 and calls.count("read en") == 1
    assert done.calls == 1 + 1 + 8 + 8 + 4 + 4 == len(calls)
    # and each planted fault holds the review in its language only, the English's reasons kept
    held = {h.split(" ")[3]: h for h in done.held}
    assert set(held) == {"de", "fr", "es", "ja"}
    assert "numbers" in held["de"] and "grade" in held["fr"]
    assert "reasons 'held' not 'partly'" in held["es"] and "extra" in held["ja"]
    record = done.record[cli.review_key(REVIEW_ROW)]
    assert set(record["texts"]) == set(cli.LANGUAGES) - {"de", "fr", "es", "ja"}
    assert record["en_hash"] == cli.review_hash(REVIEW_ROW["review"])


def test_a_review_shows_in_english_marked_when_its_english_changed() -> None:
    # given a written review, then its English changed in the ledger
    done = cli.languages_reviews([REVIEW_ROW], run=lambda p: _review_stub(p, []))
    changed = dict(REVIEW_ROW, review="A different look back.")

    # when the Italian text is asked for, before and after
    before = cli.review_text("it", REVIEW_ROW, done.record)
    after = cli.review_text("it", changed, done.record)

    # then the Italian shows while its English is the ledger's, else the English, marked
    assert before == ("it 1,1", False)
    assert after == ("A different look back.", True)


def test_the_reviews_file_holds_each_ledger_review_it_was_written_from() -> None:
    # given the committed reviews file, if any, and the ledger
    predicts = Path(__file__).parent.parent / "docs" / "predicts"
    path = predicts / "reviews.json"
    if not path.exists():
        return
    ledger = {cli.review_key(r): r for r in cli._read_rows(predicts / "our-guesses.csv")}

    # when each record is read
    for key, record in json.loads(path.read_text()).items():
        # then it is a ledger guess with a review, its hash its English's, its English the ledger's
        assert key in ledger and ledger[key].get("review"), key
        assert record["texts"]["en"] == ledger[key]["review"], key
        assert record["en_hash"] == cli.review_hash(record["texts"]["en"]), key
        assert set(record["texts"]) <= set(cli.LANGUAGES)


def test_a_chinese_weekday_is_no_number_word() -> None:
    # given
    friday = {"statement": "周五收盘价会更低。", "why": "星期三公布4。"}
    five = {"statement": "五个原因。", "why": "周五公布4。"}
    thrice = {"statement": "每周三次。", "why": "4。"}

    # when
    found = [cli.guess_part1(t, [4.0], "zh-Hans") for t in (friday, five, thrice)]

    # then
    assert found[0] == []
    assert found[1] and found[2]
