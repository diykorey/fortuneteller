"""Step 96, row 1: the page's catalog in eight more languages, written natively from fact sheets,
then checked (part 1 by code, part 3 by two fresh readers). Usage:
  write_catalogs.py sheets OUT            one call: a fact sheet per English string
  write_catalogs.py write OUT LANG...     one call per language: its catalog from the sheets
  write_catalogs.py check OUT LANG...     part 1, then part 3's two calls per language
  write_catalogs.py filled OUT LANG...    part 2: each template filled with sample facts, one
                                          reader call per language, its form compared
  write_catalogs.py lineform OUT LANG...  row 3b's part 2, on the sayings' and USDA's lines
  write_catalogs.py linereaders OUT LANG... row 3b's nine readers, on the lines as rendered
  write_catalogs.py basketform OUT LANG...   row 3c's part 2, on the food basket's lines
  write_catalogs.py basketreaders OUT LANG... row 3c's nine readers, on the lines as rendered
  write_catalogs.py guessreaders OUT DAY LANG... row 4a's nine readers, on History's cards
  write_catalogs.py guessmeaning OUT DAY FILE LANG... each text in FILE against its English
  write_catalogs.py reviewreaders OUT LANG... row 4d's nine readers, on the reviews as shown
Every model answer is saved in OUT; nothing is written into the repository. Row 2a: with
OUT/keys.json (a list of keys), only those keys are sheeted, written and read, and each
language's file in OUT is its catalog in the repository with them merged in."""

import json
import re
import sys
from pathlib import Path

import fortuneteller.__main__ as cli

sys.path.insert(0, str(Path(__file__).parent.parent / "tests"))

EN = json.loads((Path(cli.__file__).parent / "catalog" / "en.json").read_text())
NAMES = {
    "fr": ("French", "Français"),
    "de": ("German", "Deutsch"),
    "it": ("Italian", "Italiano"),
    "es": ("Spanish", "Español"),
    "nl": ("Dutch", "Nederlands"),
    "zh-Hans": ("Simplified Chinese", "简体中文"),
    "ja": ("Japanese", "日本語"),
    "uk": ("Ukrainian", "Українська"),
}
SKIP = {"lang.name", "check.number_words"}
SUBSET: list[str] = []
PAGE = (
    "The strings belong to a free public web page, FortuneTeller predicts, for readers with no "
    "financial education. It shows which way markets usually go and the makers' own guesses from "
    "the news, each checked when its time is up; it is for fun, not financial advice. Its parts: "
    "a header; region chips; four tabs (Today, History, Stats, Studies); forecast cards (a "
    "market's name, a badge saying higher or lower by a date, a countdown, the record behind "
    "it); a history of every guess by day or by market; the stats of each kind of forecast, "
    "with two day-by-day charts per kind, their tooltips and tables; and a separate page listing "
    "every guess with its reasoning, its grade and the record by kind of reasoning, with tables."
)
# Row 3a: the Studies tab's own words, long explanatory text with numbers written by hand.
STUDY = (
    " Some strings (keys starting study.) are the Studies tab: for each study, a heading and"
    " paragraphs telling readers with no financial education what was checked, against which"
    " public figures, and what was found. For these, the sheet's points carry every number and"
    " date exactly as the English writes it, in digits where it uses digits, and name each count"
    ' the English writes in words ("twelve", "half"); the writer writes them as full, natural'
    " paragraphs, every number in digits as on the sheet and each count named in words in words,"
    " no number added, dropped or rounded, the same findings in the same order, and no sentence"
    " the sheet lacks."
)
# Row 3b: the sayings' and USDA's lines, each a bold name, a colon and sentences from parts.
LINES = (
    " Some strings (keys starting saying. or usda.) are lines of the Studies tab, each shown as a"
    " bold name, a colon, then sentences: old sayings about the US stock market (a saying's name,"
    " saying.<name>; what it claims, saying.rule.<name>, a clause after the colon ending in a full"
    " stop; how often it came true against chance; its verdict), and the US Department of"
    " Agriculture's forecasts of food prices for next year (a food group's name, usda.group.<group>;"
    " its best guess and range in percent, each value given with its sign in its placeholder, the"
    " string adding the % sign; how often its past ranges held). Every number is in a placeholder"
    " or in digits; keep each sentence's facts, and add none."
)
# Row 3c: the food basket's lines, each a bold food name, a colon and sentences from parts.
BASKET = (
    " Some strings (keys starting food. or basket.) are the food basket's lines on the Studies tab,"
    " each a bold name, a colon, then sentences: a food's name (food.<market>, the name only, a"
    " country prefix in the key not shown), an example product (food.example.<product>, shown"
    " mid-sentence after 'for example') or a UK statistics office's index (food.ons.<index>, shown"
    " mid-sentence after 'the index for'); its latest price, index value or change over the year in"
    " a month; whether it is likely to cost more or less a year on, with how often that guess was"
    " right; or why there is no forecast; and how often it rose. Keep every unit as the sheet gives"
    " it (a pound, 12 ounces, a gallon, a dozen, a kilo, 500 grams), never converted. Each currency"
    " sign ($, £) is in the string: place it as {name} writes prices. A {{month}}, {{before}} or"
    " {{from}} placeholder holds a month and its year as the browser writes them in {name}"
    " (Ukrainian: in the nominative, as «lистопад 2026 р.»; write the sentence around that"
    " form). lines.stop follows a bold name with no figure, before the next sentence."
)
WRITE = """You write the {name} version of a web page's interface, as a native {name} product
writer would, for {name}-speaking readers. {page}

You get, for each string, a fact sheet: the points it must make, its placeholders and its markup.
You do not get the English, and you must not try to reconstruct it: write each string the way a
{name} page would naturally say it, short and plain, in the {name} usual for such pages.

Rules:
- Keep every placeholder exactly: {{day}}, {{n}}, ICU MessageFormat plural and select blocks with
  their keywords and selector values unchanged ("{{n, plural, ...}}", "{{said, select, up {{...}}
  other {{...}}}}"); write the words inside each option in {name}. For plurals use the plural
  categories {name} needs (CLDR: {cats}), always with "other"; "#" stands for the number.
- Keep every HTML tag and attribute exactly as listed, around the {name} words it marks.
- Keep emoji and symbols (▲ ▼ ✓ ✗ ⏳ 📊 💭 ·) where the sheet places them.
- Numbers stay in digits. Proper names stay as the sheet gives them (S&P 500, Nasdaq, DAX, SSI,
  Andriy Andrunevchyn); use the {name} name a {name} reader knows for a market or country.
- Address the reader as a {name} consumer website would.

Answer with one JSON object and nothing else: {{"key": "string", ...}}, every key below.

Fact sheets:
{sheets}
"""
SHEETS = """For each string of a web page's interface below, write its fact sheet: what it must say,
as neutral notes in English, never the sentence itself, so a writer in another language can write
it without seeing it. {page}

For each key give: "points" (the meaning, as short notes, in order; say what kind of thing the
string is: a button, a tab, a heading, a sentence, a badge), "placeholders" (each {{name}} or ICU
block, copied exactly, with what it holds), "markup" (each HTML tag with its attributes, copied
exactly, and which words it wraps, described not quoted). Answer with one JSON object and nothing
else: {{"key": {{"points": [...], "placeholders": [...], "markup": [...]}}, ...}}.

Strings:
{strings}
"""
MEANING = """Each string below is from a {name} web page's interface. {page} For each key, say in
plain English what the string means, as a reader would understand it, in a short sentence.
Placeholders in braces stay as they are, and so does every HTML tag: copy each link's tag with
its address and give its words' meaning inside it. Answer with one JSON object and nothing else:
{{"key": "meaning", ...}}.

Strings:
{strings}
"""
SAME = """For each key below you get two English descriptions: A, the English string a web page
uses, and B, someone's reading of what another language's version of that string means. Answer
whether B means the same as A for a reader of the page: the same facts, direction, numbers and
placeholders, the same kind of thing (button, heading, sentence); different wording is fine, a
missing or added point is not. Answer with one JSON object and nothing else:
{{"key": {{"same": true or false, "why": "a few words when false"}}, ...}}.

{pairs}
"""
# Row 2a's part 2: each template with numbers, filled as the page fills it, and the facts a reader
# must find in it: the numbers, the dates (a day or a month), the way and the kind of span; a chart's
# count of forecasts may be read as one of cases.
FILLS = [
    (
        "stated.outcome_news",
        {"way": "up", "until": "@day 2026-12-15", "what": "@plain.UGA"},
        {"numbers": [], "dates": ["2026-12-15"], "way": "up", "span": "none"},
    ),
    (
        "stated.outcome_run",
        {"way": "down", "until": "@day 2027-01-07", "base": "@day 2026-12-09"},
        {"numbers": [], "dates": ["2026-12-09", "2027-01-07"], "way": "down", "span": "none"},
    ),
    (
        "stated.outcome_home",
        {"way": "up", "until": "@month 2027-09-01", "base": "@month 2026-09-01"},
        {"numbers": [], "dates": ["2026-09", "2027-09"], "way": "up", "span": "none"},
    ),
    (
        "card.went_this_way",
        {"right": 402, "called": 666, "unit": "month"},
        {"numbers": [402, 666], "dates": [], "way": "none", "span": "months"},
    ),
    (
        "card.went_this_way",
        {"right": 20, "called": 31, "unit": "cases"},
        {"numbers": [20, 31], "dates": [], "way": "none", "span": "cases"},
    ),
    (
        "stated.note_run",
        {"unit": "week"},
        {"numbers": [], "dates": [], "way": "none", "span": "weeks"},
    ),
    (
        "chart.bar_tip",
        {"day": "2026-11-23", "right": 3, "wrong": 2, "waiting": 1},
        {"numbers": [1, 2, 3], "dates": ["2026-11-23"], "way": "none", "span": "none"},
    ),
    (
        "chart.dot_tip",
        {"day": "2026-11-30", "right": 1, "decided": 2, "so_far": 4, "total": 7},
        {"numbers": [1, 2, 4, 7], "dates": ["2026-11-30"], "way": "none", "span": "none"},
    ),
    (
        "top.score",
        {"right": 23, "checked": 38, "coin": 19, "luck": "yes"},
        {"numbers": [19, 23, 38], "dates": [], "way": "none", "span": "*"},
    ),
    ("chart.voided", {"n": 1}, {"numbers": [1], "dates": [], "way": "none", "span": "none"}),
    ("chart.voided", {"n": 3}, {"numbers": [3], "dates": [], "way": "none", "span": "none"}),
    (
        "chart.of",
        {"right": 2, "total": 5},
        {"numbers": [2, 5], "dates": [], "way": "none", "span": "none"},
    ),
    ("chart.percent", {"v": 50}, {"numbers": [50], "dates": [], "way": "none", "span": "none"}),
    # Row 2b, the stats sub-page, filled from the ledger of 2026-12-09 (the news guesses' tally,
    # the newest graded guess's facts, the one kind's record); a count's kind may be read as any.
    (
        "sub.lede",
        {"right": 2, "wrong": 3, "open": 166},
        {"numbers": [1, 2, 3, 30, 60, 100, 100, 166], "dates": [], "way": "none", "span": "*"},
    ),
    (
        "sub.move",
        {"a": 24089.6, "b": 24129.5},
        {"numbers": [24089, 24129], "dates": [], "way": "*", "span": "none"},
    ),
    (
        "sub.meta",
        {
            "first": "2026-11-29",
            "last": "2026-12-04",
            "market": "@plain.UNG",
            "way": "down",
            "tag": "@sub.tag:tag=season",
            "c": "medium",
        },
        {"numbers": [], "dates": ["2026-11-29", "2026-12-04"], "way": "down", "span": "none"},
    ),
    (
        "chart.of",
        {"right": 0, "total": 1},
        {"numbers": [0, 1], "dates": [], "way": "none", "span": "none"},
    ),
]
FORM = """Each text below is a line from a {name} web page about markets. For each id, fill a form
from the text alone, in English: "numbers", every number written in it (as numbers, a date's
parts not included); "dates", every date in it as YYYY-MM-DD, or YYYY-MM when it names only a
month; "way", "up" if it says something is or goes higher, "down" if lower, else "none"; "span",
what its count is of: "cases", "days", "weeks", "months", "years", or "none". Answer with one JSON
object and nothing else: {{"id": {{"numbers": [...], "dates": [...], "way": "...", "span": "..."}}, ...}}.

{texts}
"""


def filled(lang: str, cat: dict[str, object]) -> list[str]:
    """The FILLS templates in ``lang``, filled by the page's own formatter in node."""
    import subprocess

    page = (Path(cli.__file__).parent / "predicts.html").read_text()
    logic = page[page.index("// logic:start") : page.index("// logic:end")]
    script = (
        f"globalThis.CATALOGS = {json.dumps({'en': EN, lang: cat})};\n{logic}\nLANG = {json.dumps(lang)};\n"
        "const at = (iso) => new Date(iso + 'T00:00:00Z');\n"
        "const day = (iso) => at(iso).toLocaleDateString(locale(), { weekday: 'short', month: 'short', day: 'numeric', year: 'numeric', timeZone: 'UTC' });\n"
        "const month = (iso) => at(iso).toLocaleDateString(locale(), { month: 'long', year: 'numeric', timeZone: 'UTC' });\n"
        "const arg = (v) => typeof v !== 'string' || !v.startsWith('@') ? v : v.startsWith('@day ') ? day(v.slice(5)) : v.startsWith('@month ') ? month(v.slice(7)) : v.includes('=') ? say(v.slice(1, v.indexOf(':')), Object.fromEntries([v.slice(v.indexOf(':') + 1).split('=')])) : say(v.slice(1));\n"
        f"const fills = {json.dumps([[k, a] for k, a, _ in FILLS])};\n"
        "process.stdout.write(JSON.stringify(fills.map(([k, a]) => say(k, Object.fromEntries(Object.entries(a).map(([n, v]) => [n, arg(v)]))))));"
    )
    done = subprocess.run(["node", "-"], input=script, capture_output=True, text=True, check=True)
    return json.loads(done.stdout)


CATS = {
    "fr": "one, many, other",
    "de": "one, other",
    "it": "one, many, other",
    "es": "one, many, other",
    "nl": "one, other",
    "zh-Hans": "other only",
    "ja": "other only",
    "uk": "one, few, many, other",
}


def answer_json(text: str) -> dict[str, object]:
    start = text.index("{")
    return json.JSONDecoder().raw_decode(text[start:])[0]


def keys() -> list[str]:
    return SUBSET or [k for k in EN if k not in SKIP]


def tags(msg: str) -> list[str]:
    return sorted(re.findall(r"<[^>]+>", msg))


def digits(msg: str) -> list[str]:
    import test_languages

    return test_languages._digits(msg)


def names(msg: str) -> list[str]:
    return sorted(set(re.findall(r"\{\s*([A-Za-z_]+)\s*[,}]", msg)))


def part1(lang: str, cat: dict[str, object]) -> list[str]:
    """Part 1 for interface strings: every key; the same placeholders, tags and digits as the
    English; ICU blocks keep their selector values; no URL beyond the English's."""
    bad = []
    for k in keys():
        if k not in cat or not isinstance(cat[k], str) or not cat[k].strip():
            bad.append(f"{lang} {k}: missing")
            continue
        msg, en = str(cat[k]), str(EN[k])
        if names(msg) != names(en):
            bad.append(f"{lang} {k}: placeholders {names(msg)} not {names(en)}")
        if tags(msg) != tags(en):
            bad.append(f"{lang} {k}: tags differ")
        if digits(msg) != digits(en):
            bad.append(f"{lang} {k}: digits {digits(msg)} not {digits(en)}")
        import test_languages

        # Row 3c: the key test's own reading of the arguments, each select's options and each
        # plural's "other" (a count's words, "up {size}", read as a selector before).
        if test_languages._arguments(msg) != test_languages._arguments(en):
            bad.append(
                f"{lang} {k}: arguments {test_languages._arguments(msg)} not {test_languages._arguments(en)}"
            )
        if len(re.findall(r"https?://", msg)) != len(re.findall(r"https?://", en)):
            bad.append(f"{lang} {k}: links differ")
    extra = set() if SUBSET else set(cat) - set(keys())
    if extra:
        bad.append(f"{lang}: keys not in English {sorted(extra)}")
    return bad


STUDY_FORM = """Below are the sections of the Studies tab of a {name} web page about markets, each
under its id. For each id, fill a form from its text alone, in English: "numbers", every number
written in digits, each time it appears, in the order it appears, as a number (1,723 or 1.723 or
1 723 as 1723 where it is a thousand-and-more; 4.1 or 4,1 as 4.1; a date's day and year
included; a number written in words not included); "findings", each finding the
section states, in order, each as one of "yes" (a link or pattern holds), "no" (none found),
"too few" (too few cases to tell or to trust), "closest case" (the nearest a case came), "now",
"next" (a figure for now or next) or "guess" (a guess still to come); and "extra", true if it
claims anything you would not expect from a plain account of what was checked and found, else
false. Answer with one JSON object and nothing else:
{{"id": {{"numbers": [...], "findings": [...], "extra": false}}, ...}}.

{texts}
"""


def _sections(texts: dict[str, str]) -> dict[str, str]:
    """Each section's strings joined, tags stripped, by the section's id."""
    joined: dict[str, list[str]] = {}
    for key in sorted(texts):
        section = key.split(".")[1]
        joined.setdefault(section, []).append(re.sub(r"<[^>]+>", "", texts[key]))
    return {s: " ".join(parts) for s, parts in joined.items()}


def _read(name: str, sections: dict[str, str]) -> dict[str, object]:
    texts = "\n\n".join(f"[{s}]\n{t}" for s, t in sections.items())
    return answer_json(cli._run_model(STUDY_FORM.format(name=name, texts=texts), web=False))


def _same(form: dict[str, object], english: dict[str, object]) -> list[str]:
    bad = []
    for s, want in english.items():
        got = form.get(s) or {}
        assert isinstance(want, dict) and isinstance(got, dict)
        for field in ("numbers", "findings"):
            a = sorted(map(float, got.get(field, []))) if field == "numbers" else got.get(field)
            b = sorted(map(float, want.get(field, []))) if field == "numbers" else want.get(field)
            if a != b:
                bad.append(f"{s} {field}: {a} not {b}")
        if got.get("extra"):
            bad.append(f"{s}: extra")
    return bad


def studyform(step: str, out: Path, langs: list[str]) -> None:
    """Row 3a's part 2 (``studyform``, on the catalog strings) and its nine readers
    (``readers``, on the Studies tab as rendered, from studies_dump.py's OUT/dump-<lang>.json):
    each language's form against the English's, read the same way, English first."""
    for lang in ["en", *[x for x in langs if x != "en"]]:
        name = NAMES.get(lang, ("English", "English"))[0]
        if step == "studyform":
            cat = EN if lang == "en" else json.loads((out / f"{lang}.json").read_text())
            sections = _sections({k: str(cat[k]) for k in SUBSET})
        else:
            dump = json.loads((out / f"dump-{lang}.json").read_text())
            sections = {s: v["seen"] for s, v in dump.items() if v["seen"]}
        cached = out / f"{lang}.{step}.json"
        if lang == "en" and cached.exists():
            form = json.loads(cached.read_text())["form"]
        else:
            form = _read(name, sections)
        english = (
            form if lang == "en" else json.loads((out / f"en.{step}.json").read_text())["form"]
        )
        bad = (
            _same(form, english)
            if lang != "en"
            else [f"{s}: extra" for s, f in form.items() if f.get("extra")]
        )
        cached.write_text(json.dumps({"form": form, "bad": bad}, ensure_ascii=False, indent=1))
        print(
            f"{lang}: {step} {len(english) - len({b.split()[0] for b in bad})} of {len(english)} sections as the English"
        )
        for b in bad:
            print("   ", b)


LINE_FORM = """Each text below is a line from a {name} web page about markets: either an old saying
about the US stock market and its record, or a US government forecast of food prices. For each
id, fill a form from the text alone, in English. For a saying: "kind": "saying", "right" (the
years it came true), "graded" (the years checked), "from" (the first year), "chance" (how many
chance alone would give), "finding" ("holds", "does not hold" or "too few"), "needed" (the years
needed, if it says too few, else null). For a forecast: "kind": "forecast", "best", "low" and
"high" (the best guess and the range's two ends, each as written with its sign, such as "+3.0" or
"-0.7", the percent sign dropped), "year" (the year forecast), "narrow" ([times right, years] for
the narrow range, or null if it gives none), "wide" ([times right, years] for the wide range).
For both: "extra", true if it claims anything else, else false. Answer with one JSON object and
nothing else: {{"id": {{...}}, ...}}.

{texts}
"""
# Row 3b's part 2: two lines the published facts do not reach.
ADDED_LINES = [
    {
        "saying": "Sell in May",
        "verdict": "holds",
        "name": "saying.Sell in May",
        "says": [
            ["saying.rule.Sell in May", {}],
            ["saying.came_true", {"right": 50, "graded": 56, "first": "1970", "chance": 28}],
            ["saying.holds", {}],
        ],
    },
    {
        "group": "Eggs",
        "name": "usda.group.Eggs",
        "says": [
            [
                "usda.guess",
                {
                    "mid": {"sign": "minus", "n": 1.5},
                    "year": "2027",
                    "low": {"sign": "minus", "n": 9.8},
                    "high": {"sign": "plus", "n": 7.4},
                },
            ],
            ["usda.wide", {"held": 21, "graded": 23}],
        ],
    },
]


def _facts(line: dict[str, object]) -> dict[str, object]:
    """What a reader should find in ``line``, from its parts."""
    parts = {k: a for k, a in line["says"]}  # type: ignore[union-attr, misc]

    def signed(v: dict[str, object]) -> float:
        return float(str(v["n"])) * (-1 if v["sign"] == "minus" else 1)

    if "saying" in line:
        came = parts["saying.came_true"]
        return {
            "kind": "saying",
            "right": came["right"],
            "graded": came["graded"],
            "from": int(came["first"]),
            "chance": came["chance"],
            "finding": {"holds": "holds", "too few": "too few"}.get(
                str(line["verdict"]), "does not hold"
            ),
            "needed": 30 if line["verdict"] == "too few" else None,
        }
    guess = parts["usda.guess"]
    both = parts.get("usda.both")
    wide = both or parts["usda.wide"]
    return {
        "kind": "forecast",
        "best": signed(guess["mid"]),
        "low": signed(guess["low"]),
        "high": signed(guess["high"]),
        "year": int(guess["year"]),
        "narrow": [both["old_held"], both["old_graded"]] if both else None,
        "wide": [wide["held"], wide["graded"]],
    }


def _seen(form: dict[str, object]) -> dict[str, object]:
    """A reader's form, normalised: numbers as numbers, a sign's minus as a hyphen."""

    def number(v: object) -> object:
        if v is None:
            return None
        text = str(v).replace("\u2212", "-").replace("%", "").replace(",", ".").strip()
        return float(text)

    out: dict[str, object] = {"kind": form.get("kind")}
    if form.get("kind") == "saying":
        for f in ("right", "graded", "from", "chance", "needed"):
            n = number(form.get(f))
            out[f] = None if n is None else int(n)  # type: ignore[call-overload]
        out["finding"] = form.get("finding")
    else:
        for f in ("best", "low", "high"):
            out[f] = number(form.get(f))
        n = number(form.get("year"))
        out["year"] = None if n is None else int(n)  # type: ignore[call-overload]
        for f in ("narrow", "wide"):
            v = form.get(f)
            out[f] = None if not v else [int(number(x)) for x in v]  # type: ignore[union-attr, call-overload]
    return out


def lineform(step: str, out: Path, langs: list[str]) -> None:
    """Row 3b's part 2 (``lineform``: OUT/lines.json's lines and ADDED_LINES, worded by
    ``line_words`` from OUT/<lang>.json) and its nine readers (``linereaders``: the lines as the
    page renders them, from studies_dump.py's OUT/dump-<lang>.json): each language's form against
    the English's, field by field, English first; the English's also against the facts."""
    rebuilt = json.loads((out / "lines.json").read_text())
    lines = rebuilt["sayings"] + rebuilt["usda"] + (ADDED_LINES if step == "lineform" else [])
    for lang in ["en", *[x for x in langs if x != "en"]]:
        name = NAMES.get(lang, ("English", "English"))[0]
        if step == "lineform":
            cli.CATALOGS_CACHE.clear()
            cli.CATALOGS_CACHE.update(cli.catalogs())
            if lang != "en":
                cli.CATALOGS_CACHE[lang] = json.loads((out / f"{lang}.json").read_text())
            texts = [cli.line_words(lang, line) for line in lines]
        else:
            texts = json.loads((out / f"dump-{lang}.json").read_text())["lines"]["items"]
        cached = out / f"{lang}.{step}.json"
        if lang == "en" and cached.exists():
            form = json.loads(cached.read_text())["form"]
        else:
            listed = "\n".join(f"{i}: {text}" for i, text in enumerate(texts))
            form = answer_json(cli._run_model(LINE_FORM.format(name=name, texts=listed), web=False))
        english = (
            form if lang == "en" else json.loads((out / f"en.{step}.json").read_text())["form"]
        )
        bad = []
        for i, line in enumerate(lines):
            got, want = form.get(str(i)) or {}, english.get(str(i)) or {}
            if lang == "en":
                if _seen(got) != _facts(line):
                    bad.append(f"{i}: {_seen(got)} not the facts {_facts(line)}")
            elif _seen(got) != _seen(want):
                bad.append(f"{i}: {_seen(got)} not {_seen(want)}")
            if got.get("extra"):
                bad.append(f"{i}: extra")
        cached.write_text(
            json.dumps({"texts": texts, "form": form, "bad": bad}, ensure_ascii=False, indent=1)
        )
        flagged = {b.split(":")[0] for b in bad}
        print(
            f"{lang}: {step} {len(lines) - len(flagged)} of {len(lines)} lines as the {'facts' if lang == 'en' else 'English'}"
        )
        for b in bad:
            print("   ", b)


BASKET_FORM = """Each text below is a line from a {name} web page about food prices, in a country's
part of the page. For each id, fill a form from the text alone, in English, a field that does not
apply as null: "figure" (the price, index value or change it gives, as written, a currency or
percent sign dropped; null if none), "currency" ("dollar", "pound" or null), "way" ("up", "down" or
"unchanged" for a change over the year, else null), "month" (the month of the figure, or the month
a change runs to, as YYYY-MM), "carried_from" (YYYY-MM, if a price is carried forward from an
earlier month), "example" (true only if the text gives a product's price as an example ("for
example ..."); a food's own price is not one), "cannot_work_out"
(true if it says a change over the year cannot be worked out), "forecast" ("more" or "less" if it
says the price is likely to cost more or less, "higher" or "lower" if it says it is likely to be
higher or lower, else null), "forecast_month" and "against_month" (YYYY-MM, the month forecast and
the month compared with), "tested" (the past years tested; 0 if none could be), "right" and
"wrong" (the times the guess was right and wrong), "needed" (the years needed, if it says too
few), "stopped" (when a series stopped: YYYY-MM, or YYYY if only a year), "rose" and "of_years"
(it rose in how many of how many past years), "usual" (true if it says prices in general rise, so
this says little), and "extra" (true if it claims anything else). Answer with one JSON object and
nothing else: {{"id": {{...}}, ...}}.

{texts}
"""


def _basket_group(market: str) -> str:
    for code, prefix in (("uk", "UK: "), ("canada", "Canada: ")):
        if market.startswith(prefix):
            return code
    if market.startswith(("Germany: ", "Switzerland: ", "China: ")):
        return "others"
    return "us"


def _basket_line_facts(line: dict[str, object]) -> dict[str, object]:
    """What a reader should find in a basket ``line``, from its parts."""
    parts = {k: a for k, a in line["says"]}  # type: ignore[union-attr, misc]

    def month(arg: object) -> object:
        return None if arg is None else str(arg["month"])  # type: ignore[index]

    def fixed(arg: object) -> object:
        return None if arg is None else float(arg["n"])  # type: ignore[index]

    first = next(iter(parts), "")
    a = (
        parts.get(first, {})
        if first.startswith(
            ("basket.example", "basket.dollar", "basket.pound", "basket.index", "basket.change")
        )
        else {}
    )
    likely = next((k for k in parts if k.startswith("basket.likely.")), None)
    record = parts.get("basket.record") or parts.get("basket.no.not_often") or {}
    rose = next(a for k, a in parts.items() if k.startswith("basket.rose."))
    stopped = (
        month(parts["basket.no.ons_stopped"]["month"])
        if "basket.no.ons_stopped" in parts
        else "2018"
        if "basket.no.de_stopped" in parts
        else next(
            (
                month(parts[k]["month"])
                for k in ("basket.no.ch_stopped", "basket.no.ch_unread")
                if k in parts
            ),
            None,
        )
    )
    tested = (
        record.get("called")
        if record
        else parts["basket.no.too_few"]["called"]
        if "basket.no.too_few" in parts
        else 0
        if "basket.no.none_yet" in parts
        else None
    )
    return {
        "figure": fixed(a.get("price") or a.get("n") or a.get("size")),
        "currency": "dollar"
        if first in ("basket.example", "basket.dollar")
        else "pound"
        if first.startswith("basket.pound")
        else None,
        "way": first.removeprefix("basket.change.") if first.startswith("basket.change.") else None,
        "month": month(a.get("month")),
        "carried_from": month(a.get("from")),
        "example": first == "basket.example",
        "cannot_work_out": "basket.gap" in parts,
        "forecast": likely.removeprefix("basket.likely.") if likely else None,
        "forecast_month": month(parts[likely]["month"]) if likely else None,
        "against_month": month(parts[likely]["before"]) if likely else None,
        "tested": tested,
        "right": record.get("right"),
        "wrong": record.get("wrong"),
        "needed": 30 if {"basket.no.too_few", "basket.no.none_yet"} & set(parts) else None,
        "stopped": stopped,
        "rose": rose["up"],
        "of_years": rose["years"],
        "usual": "basket.usual" in parts,
    }


def _basket_seen(form: dict[str, object]) -> dict[str, object]:
    """A reader's form, normalised: numbers as numbers, months as YYYY-MM, flags as booleans."""

    def number(v: object) -> object:
        if v is None or v == "":
            return None
        return float(str(v).replace("\u2212", "-").replace("%", "").replace(",", ".").strip())

    out: dict[str, object] = {}
    for f in ("figure", "tested", "right", "wrong", "needed", "rose", "of_years"):
        out[f] = number(form.get(f))
    for f in ("month", "carried_from", "forecast_month", "against_month", "stopped"):
        v = form.get(f)
        out[f] = None if v in (None, "") else str(v).strip()[:7]
    for f in ("currency", "way", "forecast"):
        v = form.get(f)
        out[f] = None if v in (None, "", "none") else str(v).strip().lower()
    for f in ("example", "cannot_work_out", "usual"):
        out[f] = bool(form.get(f))
    return out


def basketform(step: str, out: Path, langs: list[str]) -> None:
    """Row 3c's part 2 (``basketform``: OUT/lines.json's basket lines and the test's added ones,
    worded by ``line_words`` from OUT/<lang>.json) and its nine readers (``basketreaders``: the
    lines as the page renders them, from studies_dump.py's OUT/dump-<lang>.json), in four forms
    per language (the US, the UK, Canada, the rest): each language's form against the English's,
    field by field, English first; the English's also against the facts."""
    import test_languages

    lines = json.loads((out / "lines.json").read_text())["basket"]
    if step == "basketform":
        lines += test_languages._basket_lines()[:13]
    groups: dict[str, list[int]] = {}
    for i, line in enumerate(lines):
        groups.setdefault(_basket_group(str(line["market"])), []).append(i)
    for lang in ["en", *[x for x in langs if x != "en"]]:
        name = NAMES.get(lang, ("English", "English"))[0]
        if step == "basketform":
            cli.CATALOGS_CACHE.clear()
            cli.CATALOGS_CACHE.update(cli.catalogs())
            if lang != "en":
                cli.CATALOGS_CACHE[lang] = json.loads((out / f"{lang}.json").read_text())
            texts = [cli.line_words(lang, line) for line in lines]
        else:
            countries = json.loads((out / f"dump-{lang}.json").read_text())["lines"]["countries"]
            order = {c: iter(v) for c, v in countries.items()}
            texts = [""] * len(lines)
            for code in ("us", "uk", "canada", "germany", "switzerland", "china"):
                mine = [i for i, line in enumerate(lines) if _country(str(line["market"])) == code]
                shown = (
                    sorted(mine, key=lambda i: not lines[i].get("forecast"))
                    if any(lines[i].get("forecast") for i in mine)
                    else mine
                )
                for i in shown:
                    texts[i] = next(order[code])
        cached = out / f"{lang}.{step}.json"
        if lang == "en" and cached.exists():
            form = json.loads(cached.read_text())["form"]
        else:
            form = {}
            for group, ids in groups.items():
                listed = "\n".join(f"{i}: {texts[i]}" for i in ids)
                form.update(
                    answer_json(
                        cli._run_model(BASKET_FORM.format(name=name, texts=listed), web=False)
                    )
                )
        english = (
            form if lang == "en" else json.loads((out / f"en.{step}.json").read_text())["form"]
        )
        bad = []
        for i, line in enumerate(lines):
            got, want = form.get(str(i)) or {}, english.get(str(i)) or {}
            if lang == "en":
                facts = _basket_line_facts(line)
                seen = _basket_seen(got)
                wrong = [f for f in facts if seen[f] != _basket_seen(facts)[f]]
                if wrong:
                    bad.append(
                        f"{i}: {', '.join(f'{f} {seen[f]!r} not {_basket_seen(facts)[f]!r}' for f in wrong)}"
                    )
            else:
                a, b = _basket_seen(got), _basket_seen(want)
                wrong = [f for f in a if a[f] != b[f]]
                if wrong:
                    bad.append(f"{i}: {', '.join(f'{f} {a[f]!r} not {b[f]!r}' for f in wrong)}")
            if got.get("extra"):
                bad.append(f"{i}: extra")
        cached.write_text(
            json.dumps({"texts": texts, "form": form, "bad": bad}, ensure_ascii=False, indent=1)
        )
        flagged = {b.split(":")[0] for b in bad}
        print(
            f"{lang}: {step} {len(lines) - len(flagged)} of {len(lines)} lines as the {'facts' if lang == 'en' else 'English'}"
        )
        for b in bad:
            print("   ", b)


GUESS_READ = """You read web pages but have no financial education. Each card below is a guess from
the History tab of a {name} web page about markets, as the page shows it. For each id, fill a form
from the card alone, in English: "market", the market's code from the list below; "direction",
"up" if the guess says the market will be higher at its end, else "down"; "label", "our guess" if
it is the page makers' own guess, "tested forecast" if it presents a pattern tested on past data;
"hedge", the confidence the card states ("low", "medium", "high") or "none". Answer with one JSON
object and nothing else: {{"id": {{"market": "...", "direction": "...", "label": "...",
"hedge": "..."}}, ...}}.

The markets, by code:
{markets}

{cards}
"""


def guess_cards(day: str, lang: str) -> list[str]:
    """Row 4a: History's cards of ``day`` in ``lang``, as headless Chrome renders the page with the
    ledger, front.csv and langs/ files of the repository, each card's text."""
    import html as html_lib
    import tempfile

    import test_predicts

    predicts = Path(__file__).parent.parent / "docs" / "predicts"
    ledger = cli._read_rows(predicts / "our-guesses.csv")
    front = cli._read_rows(predicts / "front.csv")
    with tempfile.TemporaryDirectory() as folder:
        tmp = Path(folder)
        (tmp / "langs").mkdir()
        for f in (predicts / "langs").glob("*.json"):
            (tmp / "langs" / f.name).write_text(f.read_text())
        dom = test_predicts._render(
            tmp,
            1280,
            [],
            front,
            "#all-history",
            True,
            ledger=[r for r in ledger if r["stated"] == day],
            extra={"langs": sorted(f.stem for f in (tmp / "langs").glob("*.json"))},
            query=f"?lang={lang}",
        )
    days = dom[dom.index('id="days"') : dom.index('id="markets"')]
    entries = re.findall(r'<li class="entry">(.*?)</li>', days, re.S)
    return [" ".join(html_lib.unescape(re.sub(r"<[^>]+>", " ", e)).split()) for e in entries]


def guessreaders(out: Path, day: str, langs: list[str]) -> None:
    """Row 4a's nine readers: each language's History cards of ``day`` read by a fresh reader,
    the eight matched with the English card by card on market, direction, label and hedge."""
    forms = {}
    for lang in ["en", *[x for x in langs if x != "en"]]:
        name = NAMES.get(lang, ("English", "English"))[0]
        cards = guess_cards(day, lang)
        listed = "\n\n".join(f"{i}: {c}" for i, c in enumerate(cards))
        prompt = GUESS_READ.format(name=name, markets=cli.market_list(), cards=listed)
        form = answer_json(cli._run_model(prompt, web=False))
        forms[lang] = form

        def seen(f: object) -> list[str]:
            f = f if isinstance(f, dict) else {}
            market = str(f.get("market", "")).strip()
            codes = [line.split(": ")[0] for line in cli.market_list().splitlines()]
            market = next((c for c in codes if c.split(" / ")[0] == market), market)
            return [
                market,
                *(str(f.get(k, "")).strip().lower() for k in ("direction", "label", "hedge")),
            ]

        bad = []
        if lang != "en":
            english = forms["en"]
            if len(cards) != len(english):
                bad.append(f"{len(cards)} cards, the English {len(english)}")
            for i in range(len(cards)):
                if seen(form.get(str(i))) != seen(english.get(str(i))):
                    bad.append(f"{i}: {seen(form.get(str(i)))} not {seen(english.get(str(i)))}")
        (out / f"{day}.readers-{lang}.json").write_text(
            json.dumps({"cards": cards, "form": form, "bad": bad}, ensure_ascii=False, indent=1)
        )
        print(f"{day} {lang}: {len(cards)} cards, {len(cards) - len(bad)} as the English")
        for b in bad:
            print("   ", b)


GUESS_MEANING = """You read {name} and English. Below are market guesses, each in English and in {name}. The {name}
was written freely, not sentence by sentence: other wording, order or emphasis, and a detail left
out or added that does not change the guess, are fine. For each id answer: "level", true if the
{name} gives a different end condition from the English (another date or direction, or an end price
the English names that is lost, changed or turned into something else); "reversed", a list of the
points where the {name} says the opposite of the English, or says or clearly means a reason or a
risk pushes the market the other way from the English, or makes a number something it is not in the
English (a rate already above a level said to be heading for it), each in a few English words, []
if none. Be strict but do not invent. Answer with one JSON object and nothing else:
{{"id": {{"level": false, "reversed": []}}, ...}}.

{texts}
"""


def guessmeaning(out: Path, day: str, source: Path, langs: list[str]) -> None:
    """Step 96's amendment of 2026-12-23: one fresh reader a language compares each text in the
    ``langs`` file ``source`` with its English, and names a changed end or a reversed point."""
    from concurrent.futures import ThreadPoolExecutor

    record = json.loads(source.read_text())
    pairs = [
        (f"{k} {kind}", e["texts"]) for k, kinds in record.items() for kind, e in kinds.items()
    ]

    def one(lang: str) -> tuple[list[str], dict[str, object]]:
        shown = [(k, t) for k, t in pairs if lang in t]
        listed = [
            f"{i}:\nEnglish: {t['en']['statement']} {t['en']['why']}\n"
            f"{NAMES[lang][0]}: {t[lang]['statement']} {t[lang]['why']}"
            for i, (_, t) in enumerate(shown)
        ]
        form: dict[str, object] = {}
        for at in range(0, len(listed), 40):
            texts = "\n\n".join(listed[at : at + 40])
            prompt = GUESS_MEANING.format(name=NAMES[lang][0], texts=texts)
            form |= answer_json(cli._run_model(prompt, web=False))
        return [k for k, _ in shown], form

    with ThreadPoolExecutor(max_workers=8) as pool:
        done = dict(zip(langs, pool.map(one, langs)))
    texts = levels = turned = 0
    for lang, (names, form) in done.items():
        lines = []
        for i, name in enumerate(names):
            f = form.get(str(i))
            if not isinstance(f, dict):
                raise SystemExit(f"{day} {lang}: no answer for {name}")
            levels += bool(f.get("level"))
            turned += bool(f.get("reversed"))
            if f.get("level") or f.get("reversed"):
                lines.append(f"    {name}: level {bool(f.get('level'))}, {f.get('reversed')}")
        texts += len(names)
        (out / f"{day}.meaning-{lang}.json").write_text(
            json.dumps({"names": names, "form": form}, ensure_ascii=False, indent=1)
        )
        print(f"{day} {lang}: {len(names)} texts, {len(lines)} flagged", *lines, sep="\n")
    print(f"{day}: {texts} texts, {levels} with a changed end, {turned} with a reversed point")


REVIEW_READ = """Below are short reviews from a {name} web page about market guesses, each looking
back at a guess after it was graded. From each text alone, fill a form in English: "market", its
code from the list below; "grade", "came true" if the review says the guess came true, else "did
not"; "reasons", "held" if it says the guess's reasoning held, "partly" if only in part, "did not"
if it did not, or "none" if it does not say. Answer with one JSON object and nothing else:
{{"id": {{"market": "...", "grade": "...", "reasons": "..."}}, ...}}.

The markets, by code:
{markets}

{reviews}
"""


def reviewreaders(out: Path, langs: list[str]) -> None:
    """Row 4d's nine readers: each language's reviews as the stats sub-page shows them, read by a
    fresh reader, the eight matched with the English on market, grade and reasons; a review shown
    in English, marked, is left out of its language's count."""
    predicts = Path(__file__).parent.parent / "docs" / "predicts"
    rows = [r for r in cli._read_rows(predicts / "our-guesses.csv") if r.get("review")]
    reviews = json.loads((predicts / "reviews.json").read_text())
    forms = {}
    for lang in ["en", *[x for x in langs if x != "en"]]:
        name = NAMES.get(lang, ("English", "English"))[0]
        shown = [cli.review_text(lang, r, reviews) for r in rows]
        listed = "\n\n".join(f"{i}: {text}" for i, (text, _) in enumerate(shown))
        prompt = REVIEW_READ.format(name=name, markets=cli.market_list(), reviews=listed)
        form = answer_json(cli._run_model(prompt, web=False))
        forms[lang] = form

        def seen(f: object) -> list[str]:
            f = f if isinstance(f, dict) else {}
            market = str(f.get("market", "")).strip()
            codes = [line.split(": ")[0] for line in cli.market_list().splitlines()]
            market = next((c for c in codes if c.split(" / ")[0] == market), market)
            return [market, *(str(f.get(k, "")).strip().lower() for k in ("grade", "reasons"))]

        bad = []
        english = [i for i, (_, marked) in enumerate(shown) if marked]
        if lang != "en":
            for i in range(len(shown)):
                if i not in english and seen(form.get(str(i))) != seen(forms["en"].get(str(i))):
                    bad.append(f"{i}: {seen(form.get(str(i)))} not {seen(forms['en'].get(str(i)))}")
        (out / f"reviews.readers-{lang}.json").write_text(
            json.dumps({"shown": shown, "form": form, "bad": bad}, ensure_ascii=False, indent=1)
        )
        own = len(shown) - len(english) if lang != "en" else len(shown)
        print(
            f"reviews {lang}: {len(shown)} reviews, {len(english)} in English, {own - len(bad)} of {own} as the English"
        )
        for b in bad:
            print("   ", b)


def _country(market: str) -> str:
    for code, prefix in (
        ("uk", "UK: "),
        ("canada", "Canada: "),
        ("germany", "Germany: "),
        ("switzerland", "Switzerland: "),
        ("china", "China: "),
    ):
        if market.startswith(prefix):
            return code
    return "us"


def main() -> None:
    step, out = sys.argv[1], Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    if (out / "keys.json").exists():
        SUBSET.extend(json.loads((out / "keys.json").read_text()))
    global PAGE
    if any(k.startswith("study.") for k in SUBSET):
        PAGE += STUDY
    if any(k.startswith(("saying.", "usda.")) for k in SUBSET):
        PAGE += LINES
    if any(k.startswith(("food.", "basket.")) for k in SUBSET):
        PAGE += BASKET
    if step in ("lineform", "linereaders"):
        lineform(step, out, sys.argv[3:])
        return
    if step in ("basketform", "basketreaders"):
        basketform(step, out, sys.argv[3:])
        return
    if step == "reviewreaders":
        reviewreaders(out, sys.argv[3:])
        return
    if step == "guessreaders":
        guessreaders(out, sys.argv[3], sys.argv[4:])
        return
    if step == "guessmeaning":
        guessmeaning(out, sys.argv[3], Path(sys.argv[4]), sys.argv[5:])
        return
    if step == "guesscards":
        for lang in sys.argv[4:]:
            cards = guess_cards(sys.argv[3], lang)
            (out / f"{sys.argv[3]}.cards-{lang}.json").write_text(
                json.dumps(cards, ensure_ascii=False, indent=1)
            )
            print(f"{sys.argv[3]} {lang}: {len(cards)} cards")
        return
    if step in ("studyform", "readers"):
        studyform(step, out, sys.argv[3:])
        return
    if step == "sheets":
        strings = json.dumps({k: EN[k] for k in keys()}, ensure_ascii=False, indent=1)
        text = cli._run_model(SHEETS.format(page=PAGE, strings=strings), web=False)
        (out / "sheets.raw.txt").write_text(text)
        sheets = answer_json(text)
        missing = [k for k in keys() if k not in sheets]
        (out / "sheets.json").write_text(json.dumps(sheets, ensure_ascii=False, indent=1))
        print(f"sheets: {len(sheets)} written, missing {missing}")
        return
    sheets = json.loads((out / "sheets.json").read_text())
    for lang in sys.argv[3:]:
        name, own = NAMES.get(lang, ("English", "English"))
        if step == "write":
            prompt = WRITE.format(
                name=name,
                page=PAGE,
                cats=CATS[lang],
                sheets=json.dumps(sheets, ensure_ascii=False, indent=1),
            )
            text = cli._run_model(prompt, web=False)
            (out / f"{lang}.raw.txt").write_text(text)
            if SUBSET:
                cat = json.loads(
                    (Path(cli.__file__).parent / "catalog" / f"{lang}.json").read_text()
                )
                got = answer_json(text)
                cat.update({k: got[k] for k in SUBSET if k in got})
            else:
                cat = {"lang.name": own, **answer_json(text), "check.number_words": []}
            (out / f"{lang}.json").write_text(json.dumps(cat, ensure_ascii=False, indent=2) + "\n")
            print(f"{lang}: written, part 1 {len(part1(lang, cat))} problems")
        elif step == "rewrite":
            # One round: only the keys part 1 flagged, from their sheets and the reason, merged in.
            keys_now = sys.argv[4:]
            own = out / f"rewrite-notes-{lang}.json"
            notes = json.loads((own if own.exists() else out / "rewrite-notes.json").read_text())
            asked = {k: {**sheets[k], "note": notes.get(k, "")} for k in keys_now}
            prompt = WRITE.format(
                name=name,
                page=PAGE,
                cats=CATS[lang],
                sheets=json.dumps(asked, ensure_ascii=False, indent=1),
            )
            text = cli._run_model(prompt, web=False)
            (out / f"{lang}.rewrite.raw.txt").write_text(text)
            cat = json.loads((out / f"{lang}.json").read_text())
            got = answer_json(text)
            cat.update({k: got[k] for k in keys_now})
            (out / f"{lang}.json").write_text(json.dumps(cat, ensure_ascii=False, indent=2) + "\n")
            print(f"{lang}: rewrote {keys_now}; part 1 {part1(lang, cat)}")
            break
        elif step == "filled":
            cat = json.loads((out / f"{lang}.json").read_text())
            texts = filled(lang, cat)
            form = answer_json(
                cli._run_model(
                    FORM.format(
                        name=name,
                        texts="\n".join(f"{i}: {text}" for i, text in enumerate(texts)),
                    ),
                    web=False,
                )
            )
            bad = []
            for i, ((key, _, want), text) in enumerate(zip(FILLS, texts)):
                got = form.get(str(i)) or {}
                seen = {
                    "numbers": sorted(int(float(n)) for n in got.get("numbers", [])),
                    "dates": sorted(got.get("dates", [])),
                    "way": got.get("way"),
                    "span": got.get("span"),
                }
                spans = [want["span"], "cases"] if key.startswith("chart.") else [want["span"]]
                sure = {**want, "numbers": sorted(want["numbers"]), "dates": sorted(want["dates"])}
                if want["way"] == "*":  # a move from one number to a higher one reads as up
                    sure["way"] = seen["way"]
                if {**seen, "span": ""} != {**sure, "span": ""} or (
                    seen["span"] not in spans and "*" not in spans
                ):
                    bad.append(f"{key} {i}: {text!r} read as {seen}")
            (out / f"{lang}.filled.json").write_text(
                json.dumps({"texts": texts, "form": form, "bad": bad}, ensure_ascii=False, indent=1)
            )
            print(f"{lang}: part 2 {len(FILLS) - len(bad)} of {len(FILLS)} read as filled")
            for b in bad:
                print("   ", b)
        elif step == "check":
            cat = json.loads((out / f"{lang}.json").read_text())
            bad = part1(lang, cat)
            meaning = answer_json(
                cli._run_model(
                    MEANING.format(
                        name=name,
                        page=PAGE,
                        strings=json.dumps(
                            {k: cat[k] for k in keys()}, ensure_ascii=False, indent=1
                        ),
                    ),
                    web=False,
                )
            )
            pairs = "\n".join(
                f"{k}:\n  A: {EN[k]}\n  B: {meaning.get(k, '(no reading)')}" for k in keys()
            )
            same = answer_json(cli._run_model(SAME.format(pairs=pairs), web=False))
            (out / f"{lang}.check.json").write_text(
                json.dumps(
                    {"part1": bad, "meaning": meaning, "same": same}, ensure_ascii=False, indent=1
                )
            )
            nos = [k for k in keys() if not (same.get(k) or {}).get("same")]
            print(
                f"{lang}: part 1 {len(bad)} problems; part 3 {len(keys()) - len(nos)} of "
                f"{len(keys())} the same; not: {nos}"
            )
            for b in bad:
                print("   ", b)
            for k in nos:
                print(f"    {k}: {(same.get(k) or {}).get('why', '')}")


main()
