"""Step 97's page audit (docs/steps/page-restyle.md): the predictions page built from REPO's
published data with whichever code is imported, and its stats sub-page, each run through
tests/page_audit.js by headless Chrome in a frame of each width, in each language, light and
dark (Chrome's own dark preference, so the page's media query is what is tested). Prints one
JSON line per render. Usage: page_audit.py REPO OUT [LANG ...]"""

import functools
import http.server
import json
import re
import shutil
import subprocess
import sys
import threading
from pathlib import Path

import fortuneteller.__main__ as cli

AUDIT = Path(__file__).parent.parent / "tests" / "page_audit.js"


def build(repo: Path, out: Path) -> None:
    """The page and its stats sub-pages under ``out/predicts``, with the fonts if the code has
    them, from the data block of REPO's published page and REPO's ledger."""
    published = (repo / "docs" / "predicts" / "index.html").read_text()
    data = re.search(r'<script id="data" type="application/json">(.*?)</script>', published, re.S)
    assert data is not None
    page = cli.predicts_template().replace(cli.PREDICTS_DATA_MARK, data.group(1))
    page = re.sub(r'<script defer src="https://cloud\.umami\.is.*?</script>', "", page, flags=re.S)
    probe = f"<script>setTimeout(() => {{ {AUDIT.read_text()} }}, 1500)</script></body>"
    target = out / "predicts"
    shutil.copytree(repo / "docs" / "predicts", target, dirs_exist_ok=True)
    (target / "index.html").write_text(page.replace("</body>", probe))
    if hasattr(cli, "write_page_files"):
        cli.write_page_files(target)
    ledger = cli._read_rows(repo / "docs" / "predicts" / "our-guesses.csv")
    guesses = [g for g in ledger if g["guesser"] == "news"]
    cli.write_stats(target / "stats" / "index.html", guesses, cli.promoted_tags(guesses), ledger)
    for sub in (target / "stats").rglob("index.html"):
        sub.write_text(
            re.sub(
                r'<script defer src="https://cloud\.umami\.is.*?</script>',
                "",
                sub.read_text(),
                flags=re.S,
            ).replace("</body>", probe)
        )


def audit(out: Path, path: str, width: int, dark: bool) -> dict[str, object]:
    """``path`` under ``out`` rendered ``width`` pixels wide, light or dark: the audit's JSON."""
    (out / "frame.html").write_text(
        f"<iframe id='f' src='{path}' style='width:{width}px;height:1000px;border:0'></iframe>"
        "<script>setTimeout(() => { const a = document.getElementById('f').contentDocument"
        ".getElementById('audit'); document.body.textContent = 'AUDIT' + (a ? a.textContent : 'none')"
        " + 'END' }, 9000)</script>"
    )
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(out))
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        dom = subprocess.run(
            [
                "google-chrome",
                "--headless=new",
                "--disable-gpu",
                "--no-sandbox",
                f"--blink-settings=preferredColorScheme={0 if dark else 1}",
                "--virtual-time-budget=15000",
                "--window-size=1400,1000",
                "--dump-dom",
                f"http://127.0.0.1:{server.server_address[1]}/frame.html",
            ],
            capture_output=True,
            text=True,
            timeout=180,
            check=True,
        ).stdout
    finally:
        server.shutdown()
    found = re.search(r"AUDIT(.*?)END", dom, re.S)
    assert found is not None and found.group(1) != "none", path
    return dict(json.loads(found.group(1).replace("&amp;", "&").replace("&lt;", "<")))


if __name__ == "__main__":
    repo, out = Path(sys.argv[1]), Path(sys.argv[2])
    langs = sys.argv[3:] or list(cli.LANGUAGES)
    build(repo, out)
    for lang in langs:
        stats = "stats/index.html" if lang == "en" else f"stats/{lang}/index.html"
        for path in (f"predicts/index.html?lang={lang}", f"predicts/{stats}"):
            for width in (390, 1280):
                for dark in (False, True):
                    result = audit(out, path, width, dark)
                    print(json.dumps({"path": path, "width": width, "dark": dark, **result}))
