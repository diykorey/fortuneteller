"""Step 96, row 2b's *English unchanged* check (docs/steps/languages.md): the stats sub-page written
from REPO's ledger by whichever code is imported, into OUT. Run it with the code before
(PYTHONPATH=<old checkout>/src) and after, and diff the two English pages' text.
Usage: stats_dump.py REPO OUT"""

import sys
from pathlib import Path

import fortuneteller.__main__ as cli

repo, out = Path(sys.argv[1]), Path(sys.argv[2])
ledger = cli._read_rows(repo / "docs" / "predicts" / "our-guesses.csv")
guesses = [g for g in ledger if g["guesser"] == "news"]
cli.write_stats(out / "stats" / "index.html", guesses, cli.promoted_tags(guesses), ledger)
print(sorted(str(p.relative_to(out)) for p in out.rglob("index.html")))
