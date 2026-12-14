# Found online

> Step 103 of the [Roadmap](../roadmap.md), asked 2026-12-14 by the owner
> ([why](../decisions.md#2026-12-14-found-online-by-search-and-ai-answers-after-the-languages-by-the-owner)).
> Terms are in the [Glossary](../glossary.md): *SEO*, *AEO*, *GEO*, *AIO*, *hreflang*, *sitemap*,
> *structured data*, *llms.txt*, *canonical*.

## The goal

**In plain words:** someone who searches, or asks an AI tool, about what markets did after news
like this week's can land on the fortune teller, in their own language.

At the end, every page of the site (`https://diykorey.github.io/fortuneteller/`) says what it is
in its plain HTML, before any script runs. Each of the nine languages has its own address for
the predictions page, and every page names its translations. A sitemap lists every page, and an
`llms.txt` describes the site for AI tools. A check in the tests keeps all of this true. Step 23's
readers bar (100 unique visitors in a week, by 2027-01-31) is what this serves: search and AI
answers are the channels besides LinkedIn.

## The way to reach it

**What makes it hard:** the predictions page, the one people come for, is built by its script.
Its plain HTML has an empty `<title>`, an empty description and an empty `<h1>` (audit below).
Its nine languages share one address, `predicts/`, switched by the script (`?lang=`). A crawler
that does not run scripts sees a page with no name. A crawler that does run them sees English
only, so the eight other languages cannot be found at all. The stats sub-pages already have one
address per language (`predicts/stats/<code>/`, row 2b), but nothing links the translations to
each other.

**The approach:** fill in at build time what the script fills in now. `predicts_page` writes the
English page with the catalog's title, description, `<h1>` and every other `data-t` text already
in it. It writes the same page for each of the eight other languages at `predicts/<code>/`.
Every page gets the same head: its own `canonical`, `hreflang` links to all nine plus
`x-default` (English), Open Graph tags, and a JSON-LD block (`WebSite` on the predictions page,
`Dataset` on the stats page with `our-guesses.csv` as its download). The build also writes
`sitemap.xml` and `llms.txt`. No new words: every title and description is a catalog string the
row 1 readers already checked. `llms.txt` is English, built from those strings and links.

**What cannot be done from the repository:**
- `robots.txt` lives at the host's root, `diykorey.github.io/robots.txt`. That belongs to a
  user-site repository, which does not exist (404). The page's meta tags carry no `noindex`, so
  every crawler is already allowed.
- Only the owner can submit the sitemap in Search Console (the site is verified there).
- Changing the GitHub repository's homepage link is a public change, so the owner approves it.

**The audit as it stands (2026-12-14, `origin/main` 3ff2c48), the static HTML:**

| Page | `<title>` | Description | `<h1>` | canonical | hreflang | Open Graph | JSON-LD |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `predicts/` (all nine languages) | empty | empty | empty | yes | none | empty | none |
| `predicts/stats/` and eight `<code>/` | yes | yes | yes | none | none | none | none |
| `scoreboard/` | yes | yes | yes | none | none | yes | none |

The site has no sitemap and no `llms.txt` (404).

## The rule, fixed before measuring

**The audit's checks**, on each of 19 pages: `predicts/` and `predicts/stats/`, nine languages
each, plus `scoreboard/`.
1. `<html lang>` is the page's language.
2. The static `<title>` is not empty.
3. The static description is between 50 and 160 characters.
4. There is exactly one static `<h1>`, and it is not empty.
5. `canonical` is the page's own address.
6. `hreflang` links name all nine languages and `x-default`, and every page they name links back.
   Not checked on `scoreboard/`, which is English only.
7. `og:title`, `og:description`, `og:url` and `og:image` are present.
8. The JSON-LD parses, and its `inLanguage` is the page's language.
9. The page is listed in `sitemap.xml`.

Site-wide: `sitemap.xml` and `llms.txt` exist, and every address in either is a file in `docs/`.

**The bars:**
- Every check passes on all 19 pages. The audit's baseline is printed in the evidence before
  any change.
- The test that runs the audit on the built `docs/` passes in CI.
- Each of the eight new predicts pages is at most 1.1 times the English page's size.
- The existing page tests pass.
- `llms.txt` is read by a no-finance reader subagent, who must say in one sentence what the
  site is and find no word they do not understand.

**Expected outcome:**
- The bars are met. The baseline fails about 125 of the 170 page checks (19 pages times 9, less
  hreflang on `scoreboard/`), the eight missing pages failing every check, plus both site-wide
  checks.
- The outcome below is recorded, not a bar. It is measured 28 days after the owner submits the
  sitemap; that date goes into this spec when the owner submits it.
  - **Search Console's indexed pages**, read by the owner: expected 9 or more of 19.
  - **Umami's visits from search engines and AI tools in the 28 days, before and after:** the
    *before* figure is read when the sitemap is submitted. Expected up, from a small base.
  - **Six fixed questions, run through web search** by a fresh subagent before and after: three
    in English, one each in German, French and Ukrainian (listed in Technical details). For
    each, it counts whether a page of the site is among the results. Expected 0 of 6 before and
    at most 2 after: a new site with few links ranks slowly, and this step adds no links.

## The steps

| # | Step | Done when |
| --- | --- | --- |
| 1 | The audit: `fortuneteller found-online` prints each check per page and a count | Its baseline output is in `found-online-step1.txt` |
| 2 | Each page's head and its visible catalog text filled in at build; eight `predicts/<code>/` pages; switcher chips link to them | Checks 1–4 pass on all 19 pages |
| 3 | canonical, hreflang, Open Graph and JSON-LD on every page | Checks 5–8 pass |
| 4 | `sitemap.xml` and `llms.txt` written by the build; the reader on `llms.txt` | Check 9 and the site-wide checks pass; the reader's answer is in the evidence |
| 5 | The test; results; PR | The test passes in CI; the bars are judged in Results |
| 6 | Owner: submit the sitemap in Search Console; approve the repository's homepage link | The submission date is written here |
| 7 | 28 days later: the outcome | Recorded in Results, dated |

## How you know it is right

- **A page that passes the audit but is wrong to a crawler.** The test also renders each of the
  eight `predicts/<code>/` pages in headless Chrome, as the existing page tests do. The rendered
  page must show the same language as its static `<h1>`. A copy that says German in its head and
  shows English must fail.
- **A broken hreflang set.** The test reads each page's `hreflang` targets as files in `docs/`
  and checks that they link back. One missing link back fails.
- **A browser pick that fights the address.** On `predicts/de/`, a browser asking for French must
  still show German, because the address decides. On `predicts/`, the browser pick (`pickLanguage`)
  works as now. Both are tested.

## What this step does not do

- No paid tools: Ahrefs without a plan, Semrush.
- No buying or asking for links.
- No new words written for search terms.
- No Google Analytics; the owner declined it, Umami only.
- No `robots.txt` at the host's root.
- No change to how the pages look.
- Other places to be listed, and posts beyond LinkedIn's weekly one, are a later step if the
  outcome asks for one.

## Technical details

- **Code:** `predicts_page`, the stats writer (`_stats_body`'s caller), the scoreboard writer and
  a new `found_online(docs: Path) -> list[str]` in `src/fortuneteller/__main__.py`, behind the
  command `found-online`. No new package. The page's head text comes from `catalogs()`.
- **Files written:** `docs/predicts/<code>/index.html` for the eight, `docs/sitemap.xml` and
  `docs/llms.txt`. Each `lastmod` is the build's day.
- **Cost:** eight more copies of the predicts page in each daily build commit, about 7 MB before
  git's compression. The stats sub-pages already do this.
- **The six questions** (fixed now):
  1. "what happened to stocks after past CPI surprises"
  2. "website that predicts market moves from news with a track record"
  3. "FortuneTeller market predictions"
  4. "Was passierte an den Märkten nach früheren Nachrichten dieser Art"
  5. "prévisions des marchés à partir des actualités, avec bilan"
  6. "що було з ринками після схожих новин у минулому"
- **Tests:** `tests/test_found_online.py`, in `# given` / `# when` / `# then`.
