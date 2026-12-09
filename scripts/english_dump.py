"""Step 96, row 2a's *English unchanged* check (docs/steps/languages.md): the page's text on
Today, History and Stats, every <details> open and every kind's charts shown, with its aria-labels
and SVG titles, built from one set of facts (a stated forecast of each shape, and REPO's ledger,
forecasts.csv, basket.csv and the scoreboard's calls) by whichever code is imported. Run it with
the code before and after (PYTHONPATH=<old checkout>/src for the before) and diff the two files.
Usage: english_dump.py REPO OUT LANG"""

import functools
import html
import http.server
import json
import re
import subprocess
import sys
import tempfile
import threading
from datetime import date
from pathlib import Path

import fortuneteller.__main__ as cli

repo, out, lang = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]
docs = repo / "docs" / "predicts"


def run(market: str, span: str) -> dict[str, object]:
    return {
        "market": market,
        "span": span,
        "right": 402,
        "called": 666,
        "verdict": "holds",
        "now": "up",
        "latest": "2026-09-01" if market == cli.HOME else None,
    }


cells = [
    {
        "kind": "above",
        "span": "week",
        "market": "UGA",
        "market_name": "Gasoline",
        "answer": "up",
        "right": 20,
        "graded": 31,
        "verdict": "holds",
        "period": False,
        "open_until": "2026-12-15",
    }
]
data = {
    "market_names": {},
    "ask": [{"name": "cpi", "latest": {"day": "2026-12-08", "kind": "above"}, "cells": cells}],
    "forecasts": [run("SPY / ES", "month"), run("COMP", "week"), run(cli.HOME, "year")],
}
told = cli.stated(data, date(2026, 12, 9))
ledger = cli._read_rows(docs / "our-guesses.csv")
calls = json.loads((repo / "docs" / "scoreboard" / "data.json").read_text()).get("calls") or []
grades = {"right": cli.CAME_TRUE, "wrong": cli.DID_NOT, "void": "void"}
live = [
    {
        "stated": c["day"],
        "last": c["day"],
        "market": c.get("market") or "",
        "grade": grades.get(c.get("grade") or "", ""),
    }
    for c in calls
    if c.get("direction")
]
groups = [
    [g for g in ledger if g["guesser"] == "news"],
    [g for g in ledger if g["guesser"] == "grounded"],
    cli._read_rows(docs / "forecasts.csv"),
    cli._read_rows(docs / "basket.csv"),
    live,
]
names = list(
    getattr(cli, "KINDS", None)
    or (
        "Quick guesses from the news",
        "Guesses checked against the past",
        "Long-run forecasts",
        "Food prices",
        "Report-day calls",
    )
)
kinds = list(zip(names, groups))
tmp = Path(tempfile.mkdtemp(dir=out))
cli._write_rows(tmp / "front.csv", cli.FRONT_FIELDS, [])
page = {
    "written": "2026-12-09",
    "stated": [{k: v for k, v in t.items() if k != "row"} for t in told],
    "tally": None,
    "kept_since": None,
    "regions": cli.REGIONS,
    "days": cli.write_days(ledger, tmp / "days"),
    "kinds": cli.kind_rows(kinds),
    "charts": cli.day_section(kinds),
}
template = re.sub(
    r'<script defer src="https://cloud\.umami\.is.*?</script>',
    "",
    cli.predicts_template(),
    flags=re.S,
)
probe = """<script>setTimeout(() => { const seen = [];
 const take = () => { document.querySelectorAll('details').forEach((d) => { d.open = true; }); document.querySelectorAll('section.kind').forEach((s) => { s.hidden = false; });
  seen.push('== ' + location.hash, document.body.innerText,
   ...[...document.querySelectorAll('[aria-label]')].map((n) => 'aria: ' + n.getAttribute('aria-label')),
   ...[...document.querySelectorAll('svg title, [title]')].map((n) => 'title: ' + (n.getAttribute('title') || n.textContent))); };
 take(); location.hash = '#all-history'; setTimeout(() => { take(); location.hash = '#all-stats';
 setTimeout(() => { take(); const p = document.createElement('pre'); p.id = 'dump';
 p.textContent = seen.join('\\n'); document.body.replaceChildren(p); }, 800); }, 800); }, 1500)</script></body>"""
(tmp / "index.html").write_text(
    template.replace(cli.PREDICTS_DATA_MARK, json.dumps(page).replace("<", "\\u003c")).replace(
        "</body>", probe
    )
)
handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(tmp))
server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
threading.Thread(target=server.serve_forever, daemon=True).start()
dom = subprocess.run(
    [
        "google-chrome",
        "--headless=new",
        "--disable-gpu",
        "--no-sandbox",
        "--virtual-time-budget=15000",
        "--window-size=1280,1000",
        "--dump-dom",
        f"http://127.0.0.1:{server.server_address[1]}/index.html?lang={lang}",
    ],
    capture_output=True,
    text=True,
    timeout=180,
    check=True,
).stdout
server.shutdown()
text = html.unescape(re.search(r'<pre id="dump">(.*?)</pre>', dom, re.S).group(1))
(out / f"page-{lang}.txt").write_text(text)
print(len(text.splitlines()), "lines")
