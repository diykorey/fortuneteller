"""Step 91's seed: Germany's weekly pump prices (docs/steps/germany-pump-after-opec.md).

Reads the European Commission's Weekly Oil Bulletin history workbook, as downloaded from
https://energy.ec.europa.eu/data-and-analysis/weekly-oil-bulletin_en, and writes
data/seed/de_pump.csv: each Monday's Euro-super 95 and diesel price in Germany in euros per
1,000 litres, with taxes and without.

Usage: uv run --with openpyxl python scripts/oil_bulletin.py WORKBOOK_XLSX
"""

import csv
import sys
from datetime import date
from pathlib import Path

import openpyxl  # type: ignore[import-untyped]

SEED = Path("data/seed/de_pump.csv")
SHEETS = {"": "Prices with taxes", "_net": "Prices wo taxes"}


def germany(path: str, sheet: str) -> dict[date, tuple[float, float]]:
    """Each Monday's petrol and diesel from the sheet's DE columns, found by their header."""
    rows = list(openpyxl.load_workbook(path, read_only=True, data_only=True)[sheet].values)
    head = rows[0]
    petrol = next(i for i, h in enumerate(head) if str(h).startswith("DE_") and "euro95" in h)
    diesel = next(i for i, h in enumerate(head) if str(h).startswith("DE_") and "diesel" in h)
    return {
        r[0].date(): (float(r[petrol]), float(r[diesel])) for r in rows[3:] if hasattr(r[0], "date")
    }


def main(path: str) -> None:
    taxed, net = germany(path, SHEETS[""]), germany(path, SHEETS["_net"])
    assert taxed.keys() == net.keys()
    with SEED.open("w", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(["day", "petrol", "diesel", "petrol_net", "diesel_net"])
        for day in sorted(taxed):
            out.writerow([day.isoformat(), *(f"{v:.10g}" for v in (*taxed[day], *net[day]))])
    print(f"{len(taxed)} Mondays, {min(taxed)} to {max(taxed)}")


if __name__ == "__main__":
    main(sys.argv[1])
