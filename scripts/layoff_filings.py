"""Step 93's seed: every 8-K under Item 2.05 (cutting jobs or closing sites) from EDGAR's full-text
search, one calendar month a query (docs/steps/unemployment-after-layoffs.md).

`fetch DIR` saves under DIR each month's pages of hits for "Item 2.05" in form 8-K, from 2004-09
to the last whole month, one request a second. `seed DIR` writes data/seed/layoff_filings.csv, one
row a filing whose own items list 2.05, and prints each month's hits, the total the search
reported, and the filings kept; it stops if a month's hits fetched differ from its total.

Usage: uv run python -I scripts/layoff_filings.py fetch DIR
       uv run python -I scripts/layoff_filings.py seed DIR
"""

import csv
import json
import sys
import urllib.error
import urllib.request
from datetime import date
from pathlib import Path
from time import sleep

from fortuneteller import study

FIRST = date(2004, 9, 1)
PAGE = 100
SEARCH = (
    "https://efts.sec.gov/LATEST/search-index?q=%22Item%202.05%22&forms=8-K"
    "&dateRange=custom&startdt={start}&enddt={end}&from={start_at}"
)
HEADERS = {"User-Agent": "research-client admin@example.com", "Accept-Encoding": "identity"}
SEED = Path(__file__).resolve().parents[1] / "data" / "seed" / study.LAYOFF_FILINGS


def _months(last: date) -> list[date]:
    months, month = [], FIRST
    while month <= last:
        months.append(month)
        month = date(month.year + month.month // 12, month.month % 12 + 1, 1)
    return months


def _month_end(month: date) -> date:
    following = date(month.year + month.month // 12, month.month % 12 + 1, 1)
    return date.fromordinal(following.toordinal() - 1)


def _get(url: str, path: Path) -> dict[str, object]:
    """``url``'s reply, saved at ``path``; a server error is asked twice more, 5 seconds apart."""
    for attempt in range(3):
        if path.exists():
            break
        try:
            with urllib.request.urlopen(
                urllib.request.Request(url, headers=HEADERS), timeout=60
            ) as r:
                path.write_bytes(r.read())
        except urllib.error.HTTPError as error:
            if error.code < 500 or attempt == 2:
                raise
            sleep(5)
        sleep(1)
    reply: dict[str, object] = json.loads(path.read_bytes())
    return reply


def _pages(folder: Path, month: date) -> list[dict[str, object]]:
    pages, start_at = [], 0
    while True:
        url = SEARCH.format(start=month, end=_month_end(month), start_at=start_at)
        page = _get(url, folder / f"{month:%Y-%m}-{start_at // PAGE}.json")
        pages.append(page)
        start_at += PAGE
        if start_at >= study.search_total(page):
            return pages


def main(command: str, folder: Path) -> None:
    today = date.today()
    last = date(today.year - (today.month == 1), (today.month - 2) % 12 + 1, 1)
    folder.mkdir(parents=True, exist_ok=True)
    rows: list[dict[str, str]] = []
    print("month,hits,total,filings")
    for month in _months(last):
        pages = _pages(folder, month)
        if command == "fetch":
            continue
        hits = [hit for page in pages for hit in study.search_hits(page)]
        total = study.search_total(pages[0])
        filings = study.layoff_filings(hits)
        print(f"{month:%Y-%m},{len(hits)},{total},{len(filings)}")
        if len(hits) != total:
            sys.exit(f"{month:%Y-%m}: {len(hits)} hits fetched, the search reports {total}")
        rows.extend(filings)
    if command == "seed":
        with SEED.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(
                handle, fieldnames=["accession", "file_date", "cik"], lineterminator="\n"
            )
            writer.writeheader()
            writer.writerows(sorted(rows, key=lambda r: (r["file_date"], r["accession"])))
        print(f"{len(rows)} filings written to {SEED}")


if __name__ == "__main__":
    main(sys.argv[1], Path(sys.argv[2]))
