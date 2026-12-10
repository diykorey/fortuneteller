"""Step 96, row 3a (docs/steps/languages.md): compares two of studies_dump.py's outputs, section by
section, and prints each section the same or where it first differs. With --count, prints how
many study strings the English catalog holds. Usage: studies_compare.py BEFORE AFTER | --count"""

import json
import sys
from pathlib import Path

import fortuneteller.__main__ as cli


def main() -> None:
    if sys.argv[1] == "--count":
        english = cli.catalogs()["en"]
        print(f"{sum(key.startswith('study.') for key in english)} study strings")
        return
    before = json.loads(Path(sys.argv[1]).read_text())
    after = json.loads(Path(sys.argv[2]).read_text())
    print(f"sections: {len(before)} before, {len(after)} after")
    for section in sorted(before.keys() | after.keys()):
        for part in ("written", "seen"):
            a = (before.get(section) or {}).get(part, "")
            b = (after.get(section) or {}).get(part, "")
            if a == b:
                print(f"{section} {part}: the same ({len(a)} characters)")
                continue
            at = next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))
            print(
                f"{section} {part}: differs at {at}: {a[at - 30 : at + 40]!r} / {b[at - 30 : at + 40]!r}"
            )


main()
