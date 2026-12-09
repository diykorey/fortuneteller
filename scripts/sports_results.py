"""Step 94's seed: national-team sports results from saved source pages
(docs/steps/sports-results.md).

`fetch DIR` saves under DIR one folder a source: Wikipedia's wikitext in fin (Canadian finals), sb
(Super Bowls), wbc, ih (ice hockey) and bk (basketball), FIBA's EuroBasket 1971-81 game pages in
fiba, and martj42/international_results' results.csv and shootouts.csv (CC0) in soccer.
`seed DIR` writes data/seed/sports.csv, one row a side of a game kept (day, set, team, against,
kind), and prints each set's games, rows and games left out, and each tournament's games read
against its stated or format-derived count; it writes nothing and exits non-zero if one fails.

Usage: uv run python -I scripts/sports_results.py fetch DIR
       uv run python -I scripts/sports_results.py seed DIR
"""

import argparse
import csv
import json
import re
import sys
import urllib.parse
import urllib.request
from collections import Counter
from datetime import date, datetime
from pathlib import Path
from time import sleep
from typing import Any, NamedTuple

SEED = Path(__file__).resolve().parents[1] / "data" / "seed" / "sports.csv"
WIKI_API = "https://en.wikipedia.org/w/api.php"
WIKI_HEADERS = {"User-Agent": "research-client admin@example.com"}
BROWSER_HEADERS = {
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/124.0 Safari/537.36"
}
FIBA_GAMES = "https://www.fiba.basketball/en/history/208-fiba-eurobasket/{}/games"
RESULTS = "https://raw.githubusercontent.com/martj42/international_results/master/{}.csv"

SOCCER_FROM = "1974-01-01"
CANADA_FROM = date(1979, 6, 29)
FIRST_YEAR_OF_SUPER_BOWL = 1966
MONTHS_LIST = (
    "January February March April May June July August September October November December".split()
)
DASH = "[–−\\-—]"

SOCCER_TOURNAMENTS = ("FIFA World Cup", "UEFA Euro")
# Games a tournament played, by its format: the World Cup's 1974-78 38, 1982-94 52, 1998-2022 64,
# 2026 104; the Euro's 1976 4, 1980 14, 1984-92 15, 1996-2012 31, 2016-24 51. The Euro of 2020
# was played in 2021.
# fmt: off
SOCCER_GAMES = {
    ("FIFA World Cup", 1974): 38, ("FIFA World Cup", 1978): 38, ("FIFA World Cup", 1982): 52,
    ("FIFA World Cup", 1986): 52, ("FIFA World Cup", 1990): 52, ("FIFA World Cup", 1994): 52,
    ("FIFA World Cup", 1998): 64, ("FIFA World Cup", 2002): 64, ("FIFA World Cup", 2006): 64,
    ("FIFA World Cup", 2010): 64, ("FIFA World Cup", 2014): 64, ("FIFA World Cup", 2018): 64,
    ("FIFA World Cup", 2022): 64, ("FIFA World Cup", 2026): 104, ("UEFA Euro", 1976): 4,
    ("UEFA Euro", 1980): 14, ("UEFA Euro", 1984): 15, ("UEFA Euro", 1988): 15,
    ("UEFA Euro", 1992): 15, ("UEFA Euro", 1996): 31, ("UEFA Euro", 2000): 31,
    ("UEFA Euro", 2004): 31, ("UEFA Euro", 2008): 31, ("UEFA Euro", 2012): 31,
    ("UEFA Euro", 2016): 51, ("UEFA Euro", 2020): 51, ("UEFA Euro", 2024): 51,
}
# fmt: on
SOCCER_EDITION_YEAR = {("UEFA Euro", 2021): 2020}

# FIBA's EuroBasket 1971-81 game pages: its id, and the games the page lists.
FIBA_EUROBASKET = {
    1971: (1853, 42),
    1973: (1854, 42),
    1975: (1855, 42),
    1977: (1856, 42),
    1979: (1857, 44),
    1981: (1858, 50),
}

# FIBA's own record overrides Wikipedia where the two disagree on a game's date or score:
# (tournament, day, team, score, team, score). Wikipedia's box and its summary table disagree on
# these games; the FIBA game pages (and its box score) give these.
BASKETBALL_FIBA_FIXES = [
    ("EB1997", date(1997, 7, 5), "ESP", 86, "TUR", 81),
    ("EB2007", date(2007, 9, 15), "FRA", 69, "CRO", 86),
    ("EB2013", date(2013, 9, 8), "BIH", 62, "MKD", 54),
    ("EB2013", date(2013, 9, 8), "SRB", 80, "LAT", 71),
    ("EB2013", date(2013, 9, 8), "LTU", 77, "MNE", 70),
]

# Wikipedia gives game 2 of the 1982 Stanley Cup Final the date of game 1, May 8; the NHL's
# record has it on May 11. (year, game's place on the page): (Wikipedia's day, the day kept).
STANLEY_CUP_FIXES = {(1982, 2): (date(1982, 5, 8), date(1982, 5, 11))}

# fmt: off
CANADIAN_TEAMS = {
    "Toronto Raptors", "Quebec Nordiques", "Vancouver Grizzlies", "Montreal Canadiens",
    "Vancouver Canucks", "Winnipeg Jets", "Toronto Maple Leafs", "Montreal Expos",
    "Edmonton Oilers", "Toronto Blue Jays", "Calgary Flames", "Ottawa Senators",
}
# fmt: on
CANADIAN_CITIES = {
    "Toronto",
    "Montreal",
    "Vancouver",
    "Edmonton",
    "Calgary",
    "Ottawa",
    "Winnipeg",
    "Quebec",
}

# A team's name by the code its source gives (IOC, FIBA, IIHF and WBC codes alike).
# fmt: off
COUNTRIES = {
    "ALG": "Algeria", "ANG": "Angola", "ARG": "Argentina", "AUS": "Australia", "AUT": "Austria",
    "BEL": "Belgium", "BIH": "Bosnia and Herzegovina", "BLR": "Belarus", "BRA": "Brazil",
    "BUL": "Bulgaria", "CAN": "Canada", "CAR": "Central African Republic", "CHN": "China",
    "CIV": "Ivory Coast", "COL": "Colombia", "CPV": "Cape Verde", "CRO": "Croatia",
    "CUB": "Cuba", "CYP": "Cyprus", "CZE": "Czech Republic", "DEN": "Denmark",
    "DOM": "Dominican Republic", "EGY": "Egypt", "ENG": "England", "ESP": "Spain",
    "EST": "Estonia", "EUN": "Unified Team", "FIN": "Finland", "FRA": "France",
    "FRG": "West Germany", "FRY": "FR Yugoslavia", "GBR": "Great Britain",
    "GDR": "East Germany", "GEO": "Georgia", "GER": "Germany", "GRE": "Greece",
    "HUN": "Hungary", "IND": "India", "IRI": "Iran", "ISL": "Iceland", "ISR": "Israel",
    "ITA": "Italy", "JOR": "Jordan", "JPN": "Japan", "KAZ": "Kazakhstan", "KOR": "South Korea",
    "LAT": "Latvia", "LBN": "Lebanon", "LTU": "Lithuania", "MAS": "Malaysia", "MEX": "Mexico",
    "MKD": "North Macedonia", "MNE": "Montenegro", "NCA": "Nicaragua", "NED": "Netherlands",
    "NGR": "Nigeria", "NOR": "Norway", "NZL": "New Zealand",
    "OAR": "Olympic Athletes from Russia", "PAN": "Panama", "PHI": "Philippines",
    "POL": "Poland", "POR": "Portugal", "PUR": "Puerto Rico", "QAT": "Qatar", "ROU": "Romania",
    "RSA": "South Africa", "RUS": "Russia", "SCG": "Serbia and Montenegro", "SEN": "Senegal",
    "SLO": "Slovenia", "SRB": "Serbia", "SSD": "South Sudan", "SUI": "Switzerland",
    "SVK": "Slovakia", "SVN": "Slovenia", "SWE": "Sweden", "TCH": "Czechoslovakia",
    "TPE": "Taiwan", "TUN": "Tunisia", "TUR": "Turkey", "UAR": "United Arab Republic",
    "UKR": "Ukraine", "URS": "Soviet Union", "URU": "Uruguay", "USA": "United States",
    "VEN": "Venezuela", "YUG": "Yugoslavia",
}
# fmt: on

# Hockey pages' team names and the codes they stand for, where a page gives a name.
# fmt: off
HOCKEY_NAMES = {
    "USSR": "URS", "Soviet Union": "URS", "United States": "USA", "USA": "USA",
    "Czechoslovakia": "TCH", "Finland": "FIN", "West Germany": "FRG", "East Germany": "GDR",
    "Poland": "POL", "Sweden": "SWE", "Switzerland": "SUI", "Canada": "CAN", "Japan": "JPN",
    "Yugoslavia": "YUG", "Norway": "NOR", "Romania": "ROU", "Bulgaria": "BUL", "Austria": "AUT",
    "France": "FRA", "Netherlands": "NED", "Italy": "ITA", "Russia": "RUS", "Germany": "GER",
    "China": "CHN", "Hungary": "HUN", "Great Britain": "GBR",
}
# fmt: on

# Basketball pages' team names and the codes they stand for; ALIAS maps the other codes pages use.
# fmt: off
BASKETBALL_NAMES = {
    "FR Yugoslavia": "FRY", "Yugoslavia": "YUG", "SFR Yugoslavia": "YUG", "Soviet Union": "URS",
    "USSR": "URS", "Russia": "RUS", "Serbia": "SRB", "Serbia and Montenegro": "SCG",
    "West Germany": "FRG", "Germany": "GER", "Czechoslovakia": "TCH", "Czech Republic": "CZE",
    "Macedonia": "MKD", "North Macedonia": "MKD", "Great Britain": "GBR",
    "United Kingdom": "GBR", "England": "ENG", "Scotland": "SCO", "Ireland": "IRL",
    "Cote d'Ivoire": 'CIV', "Spain": "ESP", "Turkey": "TUR", "France": "FRA", "Italy": "ITA",
    "Israel": "ISR", "Argentina": "ARG", "Greece": "GRE", "Poland": "POL", "Brazil": "BRA",
    "Bulgaria": "BUL", "Lithuania": "LTU", "China": "CHN", "Romania": "ROU", "Australia": "AUS",
    "United States": "USA", "Slovenia": "SLO", "Netherlands": "NED", "New Zealand": "NZL",
    "Croatia": "CRO", "Canada": "CAN", "Puerto Rico": "PUR", "Angola": "ANG", "Japan": "JPN",
    "Finland": "FIN", "Belgium": "BEL", "Tunisia": "TUN", "Nigeria": "NGR",
    "Philippines": "PHI", "South Korea": "KOR", "Venezuela": "VEN", "Latvia": "LAT",
    "Lebanon": "LBN", "Austria": "AUT", "Sweden": "SWE", "Cuba": "CUB",
    "Bosnia and Herzegovina": "BIH", "Algeria": "ALG", "Uruguay": "URU", "Hungary": "HUN",
    "Albania": "ALB", "Montenegro": "MNE", "Slovakia": "SVK", "Ukraine": "UKR",
    "Colombia": "COL", "Mexico": "MEX", "Malaysia": "MAS", "Cyprus": "CYP", "Denmark": "DEN",
    "Estonia": "EST", "Georgia": "GEO", "Portugal": "POR", "Qatar": "QAT",
    "South Africa": "RSA", "Egypt": "EGY", "Senegal": "SEN", "Panama": "PAN", "Norway": "NOR",
    "Dominican Republic": "DOM", "Taiwan": "TPE", "Madagascar": "MAD", "Kosovo": "KOS",
    "Iran": "IRI", "Hong Kong": "HKG", "Singapore": "SIN", "India": "IND", "Thailand": "THA",
    "Mali": "MLI", "Morocco": "MAR", "Mozambique": "MOZ", "Central African Republic": "CAR",
    "Unified Team": "EUN", "Iceland": "ISL", "Cameroon": "CMR", "Jordan": "JOR", "Macau": "MAC",
    "Mongolia": "MGL",
}
# fmt: on
# fmt: off
BASKETBALL_ALIAS = {
    "AGO": "ANG", "CSK": "TCH", "GRC": "GRE", "HRV": "CRO", "IRN": "IRI", "JAP": "JPN",
    "LIB": "LBN", "LIT": "LTU", "LVA": "LAT", "MYS": "MAS", "NGA": "NGR", "PRT": "POR",
    "PRI": "PUR", "SER": "SRB", "SPA": "ESP", "SVN": "SLO", "CAF": "CAR",
}
# fmt: on

# Games a basketball tournament played where its page states none, from its format.
BASKETBALL_DERIVED = {
    "OG1972": (72, "2 groups of 8 round-robin 2*28=56, four 4-team brackets of 4 games = 16"),
    "OG1976": (42, "2 groups of 6 round-robin 2*15=30, three 4-team brackets of 4 games = 12"),
    "OG1980": (
        44,
        "3 groups of 4 = 18; final-round and classification groups of 6 teams, 15 pairs minus 3 "
        "carried-over pairs = 12 each, 24; gold and bronze games 2",
    ),
    "OG1984": (46, "2 groups of 6 = 30; QF 4, SF 2, gold+bronze 2; 5-8 bracket 4; 9-12 bracket 4"),
    "EB1991": (20, "2 groups of 4 = 12; semis 2, third place 1, final 1; 5-8 bracket 4"),
    "EB1993": (
        54,
        "4 groups of 4 = 24; second round 2 groups of 6, 15 pairs minus 6 carried-over = 9 each "
        "= 18; QF 4, SF 2, third 1, final 1; 5-8 bracket 4",
    ),
    "EB1995": (54, "2 groups of 7 = 42; QF 4, SF 2, third 1, final 1; 5-8 bracket 4"),
    "EB1997": (
        62,
        "4 groups of 4 = 24; second stage 2 groups of 6, 9 new games each = 18; QF 4, SF 2, "
        "third 1, final 1; 5-8, 9-12 and 13-16 brackets 4 each = 12",
    ),
}
BASKETBALL_SKIP_SUBPAGE = re.compile(
    r"squads|qualif|seeding|bids|broadcast|All-Tournament|finalists", re.I
)

HOCKEY_BOX = r"(?:[Ii]ce\s?[Hh]ockey\s?[Bb]ox|[Hh]ockeybox)\w*"
BASKETBALL_TEAM = re.compile(
    r"\{\{\s*(?:bk|bkw|bk-rt|bkw-rt|bkteam)\s*\|\s*([^|}]+?)\s*(?:\|[^}]*)?\}\}", re.I
)
BASKETBALL_ANY_TEAM = re.compile(
    r"\{\{\s*(?:bk|bkw|bk-rt|bkw-rt|bkteam|flagicon|flagIOCteam|flag|flagathlete|fb|flagcountry)"
    r"\s*\|\s*([^|}]+?)\s*(?:\|[^}]*)?\}\}",
    re.I,
)
SUPER_BOWL = re.compile(
    r"\{\{Sort\|(\d\d)\|\[\[Super Bowl [IVXLC0-9]+\|[IVXLC0-9]+\]\].*?\n"
    r"\|\{\{Dts\|(\d{4})\|(\w{3})\|(\d+)\|",
    re.S,
)


class Report(NamedTuple):
    """One set's seed rows, the games it read, those it left out and why, its tournaments' lines."""

    name: str
    games: int
    rows: list[tuple[str, str, str, str, str]]
    left_out: list[str]
    coverage: list[tuple[str, bool]]


# ---------------------------------------------------------------------------------------------
# fetch


def wiki_name(title: str) -> str:
    return "".join(c if c.isalnum() else "_" for c in title) + ".txt"


def wiki_reply(params: dict[str, str]) -> dict[str, Any]:
    url = WIKI_API + "?" + urllib.parse.urlencode(params)
    for attempt in range(6):
        try:
            request = urllib.request.Request(url, headers=WIKI_HEADERS)
            with urllib.request.urlopen(request, timeout=60) as reply:
                answer: dict[str, Any] = json.loads(reply.read().decode())
            return answer
        except (OSError, ValueError):
            sleep(10 * (attempt + 1))
    raise RuntimeError(f"Wikipedia did not answer {url}")


def wiki_fetch(titles: list[str], folder: Path) -> list[str]:
    """Saves each title's wikitext in ``folder`` (a page that is not there leaves a .missing file),
    ten titles a request and one request at a time; the titles with no page."""
    folder.mkdir(parents=True, exist_ok=True)
    todo = [
        t
        for t in titles
        if not (folder / wiki_name(t)).exists()
        and not (folder / (wiki_name(t) + ".missing")).exists()
    ]
    for start in range(0, len(todo), 10):
        batch = todo[start : start + 10]
        answer = wiki_reply(
            {
                "action": "query",
                "prop": "revisions",
                "rvprop": "content",
                "rvslots": "main",
                "format": "json",
                "formatversion": "2",
                "redirects": "1",
                "titles": "|".join(batch),
            }
        )
        asked = {t: t for t in batch}
        for key in ("normalized", "redirects"):
            for move in answer["query"].get(key, []):
                asked[move["to"]] = asked.pop(move["from"], move["from"])
        for page in answer["query"]["pages"]:
            title = asked.get(page["title"], page["title"])
            if "revisions" in page:
                content = page["revisions"][0]["slots"]["main"]["content"]
                (folder / wiki_name(title)).write_text(content, encoding="utf-8")
            else:
                (folder / (wiki_name(title) + ".missing")).write_text("")
        sleep(3)
    return [t for t in titles if not (folder / wiki_name(t)).exists()]


def finals_titles() -> list[str]:
    return [
        f"{year} {final}"
        for year in range(1979, 2027)
        for final in ("NBA Finals", "Stanley Cup Final", "World Series")
    ]


def baseball_titles() -> list[str]:
    pools = {
        2006: ["Pool 1", "Pool 2", "Pool A", "Pool B", "Pool C", "Pool D", "championship"],
        2009: ["Pool 1", "Pool 2", "Pool A", "Pool B", "Pool C", "Pool D", "championship"],
        2013: ["Pool 1", "Pool 2", "Pool A", "Pool B", "Pool C", "Pool D", "championship"],
        2017: [f"Pool {p}" for p in "ABCDEF"] + ["championship"],
        2023: [f"Pool {p}" for p in "ABCD"] + ["knockout stage", "championship"],
        2026: [f"Pool {p}" for p in "ABCD"] + ["knockout stage", "championship"],
    }
    titles = []
    for year, subpages in pools.items():
        titles.append(f"{year} World Baseball Classic")
        titles += [f"{year} World Baseball Classic {s}" for s in subpages]
    return titles


def hockey_titles() -> list[str]:
    titles = []
    for year in range(1970, 2027):
        if year in (1980, 1984, 1988, 2020):
            continue
        if year <= 1989:
            titles.append(f"{year} World Ice Hockey Championships")
        elif year <= 1997:
            titles.append(f"{year} Men's World Ice Hockey Championships")
        else:
            titles.append(f"{year} IIHF World Championship")
        if year >= 2016:
            final = "final" if year >= 2024 else "Final"
            titles += [
                f"{year} IIHF World Championship {s}"
                for s in ("Group A", "Group B", "playoff round", final)
            ]
    for year in (1972, 1976, 1980, 1984, 1988, 1992, 1994):
        titles.append(f"Ice hockey at the {year} Winter Olympics")
    for year in (1998, 2002, 2006, 2010, 2014, 2018, 2022, 2026):
        titles.append(f"Ice hockey at the {year} Winter Olympics – Men's tournament")
    return titles


def basketball_titles() -> list[str]:
    titles = ["Basketball at the 1972 Summer Olympics"]
    titles += [
        f"Basketball at the {year} Summer Olympics – Men's tournament"
        for year in range(1976, 2025, 4)
    ]
    titles += [
        f"{year} FIBA World Championship" for year in (1970, 1974, 1978, 1982, 1986, 1990, 1994)
    ]
    titles += [f"{year} FIBA World Championship" for year in (1998, 2002, 2006, 2010, 2014)]
    titles += [f"{year} FIBA Basketball World Cup" for year in (2019, 2023)]
    titles += [
        f"{pfx} Final" for pfx in ("2002 FIBA World Championship", "2010 FIBA World Championship")
    ]
    titles.append("2006 FIBA World Championship final")
    cup = "FIBA Basketball World Cup"
    titles += [f"2010 FIBA World Championship Group {g}" for g in "ABCD"]
    titles.append("2010 FIBA World Championship knockout stage")
    titles += [f"2014 {cup} {s}" for s in ("Final", "final round")]
    titles += [f"2014 {cup} Group {g}" for g in "ABCD"]
    titles += [f"2019 {cup} {s}" for s in ("Final", "final round")]
    titles += [f"2019 {cup} Group {g}" for g in "ABCDEFGHIJKLMNOP"]
    titles += [f"2023 {cup} {s}" for s in ("final", "final round")]
    titles += [f"2023 {cup} Group {g}" for g in "ABCDEFGHIJKLMNOP"]
    titles += [f"EuroBasket {year}" for year in range(1971, 2016, 2)]
    titles += [f"EuroBasket {year}" for year in (2017, 2022, 2025)]
    for year, final, groups in (
        (2011, "Final", "ABCDEF"),
        (2013, None, "ABCDEF"),
        (2015, "Final", "ABCD"),
        (2017, "Final", "ABCD"),
        (2022, "Final", "ABCD"),
        (2025, "final", "ABCD"),
    ):
        titles += [f"EuroBasket {year} Group {g}" for g in groups]
        titles.append(f"EuroBasket {year} knockout stage")
        if final:
            titles.append(f"EuroBasket {year} {final}")
    titles += ["FIBA EuroBasket 2013 Final"] + [f"FIBA EuroBasket 2013 Group {g}" for g in "ABCD"]
    pairs = {
        "Final": ["BRA ARG", "DOM SVN", "ESP FRA", "ESP SEN", "FRA CRO", "LTU TUR", "NZL LTU"]
        + ["SRB BRA", "SRB GRE", "TUR AUS", "USA MEX", "USA SLO"],
        "Group C": ["DOM USA", "TUR USA", "UKR USA", "USA FIN", "USA NZL"],
    }
    titles += [
        f"Template:2014 {cup} {stage} {p.replace(' ', ' vs ')}"
        for stage, ps in pairs.items()
        for p in ps
    ]
    titles += [f"Template:2014 {cup} Semifinal {city}" for city in ("Barcelona", "Madrid")]
    titles += [
        f"Template:{year} {cup} {medal} Medal"
        for year in (2014, 2019, 2023)
        for medal in ("Bronze", "Gold")
    ]
    titles += [f"Template:EuroBasket 2022 Group {g} matches" for g in "ABCD"]
    titles.append("Template:EuroBasket 2022 knockout stage matches")
    return titles


def fetch_file(url: str, path: Path, headers: dict[str, str]) -> None:
    if path.exists():
        return
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=120) as reply:
        path.write_bytes(reply.read())
    sleep(1)


def fetch(folder: Path) -> None:
    sources = {
        "fin": finals_titles(),
        "sb": ["List of Super Bowl champions"],
        "wbc": baseball_titles(),
        "ih": hockey_titles(),
        "bk": basketball_titles(),
    }
    missing = []
    for name, titles in sources.items():
        missing += [f"{name}: {t}" for t in wiki_fetch(titles, folder / name)]
        print(f"{name}: {len(titles)} pages")
    (folder / "fiba").mkdir(exist_ok=True)
    for page, _ in FIBA_EUROBASKET.values():
        fetch_file(FIBA_GAMES.format(page), folder / "fiba" / f"{page}.html", BROWSER_HEADERS)
    (folder / "soccer").mkdir(exist_ok=True)
    for name in ("results", "shootouts"):
        fetch_file(RESULTS.format(name), folder / "soccer" / f"{name}.csv", WIKI_HEADERS)
    if missing:
        sys.exit("no page for: " + "; ".join(missing))


# ---------------------------------------------------------------------------------------------
# wikitext helpers


def link(value: str) -> str:
    m = re.search(r"\[\[([^\]|]*\|)?([^\]]+)\]\]", value)
    return (m.group(2) if m else value).strip(" '")


def params(block: str) -> dict[str, str]:
    """A template's named parameters, split at its own pipes only."""
    parts = split_top(block[2:-2])
    out = {}
    for part in parts[1:]:
        if "=" in part:
            key, value = part.split("=", 1)
            out[key.strip()] = value.strip()
    return out


def split_top(text: str) -> list[str]:
    parts, depth, current, i = [], 0, "", 0
    while i < len(text):
        two = text[i : i + 2]
        if two in ("{{", "[["):
            depth += 1
            current += two
            i += 2
        elif two in ("}}", "]]"):
            depth -= 1
            current += two
            i += 2
        elif text[i] == "|" and depth == 0:
            parts.append(current)
            current = ""
            i += 1
        else:
            current += text[i]
            i += 1
    parts.append(current)
    return parts


def field(block: str, key: str) -> str | None:
    return params(block).get(key)


def blocks_at(text: str, pattern: str, flags: int = 0) -> list[tuple[int, str]]:
    """Each template whose name starts with ``pattern``, with its position, braces balanced."""
    out = []
    for m in re.finditer(r"\{\{\s*" + pattern, text, flags):
        depth, i = 0, m.start()
        while i < len(text):
            if text.startswith("{{", i):
                depth += 1
                i += 2
            elif text.startswith("}}", i):
                depth -= 1
                i += 2
                if depth == 0:
                    break
            else:
                i += 1
        out.append((m.start(), text[m.start() : i]))
    return out


def blocks(text: str, name: str) -> list[str]:
    return [b for _, b in blocks_at(text, name, re.I)]


def day(text: str, year: int) -> date:
    text = re.sub(r"\{\{[^}]*\}\}|\[\[|\]\]|'''|<[^>]*>", "", text).strip().rstrip(",").strip()
    for fmt in ("%A, %B %d, %Y", "%B %d, %Y", "%B %d"):
        try:
            d = datetime.strptime(text, fmt).date()
            return d.replace(year=year) if fmt == "%B %d" else d
        except ValueError:
            continue
    raise ValueError(f"date not read: {text!r}")


def strip_refs(text: str) -> str:
    text = re.sub(r"<ref[^>]*/>", "", text)
    text = re.sub(r"<ref[^>]*>.*?</ref>", "", text, flags=re.S)
    return re.sub(r"\{\{efn[^}]*\}\}", "", text)


def headings(text: str) -> list[tuple[int, int, str]]:
    out = []
    for m in re.finditer(r"^(={2,6})\s*(.*?)\s*=+\s*$", text, re.M):
        title = re.sub(r"<[^>]*>|\[\[|\]\]|'''|''", "", m.group(2)).strip()
        out.append((m.start(), len(m.group(1)), title))
    return out


def heading_path(heads: list[tuple[int, int, str]], pos: int) -> str:
    current: dict[int, str] = {}
    for start, level, title in heads:
        if start > pos:
            break
        current[level] = title
        for k in [k for k in current if k > level]:
            del current[k]
    return " > ".join(current[k] for k in sorted(current))


def read_page(folder: Path, name: str) -> str:
    return (folder / name).read_text(encoding="utf-8")


def result_kind(own: int, other: int) -> str:
    return "win" if own > other else "loss" if own < other else "tie"


def both_sides(
    when: date, name: str, a: str, a_score: int, b: str, b_score: int, tie: str = ""
) -> list[tuple[str, str, str, str, str]]:
    """The two rows of a game; a level score is ``tie``, or an error where no sport has one."""
    if a_score == b_score:
        if not tie:
            raise ValueError(f"{name} game level on {when}: {a} {b} {a_score}")
        kinds = (tie, tie)
    else:
        kinds = (result_kind(a_score, b_score), result_kind(b_score, a_score))
    return [
        (when.isoformat(), name, COUNTRIES[a], COUNTRIES[b], kinds[0]),
        (when.isoformat(), name, COUNTRIES[b], COUNTRIES[a], kinds[1]),
    ]


# ---------------------------------------------------------------------------------------------
# soccer


def soccer(folder: Path) -> Report:
    with (folder / "soccer" / "results.csv").open(newline="", encoding="utf-8") as handle:
        results = list(csv.DictReader(handle))
    with (folder / "soccer" / "shootouts.csv").open(newline="", encoding="utf-8") as handle:
        shootouts = {
            (r["date"], r["home_team"], r["away_team"]): r["winner"] for r in csv.DictReader(handle)
        }
    rows: list[tuple[str, str, str, str, str]] = []
    read: Counter[tuple[str, int]] = Counter()
    no_score, used = [], set()
    for r in results:
        if r["tournament"] not in SOCCER_TOURNAMENTS or r["date"] < SOCCER_FROM:
            continue
        year = int(r["date"][:4])
        read[(r["tournament"], SOCCER_EDITION_YEAR.get((r["tournament"], year), year))] += 1
        home, away = r["home_team"], r["away_team"]
        if "NA" in (r["home_score"], r["away_score"]) or "" in (r["home_score"], r["away_score"]):
            no_score.append(f"{r['date']} {home} v {away}: score NA")
            continue
        a, b = int(r["home_score"]), int(r["away_score"])
        key = (r["date"], home, away)
        if key in shootouts:
            used.add(key)
            if a != b or shootouts[key] not in (home, away):
                raise ValueError(f"shootout does not fit the match: {key} {a}-{b}")
            kinds = ("win", "loss") if shootouts[key] == home else ("loss", "win")
        else:
            kinds = (
                result_kind(a, b).replace("tie", "draw"),
                result_kind(b, a).replace("tie", "draw"),
            )
        rows += [
            (r["date"], "soccer", home, away, kinds[0]),
            (r["date"], "soccer", away, home, kinds[1]),
        ]
    coverage = []
    for (tournament, year), expected in sorted(
        SOCCER_GAMES.items(), key=lambda x: (x[0][1], x[0][0])
    ):
        n = read[(tournament, year)]
        status = "PASS" if n == expected else "FAIL"
        coverage.append(
            (
                f"{tournament} {year}\tread={n}\texpected={expected} (format)\t{status}",
                n == expected,
            )
        )
    unknown = set(read) - set(SOCCER_GAMES)
    if unknown:
        coverage.append((f"soccer editions not in the format table: {sorted(unknown)}", False))
    return Report("soccer", sum(read.values()) - len(no_score), rows, no_score, coverage)


# ---------------------------------------------------------------------------------------------
# hockey


def hockey_code(value: str) -> str | None:
    m = re.search(r"\{\{\s*ih(?:-rt)?\s*\|\s*([^|}]+)", value, re.I)
    if m:
        code = m.group(1).strip()
        return HOCKEY_NAMES.get(code, code)
    if "Olympic Athletes from Russia" in value:
        return "OAR"
    return None


def hockey_date(text: str, year: int) -> str | None:
    text = strip_refs(text)
    m = re.search(
        r"\{\{\s*(?:dts|[Ss]tart date)\s*\|(?:[^|}=]*=[^|}]*\|)*(\d{4})\|(\d{1,2})\|(\d{1,2})", text
    )
    if m:
        return date(int(m.group(1)), int(m.group(2)), int(m.group(3))).isoformat()
    text = re.sub(r"\[\[|\]\]|'''|''|<[^>]*>", " ", text)
    m = re.search(r"(\d{1,2})\.?\s+([A-Z][a-z]+)\.?(?:,)?\s*(\d{4})?", text)
    if m and m.group(2) in MONTHS_LIST:
        month = MONTHS_LIST.index(m.group(2)) + 1
        return date(int(m.group(3) or year), month, int(m.group(1))).isoformat()
    m = re.search(r"([A-Z][a-z]+)\s+(\d{1,2})(?:,\s*(\d{4}))?", text)
    if m and m.group(1) in MONTHS_LIST:
        month = MONTHS_LIST.index(m.group(1)) + 1
        return date(int(m.group(3) or year), month, int(m.group(2))).isoformat()
    return None


Game = dict[str, Any]


def hockey_box(block: str, year: int) -> tuple[Game | None, str]:
    p = params(block)
    d = hockey_date(p.get("date", ""), year)
    t1, t2 = hockey_code(p.get("team1", "")), hockey_code(p.get("team2", ""))
    raw = strip_refs(p.get("score", ""))
    m = re.match(r"\s*\[*(?:[^\]|]*\|)?(\d+)\]*\s*" + DASH + r"\s*(\d+)", raw) or re.search(
        r"(\d+)\s*" + DASH + r"\s*(\d+)", raw
    )
    if not (d and t1 and t2 and m):
        return None, f"unparsed: date={d} t1={t1} t2={t2} score={p.get('score')!r}"
    return dict(date=d, team1=t1, team2=t2, score1=int(m.group(1)), score2=int(m.group(2))), ""


def hockey_boxes(text: str, year: int, include: Any) -> tuple[list[Game], list[str]]:
    heads = headings(text)
    games, errors = [], []
    for pos, block in blocks_at(text, HOCKEY_BOX):
        if not include(heading_path(heads, pos)):
            continue
        game, error = hockey_box(block, year)
        if game is None:
            errors.append(error)
        else:
            games.append(game)
    return games, errors


def hockey_text_games(text: str, year: int, include: Any) -> tuple[list[Game], list[str]]:
    """1970 and 1971: '''{{ih|A}} – {{ih|B}} 6:3 (..)''' then '''14. March 1970 – Stockholm'''."""
    heads = headings(text)
    games, errors = [], []
    pattern = re.compile(
        r"^'''\s*\{\{ih\|([A-Z]{3})[^}]*\}\}\s*"
        + DASH
        + r"\s*\{\{ih\|([A-Z]{3})[^}]*\}\}\s*(\d+)\s*:\s*(\d+)\s*[^\n]*?'''\s*\n+"
        r"(?:\[\[File[^\n]*\n)?'''\s*([^'\n]*?)\s*(?:" + DASH + r"[^'\n]*)?'''",
        re.M,
    )
    for m in pattern.finditer(text):
        if not include(heading_path(heads, m.start())):
            continue
        d = hockey_date(m.group(5), year)
        if not d:
            errors.append(f"bad date {m.group(5)!r}")
            continue
        games.append(
            dict(
                date=d,
                team1=m.group(1),
                team2=m.group(2),
                score1=int(m.group(3)),
                score2=int(m.group(4)),
            )
        )
    return games, errors


def hockey_bullet_team(value: str) -> str:
    value = re.sub(r"'''|''|\[\[|\]\]", "", value)
    value = re.sub(r"\(\d+(?:st|nd|rd|th)\)", "", value)
    value = re.sub(r"\{\{[^}]*\}\}|<[^>]*>", "", value).strip()
    return HOCKEY_NAMES.get(value, "?" + value)


def hockey_bullets(text: str, year: int, include: Any) -> tuple[list[Game], list[str]]:
    """1972 and 1976: '*3 February' then '**Japan (12th) 2–8 '''Czechoslovakia (2nd)'''."""
    heads = headings(text)
    games, errors = [], []
    pos, current = 0, None
    for line in text.split("\n"):
        here = pos
        pos += len(line) + 1
        m = re.match(r"^\*\s*(?:'''\s*)?([A-Za-z0-9 .]+?)\s*(?:''')?\s*$", line)
        if m and not line.startswith("**"):
            current = hockey_date(m.group(1), year) or current
            continue
        m = re.match(r"^\*\*\s*(.*?)\s*(\d+)\s*" + DASH + r"\s*(\d+)\s*(.*)$", strip_refs(line))
        if not m or not include(heading_path(heads, here)):
            continue
        t1, t2 = hockey_bullet_team(m.group(1)), hockey_bullet_team(m.group(4))
        if t1.startswith("?") or t2.startswith("?") or not current:
            errors.append(f"unparsed bullet {line!r}")
            continue
        games.append(
            dict(
                date=current,
                team1=t1,
                team2=t2,
                score1=int(m.group(2)),
                score2=int(m.group(3)),
            )
        )
    return games, errors


def hockey_stated(text: str) -> tuple[int | None, str]:
    m = re.search(r"\|\s*games\s*=\s*([^\n|]*)", text)
    if not m:
        return None, "no games field"
    value = m.group(1).strip()
    n = re.match(r"(\d+)", value)
    return (int(n.group(1)) if n else None), value


def hockey_group_a(path: str) -> bool:
    return bool(re.match(r"World Championship Group A\b", path))


def hockey_plan(folder: Path) -> dict[str, dict[str, Any]]:
    """Each tournament's pages, reader, the sections it keeps and the page stating its games."""
    plan: dict[str, dict[str, Any]] = {}

    def add(
        name: str,
        files: list[str],
        reader: Any,
        include: Any,
        year: int,
        stated: str,
        note: str = "",
    ) -> None:
        plan[name] = dict(
            files=files, reader=reader, include=include, year=year, stated=stated, note=note
        )

    for y in range(1970, 2027):
        name = f"WC{y}"
        if y in (1980, 1984, 1988):
            plan[name] = dict(skip="no World Championship held (Olympic year)")
        elif y == 2020:
            plan[name] = dict(skip="cancelled (COVID-19), no games played")
        elif y <= 1997:
            old = f"{y}_World_Ice_Hockey_Championships.txt"
            if y >= 1990:
                old = f"{y}_Men_s_World_Ice_Hockey_Championships.txt"
            reader = hockey_text_games if y <= 1971 else hockey_boxes
            note = "Group A section only"
            if y <= 1971:
                note = "plain-text game lines; Group A section only"
            if y == 1971:
                note += "; 1971 qualifying round FRG-POL excluded"
            add(name, [old], reader, hockey_group_a, y, old, note)
        elif y <= 2015:
            page = f"{y}_IIHF_World_Championship.txt"
            include, note = (lambda p: True), ""
            if y == 1998:
                include = lambda p: not p.startswith("Qualifying Round")  # noqa: E731
                note = "qualifying round (Group B level) excluded"
            elif y == 1999:
                include = lambda p: "Qualifying round" not in p  # noqa: E731
                note = "qualifying round (Group 1/2/Far East, Group B level) excluded"
            elif y <= 2004:
                include = lambda p: not re.match(r"Qualification", p)  # noqa: E731
                note = "qualification tournament excluded; games repeated on the page de-duplicated"
            add(name, [page], hockey_boxes, include, y, page, note)
        else:
            base = f"{y}_IIHF_World_Championship"
            final = "final" if y >= 2024 else "Final"
            files = [f"{base}_Group_A.txt", f"{base}_Group_B.txt", f"{base}_playoff_round.txt"]
            files.append(f"{base}_{final}.txt")
            add(name, files, hockey_boxes, lambda p: True, y, f"{base}.txt", "groups A and B")
    for y in (
        1972,
        1976,
        1980,
        1984,
        1988,
        1992,
        1994,
        1998,
        2002,
        2006,
        2010,
        2014,
        2018,
        2022,
        2026,
    ):
        name = f"OG{y}"
        page = f"Ice_hockey_at_the_{y}_Winter_Olympics.txt"
        if y >= 1998:
            page = f"Ice_hockey_at_the_{y}_Winter_Olympics___Men_s_tournament.txt"

        def not_qualification(p: str) -> bool:
            return not p.startswith("Qualification")

        def old_rounds(p: str) -> bool:
            return p.split(" > ")[0] in (
                "First round", "Final round", "Consolation Round", "Consolation round",
                "Qualification round",
            )  # fmt: skip

        if y in (1972, 1976):
            add(name, [page], hockey_bullets, old_rounds, y, page, "bullet-list pages")
        else:
            add(name, [page], hockey_boxes, not_qualification, y, page)
    return plan


def hockey(folder: Path) -> Report:
    pages = folder / "ih"
    rows: list[tuple[str, str, str, str, str]] = []
    coverage: list[tuple[str, bool]] = []
    left_out: list[str] = []
    games = 0
    for name, entry in hockey_plan(pages).items():
        if "skip" in entry:
            coverage.append((f"{name}\tread=0\tstated=n/a\tNOT HELD: {entry['skip']}", True))
            continue
        found, errors = [], []
        for file in entry["files"]:
            got, bad = entry["reader"](read_page(pages, file), entry["year"], entry["include"])
            found += got
            errors += bad
        stated, raw = hockey_stated(read_page(pages, entry["stated"]))
        seen, unique = set(), []
        for g in found:
            key = (g["date"], g["team1"], g["team2"])
            if key not in seen:
                seen.add(key)
                unique.append(g)
        dups = len(found) - len(unique)
        ok = stated == len(unique) and not errors
        why = ""
        if stated != len(unique):
            why += f"read {len(unique)} != stated {stated}; "
        if errors:
            why += f"{len(errors)} unparsed boxes; "
        coverage.append(
            (
                f"{name}\tread={len(unique)}\tstated={stated} (infobox games={raw!r})\t"
                f"dups_removed={dups}\t{'PASS' if ok else 'FAIL'} {why}{entry['note']}",
                ok,
            )
        )
        if dups:
            left_out.append(f"{name}: {dups} repeated games")
        left_out += [f"{name}: {e}" for e in errors]
        games += len(unique)
        for g in unique:
            when = date.fromisoformat(g["date"])
            rows += both_sides(
                when, "hockey", g["team1"], g["score1"], g["team2"], g["score2"], "tie"
            )
    return Report("hockey", games, rows, left_out, coverage)


# ---------------------------------------------------------------------------------------------
# basketball


def bk_clean(text: str) -> str:
    text = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    text = re.sub(r"<ref[^>]*?/>|<ref[^>]*>.*?</ref>", "", text, flags=re.S)
    text = re.sub(r"<[^>]*>", " ", text)
    text = text.replace("&nbsp;", " ").replace("&ndash;", "–").replace("\xa0", " ")
    return text.replace("'''", "").replace("''", "")


def bk_team(raw: str) -> str | None:
    raw = bk_clean(raw)
    m = BASKETBALL_TEAM.search(raw)
    if m:
        token = m.group(1).strip()
    else:
        links = [
            x
            for x in re.findall(r"\[\[([^\]]+)\]\]", raw)
            if not re.match(r"(File|Image):", x, re.I)
        ]
        if links:
            token = links[0].split("|")[-1].strip()
        else:
            m = BASKETBALL_ANY_TEAM.search(raw)
            token = m.group(1).strip() if m else re.sub(r"\{\{[^}]*\}\}", "", raw).strip()
    if not token:
        return None
    if re.fullmatch(r"[A-Z]{3}", token):
        return BASKETBALL_ALIAS.get(token, token)
    if token in BASKETBALL_NAMES:
        return BASKETBALL_ALIAS.get(BASKETBALL_NAMES[token], BASKETBALL_NAMES[token])
    raise KeyError(f"unmapped team name {token!r}")


def bk_score(raw: str) -> int | None:
    m = re.fullmatch(r"\s*(\d{1,3})\s*", bk_clean(raw))
    return int(m.group(1)) if m else None


def bk_date(raw: str | None, year: int) -> date | None:
    raw = raw or ""
    m = re.search(r"\{\{\s*(?:Start date|dts|date table sorting)\s*\|([^}]*)\}\}", raw, re.I)
    if m:
        parts = [p.strip() for p in m.group(1).split("|") if "=" not in p]
        nums = [p for p in parts if p]
        if len(nums) >= 3 and all(re.fullmatch(r"\d+", x) for x in nums[:3]):
            return date(int(nums[0]), int(nums[1]), int(nums[2]))
        raw = " ".join(nums)
    raw = bk_clean(re.sub(r"\{\{[^}]*\}\}", "", raw)) if not m else bk_clean(raw)
    raw = re.sub(r"\[\[|\]\]", "", raw).strip(" ,.\n").replace(",", " ")
    raw = re.sub(r"\s+", " ", raw)
    raw = re.sub(r"^(Mon|Tues|Wednes|Thurs|Fri|Satur|Sun)day ", "", raw)
    for fmt in ("%d %B %Y", "%B %d %Y", "%Y-%m-%d", "%d %B", "%B %d"):
        try:
            d = datetime.strptime(raw, fmt).date()
        except ValueError:
            continue
        return d.replace(year=year) if "%Y" not in fmt else d
    return None


Raw = tuple[Any, Any, Any, Any, Any, str, str]


def bk_box_games(text: str, src: str) -> list[Raw]:
    out = []
    for b in blocks(text, "basketballbox"):
        p = params(b)
        out.append(
            (
                p.get("date"),
                p.get("team1", p.get("teamA")),
                p.get("team2", p.get("teamB")),
                p.get("score1", p.get("scoreA")),
                p.get("score2", p.get("scoreB")),
                src,
                b,
            )
        )
    return out


BK_DATE_LINE = re.compile(
    r"^(?:\|?\s*(?:align=\w+\s*\|)?\s*)?(?:=+\s*)?"
    r"((?:(?:Mon|Tues|Wednes|Thurs|Fri|Satur|Sun)day,? )?(?:\d{1,2} (?:%s)(?: \d{4})?|(?:%s) \d{1,2}(?:,? \d{4})?))\s*(?:=+)?\s*$"
    % ("|".join(MONTHS_LIST), "|".join(MONTHS_LIST))
)


def bk_table_games(text: str, year: int, src: str) -> list[Raw]:
    """Rows of wikitext tables holding two team templates and a score, dated by the nearest date
    line or date-only row before them."""
    out = []
    current = None
    for blk in blocks(text, "basketballbox"):
        text = text.replace(blk, "\n|-\n")
    rows: list[list[Any]] = [[]]
    for line in text.split("\n"):
        s = bk_clean(line).strip()
        s2 = re.sub(r"\s*<br\s*/?>\s*$", "", s)
        m = BK_DATE_LINE.match(s2)
        if m:
            d = bk_date(m.group(1), year)
            if d:
                rows.append([("DATE", d)])
                rows.append([])
                continue
        if s.startswith("|-") or s.startswith("{|") or s.startswith("|}"):
            rows.append([])
            continue
        rows[-1].append(line)
    for r in rows:
        if r and isinstance(r[0], tuple):
            current = r[0][1]
            continue
        joined = " ".join(r)
        if not joined.strip():
            continue
        teams = [m.group(0) for m in BASKETBALL_ANY_TEAM.finditer(bk_clean(joined))]
        if len(teams) != 2:
            continue
        j = bk_clean(joined)
        j = re.sub(r"\[\[[^\]|]*\|([^\]]*)\]\]", r"\1", j)
        j = re.sub(r"\{\{[^}]*\}\}", " ", j)
        j = j.replace("–", "-").replace("—", "-").replace("−", "-")
        m = re.search(r"(?<![\d:])(\d{2,3})\s*-\s*(\d{2,3})(?![\d:])", j)
        if not m or current is None:
            continue
        out.append((current, teams[0], teams[1], m.group(1), m.group(2), src, joined[:100]))
    return out


def bk_template_games(text: str, year: int, src: str) -> list[Raw]:
    """Bracket rows of the form |date - place|team1|score1|team2|score2."""
    out = []
    for line in text.split("\n"):
        if not line.startswith("|") or line.startswith("|-") or line.startswith("|}"):
            continue
        while line.count("}}") > line.count("{{") and line.rstrip().endswith("}}"):
            line = line.rstrip()[:-2]
        p = split_top(line[1:])
        if len(p) != 5:
            continue
        head = re.split(r"\s+[–-]\s+", bk_clean(re.sub(r"\[\[[^\]]*\]\]", "", p[0])), 1)[0]
        d = bk_date(head.strip(), year)
        if d is None:
            continue
        out.append((d, p[1], p[3], p[2], p[4], src, line[:100]))
    return out


def bk_bracket_games(text: str, year: int, src: str) -> list[Raw]:
    """Games of *Bracket templates: RDn-team{k}/score{k} pairs, dated by the round's header."""
    out = []
    for _, b in blocks_at(text, r"[0-9A-Za-z]*Team ?Bracket", re.I):
        p = params(b)
        rounds = sorted({m.group(1) for k in p if (m := re.match(r"(RD\d+b?)-team\d+", k))})
        for rd in rounds:
            header = p.get(rd, "")
            plain = re.sub(r"<ref[^>]*?/>|<ref[^>]*>.*?</ref>", "", header, flags=re.S)
            d = None
            for candidate in re.findall(r"\(([^)]*)\)", plain):
                d = bk_date(candidate, year)
                if d:
                    break
            if d is None:
                d = bk_date(plain, year)
            ks = sorted(
                {
                    int(m.group(1))
                    for k in p
                    if k.startswith(rd + "-team") and (m := re.search(r"team(\d+)", k))
                }
            )
            for a in ks:
                if a % 2 == 1 and a + 1 in ks:
                    when = d
                    detail = p.get(f"{rd}-details{(a + 1) // 2}")
                    if detail:
                        head = re.split(
                            r"\s+[–-]\s+", bk_clean(re.sub(r"\[\[[^\]]*\]\]", "", detail)), 1
                        )[0]
                        when = bk_date(head.strip(), year) or when
                    out.append(
                        (
                            when,
                            p.get(f"{rd}-team{a}"),
                            p.get(f"{rd}-team{a + 1}"),
                            p.get(f"{rd}-score{a}"),
                            p.get(f"{rd}-score{a + 1}"),
                            src,
                            f"{rd} {header[:40]}",
                        )
                    )
    return out


def bk_walkover(s1: Any, s2: Any) -> bool:
    """A walkover is recorded as 2-0 (a played game never ends so)."""
    x, y = (re.sub(r"\{\{.*?\}\}|'''|<[^>]*>", "", v or "").strip() for v in (s1, s2))
    return {x, y} == {"2", "0"}


def bk_period_sums(raw: Any) -> tuple[int, int] | None:
    """The sum of a box's period scores (four quarters or two halves, and overtimes), or None."""
    if not isinstance(raw, str) or "basketballbox" not in raw.lower():
        return None
    p = params(raw)

    def pair(key: str) -> tuple[int, int] | None:
        m = re.fullmatch(r"\s*(\d+)\s*[–-]\s*(\d+)\s*", bk_clean(p.get(key, "")))
        return (int(m.group(1)), int(m.group(2))) if m else None

    for base in (["Q1", "Q2", "Q3", "Q4"], ["H1", "H2"]):
        periods = [pair(k) for k in base]
        if all(periods):
            extra = [pair(k) for k in p if re.fullmatch(r"OT\d?", k) and pair(k)]
            every = [x for x in periods + extra if x]
            return (sum(x[0] for x in every), sum(x[1] for x in every))
    return None


def bk_stated(text: str) -> int | None:
    m = re.search(r"\|\s*(?:games|matches)\s*=\s*(\d+)\s*(?:\n|\|)", text[:6000])
    return int(m.group(1)) if m else None


def bk_files(tid: str, folder: Path) -> list[Path]:
    kind, year = tid[:2], int(tid[2:])
    if kind == "OG":
        main = (
            "Basketball at the 1972 Summer Olympics"
            if year == 1972
            else f"Basketball at the {year} Summer Olympics – Men's tournament"
        )
    elif kind == "WC":
        main = (
            f"{year} FIBA Basketball World Cup"
            if year >= 2019
            else f"{year} FIBA World Championship"
        )
    else:
        main = f"EuroBasket {year}"
    files = [folder / wiki_name(main)]
    if kind in ("WC", "EB"):
        prefixes = [
            wiki_name(t)[:-4]
            for t in (
                f"{year} FIBA",
                f"Template:{year} FIBA",
                f"EuroBasket {year} ",
                f"FIBA EuroBasket {year} ",
                f"Template:EuroBasket {year}",
                f"Template:FIBA EuroBasket {year}",
            )
        ]
        for f in sorted(folder.glob("*.txt")):
            if f == files[0]:
                continue
            named = any(f.name.startswith(p) for p in prefixes)
            if named and not BASKETBALL_SKIP_SUBPAGE.search(f.name):
                if (kind == "WC" and str(year) in f.name) or (
                    kind == "EB" and re.search(rf"EuroBasket_{year}", f.name)
                ):
                    files.append(f)
    return files


class Tournament(NamedTuple):
    games: list[tuple[str, str, str, str, int, int]]
    walkovers: list[tuple[frozenset[str], str, Any]]
    problems: list[str]
    conflicts: dict[frozenset[str], str]
    notes: list[str]
    stated: int | None
    pages: int
    off_year: list[str]


def bk_read(tid: str, folder: Path) -> Tournament:
    year = int(tid[2:]) + (1 if tid == "OG2020" else 0)
    files = bk_files(tid, folder)
    candidates: dict[Any, list[Any]] = {}
    notes, problems, walkovers, undated, off_year = [], [], [], [], []
    for f in files:
        if not f.exists():
            problems.append(f"missing {f.name}")
            continue
        text = re.sub(r"\{\{\{[^{}]*\}\}\}", "", f.read_text(encoding="utf-8"))
        rows = bk_box_games(text, f.name) + bk_table_games(text, year, f.name)
        rows += bk_template_games(text, year, f.name)
        rows += bk_bracket_games(text, year, f.name)
        for d, a, b, s1, s2, src, raw in rows:
            if re.search(r"bkw|women", (a or "") + (b or ""), re.I):
                continue
            if bk_walkover(s1, s2):
                try:
                    pair = frozenset((bk_team(a or "") or "", bk_team(b or "") or ""))
                except KeyError as e:
                    problems.append(f"{src}: {e}")
                    continue
                if pair not in {x[0] for x in walkovers}:
                    walkovers.append((pair, src, d))
                continue
            when = bk_date(d, year) if isinstance(d, str) else d
            try:
                t1, t2 = bk_team(a or ""), bk_team(b or "")
            except KeyError as e:
                problems.append(f"{src} {when}: {e}")
                continue
            if when is None:
                undated.append((src, d, t1, t2, bk_score(s1 or ""), bk_score(s2 or "")))
                continue
            sc1, sc2 = bk_score(s1 or ""), bk_score(s2 or "")
            if not (t1 and t2 and sc1 is not None and sc2 is not None):
                problems.append(f"unreadable game in {src}: {when} {a!r} {b!r} {s1!r} {s2!r}")
                continue
            if when.year != year:
                off_year.append(f"{src} {when} {t1}-{t2}")
                continue
            origin = "box" if str(raw).lstrip().lower().startswith("{{basketballbox") else "other"
            candidates.setdefault((when, frozenset((t1, t2))), []).append(
                ((tid, when.isoformat(), t1, t2, sc1, sc2), bk_period_sums(raw), origin)
            )
    games: dict[Any, Any] = {}
    origins: dict[Any, set[str]] = {}
    for key, found in candidates.items():
        scores: dict[Any, Any] = {}
        for row, _, _ in found:
            scores.setdefault(frozenset({(row[2], row[4]), (row[3], row[5])}), row)
        if len(scores) == 1:
            row = next(iter(scores.values()))
        else:
            sums = {frozenset({(r[2], q[0]), (r[3], q[1])}) for r, q, _ in found if q}
            ok = [k for k in scores if k in sums]
            if len(ok) == 1:
                row = scores[ok[0]]
                notes.append(
                    f"{key[0].isoformat()} {sorted(key[1])}: sources disagree on the score "
                    f"{[sorted(x) for x in scores]}; kept the one equal to the period-score sum"
                )
            else:
                problems.append(
                    f"UNRESOLVED score conflict {key[0].isoformat()} {sorted(key[1])}: "
                    f"{[sorted(x) for x in scores]}"
                )
                row = next(iter(scores.values()))
        games[key] = row
        origins[key] = {c[2] for c in found}
    target = bk_stated(files[0].read_text(encoding="utf-8")) if files[0].exists() else None
    stated = target
    if target is None:
        target = BASKETBALL_DERIVED.get(tid, (None, ""))[0]
    conflicts: dict[frozenset[str], str] = {}
    if target is not None and len(games) + len(walkovers) > target:
        merges = []
        for k1 in games:
            if "box" not in origins[k1]:
                continue
            for k2 in games:
                if k2 is k1 or k2[1] != k1[1] or origins[k2] != {"other"}:
                    continue
                if 0 < abs((k2[0] - k1[0]).days) <= 2:
                    merges.append((k1, k2))
        if len(games) + len(walkovers) - len(merges) == target:
            for k1, k2 in merges:
                conflicts[k1[1]] = (
                    f"DATE/SCORE CONFLICT {sorted(k1[1])}: box says {k1[0].isoformat()} "
                    f"{games[k1][4]}-{games[k1][5]}, summary says {k2[0].isoformat()} "
                    f"{games[k2][4]}-{games[k2][5]}; kept the box"
                )
                del games[k2]
        else:
            problems.append(
                f"{len(games) + len(walkovers) - target} games more than expected; "
                f"{len(merges)} box-vs-summary near-duplicates found, not enough to explain"
            )
    rows = sorted(games.values(), key=lambda r: (r[1], r[2], r[3]))
    have = {frozenset({(r[2], r[4]), (r[3], r[5])}) for r in rows}
    for src, _, t1, t2, sc1, sc2 in undated:
        if frozenset({(t1, sc1), (t2, sc2)}) not in have:
            problems.append(f"undated game not found dated elsewhere: {src} {t1} {sc1} {t2} {sc2}")
    return Tournament(rows, walkovers, problems, conflicts, notes, stated, len(files), off_year)


def bk_fix(tid: str, t: Tournament) -> tuple[Tournament, list[str]]:
    """``t`` with FIBA's record laid over Wikipedia's: each fix replaces the one game between its
    two teams within two days of its day, and settles the conflict found there."""
    games = list(t.games)
    conflicts = dict(t.conflicts)
    applied = []
    for tournament, when, a, sa, b, sb in BASKETBALL_FIBA_FIXES:
        if tournament != tid:
            continue
        pair = frozenset((a, b))
        hits = [
            i
            for i, g in enumerate(games)
            if frozenset((g[2], g[3])) == pair and abs((date.fromisoformat(g[1]) - when).days) <= 2
        ]
        if len(hits) != 1:
            raise ValueError(f"FIBA fix does not apply: {tid} {a} {b} {when} ({len(hits)} games)")
        old = games[hits[0]]
        games[hits[0]] = (tid, when.isoformat(), a, b, sa, sb)
        conflicts.pop(pair, None)
        applied.append(
            f"{tid} {a} {sa}-{sb} {b}: FIBA {when} "
            f"(Wikipedia {old[1]} {old[2]} {old[4]}-{old[5]} {old[3]})"
        )
    return t._replace(games=games, conflicts=conflicts), applied


def fiba_games(path: Path) -> list[dict[str, Any]]:
    """The games in a saved FIBA history 'games' page."""
    text = path.read_text(encoding="utf-8", errors="ignore").replace('\\"', '"')
    decoder = json.JSONDecoder()
    i = text.find('{"games":[')
    while i >= 0:
        obj, _ = decoder.raw_decode(text[i:])
        games: list[dict[str, Any]] = obj["games"]
        if games and "teamA" in games[0] and "competition" in games[0]:
            return games
        i = text.find('{"games":[', i + 1)
    return []


def basketball(folder: Path) -> Report:
    pages = folder / "bk"
    rows: list[tuple[str, str, str, str, str]] = []
    coverage: list[tuple[str, bool]] = []
    left_out: list[str] = []
    fixes: list[str] = []
    games = 0
    tids = [f"OG{y}" for y in range(1972, 2025, 4)]
    tids += [
        f"WC{y}"
        for y in (
            1970,
            1974,
            1978,
            1982,
            1986,
            1990,
            1994,
            1998,
            2002,
            2006,
            2010,
            2014,
            2019,
            2023,
        )
    ]
    tids += [f"EB{y}" for y in list(range(1983, 2016, 2)) + [2017, 2022, 2025]]
    for tid in tids:
        t, applied = bk_fix(tid, bk_read(tid, pages))
        fixes += applied
        problems = t.problems + list(t.conflicts.values())
        expected, how = t.stated, "page infobox"
        if expected is None:
            expected, how = BASKETBALL_DERIVED.get(tid, (None, "no stated count and no derivation"))
            how = "derived from format: " + how
        n, walked = len(t.games), len(t.walkovers)
        ok = expected is not None and n + walked == expected and not problems and n > 0
        verdict = "PASS"
        if not ok:
            why = [f"read {n} + {walked} walkovers != {expected}"] if n + walked != expected else []
            verdict = "FAIL: " + "; ".join(why + problems[:3])
        note = ("\tNOTE: " + " | ".join(t.notes)) if t.notes else ""
        coverage.append(
            (
                f"{tid}\tread={n}\tstated={expected}\t({how})\twalkovers={walked}\t{verdict}\tpages={t.pages}{note}",
                ok,
            )
        )
        for pair, src, d in t.walkovers:
            left_out.append(f"{tid}: walkover {'-'.join(sorted(pair))} ({src}, {d})")
        left_out += [f"{tid}: game dated outside its year: {x}" for x in t.off_year]
        games += n
        for g in t.games:
            rows += both_sides(date.fromisoformat(g[1]), "basketball", g[2], g[4], g[3], g[5])
    for year, (page, expected) in FIBA_EUROBASKET.items():
        listed = fiba_games(folder / "fiba" / f"{page}.html")
        ids = {g["gameId"] for g in listed}
        valid = [
            g
            for g in listed
            if g["statusCode"] == "VALID"
            and g["teamAScore"] is not None
            and g["teamBScore"] is not None
            and g["competition"]["season"] == year
        ]
        for g in listed:
            if g not in valid:
                left_out.append(f"EB{year}: FIBA game {g['gameId']} not a played game of the year")
        ok = len(valid) == expected and len(ids) == len(listed) == expected
        coverage.append(
            (
                f"EB{year}\tread={len(valid)}\tstated={expected}\t(FIBA games page {page}, all VALID)\t"
                f"{'PASS' if ok else 'FAIL'}",
                ok,
            )
        )
        games += len(valid)
        for g in valid:
            when = date.fromisoformat(g["gameDateTime"][:10])
            a, b = g["teamA"]["code"], g["teamB"]["code"]
            rows += both_sides(when, "basketball", a, g["teamAScore"], b, g["teamBScore"])
    coverage += [(f"FIBA fix applied: {line}", True) for line in fixes]
    return Report("basketball", games, rows, left_out, coverage)


# ---------------------------------------------------------------------------------------------
# baseball


def wbc_team(value: str) -> str:
    value = re.sub(r"\{\{flag(?:icon|country)?\|([^}|]+)[^}]*\}\}", r"\1", value, flags=re.I)
    value = re.sub(r"\{\{[^}]*\}\}", "", value)
    return link(value).strip(" '")


def baseball(folder: Path) -> Report:
    pages = folder / "wbc"
    rows: list[tuple[str, str, str, str, str]] = []
    coverage: list[tuple[str, bool]] = []
    left_out: list[str] = []
    games = 0
    for year in (2006, 2009, 2013, 2017, 2023, 2026):
        stated = re.search(
            r"\|\s*games\s*=\s*(\d+)", read_page(pages, f"{year}_World_Baseball_Classic.txt")
        )
        found: set[tuple[date, str, str, tuple[str, str]]] = set()
        undated = 0
        for f in sorted(pages.glob(f"{year}_World_Baseball_Classic*.txt")):
            for b in blocks(f.read_text(encoding="utf-8"), "Linescore"):
                raw = field(b, "Date") or ""
                d = re.sub(
                    r"\{\{(?:date|dts|start date)\|([^|}]*)[^}]*\}\}", r"\1", raw, flags=re.I
                )
                if not d:
                    undated += 1
                    continue
                road = field(b, "RoadAbr") or wbc_team(field(b, "Road") or "")
                home = field(b, "HomeAbr") or wbc_team(field(b, "Home") or "")
                rr, hr = field(b, "RR"), field(b, "HR")
                score = (re.sub(r"\D", "", rr or ""), re.sub(r"\D", "", hr or ""))
                found.add((day(d, year), road, home, score))
        bad = [g for g in found if not all(g[3]) or not g[1] or not g[2]]
        expected = int(stated.group(1)) if stated else None
        ok = len(found) == expected and not bad and not undated
        coverage.append(
            (
                f"WBC{year}\tread={len(found)}\tstated={expected} (infobox games)\t"
                f"{'PASS' if ok else 'FAIL'} {len(bad)} without a team or score, {undated} undated",
                ok,
            )
        )
        if undated:
            left_out.append(f"WBC{year}: {undated} boxes without a date")
        games += len(found)
        for when, road, home, (rr, hr) in sorted(found):
            if road in COUNTRIES and home in COUNTRIES and rr and hr:
                rows += both_sides(when, "baseball", road, int(rr), home, int(hr))
            else:
                raise KeyError(f"WBC{year} game {when}: {road!r} {home!r} {rr!r} {hr!r}")
    return Report("baseball", games, rows, left_out, coverage)


# ---------------------------------------------------------------------------------------------
# Canadian finals


def final_teams(text: str) -> list[str]:
    head = text[:6000]
    out = []
    for key in ("team1", "team2", "champion", "runnerup"):
        m = re.search(rf"\|\s*{key}\s*=\s*([^\n]*)", head)
        if m:
            out.append(link(m.group(1)))
    return out


def final_wins(text: str, name: str) -> int | None:
    """The games the series was won by, both sides, from the page's infobox."""
    head = text[:6000]
    if "Stanley_Cup" in name:
        wins = re.findall(r"\|\s*team[12]_tot\s*=\s*'*(\d+)", head)
    elif "NBA" in name:
        wins = re.findall(r"\|\s*(?:champion|runnerup)_games\s*=\s*'*(\d+)", head)
    else:
        wins = re.findall(r"\|\s*(?:champion|runnerup)\s*=[^\n]*\((\d)\)", head)
    return sum(int(w) for w in wins) if len(wins) == 2 else None


def final_games(name: str, text: str) -> tuple[list[tuple[date, str, str]], list[str], list[str]]:
    """(day, Canadian team, win or loss) for each game of one final with a winner, the games with
    none, and the boxes with no date."""
    year = int(name[:4])
    two = final_teams(text)
    canadian = [x for x in two if x in CANADIAN_TEAMS]
    if len(two) != 2 or len(canadian) != 1:
        return [], [], []
    me = canadian[0]
    out, no_winner, no_date = [], [], []
    if "Stanley_Cup" in name:
        number = 0
        for b in blocks(text, "NHLPlayoffs"):
            t1, t2 = link(field(b, "team1") or ""), link(field(b, "team2") or "")
            for n in sorted({int(x) for x in re.findall(r"\|\s*date(\d)\s*=", b)}):
                raw, won = field(b, f"date{n}"), field(b, f"won{n}")
                assert raw is not None
                number += 1
                when = day(raw, year)
                if (year, number) in STANLEY_CUP_FIXES:
                    old, new = STANLEY_CUP_FIXES[(year, number)]
                    assert when == old, f"{name} game {number} is {when}, not {old}"
                    when = new
                if not won:
                    no_winner.append(f"{name}: game {number} on {when} {field(b, f'score{n}')}")
                    continue
                winner = (t1, t2)[int(won) - 1]
                out.append((when, me, "win" if winner == me else "loss"))
    elif "NBA" in name:
        for b in blocks(text, "basketballbox"):
            when = day(field(b, "date") or "", year)
            if when < date(year, 5, 1):
                continue
            s1 = int(re.sub(r"\D", "", field(b, "score1") or ""))
            s2 = int(re.sub(r"\D", "", field(b, "score2") or ""))
            t1, t2 = link(field(b, "team1") or ""), link(field(b, "team2") or "")
            winner = t1 if s1 > s2 else t2
            out.append((when, me, "win" if winner == me else "loss"))
    else:
        city = next(c for c in CANADIAN_CITIES if me.startswith(c))
        for b in blocks(text, "Linescore"):
            if not field(b, "Date"):
                no_date.append(f"{name}: a box with no date {b[:60]!r}")
                continue
            when = day(field(b, "Date") or "", year)
            road, home = link(field(b, "Road") or ""), link(field(b, "Home") or "")
            rr, hr = int(field(b, "RR") or ""), int(field(b, "HR") or "")
            winner = road if rr > hr else home
            out.append((when, me, "win" if winner == city else "loss"))
    return out, no_winner, no_date


def canada(folder: Path) -> Report:
    pages = folder / "fin"
    rows: list[tuple[str, str, str, str, str]] = []
    coverage: list[tuple[str, bool]] = []
    left_out: list[str] = []
    games = 0
    for f in sorted(pages.glob("*.txt")):
        text = f.read_text(encoding="utf-8")
        found, no_winner, no_date = final_games(f.name, text)
        two = final_teams(text)
        if not found and not no_winner:
            canadian = [x for x in two if x in CANADIAN_TEAMS]
            if len(two) == 2 and len(canadian) == 2:
                left_out.append(f"{f.stem}: both teams Canadian")
            continue
        left_out += no_winner + no_date
        expected = final_wins(text, f.name)
        ok = expected == len(found)
        coverage.append(
            (
                f"{f.stem}\tread={len(found)}\tstated={expected} (games won, infobox)\t"
                f"{'PASS' if ok else 'FAIL'}",
                ok,
            )
        )
        kept = [g for g in found if g[0] >= CANADA_FROM]
        if len(kept) < len(found):
            left_out.append(f"{f.stem}: {len(found) - len(kept)} games before {CANADA_FROM}")
        games += len(kept)
        rows += [(d.isoformat(), "canada", "Canada", "United States", kind) for d, _, kind in kept]
    return Report("canada", games, rows, left_out, coverage)


# ---------------------------------------------------------------------------------------------
# Super Bowl


def superbowl(folder: Path) -> Report:
    text = read_page(folder / "sb", "List_of_Super_Bowl_champions.txt")
    today = date.today()
    played: list[tuple[int, date]] = []
    future = []
    for m in SUPER_BOWL.finditer(text):
        when = datetime.strptime(f"{m.group(2)} {m.group(3)} {m.group(4)}", "%Y %b %d").date()
        (played if when <= today else future).append((int(m.group(1)), when))
    numbers = [n for n, _ in played]
    in_order = numbers == list(range(1, len(numbers) + 1))
    in_year = all(when.year == FIRST_YEAR_OF_SUPER_BOWL + n for n, when in played)
    ok = in_order and in_year and len(played) > 0
    coverage = [
        (
            f"Super Bowls\tread={len(played)}\tstated={len(numbers)} (numbers 1..n, one a year from "
            f"{FIRST_YEAR_OF_SUPER_BOWL + 1})\t{'PASS' if ok else 'FAIL'}",
            ok,
        )
    ]
    left_out = [f"Super Bowl {n} on {when}: not yet played" for n, when in future]
    rows = [(when.isoformat(), "superbowl", "United States", "", "game") for _, when in played]
    return Report("superbowl", len(played), rows, left_out, coverage)


# ---------------------------------------------------------------------------------------------


def seed(folder: Path) -> None:
    reports = [
        soccer(folder),
        hockey(folder),
        basketball(folder),
        baseball(folder),
        canada(folder),
        superbowl(folder),
    ]
    failed = 0
    for report in reports:
        kinds = Counter(r[4] for r in report.rows)
        print(f"== {report.name}: {report.games} games read, {len(report.rows)} rows written")
        print(f"   rows per kind: {dict(sorted(kinds.items()))}")
        if report.left_out:
            print(f"   {len(report.left_out)} left out:")
            for line in report.left_out:
                print(f"     {line}")
        else:
            print("   left out: none")
        for line, ok in report.coverage:
            print(f"   {line}")
            failed += not ok
    if failed:
        sys.exit(f"{failed} tournaments failed their coverage check; nothing written")
    rows = sorted(r for report in reports for r in report.rows)
    with SEED.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["day", "set", "team", "against", "kind"])
        writer.writerows(rows)
    print(f"{len(rows)} rows written to {SEED}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("fetch", "seed"):
        commands.add_parser(name).add_argument("folder", type=Path)
    args = parser.parse_args()
    if args.command == "fetch":
        fetch(args.folder)
    else:
        seed(args.folder)


if __name__ == "__main__":
    main()
