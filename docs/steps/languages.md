# The page in the languages of the countries it covers

> Step 96 of the [Roadmap](../roadmap.md). Asked for 2026-12-09 by the owner
> ([why](../decisions.md#2026-12-09-the-page-in-nine-languages-each-written-natively-by-the-owner)):
> "define native language(s) for each country we support, create localization", "everything
> should be covered", "each time we publish new prediction it should be in all languages", and
> "I would prefer you made prediction in each language instead translating". Terms are in the
> [Glossary](../glossary.md): *language*, *fact sheet*, *native write-up*, *fact check*, *our
> guess*, *front pull request*, *region*, *tested forecast*. The page's parts (its tabs, chips,
> cards, day files and stats sub-page) are as [step 80](new-page.md) built them; a no-finance
> reader is a fresh subagent told it knows nothing of markets.

## The goal

**In plain words:** a reader of the predictions page picks a language, or gets their browser's,
and reads everything in it: the frame, the studies, the charts and every forecast. No text is a
translation of the English: each language's words are written in that language from the same
facts, and checked against them. A forecast is published in every language at once, or not at all.

At the end: the page offers nine languages: the native languages of the countries its regions
and studies cover, and Ukrainian, for Ukraine, which the owner added to the countries the page
serves on 2026-12-09 before any Ukrainian market is on it. Every reader-visible string exists in
each.

| Language | Code | For |
| --- | --- | --- |
| English | `en` | the United States, the United Kingdom, Canada, World markets |
| French | `fr` | Canada, Switzerland, the euro area |
| German | `de` | Germany, Switzerland, the euro area |
| Italian | `it` | Switzerland, the euro area |
| Spanish | `es` | the euro area |
| Dutch | `nl` | the euro area |
| Chinese, simplified | `zh-Hans` | China |
| Japanese | `ja` | Japan |
| Ukrainian | `uk` | Ukraine, added by the owner 2026-12-09 (no market yet) |

The euro area's other languages (Portuguese, Greek, Finnish and the rest) wait for a region or a
study of their own; Romansh is left out as Switzerland's sites leave it out.

## The way to reach it

- **One page, nine languages.** A row of language chips above the regions; the first visit takes
  the browser's first language on the list, else English; the choice is kept in the address
  (`?lang=de`), so a link shares it, and in `localStorage` as a convenience. `<html lang>` follows.
- **Facts apart from words.** Every text the page shows comes from facts the code fixes
  (markets, directions, numbers, dates as ISO, counts) and words per language. Numbers and dates
  are formatted by the reader's language (`Intl` in the page, Babel in Python): 4,3 % in German,
  4.3% in English, 2026年12月9日 in Japanese. Plurals follow each language's rules (Ukrainian has
  three forms; Chinese and Japanese none).
- **Words kept in one place per language:** `src/fortuneteller/words/<code>.json`, a catalog of
  the page's strings, the sentence templates the Python fills, and the study sections. A key
  missing in any language fails the tests.
- **Written natively, not translated.** Each language's catalog, study sections and forecast
  words are written by the Subscription LLM in that language from the fact sheet alone, in that
  language's usual phrasing and with its markets' usual names. The fact sheet holds the facts
  and the points a text makes, in order, as neutral notes (`direction: up; label: our guess;
  hedge: a hunch, not a tested link`), never the English's sentences. An owner's rewording of
  the English changes the points only if it changes what is said, and then on the sheet.
- **The fact check, on every text in every language, before it is published:**
  1. code: every number and date in the text, read with that language's formats, is on the fact
     sheet, and every number the fact sheet requires is in the text;
  2. a fresh reader subagent, given only the text, fills a fixed form in JSON: market,
     direction, end date, every count with what it counts, the label (a tested forecast or our
     guess) and the hedge (how sure the text says it is, from a fixed list); code compares each
     field with the fact sheet. Any difference blocks it.
- **New forecasts:** the evening's guess run writes each guess's fact sheet, then its statement
  and reasoning in each language; the words go to `docs/predicts/words/<day>.json`, the ledger
  keeps its English columns unchanged. The front pull request shows every language; the owner
  rewords the English as now, and a rewording is rewritten natively in the other eight from the
  same fact sheet before the merge, by `fortuneteller words` run on the pull request; its CI
  check fails while any language is older than the English. A guess whose fact check fails in
  any language is not published that evening, and the job says which.
- **Past guesses:** the 248 already in the ledger are written in the eight languages once, from
  their fact sheets, by step 4.
- **Study sections** change only with all nine versions in the same change; their numbers are
  checked against the English's.

## The bars, fixed before anything is built

Written 2026-12-09. There is nothing to measure; each step passes or not on these:

- every reader-visible string, on the page, its stats sub-page and the day files, exists in all
  nine languages: a test walks the catalog, the data and each day file, and a key or a text
  missing in any language fails;
- the English page is unchanged by steps 1 to 3, word for word: the tests that pin English text
  pass untouched;
- every text with numbers or a claim (a card, a study, a built sentence) passes the fact check,
  both parts, in every language; a label or button passes part 1 only;
- at 390, 720 and 1280 px, light and dark, in every language: the page's `scrollWidth` at most
  its `clientWidth`, and no element's `scrollWidth` over its `clientWidth` (a cut text);
- a fresh no-finance reader per language, given that language's page text, answers in English
  what the page says happens next and how sure it is; all nine must give the English reader's
  answer, market, direction and label alike, or the step fails;
- the owner approves the English words; the other languages pass on the checks above, as no
  native speaker reads them (said in Results).

## The steps

| # | Step | Done when |
| --- | --- | --- |
| 1 | The frame | The language chips, `?lang=`, `<html lang>`, number and date formats by language; every string the page's script builds (the region and market names, hints, card labels, the History and Stats tabs' headings and sentences), listed in the evidence with its count, in the nine catalogs. The key test, part 1 of the fact check, the width checks; English unchanged. |
| 2 | The built texts | Every sentence the Python builds, listed in the evidence: the tested forecasts' cards, the food basket and USDA lines, the sayings' lines, the kinds' names, the charts' headings and tooltips, and the stats sub-page; from facts and per-language templates with plurals. The key test, both parts of the fact check on each template filled with today's data, the width checks; English unchanged. |
| 3 | The studies | The study sections (`sayings`, `mortgage`, `pump`, `sweets`, `softs`, `layoffs`, `depumptoday`, `depump`, `ofgem`, `basket` with its USDA block) written natively in eight more languages, each from a fact sheet of its numbers and findings. The key test, both parts of the fact check per section, the width checks, the nine readers; the owner approves the English, unchanged. |
| 4 | The forecasts | The evening job writes and checks every new guess in nine languages; the front pull request shows each, and `fortuneteller words` rewrites them after a rewording, its CI check failing while one is older; a failed check holds the guess back, tested with a planted wrong number and a planted lost label; the 248 past guesses written once. Two evenings run end to end, their pull requests linked. The key test over every day file, the width checks, the nine readers. |

Each step is its own pull request, reviewed by the goldfish before it is built.

## How you know it is right

- **A number changed in writing.** Part 1 of the fact check reads every number in each language.
- **A claim turned round** ("higher" written as "lower", a market named wrong), **counts
  swapped** (wins as the total), **a label or hedge lost** (a guess reading as a tested
  forecast). Part 2's form asks for each count with what it counts, the label and the hedge.
- **A language left behind.** A missing key fails the tests; a guess missing a language is held.
- **A page that breaks in one language.** The width checks run in each.

## What this step does not do

- No new markets, regions or forecasts; Ukraine as a market waits on its own step.
- Source links stay in their own language (English news articles stay English).
- The docs, specs and the scoreboard stay in English.
- No native speaker's review: the eight other languages' fluency is not measured, and Results
  says so; if the owner finds a reviewer, a later step adds one.

## Technical details

- `src/fortuneteller/words/*.json` (data, not a package); `predicts.html` reads the chosen
  language's catalog from the data block.
- Babel added for Python's number and date formats.
- Glossary: *language*, *fact sheet*, *native write-up*, *fact check*. `docs/schema.md`: the
  words files. Tests: `tests/test_languages.py`.
