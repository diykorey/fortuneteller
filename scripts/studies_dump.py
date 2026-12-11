"""Step 96, row 3a (docs/steps/languages.md): the Studies tab's text in one language, from REPO's
published data block, by whichever code is imported. Prints JSON: for each study section, its
text as written in the page (hidden parts too, for *English unchanged*) and as a reader sees it
under All with the Studies tab shown (for the nine readers). Run it with the code before and
after (PYTHONPATH=<old checkout>/src for the before) and diff. Row 3b: with LINES (lines_facts.py's
output), the data block's sayings and USDA lines are those, and the dump also holds the sayings'
and the USDA block's lines, written and seen, under `lines`. Row 3c: the basket's lines too, under
`lines.basket` (written, and seen with the folds shut) and `lines.countries` (each country's lines,
its fold opened). Usage: studies_dump.py REPO LANG [LINES]"""

import functools
import http.server
import re
import shutil
import subprocess
import sys
import tempfile
import threading
from pathlib import Path

import fortuneteller.__main__ as cli

PROBE = """<script>setTimeout(() => {
  document.getElementById('tab-studies').click();
  const all = document.querySelector('#regions button');
  if (all) all.click();
  setTimeout(() => {
    // The lines the Python writes (basket, USDA, sayings) are row 3b's: left out of what is seen.
    const own = (s) => {
      const copy = s.cloneNode(true);
      copy.querySelectorAll('.held, .rest, .usda-top, .usda-rest, details.more > summary').forEach((e) => e.remove());
      if (s.id === 'sayings') copy.querySelector('.said').remove();
      document.body.appendChild(copy);
      const text = copy.innerText.replace(/[ \\t]+/g, ' ').trim();
      copy.remove();
      return text;
    };
    const out = {};
    const seen = (e) => e.innerText.replace(/[ \\t]+/g, ' ').trim();
    const usda = document.querySelector('#basket .usda');
    out.lines = { sayings: { written: document.querySelector('#sayings .said').textContent, seen: seen(document.querySelector('#sayings .said')) },
      usda: { written: usda.textContent.replace(/\\s+/g, ' ').trim(), seen: seen(usda) } };
    // For the nine readers: each line, the USDA fold opened.
    usda.querySelectorAll('details').forEach((d) => { d.open = true; });
    out.lines.items = [...document.querySelectorAll('#sayings .said li, #basket .usda li')].map((li) => li.innerText.trim());
    // Row 3c: the food basket's lines, written and seen with their folds shut, then each
    // country's lines with its fold opened.
    const parts = [...document.querySelectorAll('#basket .country')];
    const kept = (part) => [...part.querySelectorAll('.held, .rest')];
    out.lines.basket = { written: parts.map((p) => kept(p).map((e) => e.textContent).join('')).join(''),
      seen: parts.map((p) => kept(p).map(seen).join('\\n')).join('\\n') };
    document.querySelectorAll('#basket details.more').forEach((d) => { d.open = true; });
    out.lines.countries = Object.fromEntries(parts.map((p) => [p.dataset.country,
      [...p.querySelectorAll('.held li, .rest li')].map((li) => li.innerText.trim())]));
    document.querySelectorAll('#studies > section').forEach((s) => {
      out[s.id] = { written: s.textContent.replace(/\\s+/g, ' ').trim(),
        seen: s.hidden ? '' : own(s) };
    });
    const pre = document.createElement('pre');
    pre.id = 'dump';
    pre.textContent = JSON.stringify(out);
    document.body.appendChild(pre);
  }, 500);
}, 1500)</script></body>"""


def main() -> None:
    repo, lang = Path(sys.argv[1]), sys.argv[2]
    published = (repo / "docs" / "predicts" / "index.html").read_text()
    data = re.search(r'<script id="data" type="application/json">(.*?)</script>', published, re.S)
    assert data is not None
    block = data.group(1)
    if len(sys.argv) > 3:
        import json

        facts = json.loads(block)
        facts.update(json.loads(Path(sys.argv[3]).read_text()))
        block = json.dumps(facts, ensure_ascii=False)
    page = cli.predicts_template().replace(cli.PREDICTS_DATA_MARK, block)
    page = re.sub(r'<script defer src="https://cloud\.umami\.is.*?</script>', "", page, flags=re.S)
    with tempfile.TemporaryDirectory() as tmp:
        site = Path(tmp) / "predicts"
        shutil.copytree(repo / "docs" / "predicts", site)
        (site / "index.html").write_text(page.replace("</body>", PROBE, 1))
        handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=tmp)
        server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        url = f"http://127.0.0.1:{server.server_address[1]}/predicts/index.html?lang={lang}"
        command = ["google-chrome", "--headless=new", "--disable-gpu", "--no-sandbox"]
        command += ["--virtual-time-budget=8000", "--dump-dom", url]
        dom = subprocess.run(command, capture_output=True, text=True, timeout=120).stdout
        server.shutdown()
    found = re.search(r'<pre id="dump">(.*?)</pre>', dom, re.S)
    assert found is not None, "no dump"
    import html

    print(html.unescape(found.group(1)))


main()
