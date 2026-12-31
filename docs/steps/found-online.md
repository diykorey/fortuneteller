# Found online

> Step 103 of the [Roadmap](../roadmap.md), asked 2026-12-14 by the owner
> ([why](../decisions.md#2026-12-14-found-online-by-search-and-ai-answers-after-the-languages-by-the-owner)).
> Terms are in the [Glossary](../glossary.md): *SEO*, *AEO*, *GEO*, *AIO*, *hreflang*, *sitemap*,
> *structured data*, *llms.txt*, *canonical*, *Open Graph*, *x-default*, *Search Console*,
> *catalog*.

## The goal

**In plain words:** someone who searches, or asks an AI tool, about what markets did after news
like this week's can land on the fortune teller, in their own language.

At the end, each page of the site (`https://diykorey.github.io/fortuneteller/`) says what it is in
its plain HTML, before any script runs, and carries the week's guesses as text. Each of the nine
languages (codes `en`, `fr`, `de`, `it`, `es`, `nl`, `zh-Hans`, `ja`, `uk`, step 96's) has its own
address for the predictions page, and every page names its translations. A sitemap lists every
page, and an `llms.txt` describes the site for AI tools. A test keeps all of this true.

This serves step 23's readers bar, at least 100 unique visitors in one week by 2027-01-31
([be seen](be-seen.md)): search and AI answers are the channels besides LinkedIn.

**The pages** are the 19 people read: `predicts/` and `predicts/stats/`, nine languages each, and
`scoreboard/`. Left out, each for its reason:
- `index.html` is a redirect to `predicts/` and already names it as `canonical`.
- `scoreboard/preview.html` is the source of the shared preview image.
- `google…html` is Search Console's ownership file.

## The way to reach it

**What makes it hard:** the predictions page, the one people come for, is built by its script.
Its plain HTML has an empty `<title>`, description and `<h1>` (the audit below), and its guesses
exist only as data the script draws. AI tools' crawlers, and often search engines' first pass,
read the plain HTML without running scripts. They see a page with no name and no guesses. The
nine languages share one address, `predicts/`, switched by the script (`?lang=`, or the browser's
languages), so the eight other languages cannot be found at all. The stats sub-pages already have
an address per language (`predicts/stats/<code>/`, step 96's row 2b), but nothing links the
translations to each other.

**The approach:**
- **The plain HTML.** The build (`predicts_page`) fills in what the script fills in now. The
  title, description, `<h1>` and every other text the script takes from the page's catalog (its
  strings in each language, `src/fortuneteller/catalog/<code>.json`) are in the HTML already. So
  is a list of the week's guesses, each with its statement and reasoning in the page's language,
  from `docs/predicts/langs/`, or in English where a language has none. The script replaces that
  list when it runs, so the page looks as now.
- **The addresses.** The build writes that page for each of the eight other languages at
  `predicts/<code>/`, where the address sets the language. `predicts/` stays English for
  crawlers, and for people it still follows the browser (`pickLanguage`) as now. The language
  chips link to `predicts/<code>/` instead of `?lang=`, so the site makes no `?lang=` addresses.
  The chips look the same.
- **The head of every page.** Its own `canonical`; `hreflang` to all nine and `x-default`
  (`predicts/`, English); Open Graph tags; and a JSON-LD block, `WebSite` on the predictions page
  and `Dataset` on the stats page, with `our-guesses.csv` (the record of every guess) as its
  download.
- **Site-wide.** The build writes `sitemap.xml` and `llms.txt`.

No new words: every text is a catalog string step 96's readers already checked, or a guess's
own words. `llms.txt` is English, built from those strings and the addresses.

**For each kind of finding:**

| Kind | What answers it here |
| --- | --- |
| SEO | Titles, descriptions, `<h1>`, one address per language, hreflang, sitemap |
| AEO | The plain HTML stating what the page is and the week's guesses as text; JSON-LD |
| GEO and AIO | The same plain HTML, which AI crawlers read without scripts, and `llms.txt` |

`llms.txt` is a proposal, not a standard. It costs one small file, and nothing here counts on it.

**What cannot be done from the repository:**
- `robots.txt` lives at the host's root, `diykorey.github.io/robots.txt`. That belongs to a
  user-site repository, which does not exist; the address answers 404 (`curl`, 2026-12-14). With
  no `robots.txt`, a crawler may read every page. Check 0 below keeps `noindex` out.
- Only the owner can submit the sitemap in Search Console, where the site is verified.
- Changing the GitHub repository's homepage link is a public change, so the owner approves it.

**The audit as it stands (2026-12-14, `origin/main` 7d960de), the static HTML:**

| Page | `<title>` | Description | `<h1>` | canonical | hreflang | Open Graph | JSON-LD |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `predicts/` (all nine languages) | empty | empty | empty | yes | none | empty | none |
| `predicts/stats/` and eight `<code>/` | yes | yes | yes | none | none | none | none |
| `scoreboard/` | yes | yes | yes | none | none | yes | none |

`sitemap.xml` and `llms.txt` answer 404 (`curl`, 2026-12-14).

Descriptions run from 40 characters (Chinese) to 189 (Italian), and search engines shorten long
ones. Their length is not a check, because the words stay step 96's.

## The rule, fixed before measuring

**The audit's checks**, on each of the 19 pages:
0. No `noindex` in a robots meta tag.
1. `<html lang>` is the page's language.
2. The static `<title>` is not empty. On the 18 language pages, it is the catalog's title in
   that language.
3. The static description is not empty. On the 18 language pages, it is the catalog's
   description in that language.
4. There is exactly one static `<h1>`, not empty. On the 18 language pages, it is the catalog's
   `<h1>` in that language.
5. `canonical` is the page's own address, beginning `https://diykorey.github.io/fortuneteller/`.
6. The `hreflang` codes are exactly the nine and `x-default`. Each named page names this one
   back. Not checked on `scoreboard/`, which is English only.
7. `og:title`, `og:description`, `og:url` and `og:image` are present, and `og:url` is the
   `canonical`.
8. The JSON-LD parses, and its `inLanguage` is the page's language.
9. The page is listed in `sitemap.xml`.
10. On the nine predicts pages, the statement of every guess shown that week is in the static
    HTML's text.

Site-wide: `sitemap.xml` and `llms.txt` exist, and every address in either is a file in `docs/`.

**The bars:**
- Every check passes on all 19 pages, and both site-wide checks pass. The audit's baseline is
  printed in the evidence before any change.
- The test that runs the audit on the built `docs/` passes in CI.
- Each of the eight new predicts pages is at most 1.1 times the English page's size.
- The existing page tests pass.
- `llms.txt` is read by a fresh reader subagent told only that it knows nothing about finance.
  It must answer in one sentence what the site is, naming both that it shows what markets did
  after past events of the same kind and that it keeps a record of its guesses. It must also
  list the words it did not understand, and that list must be empty. Its answer is quoted in
  the evidence.

**Expected outcome:**
- The bars are met.
- The baseline fails 145 of the 198 page checks (the count below), plus both site-wide
  checks.
- The outcome below is recorded, not a bar. It is measured 28 days after the owner submits the
  sitemap; that date goes into this spec when the owner submits it. *Submitted, as the owner said
  on 2026-12-15; the outcome is read on 2027-01-12.*
  - **Search Console's indexed pages**, read by the owner: expected 9 or more of 19.
  - **Umami's visits from search engines and AI tools, in the 28 days after:** expected 10 or
    more. The 28 days before are recorded beside them.
  - **Six fixed questions, run through web search** by a fresh subagent before and after (listed
    in Technical details). For each, it counts whether a page of the site is among the results.
    Expected 0 of 6 before and at most 2 after: a new site with few links ranks slowly, and this
    step adds no links.

**The baseline's count, checks 0 to 10:**

| Pages | Checks | Failing each |
| --- | --- | --- |
| 8 `predicts/<code>/` (missing) | 11 | all 11 |
| `predicts/` | 11 | 2, 3, 4, 6, 7, 8, 9, 10 |
| 9 stats pages | 10 | 5, 6, 7, 8, 9 |
| `scoreboard/` | 9 | 5, 7 (no `canonical` for `og:url` to match), 8, 9 |

That is 88 + 8 + 45 + 4 = 145 failing, of 88 + 11 + 90 + 9 = 198. The stats pages' title,
description and `<h1>` are taken to be their catalog strings already; step 1's audit shows
whether they are.

*Amended 2026-12-15, before any code:* three points the build found, none moving a bar.
- **Check 10's guesses are the page's own day.** The evening writes the page minutes before it
  publishes that day's front-page pull request, so a page always lists the day before the newest
  in `front.csv`. Each predicts page records the day it was built from (`data-front-day` on its
  list). Check 10 reads `front.csv`'s rows of that day. A front-page pull request, which changes
  `front.csv` but not the page, then passes as before. The evening job's order is not changed.
- **The guesses' list** is `#predictions`, the list the script fills. Each item holds the
  statement and reasoning in the page's language (`langs/<day>.json`'s `front` texts), or in
  English where a language has none. The script replaces it as now.
- **The eight copies** carry `<base href="../">`, so `front.csv`, `langs/`, `days/`, `stats/`,
  the fonts and the icon resolve as they do from `predicts/`. The script reads the page's
  language from `data-lang` on `<html>` before `?lang=`, the kept choice and the browser. A
  chip's link is `<code>/`, or `./` for English, and a click on one keeps that language. The
  address's `#` part is kept on the page's own address, not the base's.

*Amended 2026-12-31:* the audit also reads each study's own page in nine languages
([step 106](visibility.md)), held to checks 0 to 9; the 19 pages and their bars stand as they were.

## The steps

| # | Step | Done when |
| --- | --- | --- |
| 1 | The audit: `fortuneteller found-online` prints each check per page and a count | Its baseline output is in `found-online-step1.txt` |
| 2 | The plain HTML filled in at build, the week's guesses listed, eight `predicts/<code>/` pages, the chips linking to them | Checks 1 to 4 and 10 pass on all 19 pages; the chips' `href`s are `predicts/<code>/` addresses (the test) |
| 3 | canonical, hreflang, Open Graph and JSON-LD on every page | Checks 0 and 5 to 8 pass |
| 4 | `sitemap.xml` and `llms.txt` written by the build; the reader on `llms.txt` | Check 9 and the site-wide checks pass; the reader's sentence names both things and its list is empty |
| 5 | The test; the results with each bar's verdict and command; the pull request merged | The test passes in CI. The step counts as built here, and status says so |
| 6 | Owner: submit the sitemap in Search Console | The submission date is written here, and the outcome's date (28 days later) goes into status |
| 7 | On that date, the outcome | Recorded in Results, dated |

The repository's homepage link is offered to the owner with step 5's pull request. It is not a
step.

## How you know it is right

- **A copy that is English inside a German label.** Checks 2 to 4 compare each language page's
  static title, description and `<h1>` with the catalog's strings in that language. The test also
  renders all 18 language pages in headless Chrome, as the existing page tests do, and the
  visible `<h1>` must be the catalog's `<h1>` in that language. A German page that shows English
  fails both.
- **Guesses missing from the plain HTML.** Check 10 reads the statements from the week's data,
  not from the page, so a list the build left empty fails.
- **A broken hreflang set.** The test reads each page's `hreflang` targets as files in `docs/`
  and checks that they link back. One missing link back fails, and so does a code outside the
  nine.
- **A browser pick that fights the address.** On `predicts/de/`, a browser asking for French must
  still show German, because the address decides. On `predicts/`, the browser pick works as now.
  Both are tested.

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

- **Code:** in `src/fortuneteller/__main__.py`, beside the writers they change. These are
  `predicts_page`, the stats pages' writer and the scoreboard's writer. A new
  `found_online(docs: Path) -> list[str]` runs behind the command `found-online`. There is no new
  package.
- **Files written:** `docs/predicts/<code>/index.html` for the eight, `docs/sitemap.xml` and
  `docs/llms.txt`.
- **`lastmod`:** in the sitemap, each page's is the latest day its data names. For the predicts
  pages that is the newest guess's `stated`; for the stats pages, the newest grade. For
  `scoreboard/` it is its data's `written`.
- **Cost:** eight more copies of the predicts page in each daily build commit, about 7 MB before
  git's compression (8 × 880 KB, the English page's size on 2026-12-14). The stats sub-pages
  already do the same.
- **The six questions** (fixed now):
  1. "what happened to stocks after past CPI surprises"
  2. "website that predicts market moves from news with a track record"
  3. "FortuneTeller market predictions"
  4. "Was passierte an den Märkten nach früheren Nachrichten dieser Art"
  5. "prévisions des marchés à partir des actualités, avec bilan"
  6. "що було з ринками після схожих новин у минулому"
- **Tests:** `tests/test_found_online.py`, in `# given` / `# when` / `# then`.

## Results

### The build (2026-12-15)

**In plain words:** every page now says what it is before its script runs. The predictions
page has its own address in each of the nine languages, the translations name each other, and
the site has a sitemap and an `llms.txt`. The audit's 198 page checks all pass, against 145
failing before, which was exactly the number expected. One bar missed: `llms.txt` reuses the
page's short lines, and a reader who knows nothing about finance named the record of guesses but
not that the site is about markets, and listed nine words and phrases it did not understand,
among them "market", "stocks", "releases", "scoreboard" and "which way, not by how much". Its
plainer wording waits for the owner. Of the existing page tests, one failed in a local run
and passed alone, and the whole suite passed in CI. The outcome, what search engines and AI tools do with all this, is read 28 days after
the sitemap is submitted.

| Bar | Result | Command |
| --- | --- | --- |
| Every check on all 19 pages, and both site-wide | Met: 0 of 198 failing, 0 site-wide ([evidence](found-online-step2.txt) section 1) | `uv run fortuneteller found-online` |
| The baseline printed before any change | Done: 145 of 198 failing, 2 site-wide ([evidence](found-online-step1.txt)) | `uv run fortuneteller found-online` on `origin/main` 6b09ad3 with the audit's code |
| The audit's test passing in CI | Passes locally (5 tests); CI: passed, on `63de635`, CodeQL's one alert then fixed | `uv run pytest tests/test_found_online.py`; CI's `check` on [#687](https://github.com/diykorey/fortuneteller-old/pull/687) |
| Each of the eight copies at most 1.1 times the English page | Met: 0.999 (Chinese) to 1.029 (Ukrainian) | `stat -c %s`; evidence section 2 |
| The existing page tests pass | Locally, three of the test files: 389 of 390, `test_every_kind_of_card_reads_easily[True]` failing, then passing alone (2 of 2), cause not shown. **Met:** the whole suite passed in CI on `63de635` | `uv run pytest -n auto tests/test_predicts.py tests/test_evening_prs.py tests/test_languages.py`; `uv run pytest tests/test_predicts.py::test_every_kind_of_card_reads_easily`; CI's `check` |
| The `llms.txt` reader: its sentence names both things, its list of unknown words empty | **Missed:** the sentence names the record of guesses, not that it is about markets ("what happened after similar past events"); the list holds nine words and phrases | a fresh subagent given only `docs/llms.txt`, its prompt and answer in evidence section 4 |
| Expected: the bars met | Missed on the reader | this table |
| Expected: 145 of 198 failing at the baseline | Met: 145 | `uv run fortuneteller found-online`, [evidence](found-online-step1.txt) |
| The outcome: indexed pages, search visits, the six questions | To come: 2027-01-12, 28 days after 2026-12-15, when the owner said the sitemap was submitted | step 7 |

- **Check 10** passes as the 2026-12-15 amendment defines it: the front-page guesses of the
  day each page records as built from, read from `front.csv`.
- **The reader's miss:** `llms.txt` is built from the page's catalog strings, as the approach
  says. Those lines lean on the page around them: its cards name the markets and its tabs the
  scoreboard. Read alone, they do not say what a market is or what is guessed. A plainer
  `llms.txt` needs new English words, so it goes to the owner before it replaces this one.
- **Found by the owner on 2026-12-15, fixed in this pull request:** the newest day's guesses
  showed in English on every language but English, the labels translated. The page asked for a
  day's `langs/` file only when its list of days named it, and the evening's front-page pull
  request brings the newest day's file just after the page is written. Every evening's newest
  day was hit, since step 96's row 4b. The page now asks for the file in any language but
  English (`test_a_days_translations_are_read_when_the_page_was_written_before_its_file`, failing
  without the change). After the rebuild, the German and Ukrainian pages show 2026-12-14's
  guesses in their language.
- **Found and fixed on 2026-12-28:** a front-page card written by a guesser other than the news one
  stood in English in the plain HTML of the eight other languages. `front.csv` does not say who
  wrote a card, and the page writer looked its translation up under the news guesser's name. The
  audit did the same, so check 10 passed. The page's script pairs the card with the ledger, so a
  visitor's browser showed the translation; a reader that runs no script got the English. Both
  now take the guesser from the ledger (`test_another_guessers_card_is_written_in_the_pages_language`,
  failing without the change). The corrected audit failed check 10 on eight pages, each for the
  Brent card of 2026-12-27, and passes once their cards are written again.
- **`llms.txt` rewritten, 2026-12-15, in the owner's words:** the owner approved a plainer text,
  then six short explanations of the words the second reader did not know. Three fresh readers,
  each given only the file and the same prompt:

  | `llms.txt` | Its sentence names both things | Unknown words and phrases |
  | --- | --- | --- |
  | The page's own lines | No: the record, not markets | 9 |
  | The owner's text | No: the record, not past events | 6 |
  | With the six explanations | Yes | 9, three of them ones it says the file explains ("shares", "US inflation"); new ones: "CSV", "front page's guesses" |

  The bar stays missed. The words each reader lists change from reader to reader, so the file is
  kept as the owner approved it.
- **Read early, 2026-12-31, before [step 106](visibility.md) changed anything:** the six questions, 0 of
  6. The reading of 2027-01-12 comes after some of that step's changes, whose dates its Results
  give.
