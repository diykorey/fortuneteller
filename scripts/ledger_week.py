"""The guess ledger's first week: each evening's kept guesses as committed at REV.

Usage: uv run python scripts/ledger_week.py REV FIRST LAST

Reads `docs/predicts/our-guesses.csv` at REV with `git show`. For each stated day from FIRST to
LAST it prints the news guesser's rows (no `guesser`, or *news*; not `by-hand`; with a tag, so
step 49's two rows are left out), the grounded guesser's, and how many of the news rows are still
open; then the news rows' tags, confidences and grades. Writes nothing.
"""

import csv
import io
import subprocess
import sys
from collections import Counter


def main(rev: str, first: str, last: str) -> None:
    text = subprocess.run(
        ["git", "show", f"{rev}:docs/predicts/our-guesses.csv"],
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    rows = [r for r in csv.DictReader(io.StringIO(text)) if first <= r["stated"] <= last]
    news = [
        r
        for r in rows
        if (r["guesser"] or "news") == "news" and r["prompt"] != "by-hand" and r["tag"]
    ]
    grounded = [r for r in rows if r["guesser"] == "grounded"]
    print(f"{rev}: stated {first} to {last}")
    print("day         news  grounded  news open")
    for day in sorted({r["stated"] for r in rows}):
        n = [r for r in news if r["stated"] == day]
        g = sum(r["stated"] == day for r in grounded)
        print(f"{day}  {len(n):4}  {g:8}  {sum(not r['grade'] for r in n):9}")
    print(f"news {len(news)}, grounded {len(grounded)}")
    print("tags:", Counter(r["tag"] for r in news).most_common())
    print("confidence:", Counter(r["confidence"] for r in news).most_common())
    print("grades:", Counter(r["grade"] or "open" for r in news).most_common())


if __name__ == "__main__":
    main(*sys.argv[1:4])
