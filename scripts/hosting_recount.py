"""Step 95's recount (docs/steps/hosting.md): a line per host vote or opening and span, read from
the seed and the saved Yahoo replies with no code from the package, to diff against
``fortuneteller follows --event hosting --each``.

Usage: python -I scripts/hosting_recount.py SEED_CSV YAHOO_DIR TODAY
"""

import csv
import json
import sys
from datetime import date, datetime, timedelta
from pathlib import Path
from statistics import quantiles
from zoneinfo import ZoneInfo

INDEX = {
    "Australia": "^AXJO", "Austria": "^ATX", "Brazil": "^BVSP", "Canada": "^GSPTSE",
    "China": "000001.SS", "France": "^FCHI", "Germany": "^GDAXI", "Great Britain": "^FTSE",
    "Greece": "GD.AT", "Italy": "FTSEMIB.MI", "Japan": "^N225", "Mexico": "^MXX",
    "Norway": "OSEBX.OL", "Portugal": "PSI20.LS", "South Korea": "^KS11", "Spain": "^IBEX",
    "United States": "^GSPC", "West Germany": "^GDAXI",
}  # fmt: skip
CELLS = [
    ("chosen", "month", 21),
    ("chosen", "quarter", 63),
    ("chosen", "year", 252),
    ("held", "quarter before", 63),
    ("held", "year after", 252),
]
BASE = 1260
GAP = 10

Closes = list[tuple[date, float]]


def closes(path: Path, today: date) -> Closes:
    """Weekday closes before ``today`` in the exchange's zone; a repeated bar with its day's
    close dropped, two closes on one day refused."""
    result = json.loads(path.read_text())["chart"]["result"][0]
    zone = ZoneInfo(result["meta"]["exchangeTimezoneName"])
    out: dict[date, float] = {}
    for ts, close in zip(result["timestamp"], result["indicators"]["quote"][0]["close"]):
        if close is None:
            continue
        day = datetime.fromtimestamp(ts, zone).date()
        if day >= today or day.weekday() > 4:
            continue
        if day in out and out[day] != close:
            raise SystemExit(f"{path.name}: two closes on {day}")
        out[day] = close
    return sorted(out.items())


def whole(s: Closes, first: int, last: int) -> bool:
    """No gap of over ``GAP`` days between closes ``first`` and ``last``."""
    return all((s[i + 1][0] - s[i][0]).days <= GAP for i in range(first, last))


def key_of(kind: str, span: str, day: date, s: Closes, c: int) -> date:
    if kind == "chosen":
        return day + timedelta(days=1)
    if span == "year after":
        return day
    last = sum(1 for d, _ in s if d < day) - 1
    return s[max(last - c + 1, 0)][0]


def cut_of(s: Closes, k: int, c: int) -> float | None:
    """The lower third of the absolute moves of the whole spans of ``c`` closes lying in the
    ``BASE`` closes from ``k - BASE`` to ``k - 1``."""
    moves = [
        s[j + c - 1][1] / s[j - 1][1] - 1
        for j in range(k - BASE + 1, k - c + 1)
        if whole(s, j - 1, j + c - 1)
    ]
    if len(moves) < 2:
        return None
    return quantiles([abs(m) for m in moves], n=3, method="inclusive")[0]


def cell(rows: list[dict[str, str]], series: dict[str, Closes], kind: str, span: str, c: int):
    """Each row's line over this span, walked per index in key order."""
    out: dict[int, str] = {}
    walks: dict[str, list[tuple[date, int]]] = {}
    for n, row in enumerate(rows):
        if row["kind"] != kind:
            continue
        ticker = INDEX.get(row["country"])
        if ticker is None:
            out[n] = "no index"
            continue
        key = key_of(kind, span, date.fromisoformat(row["day"]), series[ticker], c)
        walks.setdefault(ticker, []).append((key, n))
    for ticker, keyed in walks.items():
        s = series[ticker]
        last_end = None
        for key, n in sorted(keyed, key=lambda pair: (pair[0], row_key(rows[pair[1]]))):
            k = next((i for i, (d, _) in enumerate(s) if d >= key), len(s))
            if k in (0, len(s)) or (key - s[k - 1][0]).days > GAP or (s[k][0] - key).days > GAP:
                out[n] = "open" if key > s[-1][0] else "short" if key <= s[0][0] else "hole"
                continue
            if k + c > len(s):
                out[n] = "open"
                continue
            prices = f"{s[k - 1][0]} {s[k - 1][1]:.4f} {s[k + c - 1][0]} {s[k + c - 1][1]:.4f}"
            move = s[k + c - 1][1] / s[k - 1][1] - 1
            prices += f" {move:+.6f}"
            if not whole(s, k - 1, k + c - 1):
                out[n] = "hole"
                continue
            if last_end is not None and k - 1 < last_end:
                out[n] = f"{prices} left out"
                continue
            last_end = k + c - 1
            if k < BASE:
                out[n] = f"{prices} short"
            elif (cut := cut_of(s, k, c)) is None:
                out[n] = f"{prices} hole"
            else:
                said = "about the same" if abs(move) <= cut else "up" if move > 0 else "down"
                out[n] = f"{prices} kept cut {cut:.6f} {said}"
    return out


def row_key(row: dict[str, str]) -> tuple[str, str, str, str]:
    return (row["day"], row["games"], row["country"], row["kind"])


def main() -> None:
    seed, folder, today = Path(sys.argv[1]), Path(sys.argv[2]), date.fromisoformat(sys.argv[3])
    with seed.open(newline="", encoding="utf-8") as handle:
        rows = sorted(csv.DictReader(handle), key=row_key)
    series = {t: closes(folder / f"{t}.json", today) for t in set(INDEX.values())}
    for kind, span, c in CELLS:
        lines = cell(rows, series, kind, span, c)
        for n in sorted(lines, key=lambda n: (row_key(rows[n]), INDEX.get(rows[n]["country"], ""))):
            row = rows[n]
            ticker = INDEX.get(row["country"], "-")
            print(
                f"{row['day']} {row['games']:<20} {row['country']:<14} {kind:<6} {ticker:<11}"
                f" {span:<14} {lines[n]}"
            )


main()
