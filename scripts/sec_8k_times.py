"""Step 31's minutes: each member's 8-Ks with Item 2.02 from the SEC's filing index
(docs/steps/earnings.md).

`fetch DIR` saves the SEC's ticker list and each member's filing index, its older pages included,
under DIR, under ten requests a second. The current index, which holds the newest 8-Ks, is
fetched again each time (docs/steps/earnings-current.md); the older pages are kept as saved. A member renamed keeps its filer number; two whose reports
Nasdaq files under one symbol name both numbers here.

With `--members FILE` (step 36, docs/steps/earnings-sp500.md) the members are that file's; a
member with no filer number in the SEC's list is printed and skipped.

Usage: uv run python -I scripts/sec_8k_times.py fetch DIR [--members FILE]
"""

import csv
import json
import sys
import time
import urllib.request
from pathlib import Path

HEADERS = {"User-Agent": "research-client admin@example.com", "Accept-Encoding": "identity"}
TICKERS = "https://www.sec.gov/files/company_tickers.json"
INDEX = "https://data.sec.gov/submissions/{name}"
# Filers whose reports Nasdaq lists under a member's symbol of today: old DuPont under DD, old
# General Motors under GM, and the filers before a holding company was put on top (Disney in 2019,
# Exxon Mobil in 2026).
MORE_FILERS = {"DD": [30554], "GM": [40730], "DIS": [1001039], "XOM": [34088]}
# A member no longer listed, so not in the SEC's ticker list: Walgreens, taken private in 2025.
UNLISTED = {"WBA": 1618921}


def _get(url: str, path: Path, again: bool = False) -> bytes:
    if again or not path.exists():
        request = urllib.request.Request(url, headers=HEADERS)
        with urllib.request.urlopen(request, timeout=60) as reply:
            path.write_bytes(reply.read())
        time.sleep(0.2)
    return path.read_bytes()


def members(path: Path = Path("data/seed/dow.csv")) -> list[str]:
    with path.open(newline="") as handle:
        return sorted({row["ticker"] for row in csv.DictReader(handle)})


def fetch(folder: Path, members_file: Path = Path("data/seed/dow.csv")) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    listing = json.loads(_get(TICKERS, folder / "company_tickers.json"))
    ciks = UNLISTED | {row["ticker"]: int(row["cik_str"]) for row in listing.values()}
    for ticker in members(members_file):
        if ticker not in ciks:
            print(ticker, "no filer number")
            continue
        for cik in [ciks[ticker], *MORE_FILERS.get(ticker, [])]:
            name = f"CIK{cik:010d}.json"
            index = json.loads(_get(INDEX.format(name=name), folder / name, again=True))
            for page in index["filings"]["files"]:
                # Every older page again (step 33, amended 2026-11-30): the SEC regroups them as
                # filings leave the index's newest thousand, so a saved one misses filings.
                _get(INDEX.format(name=page["name"]), folder / page["name"], again=True)
        print(ticker, ciks[ticker], MORE_FILERS.get(ticker, []))


if __name__ == "__main__":
    command, folder = sys.argv[1], Path(sys.argv[2])
    if command == "fetch":
        if "--members" in sys.argv:
            fetch(folder, Path(sys.argv[sys.argv.index("--members") + 1]))
        else:
            fetch(folder)
