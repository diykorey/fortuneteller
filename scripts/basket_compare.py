"""Step 96, row 3c (docs/steps/languages.md): each published basket line as the page renders it
(studies_dump.py's OUT/dump-<lang>.json, each country's lines, its fold opened) and as line_words
words it, in all nine languages, compared. Usage: basket_compare.py OUT"""

import json
import re
import sys

import fortuneteller.__main__ as cli

out = sys.argv[1]
lines = json.load(open(f"{out}/lines.json"))["basket"]
order = ("us", "uk", "canada", "germany", "switzerland", "china")
prefix = {
    "uk": "UK: ",
    "canada": "Canada: ",
    "germany": "Germany: ",
    "switzerland": "Switzerland: ",
    "china": "China: ",
}


def country(m):
    return next((c for c, p in prefix.items() if m.startswith(p)), "us")


total = same = 0
for lang in cli.LANGUAGES:
    shown = json.load(open(f"{out}/dump-{lang}.json"))["lines"]["countries"]
    for c in order:
        mine = [x for x in lines if country(x["market"]) == c]
        if any(x["forecast"] for x in mine):
            mine = sorted(mine, key=lambda x: not x["forecast"])
        for line, text in zip(mine, shown[c], strict=True):
            total += 1
            a, b = re.sub(r"\s", " ", text), re.sub(r"\s", " ", cli.line_words(lang, line))
            same += a == b
            if a != b:
                print("differs:", lang, repr(a), repr(b))
print(f"{same} of {total} published lines the same, page and Python")
