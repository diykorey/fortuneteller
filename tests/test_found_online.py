"""Step 103 (docs/steps/found-online.md): what search engines and AI tools read of each page."""

import functools
import http.server
import json
import re
import shutil
import subprocess
import threading
from concurrent.futures import ThreadPoolExecutor
from html import unescape
from pathlib import Path

import pytest

import fortuneteller.__main__ as cli

DOCS = Path(__file__).parent.parent / "docs"


def test_every_page_says_what_it_is_before_its_script_runs() -> None:
    # given the site as committed

    # when the audit reads each page's plain HTML, the sitemap and llms.txt
    bad = cli.found_online(DOCS)

    # then every check passes on all 19 pages, and both site-wide checks
    assert bad == []


def test_a_german_page_showing_english_fails_the_audit(tmp_path: Path) -> None:
    # given a copy of the site whose German page carries the English heading
    shutil.copytree(DOCS, tmp_path / "docs")
    page = tmp_path / "docs" / "predicts" / "de" / "index.html"
    english = cli.say("en", "head.h1")
    html = page.read_text()
    page.write_text(re.sub(r"(<h1[^>]*>).*?(</h1>)", rf"\g<1>{english}\g<2>", html, count=1))

    # when the audit reads it
    bad = cli.found_online(tmp_path / "docs")

    # then the German page fails check 4, and nothing else does
    assert [line.split(" ")[:2] for line in bad] == [["predicts/de/index.html", "4"]]


def test_a_front_page_pull_request_leaves_the_audit_passing(tmp_path: Path) -> None:
    # given a copy of the site whose front.csv gains a newer day the page was not built from
    shutil.copytree(DOCS, tmp_path / "docs")
    front = tmp_path / "docs" / "predicts" / "front.csv"
    rows = cli._read_rows(front)
    newer = dict(rows[-1], stated="2099-01-01", statement="A guess the page has not seen.")
    cli._write_rows(front, cli.FRONT_FIELDS, [*rows, newer])

    # when the audit reads it
    bad = cli.found_online(tmp_path / "docs")

    # then check 10 still reads the day the page was built from
    assert bad == []


def test_another_guessers_card_is_written_in_the_pages_language(tmp_path: Path) -> None:
    # given a front page card the oil guesser wrote, its German kept under that guesser's name
    row = {"stated": "2099-01-01", "market": "BRN", "direction": "down", "last": "2099-02-01"}
    text = {"statement": "Oil lower.", "why": "More oil."}
    german = {"statement": "Öl tiefer.", "why": "Mehr Öl."}
    ledger = {**row, "statement": "Oil lower.", "reasoning": "More oil.", "guesser": "oil"}
    cli._write_rows(tmp_path / "front.csv", cli.FRONT_FIELDS, [{**row, **text}])
    cli._write_rows(tmp_path / "our-guesses.csv", list(ledger), [ledger])
    kept = {"en_hash": cli.en_hash(text), "texts": {"en": text, "de": german}}
    (tmp_path / "langs").mkdir()
    (tmp_path / "langs" / "2099-01-01.json").write_text(
        json.dumps({cli.guess_key(ledger): {"front": kept}})
    )

    # when the pages are written
    cli.write_predicts(tmp_path, (Path(cli.__file__).parent / "predicts.html").read_text())

    # then the German page carries the German card before its script runs
    cards = (tmp_path / "de" / "index.html").read_text().split('id="predictions"')[1]
    assert "Öl tiefer." in cards and "Mehr Öl." in cards and "Oil lower." not in cards


def test_the_site_files_written_are_the_ones_both_jobs_commit(tmp_path: Path) -> None:
    # given an empty site
    # when its site-wide files are written
    cli.write_site_files(tmp_path)

    # then each is named wherever a job commits the pages, on the laptop and on the runner
    written = " ".join(f"docs/{f.name}" for f in sorted(tmp_path.iterdir(), reverse=True))
    root = DOCS.parent
    for job in ("scripts/release-day.sh", ".github/workflows/jobs.yml"):
        text = (root / job).read_text()
        pages = re.findall(r"docs/(?:predicts docs/scoreboard|scoreboard docs/predicts).*", text)
        assert pages and all(written in line for line in pages), job


@pytest.mark.parametrize("lang", cli.LANGUAGES)
def test_a_study_pages_answer_holds_only_numbers_its_study_gives(lang: str) -> None:
    # given each study with a page of its own
    for kind, (name, _, _) in cli.STUDY_PAGES.items():
        # when the numbers of its answer are looked for in its findings and method
        answer = cli.say(lang, f"study.{name}.answer")
        study = cli.say(lang, f"study.{name}.said") + cli.say(lang, f"study.{name}.hint")
        said = set(re.findall(r"\d+(?:[.,\u202f\u00a0]\d+)*", study))

        # then each is there, and the page is light
        assert set(re.findall(r"\d+(?:[.,\u202f\u00a0]\d+)*", answer)) <= said, kind
        path = cli.page_folder(kind) + ("" if lang == "en" else lang + "/") + "index.html"
        assert (DOCS / path).stat().st_size <= 60_000


def test_the_head_block_is_written_once() -> None:
    # given a page written with its head block
    html = "<html><head><title>T</title></head><body></body></html>"
    once = cli.with_head(html, "predicts/stats/index.html", "en", "stats", "T", "D")

    # when it is written again
    twice = cli.with_head(once, "predicts/stats/index.html", "en", "stats", "T", "D")

    # then the block is there once
    assert twice == once and once.count("<!-- step 103 -->") == 1


def _shown(port: int, path: str, accept: str) -> str:
    return subprocess.run(
        [
            "google-chrome",
            "--headless=new",
            "--disable-gpu",
            "--no-sandbox",
            f"--lang={accept}",
            f"--accept-lang={accept}",
            "--virtual-time-budget=60000",
            "--dump-dom",
            f"http://127.0.0.1:{port}/{path}",
        ],
        capture_output=True,
        text=True,
        timeout=120,
        check=True,
    ).stdout


@pytest.mark.skipif(shutil.which("google-chrome") is None, reason="needs google-chrome")
def test_each_language_page_shows_its_language_when_its_script_runs() -> None:
    # given the site served locally, and a browser asking for French
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(DOCS))
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        port = server.server_address[1]
        pages = [page for page in cli.site_pages() if page[2] != "scoreboard"]
        with ThreadPoolExecutor(4) as browsers:
            doms = browsers.map(
                lambda page: _shown(port, page[0].removesuffix("index.html"), "fr"), pages
            )
            shown = dict(zip(pages, doms, strict=True))
    finally:
        server.shutdown()

    # when each page's visible heading and language are read
    for (path, lang, kind), dom in shown.items():
        heading = re.search(r"<h1[^>]*>(.*?)</h1>", dom, re.S)
        lang_shown = re.search(r'<html lang="([^"]+)"', dom)

        # then each language's own address shows its language, and predicts/ follows the browser
        want = "fr" if path == "predicts/index.html" else lang
        key = {"predicts": "head.h1", "stats": "sub.title"}.get(kind) or (
            f"study.{cli.STUDY_PAGES[kind][0]}.question"
        )
        assert lang_shown and lang_shown.group(1) == want, path
        assert heading and unescape(heading.group(1)).strip() == cli.say(want, key), path


def test_every_page_names_its_icons_and_each_is_there() -> None:
    # given the site as committed, its root page among the 19
    pages = [("index.html", "en", "root"), *cli.site_pages()]

    # when each page's icon links are read and resolved against its folder and any <base>
    for path, _, _ in pages:
        html = (DOCS / path).read_text()
        base = re.search(r'<base href="([^"]+)">', html)
        folder = (DOCS / path).parent / (base.group(1) if base else "")
        icons = re.findall(r'<link rel="(icon|apple-touch-icon)" href="([^"]+)"', html)

        # then it names the SVG, the PNG and the touch icon, and each file exists
        names = sorted(Path(href).name for _, href in icons)
        assert names == ["apple-touch-icon.png", "favicon-192.png", "favicon.svg"], path
        assert all((folder / href).resolve().is_file() for _, href in icons), path
