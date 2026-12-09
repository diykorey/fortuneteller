"""Step 96, row 1: the page's catalog in eight more languages, written natively from fact sheets,
then checked (part 1 by code, part 3 by two fresh readers). Usage:
  write_catalogs.py sheets OUT            one call: a fact sheet per English string
  write_catalogs.py write OUT LANG...     one call per language: its catalog from the sheets
  write_catalogs.py check OUT LANG...     part 1, then part 3's two calls per language
Every model answer is saved in OUT; nothing is written into the repository."""

import json
import re
import sys
from pathlib import Path

import fortuneteller.__main__ as cli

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
PAGE = (
    "The strings belong to a free public web page, FortuneTeller predicts, for readers with no "
    "financial education. It shows which way markets usually go and the makers' own guesses from "
    "the news, each checked when its time is up; it is for fun, not financial advice. Its parts: "
    "a header; region chips; four tabs (Today, History, Stats, Studies); forecast cards (a "
    "market's name, a badge saying higher or lower by a date, a countdown, the record behind "
    "it); a history of every guess by day or by market; the stats of each kind of forecast."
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
    return [k for k in EN if k not in SKIP]


def tags(msg: str) -> list[str]:
    return sorted(re.findall(r"<[^>]+>", msg))


def digits(msg: str) -> list[str]:
    return sorted(re.findall(r"\d+", re.sub(r"<[^>]+>|\{[^{}]*\}", "", msg)))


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
        for word in ("plural", "select"):
            if msg.count(word) != en.count(word):
                bad.append(f"{lang} {k}: {word} blocks differ")
        for value in ("up {", "down {", "none {", "small {"):
            if (value in en) != (value in msg):
                bad.append(f"{lang} {k}: selector {value[:-2]} differs")
        if len(re.findall(r"https?://", msg)) != len(re.findall(r"https?://", en)):
            bad.append(f"{lang} {k}: links differ")
    extra = set(cat) - set(keys())
    if extra:
        bad.append(f"{lang}: keys not in English {sorted(extra)}")
    return bad


def main() -> None:
    step, out = sys.argv[1], Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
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
        name, own = NAMES[lang]
        if step == "write":
            prompt = WRITE.format(
                name=name,
                page=PAGE,
                cats=CATS[lang],
                sheets=json.dumps(sheets, ensure_ascii=False, indent=1),
            )
            text = cli._run_model(prompt, web=False)
            (out / f"{lang}.raw.txt").write_text(text)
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
