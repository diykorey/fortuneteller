"""Step 105 (docs/steps/page-top.md), rules 1, 2 and 4: the top of the predictions page as headless
Chrome draws it. For each language on a phone (390 by 844) and for English at 720 and 1280, light
and dark: where the first card starts, the page's width against its frame with the menus shut and
each open, the open lists' edges, and the score line beside Stats' news tiles. Usage:
  uv run python scripts/page_top.py DOCS"""

import functools
import html
import http.server
import json
import re
import subprocess
import sys
import tempfile
import threading

FRAME = """<!doctype html><body><pre id="out"></pre><script>
const LANGS = ['en', 'de', 'fr', 'it', 'es', 'nl', 'uk', 'ja', 'zh-Hans'];
const wait = (ms) => new Promise((r) => setTimeout(r, ms));
async function look(lang, width, theme) {
  const f = document.createElement('iframe');
  f.style.cssText = `width:${width}px;height:844px;border:0`;
  f.src = '/predicts/?lang=' + lang;
  document.body.appendChild(f);
  await new Promise((r) => { f.onload = r; });
  const d = f.contentDocument, root = d.documentElement;
  root.dataset.theme = theme;
  for (let i = 0; i < 100 && !d.querySelector('#predictions .card'); i++) await wait(50);
  await d.fonts.ready;
  await wait(200);
  const got = { lang: root.lang, width, theme };
  got.card = Math.round(d.querySelector('#predictions .card').getBoundingClientRect().top);
  const wide = () => root.scrollWidth - root.clientWidth;
  got.over = [wide()];
  got.lists = [];
  for (const menu of d.querySelectorAll('.menu')) {
    menu.open = true;
    const box = menu.querySelector('nav').getBoundingClientRect();
    got.over.push(wide());
    got.lists.push(box.left >= 0 && box.right <= root.clientWidth && box.bottom <= 844);
    menu.open = false;
  }
  const score = d.getElementById('score');
  got.score = score ? score.textContent : '';
  got.japan = null;
  if (score) {
    d.querySelector('[data-region=japan]').click();
    got.japan = d.getElementById('region-now').textContent !== '' && score.textContent === got.score;
    d.querySelector('[data-region=all]').click();
  }
  got.news = [...d.querySelector('#kinds .kindcard').querySelectorAll('.counts b')].map((b) => b.textContent);
  f.remove();
  return got;
}
(async () => {
  const all = [];
  for (const lang of LANGS) for (const theme of ['light', 'dark']) all.push([lang, 390, theme]);
  for (const width of [720, 1280]) for (const theme of ['light', 'dark']) all.push(['en', width, theme]);
  const got = [];
  for (const [lang, width, theme] of all) got.push(await look(lang, width, theme));
  const out = document.getElementById('out');
  out.textContent = JSON.stringify(got);
  out.id = 'done';
})();
</script>"""


class Site(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format: str, *args: object) -> None:
        pass

    def do_GET(self) -> None:
        if self.path != "/frame":
            super().do_GET()
            return
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(FRAME.encode())


def main() -> None:
    server = http.server.ThreadingHTTPServer(
        ("127.0.0.1", 0), functools.partial(Site, directory=sys.argv[1])
    )
    threading.Thread(target=server.serve_forever, daemon=True).start()
    with tempfile.TemporaryDirectory() as profile:
        dom = subprocess.run(
            [
                "google-chrome",
                "--headless=new",
                "--disable-gpu",
                f"--user-data-dir={profile}",
                "--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1",
                "--window-size=1400,1000",
                "--virtual-time-budget=120000",
                "--dump-dom",
                f"http://127.0.0.1:{server.server_address[1]}/frame",
            ],
            capture_output=True,
            text=True,
            timeout=100,
        ).stdout
    found = re.search(r'<pre id="done">(.*?)</pre>', dom, re.S)
    if found is None:
        sys.exit("the page was not drawn")
    for g in json.loads(html.unescape(found[1])):
        print(
            f"{g['lang']:<8}{g['width']:<5} {g['theme']:<6}card {g['card']:<4} over {g['over']} "
            f"lists inside {g['lists']} news {g['news']} "
            f"same under Japan {g['japan']} {g['score']}"
        )


if __name__ == "__main__":
    main()
