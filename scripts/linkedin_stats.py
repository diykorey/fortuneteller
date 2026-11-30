"""Step 23's post numbers: each LinkedIn post-analytics export in a folder, as two files
(docs/steps/be-seen.md).

The owner saves LinkedIn's *Single post analytics* export (an .xlsx) into the folder. An export
not yet dated is renamed with the day it was saved (its file's date, UTC) in front, so the day
survives a checkout. POSTS gets one row per export, the post's own counts; VIEWERS one row per
line of the post's viewers by job, place, seniority, company, industry and company size, as
LinkedIn gives them. A post read on several Mondays has rows for each. The file is read with the
standard library: an .xlsx is a zip of XML.

Usage: uv run python -I scripts/linkedin_stats.py DIR POSTS VIEWERS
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
VIEWER_FIELDS = ["read", "post_date", "category", "value", "percent"]
DATED = re.compile(r"^\d{4}-\d{2}-\d{2}_")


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


def dated(path: Path) -> Path:
    """The export with the day it was saved in front of its name, renamed so if not yet."""
    if DATED.match(path.name):
        return path
    saved = datetime.fromtimestamp(path.stat().st_mtime, UTC).date()
    return path.rename(path.with_name(f"{saved.isoformat()}_{path.name}"))


def post(path: Path) -> tuple[dict[str, str], list[dict[str, str]]]:
    """One dated export's row of counts, and its rows of viewers."""
    table = rows(path)
    found = {r[0]: r[1] for r in table if len(r) > 1}
    month, day, year = found["Post Date"].split("/")
    head = {"read": path.name[:10], "post_date": f"{year}-{int(month):02d}-{int(day):02d}"}
    counts = {
        **head,
        "post_url": found["Post URL"],
        **{field: found.get(label, "") for label, field in COUNTS.items()},
    }
    start = next((n for n, r in enumerate(table) if r[:2] == ["Category", "Value"]), len(table))
    viewers = [
        {**head, "category": r[0], "value": r[1], "percent": r[2] if len(r) > 2 else ""}
        for r in table[start + 1 :]
        if len(r) > 1 and r[0]
    ]
    return counts, viewers


def write(folder: Path, posts: Path, viewers: Path) -> int:
    found = sorted(
        (post(dated(p)) for p in folder.glob("*.xlsx")),
        key=lambda r: (r[0]["post_date"], r[0]["read"]),
    )
    with posts.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, FIELDS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(counts for counts, _ in found)
    with viewers.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, VIEWER_FIELDS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(row for _, rows_ in found for row in rows_)
    return len(found)


if __name__ == "__main__":
    count = write(Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]))
    print(f"wrote {count} exports to {sys.argv[2]} and {sys.argv[3]}")
