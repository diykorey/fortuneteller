"""Step 96, rows 3b and 3c (docs/steps/languages.md): the sayings, USDA and food basket lines
rebuilt as keyed parts from REPO's published data block, and each one's English, worded by
``line_words``, compared with the published text. The sayings are rebuilt from DB by the code
imported; the USDA lines' facts are read back from their published texts by a pattern, since no
ERS file is stored; the basket lines from their published facts, a forecast's ``row`` from
REPO's ``basket.csv``, its row still open. With OUT, writes the rebuilt lines there as JSON.
Usage: lines_facts.py REPO DB [OUT]"""

import json
import re
import sys
from pathlib import Path

import duckdb

import fortuneteller.__main__ as cli
from fortuneteller import study

USDA = re.compile(
    r"(?P<group>.+?): best guess (?P<mid>[+−]\d+\.\d)% in (?P<year>\d{4})"
    r" \(range (?P<low>[+−]\d+\.\d)% to (?P<high>[+−]\d+\.\d)%\)\."
    r"(?: Narrow range right (?P<old_held>\d+) of (?P<old_graded>\d+) years;"
    r" wide range right (?P<held>\d+) of (?P<graded>\d+)\.| Wide range right (?P<w_held>\d+)"
    r" of (?P<w_graded>\d+) years\.)$"
)


def signed(text: str) -> dict[str, object]:
    return {"sign": "minus" if text[0] == "−" else "plus", "n": float(text[1:])}


def usda_line(text: str) -> dict[str, object]:
    m = USDA.match(text)
    assert m is not None, text
    g = m.groupdict()
    guess = {
        "mid": signed(g["mid"]),
        "year": g["year"],
        "low": signed(g["low"]),
        "high": signed(g["high"]),
    }
    records: list[object] = (
        ["usda.both", {k: int(g[k]) for k in ("old_held", "old_graded", "held", "graded")}]
        if g["old_held"]
        else ["usda.wide", {"held": int(g["w_held"]), "graded": int(g["w_graded"])}]
    )
    return {
        "group": g["group"],
        "name": f"usda.group.{g['group']}",
        "says": [["usda.guess", guess], records],
    }


def basket_line(published: dict[str, object], repo: Path) -> dict[str, object]:
    """A published basket line's facts as ``basket`` keeps them, its parts rebuilt."""
    import csv

    facts = {k: v for k, v in published.items() if k != "text"}
    if published["forecast"]:
        with (repo / "docs" / "predicts" / "basket.csv").open() as f:
            open_rows = [r for r in csv.DictReader(f) if not r["grade"]]
        mine = [r for r in open_rows if r["market"] == published["market"]]
        assert len(mine) == 1, (published["market"], mine)
        facts["row"] = mine[0]
    parts = cli.basket_parts(facts)
    return {
        k: v for k, v in facts.items() if k not in ("example", "joined_by", "join", "row")
    } | parts


def main() -> None:
    repo, db = Path(sys.argv[1]), sys.argv[2]
    page = (repo / "docs" / "predicts" / "index.html").read_text()
    found = re.search(r'<script id="data" type="application/json">(.*?)</script>', page, re.S)
    assert found is not None
    data = json.loads(found.group(1))
    con = duckdb.connect(db, read_only=True)
    sayings = cli.saying_lines(study.sayings(study.stored_closes(study.SAYINGS_MARKET, con)))
    usda = [usda_line(u["text"]) for u in data["usda"]]
    basket = [basket_line(b, repo) for b in data["basket"]]
    for kind, rebuilt in (("sayings", sayings), ("usda", usda), ("basket", basket)):
        published = [line["text"] for line in data[kind]]
        worded = [cli.line_words("en", line) for line in rebuilt]
        same = sum(a == b for a, b in zip(published, worded))
        print(
            f"{kind}: {len(published)} published, {len(worded)} rebuilt, {same} the same in English"
        )
        for a, b in zip(published, worded):
            if a != b:
                print(f"  differs: {a!r}\n        / {b!r}")
    if len(sys.argv) > 3:
        Path(sys.argv[3]).write_text(
            json.dumps({"sayings": sayings, "usda": usda, "basket": basket}, ensure_ascii=False)
        )


main()
