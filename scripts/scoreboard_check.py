"""The scoreboard's step 3: a commit's page against its `data/calls.csv` and `score.txt`.

Usage: uv run python scripts/scoreboard_check.py REV

Prints the call rows found on one side only (day, event, market, outcome, direction, actual),
the page's rows by outcome and grade, and every event and market whose graded and right counts
on the page differ from `score.txt`'s *walk-forward (live)* columns, which `fortuneteller score`
writes. Reads the files as committed at REV with `git show`; writes nothing.
"""

import csv
import io
import json
import re
import subprocess
import sys
from collections import Counter


def show(rev: str, path: str) -> str:
    return subprocess.run(
        ["git", "show", f"{rev}:{path}"], capture_output=True, text=True, check=True
    ).stdout


def actual(value: object) -> object:
    try:
        return float(str(value))
    except ValueError:
        return value


def live_counts(score: str) -> dict[tuple[str, str], tuple[int, int]]:
    counts: dict[tuple[str, str], tuple[int, int]] = {}
    flow, in_live = "", False
    for line in score.splitlines():
        if match := re.match(r"^(\w+): ", line):
            flow, in_live = match.group(1), False
        elif line.startswith("walk-forward (live)"):
            in_live = True
        elif not line.strip():
            in_live = False
        elif in_live and not line.startswith("instrument"):
            parts = re.split(r"\s{2,}", line.strip())
            counts[(flow, parts[0])] = (int(parts[3]), int(parts[4]))
    return counts


def main(rev: str) -> None:
    page = json.loads(show(rev, "docs/scoreboard/data.json"))
    rows = list(csv.DictReader(io.StringIO(show(rev, "data/calls.csv"))))
    calls = page["calls"]
    print(f"{rev}: page written {page['written']}, {len(calls)} call rows; calls.csv {len(rows)}")

    ours = Counter(
        (r["day"], r["flow"], r["instrument"], r["outcome"], r["direction"], actual(r["actual"]))
        for r in rows
    )
    theirs = Counter(
        (c["day"], c["event"], c["market"], c["outcome"], c["direction"] or "", actual(c["actual"]))
        for c in calls
    )
    print("in calls.csv only:", sorted((ours - theirs).elements()))
    print("on the page only:", sorted((theirs - ours).elements()))
    print("missed on the page:", page["missed"])

    by_kind = Counter((c["outcome"], c["grade"]) for c in calls)
    print("page rows by outcome and grade:", sorted(by_kind.items(), key=str))

    graded: Counter[tuple[str, str]] = Counter()
    right: Counter[tuple[str, str]] = Counter()
    for c in calls:
        if c["grade"] in ("right", "wrong"):
            graded[(c["event"], c["market"])] += 1
            right[(c["event"], c["market"])] += c["grade"] == "right"
    live = live_counts(show(rev, "data/score.txt"))
    differ = [
        (key, live.get(key, (0, 0)), (graded[key], right[key]))
        for key in sorted(set(live) | set(graded))
        if live.get(key, (0, 0)) != (graded[key], right[key])
    ]
    print(f"score.txt live rows {len(live)}, pairs graded on the page {len(graded)}")
    print("graded or right differ (score.txt, page):", differ)


if __name__ == "__main__":
    main(sys.argv[1])
