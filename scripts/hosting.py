"""Step 95's seed: the host votes and openings of the Olympics and the men's World Cup
(docs/steps/hosting.md).

`fetch DIR` saves under DIR Wikipedia's wikitext (wiki), Olympedia's host selection, editions and
edition pages (oly), RSSSF's World Cup pages (rsssf) and one report of each World Cup vote from
1996 (news).
`seed DIR` writes data/seed/hosting.csv from Wikipedia, one row a host country and kind (day,
games, country, kind), and prints each kind's rows against the source list's count.
`second DIR OUT` writes the same rows read from the second sources to OUT, each with the snippet
it was read from; `diff` the two files' first four columns to compare them.

Usage: uv run python -I scripts/hosting.py fetch DIR
       uv run python -I scripts/hosting.py seed DIR
       uv run python -I scripts/hosting.py second DIR OUT
"""

import argparse
import html
import csv
import json
import re
import urllib.parse
import urllib.request
from datetime import date
from pathlib import Path
from time import sleep

SEED = Path(__file__).resolve().parents[1] / "data" / "seed" / "hosting.csv"
WIKI_API = "https://en.wikipedia.org/w/api.php"
WIKI_HEADERS = {"User-Agent": "research-client admin@example.com"}
BROWSER_HEADERS = {
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/124.0 Safari/537.36"
}
OLYMPEDIA = "https://www.olympedia.org"
RSSSF = "https://www.rsssf.org/tables/{}.html"

FIRST_VOTE, LAST_VOTE = date(1970, 1, 1), date(2024, 12, 31)
FIRST_OPENING, LAST_OPENING = date(1970, 1, 1), date(2026, 12, 31)
WORLD_CUPS = range(1970, 2027, 4)
# The World Cups whose hosts the hosts page does not date: the vote read off the tournament's own
# page, its results table headed by the FIFA Congress and its date.
CONGRESS_VOTES = (2030, 2034)
RSSSF_PAGES = {
    1970: "70full", 1974: "74full", 1978: "78full", 1982: "82full", 1986: "86full",
    1990: "90full", 1994: "94full", 1998: "98full", 2002: "2002full", 2006: "2006full",
    2010: "2010full", 2014: "2014full", 2018: "2018full", 2022: "2022f", 2026: "2026f",
}  # fmt: skip
# The World Cup votes from 1996, which RSSSF's pages do not date: one report of each, its own
# day's or FIFA's.
NEWS = {
    "1996-05-31": "https://theme.archives.go.kr/next/worldCup2009/openDecision.do",
    "2000-07-06": "https://www.swissinfo.ch/eng/germany-clinches-bid-to-host-2006-world-cup/1556330",
    "2004-05-15": "https://www.aljazeera.com/news/2004/5/15/south-africa-wins-2010-world-cup-bid",
    "2007-10-30": "https://www.sportsvideo.org/2007/10/30/brazil-to-host-2014-world-cup/?print=1",
    "2010-12-02": "https://inside.fifa.com/media-releases/russia-and-qatar-awarded-2018-and-2022-fifa-world-cups-1344698",
    "2018-06-13": "https://www.si.com/soccer/2018/06/13/world-cup-2026-voting-results",
    "2024-12-11": "https://inside.fifa.com/media-releases/extraordinary-congress-appoints-hosts-of-2030-and-2034-editions-of-fifa-world-cup",
}  # fmt: skip
# The country names the sources use, as step 94's index table names them.
COUNTRY = {
    "USA": "United States", "United States of America": "United States",
    "United Kingdom": "Great Britain", "UK": "Great Britain", "England": "Great Britain",
    "Republic of Korea": "South Korea", "Korea": "South Korea", "Korea Republic": "South Korea",
    "People's Republic of China": "China", "FR Germany": "West Germany",
    "Federal Republic of Germany": "West Germany", "Russian Federation": "Russia",
    "Bosnia and Herzegovina": "Yugoslavia", "Italia": "Italy",
}  # fmt: skip
MONTHS = {m: i for i, m in enumerate(
    ["january", "february", "march", "april", "may", "june", "july", "august", "september",
     "october", "november", "december"], 1)}  # fmt: skip

Row = tuple[str, str, str, str]  # day, games, country, kind

# Where Wikipedia and the second source differ, a third settles it (docs/steps/hosting.txt,
# section 1): the International Society of Olympic Historians' account of the 1974 vote, and
# Sports Illustrated's report of 27 October 1986 with the IOC's archive. Montreal 1976 and France
# 1998 found no third that agrees with either and stay as Wikipedia gives them; neither can be
# measured (their indexes start later).
THIRD = {
    ("1974-10-13", "1980 Summer Olympics"): "1974-10-23",
    ("1974-10-13", "1980 Winter Olympics"): "1974-10-23",
    ("1986-10-16", "1992 Summer Olympics"): "1986-10-17",
    ("1986-10-16", "1992 Winter Olympics"): "1986-10-17",
}


def country(name: str) -> str:
    name = name.strip()
    return COUNTRY.get(name, name)


def day_of(text: str, year: int | None = None) -> date | None:
    """The first date in ``text``: 18 May 1978, May 18, 1978, 1978-05-18, 18/05/1978, 1978년 5월
    18일, or, with ``year``, 18 May or [May 18]; a range's first day (1-25 June, June 11 - July 19,
    2026)."""
    text = re.sub(r"\b(\d{1,2})\s*[-–]\s*\d{1,2} ([A-Z][a-z]+)", r"\1 \2", text)
    text = re.sub(
        r"\b([A-Z][a-z]+ \d{1,2})\s*[-–]\s*[A-Z][a-z]+ \d{1,2},? (\d{4})", r"\1, \2", text
    )
    korean = re.search(r"(\d{4})년 (\d{1,2})월 (\d{1,2})일", text)
    if korean:
        return date(*(int(g) for g in korean.groups()))
    month = r"(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.?"
    found = []
    for pattern, order in (
        (rf"\b(\d{{1,2}}) {month},? (\d{{4}})", "dmy"),
        (rf"\b{month} (\d{{1,2}}),? (\d{{4}})", "mdy"),
        (r"\b(\d{4})-(\d{2})-(\d{2})\b", "iso"),
        (r"\b(\d{2})/(\d{2})/(\d{4})\b", "slash"),
    ):
        for m in re.finditer(pattern, text):
            g = m.groups()
            try:
                if order == "dmy":
                    d = date(int(g[2]), MONTHS[_full(g[1])], int(g[0]))
                elif order == "mdy":
                    d = date(int(g[2]), MONTHS[_full(g[0])], int(g[1]))
                elif order == "iso":
                    d = date(int(g[0]), int(g[1]), int(g[2]))
                else:
                    d = date(int(g[2]), int(g[1]), int(g[0]))
            except (KeyError, ValueError):
                continue
            found.append((m.start(), d))
    if not found and year is not None:
        for pattern, order in (
            (rf"\b(\d{{1,2}}) {month}", "dm"),
            (rf"\b{month} (\d{{1,2}})", "md"),
        ):
            for m in re.finditer(pattern, text):
                g = m.groups()
                try:
                    d = (
                        date(year, MONTHS[_full(g[1])], int(g[0]))
                        if order == "dm"
                        else date(year, MONTHS[_full(g[0])], int(g[1]))
                    )
                except (KeyError, ValueError):
                    continue
                found.append((m.start(), d))
    return min(found)[1] if found else None


def _full(abbr: str) -> str:
    abbr = abbr.lower().rstrip(".")[:3]
    return next(m for m in MONTHS if m.startswith(abbr))


# ---------------------------------------------------------------------------------------------
# fetch


def wiki_title(title: str) -> str:
    return "".join(c if c.isalnum() else "_" for c in title) + ".json"


def wiki_titles() -> list[str]:
    return [
        "List of Olympic Games host cities",
        "List of bids for the Summer Olympics",
        "List of bids for the Winter Olympics",
        "FIFA World Cup hosts",
        "1976 Winter Olympics",
    ] + [f"{y} FIFA World Cup" for y in sorted({*WORLD_CUPS, *CONGRESS_VOTES})]


def save(url: str, path: Path, headers: dict[str, str]) -> None:
    if path.exists():
        return
    for attempt in range(4):
        try:
            with urllib.request.urlopen(
                urllib.request.Request(url, headers=headers), timeout=90
            ) as r:
                path.write_bytes(r.read())
            sleep(1)
            return
        except OSError:
            sleep(5 * (attempt + 1))
    raise RuntimeError(f"no answer from {url}")


def fetch(folder: Path) -> None:
    for name in ("wiki", "oly", "rsssf", "news"):
        (folder / name).mkdir(parents=True, exist_ok=True)
    for title in wiki_titles():
        params = {"action": "parse", "page": title, "redirects": "1", "prop": "wikitext",
                  "format": "json", "formatversion": "2"}  # fmt: skip
        save(WIKI_API + "?" + urllib.parse.urlencode(params), folder / "wiki" / wiki_title(title),
             WIKI_HEADERS)  # fmt: skip
    save(OLYMPEDIA + "/ioc/host_cities", folder / "oly" / "host_cities.html", BROWSER_HEADERS)
    save(OLYMPEDIA + "/editions", folder / "oly" / "editions.html", BROWSER_HEADERS)
    for number, _, _ in olympedia_editions(folder):
        save(f"{OLYMPEDIA}/editions/{number}", folder / "oly" / f"{number}.html", BROWSER_HEADERS)
    for page in RSSSF_PAGES.values():
        save(RSSSF.format(page), folder / "rsssf" / f"{page}.html", BROWSER_HEADERS)
    for day, url in NEWS.items():
        save(url, folder / "news" / f"{day}.html", BROWSER_HEADERS)
    print(f"saved under {folder}")


# ---------------------------------------------------------------------------------------------
# Wikipedia: the seed


def wikitext(folder: Path, title: str) -> str:
    text: str = json.loads((folder / "wiki" / wiki_title(title)).read_text())["parse"]["wikitext"]
    return re.sub(r"<ref[^>]*/>|<ref.*?</ref>", "", text, flags=re.S)


def flag(cell: str) -> str:
    """The country of the first flag template in ``cell``."""
    m = re.search(r"\{\{flag(?:icon|u)?\|([^}|]+)((?:\|[^}]*)?)\}\}", cell, flags=re.I)
    if m is None:
        return ""
    named = re.search(r"name=([^|}]+)", m.group(2))
    return country(named.group(1) if named else m.group(1))


def shown(cell: str) -> str:
    """A cell's text as shown: links by their label, templates and markup dropped."""
    cell = re.sub(r"\[\[(?:[^\]|]*\|)?([^\]]+)\]\]", r"\1", cell)
    return re.sub(r"\{\{[^}]*\}\}|'''?|<[^>]+>", "", cell).strip()


def olympic_votes(folder: Path) -> tuple[list[Row], list[str]]:
    rows, notes = [], []
    for season in ("Summer", "Winter"):
        text = wikitext(folder, f"List of bids for the {season} Olympics")
        for line in text.split("\n"):
            m = re.match(
                r"\|\s*(?:rowspan=\"?\d+\"?\s*\|\s*)?\[\[[^\]|]*\|(\d{4})\]\]\s*\|\|(.*)", line
            )
            if m is None:
                continue
            year, cells = int(m.group(1)), [c for c in m.group(2).split("||")]
            when = day_of(shown(re.sub(r"rowspan=\"?\d+\"?\s*\|", "", cells[0])))
            if when is None or not FIRST_VOTE <= when <= LAST_VOTE:
                continue
            host = flag(cells[-1]) or flag(cells[2])
            if host != flag(cells[2]):
                when, note = revote(folder, year, season)
                notes.append(note)
            rows.append((when.isoformat(), f"{year} {season} Olympics", host, "chosen"))
    return rows, notes


def revote(folder: Path, year: int, season: str) -> tuple[date, str]:
    """The vote that chose the host who held the Games, when the first host handed them back:
    the last date in the Games' own page's host selection."""
    text = wikitext(folder, f"{year} {season} Olympics")
    found = re.search(r"==\s*Host (?:city )?selection", text)
    part = text[found.start() if found else 0 :]
    part = part[: part.find("\n==", 5)] if "\n==" in part[5:] else part
    days = [d for s in re.split(r"(?<=\.)\s", shown(part)) if (d := day_of(s)) and d.year < year]
    return max(days), f"{year} {season}: the host who held them chosen on {max(days)}"


def olympic_openings(folder: Path) -> list[Row]:
    rows = []
    for block in wikitext(folder, "List of Olympic Games host cities").split("\n|-"):
        for m in re.finditer(r"\[\[(\d{4}) (Summer|Winter) Olympics\|", block):
            opening = re.search(r"\{\{Dts\|(\d{4}-\d{2}-\d{2})", block, flags=re.I)
            if opening is None:
                continue
            day = date.fromisoformat(opening.group(1))
            if FIRST_OPENING <= day <= LAST_OPENING and flag(block):
                rows.append(
                    (day.isoformat(), f"{m.group(1)} {m.group(2)} Olympics", flag(block), "held")
                )
    return sorted(set(rows))


def world_cup_hosts(folder: Path) -> dict[int, list[str]]:
    text = wikitext(folder, "FIFA World Cup hosts")
    table = text[: text.find("\n|}")]
    hosts = {}
    for block in table.split("\n|-"):
        m = re.search(r"\[\[(\d{4}) FIFA World Cup\|", block)
        if m:
            main = re.sub(r"<small>.*", "", block, flags=re.S)
            hosts[int(m.group(1))] = [country(c) for c in re.findall(r"\{\{flag\|([^}|]+)", main)]
    return hosts


VOTE_WORDS = re.compile(
    r"vot|decid|select|award|chose|elect|announc|appoint|confirm|acclaim|ratif|congress", re.I
)


def world_cup_votes(folder: Path) -> list[Row]:
    text, hosts, rows = wikitext(folder, "FIFA World Cup hosts"), world_cup_hosts(folder), []
    for m in re.finditer(r"\n==\s*([^=\n]+?)\s*==\n", text):
        years = [int(y) for y in re.findall(r"\d{4}", m.group(1))]
        body = text[m.end() : text.find("\n==", m.end())]
        sentences = re.split(r"(?<=[.!?])\s+", shown(body))
        for year in years:
            days = [d for s in sentences if VOTE_WORDS.search(s)
                    and not re.search(r"(?:withdr|resign)\w* (?:on|in) ", s, re.I) and (d := day_of(s))
                    and d.year < year - 2]  # fmt: skip
            when = max(days) if days else None
            if year in CONGRESS_VOTES:
                page = shown(wikitext(folder, f"{year} FIFA World Cup"))
                held = re.search(r"FIFA Congress\s*(\d{1,2} \w+ \d{4})", page)
                when = day_of(held.group(1)) if held else None
            if when and FIRST_VOTE <= when <= LAST_VOTE and year in hosts:
                rows += [(when.isoformat(), f"{year} World Cup", c, "chosen") for c in hosts[year]]
    return rows


def world_cup_openings(folder: Path) -> list[Row]:
    hosts, rows = world_cup_hosts(folder), []
    for year in WORLD_CUPS:
        text = wikitext(folder, f"{year} FIFA World Cup")
        m = re.search(r"\|\s*dates\s*=\s*([^\n]+)", text)
        first = day_of(shown(m.group(1)) if m else "", year)
        if first is not None:
            rows += [(first.isoformat(), f"{year} World Cup", c, "held") for c in hosts[year]]
    return rows


def seed_rows(folder: Path) -> tuple[list[Row], list[str]]:
    votes, notes = olympic_votes(folder)
    rows = votes + olympic_openings(folder) + world_cup_votes(folder) + world_cup_openings(folder)
    rows = [(THIRD.get((r[0], r[1]), r[0]), *r[1:]) for r in rows]
    return sorted(set(rows), key=lambda r: (r[3], r[0], r[1], r[2])), notes


def seed(folder: Path) -> None:
    rows, notes = seed_rows(folder)
    for note in notes:
        print(note)
    for kind in ("chosen", "held"):
        mine = [r for r in rows if r[3] == kind]
        games = sorted({r[1] for r in mine})
        print(f"{kind}: {len(mine)} rows, {len(games)} Games and World Cups")
        for g in ("Summer Olympics", "Winter Olympics", "World Cup"):
            print(f"  {g}: {', '.join(x[:4] for x in games if x.endswith(g))}")
    with SEED.open("w", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(["day", "games", "country", "kind"])
        out.writerows(rows)
    print(f"wrote {SEED.name}: {len(rows)} rows")


# ---------------------------------------------------------------------------------------------
# The second sources


def page_text(path: Path) -> str:
    raw = path.read_bytes()
    text = (
        raw.decode("utf-16")
        if raw[:2] in (b"\xff\xfe", b"\xfe\xff")
        else raw.decode("utf-8", "replace")
    )
    text = re.sub(r"<(script|style)\b[^>]*>.*?</\1\s*[^>]*>", " ", text, flags=re.S | re.I)
    text = re.sub(r"<[^>]+>", " ", text)
    return re.sub(r"\s+", " ", html.unescape(text))


def olympedia_editions(folder: Path) -> list[tuple[int, int, str]]:
    """Each Summer and Winter Games' edition number, year and season, from Olympedia's list: the
    Summer table first, then the Winter, the youth Games' after them left out."""
    html = (folder / "oly" / "editions.html").read_text(errors="replace")
    tables = re.findall(r"<table.*?</table>", html, flags=re.S)[:2]
    out = []
    for season, table in zip(("Summer", "Winter"), tables):
        for number, year in re.findall(r'href="/editions/(\d+)">\s*(?:<[^>]+>\s*)*(\d{4})', table):
            if 1970 <= int(year) <= 2034:
                out.append((int(number), int(year), season))
    return out


def second(folder: Path, out_path: Path) -> None:
    seed_list, _ = seed_rows(folder)
    rows: list[tuple[str, str, str, str, str]] = []
    # Olympedia: each Games' opening ceremony and host country; each host vote.
    hosts_text = page_text(folder / "oly" / "host_cities.html")
    for number, year, season in olympedia_editions(folder):
        games = f"{year} {season} Olympics"
        text = page_text(folder / "oly" / f"{number}.html")
        host = re.search(r"Number and Year [^H]*Host city ([^()]+?) \(", text)
        where = country(host.group(1).split(",")[-1]) if host else ""
        opening = re.search(r"Opening ceremony (\d{1,2} \w+(?: \d{4})?)", text)
        if opening:
            day = day_of(opening.group(1), year)
            if day and FIRST_OPENING <= day <= LAST_OPENING:
                rows.append((day.isoformat(), games, where, "held", opening.group(0)))
        start = hosts_text.find(f" {games} ")
        if start < 0:
            continue
        block = hosts_text[start + len(games) + 2 :]
        block = block[: re.search(r"\d{4} (Summer|Winter) (Youth )?Olympics", block).start()]
        city = (host.group(1).split(",")[0] if host else "").strip()
        sentences = re.split(r"(?<=\.)\s", block)
        named = [s for s in sentences if city and city in s and day_of(s)]
        chosen = named[0] if named else next((s for s in sentences if day_of(s)), "")
        day = day_of(chosen)
        if day and FIRST_VOTE <= day <= LAST_VOTE:
            rows.append((day.isoformat(), games, where, "chosen", chosen[:160]))
    # RSSSF: each World Cup's first match, and its vote up to 1992; the hosts it names.
    hosts = world_cup_hosts(folder)
    for year, page in RSSSF_PAGES.items():
        text = page_text(folder / "rsssf" / f"{page}.html")
        named = [c for c in hosts[year] if _names(text, c)]
        span = re.search(
            r"(\d{1,2} \w+ (?:-|to) \d{1,2} \w+ \d{4}|\d{1,2}-\d{1,2} \w+ \d{4}|\w+ \d{1,2} - \w+ \d{1,2}, \d{4}"
            r"|\d{2}/\d{2}/\d{4}|\[\w{3} \d{1,2}\]|\d{1,2}- ?\d{1,2}-\d{2} )", text)  # fmt: skip
        snippet = span.group(0) if span else ""
        if snippet.startswith("["):
            first = day_of(snippet.strip("[]"), year)
        elif re.match(r"\d{1,2}- ?\d{1,2}-\d{2} ", snippet):
            d, mth, _ = re.findall(r"\d+", snippet)
            first = date(year, int(mth), int(d))
        else:
            first = day_of(snippet.replace(" to ", " - "))
            if first and re.match(r"\d{1,2} \w+ (?:-|to)", snippet):
                first = day_of(snippet.split(" ")[0] + " " + snippet.split(" ")[1], year)
        for c in named:
            if first:
                rows.append((first.isoformat(), f"{year} World Cup", c, "held", snippet))
        decided = re.search(r"Decided[^.]*\.", text)
        if decided:
            day = day_of(decided.group(0))
            if day and FIRST_VOTE <= day <= LAST_VOTE:
                rows += [(day.isoformat(), f"{year} World Cup", c, "chosen", decided.group(0))
                         for c in named]  # fmt: skip
    # The reports of the World Cup votes from 1996: the day each is dated, the hosts it names.
    for day, _ in NEWS.items():
        text = page_text(folder / "news" / f"{day}.html")
        d = date.fromisoformat(day)
        shown_as = [s for s in (f"{d.day} {d:%B} {d.year}", f"{d:%B} {d.day}, {d.year}", day,
                                f"{d:%b} {d.day}, {d.year}", f"{d.year}년 {d.month}월 {d.day}일")
                    if s in text]  # fmt: skip
        for s in seed_list:
            if s[3] == "chosen" and s[1].endswith("World Cup") and s[0] == day:
                if shown_as and _names(text, s[2]):
                    rows.append((*s, f"dated {shown_as[0]}; names {s[2]}"))
    rows.sort(key=lambda r: (r[3], r[0], r[1], r[2]))
    with out_path.open("w", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(["day", "games", "country", "kind", "read"])
        out.writerows(rows)
    print(f"wrote {out_path}: {len(rows)} rows")


KOREAN = {"South Korea": "한국", "Japan": "일본"}


def _names(text: str, place: str) -> bool:
    aliases = {place, place.upper(), KOREAN.get(place, place)}
    if place == "United States":
        aliases |= {"USA", "U.S.", "United States", "America"}
    if place == "South Korea":
        aliases |= {"Korea", "KOREA"}
    return any(a in text for a in aliases)


SPANS = {"chosen": {"month": 21, "quarter": 63, "year": 252}, "held": {"before": 63, "after": 252}}
BASE = 1260


def last_bar_once(payload: bytes) -> bytes:
    """Yahoo's reply with its last bar dropped when it repeats the one before at a later time of
    the same day, as ^AXJO's and ^NZ50's did on 2026-12-12."""
    reply = json.loads(payload)
    result = reply["chart"]["result"][0]
    stamps, quote = result["timestamp"], result["indicators"]["quote"][0]
    if (
        len(stamps) > 1
        and stamps[-1] - stamps[-2] < 86400
        and quote["close"][-1] == quote["close"][-2]
    ):
        result["timestamp"] = stamps[:-1]
        for key in quote:
            quote[key] = quote[key][:-1]
    return json.dumps(reply).encode()


def count() -> None:
    """Each host's index and first close on Yahoo, and each cell's events with ``BASE`` closes
    before their span's first close and a span ending by the index's last close."""
    from fortuneteller import sources, study  # noqa: PLC0415

    rows = list(csv.DictReader(SEED.open()))
    closes = {}
    for ticker in sorted({study.SPORT_INDEXES[r["country"]] for r in rows
                          if r["country"] in study.SPORT_INDEXES}):  # fmt: skip
        bars = sources.parse_daily_bars(
            last_bar_once(sources.fetch_daily_bars(ticker)),
            weekends=ticker in study.SPORT_WEEKENDS,
        )
        closes[ticker] = [b.day for b in bars]
    for host in sorted({r["country"] for r in rows}):
        ticker = study.SPORT_INDEXES.get(host)
        first = closes[ticker][0] if ticker else None
        print(f"{host:15} {ticker or '-':11} {first or 'no index on the table'}")
    for kind, spans in SPANS.items():
        for span, c in spans.items():
            kept, short, late, none = [], 0, 0, 0
            for r in (r for r in rows if r["kind"] == kind):
                ticker = study.SPORT_INDEXES.get(r["country"])
                if ticker is None:
                    none += 1
                    continue
                days, day = closes[ticker], date.fromisoformat(r["day"])
                if kind == "chosen":
                    start = next((i for i, d in enumerate(days) if d > day), len(days)) - 1
                else:
                    start = next((i for i, d in enumerate(days) if d >= day), len(days)) - 1
                    start -= c if span == "before" else 0
                if start < BASE:
                    short += 1
                elif start + c >= len(days):
                    late += 1
                else:
                    kept.append(f"{r['games'][:4]} {r['country']}")
            print(f"{kind} {span}: {len(kept)} with {BASE} closes before; {short} fewer, "
                  f"{none} no index, {late} span past the last close")  # fmt: skip
            print("  " + ", ".join(kept))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)
    for name in ("fetch", "seed"):
        sub.add_parser(name).add_argument("folder", type=Path)
    sub.add_parser("count")
    s = sub.add_parser("second")
    s.add_argument("folder", type=Path)
    s.add_argument("out", type=Path)
    args = parser.parse_args()
    if args.cmd == "fetch":
        fetch(args.folder)
    elif args.cmd == "seed":
        seed(args.folder)
    elif args.cmd == "count":
        count()
    else:
        second(args.folder, args.out)


if __name__ == "__main__":
    main()
