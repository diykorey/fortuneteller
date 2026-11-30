"""Step 23's post numbers: each LinkedIn post-analytics export in a folder, one row per export
(docs/steps/be-seen.md).

The owner saves LinkedIn's *Single post analytics* export (an .xlsx) into the folder, which stays
out of git: it holds the owner's name and the post's viewers by job, place and company. Each row
keeps the post's own counts and the day the export was saved (its file's date, UTC), so a post read
on several Mondays has a row for each. The file is read with the standard library: an .xlsx is a
zip of XML.

Usage: uv run python -I scripts/linkedin_stats.py DIR OUT
"""

import csv
import re
import sys
import zipfile
from datetime import UTC, datetime
from pathlib import Path
from xml.etree import ElementTree

NS = {"s": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
COUNTS = {
    "Impressions": "impressions",
    "Members reached": "members_reached",
    "Profile viewers from this post": "profile_viewers",
    "Followers gained from this post": "followers_gained",
    "Reactions": "reactions",
    "Comments": "comments",
    "Reposts": "reposts",
    "Saves": "saves",
    "Sends on LinkedIn": "sends",
    "Link engagements": "link_engagements",
}
FIELDS = ["read", "post_date", "post_url", *COUNTS.values()]


def rows(path: Path) -> list[list[str]]:
    """The first sheet's rows, each cell's text, empty cells as ''."""
    with zipfile.ZipFile(path) as book:
        shared = (
            [
                "".join(t.text or "" for t in item.iter(f"{{{NS['s']}}}t"))
                for item in ElementTree.fromstring(book.read("xl/sharedStrings.xml")).findall(
                    "s:si", NS
                )
            ]
            if "xl/sharedStrings.xml" in book.namelist()
            else []
        )
        sheet = ElementTree.fromstring(book.read("xl/worksheets/sheet1.xml"))
    out = []
    for row in sheet.iter(f"{{{NS['s']}}}row"):
        cells: dict[int, str] = {}
        for cell in row.findall("s:c", NS):
            column = re.sub(r"\d", "", cell.get("r", "A"))
            index = sum((ord(c) - 64) * 26**i for i, c in enumerate(reversed(column))) - 1
            if cell.get("t") == "inlineStr":
                text = "".join(t.text or "" for t in cell.iter(f"{{{NS['s']}}}t"))
            else:
                value = cell.find("s:v", NS)
                text = value.text or "" if value is not None else ""
                if cell.get("t") == "s" and text:
                    text = shared[int(text)]
            cells[index] = text
        out.append([cells.get(i, "") for i in range(max(cells, default=-1) + 1)])
    return out


def post(path: Path) -> dict[str, str]:
    """One export's row: the day it was saved, the post's date and address, and its counts."""
    found = {r[0]: r[1] for r in rows(path) if len(r) > 1}
    month, day, year = found["Post Date"].split("/")
    saved = datetime.fromtimestamp(path.stat().st_mtime, UTC).date()
    return {
        "read": saved.isoformat(),
        "post_date": f"{year}-{int(month):02d}-{int(day):02d}",
        "post_url": found["Post URL"],
        **{field: found.get(label, "") for label, field in COUNTS.items()},
    }


def write(folder: Path, out: Path) -> int:
    found = sorted(
        (post(p) for p in folder.glob("*.xlsx")), key=lambda r: (r["post_date"], r["read"])
    )
    with out.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, FIELDS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(found)
    return len(found)


if __name__ == "__main__":
    print(f"wrote {write(Path(sys.argv[1]), Path(sys.argv[2]))} exports to {sys.argv[2]}")
