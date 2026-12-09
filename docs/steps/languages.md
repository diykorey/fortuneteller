# The page in the languages of the countries it covers

> Step 96 of the [Roadmap](../roadmap.md). Asked for 2026-12-09 by the owner
> ([why](../decisions.md#2026-12-09-the-page-in-nine-languages-each-written-natively-by-the-owner)):
> "define native language(s) for each country we support, create localization", "everything
> should be covered", "each time we publish new prediction it should be in all languages", and
> "I would prefer you made prediction in each language instead translating". Terms are in the
> [Glossary](../glossary.md): *language*, *fact sheet*, *native write-up*, *fact check*, *our
> guess*, *front pull request*, *region*.

## The goal

**In plain words:** a reader of the predictions page picks a language, or gets their browser's,
and reads everything in it: the frame, the studies, the charts and every forecast. No text is a
translation of the English: each language's words are written in that language from the same
facts, and checked against them. A forecast is published in every language at once, or not at all.

At the end: the page offers nine languages, one per native language of the countries its regions
and studies cover, and every reader-visible string exists in each.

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
| Ukrainian | `uk` | Ukraine, added by the owner 2026-12-09 |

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
  words are written by the Subscription LLM (`docs/glossary.md`) in that language from the fact
  sheet and the English's points, in that language's usual phrasing and with its markets' usual
  names, never sentence by sentence from the English.
- **The fact check, on every text in every language, before it is published:**
  1. code: every number and date in the text, read with that language's formats, is on the fact
     sheet, and every number the fact sheet requires is in the text;
  2. a fresh reader subagent, given only the text, states in English what it claims (market,
     direction, span, counts); code compares that with the fact sheet. Any difference blocks it.
- **New forecasts:** the evening's guess run writes each guess's fact sheet, then its statement
  and reasoning in each language; the words go to `docs/predicts/words/<day>.json`, the ledger
  keeps its English columns unchanged. The front pull request shows every language; the owner
  rewords the English as now, and a rewording is rewritten natively in the other eight from the
  same fact sheet before the merge. A guess whose fact check fails in any language is not
  published that evening, and the job says which.
- **Study sections** change only with all nine versions in the same change; their numbers are
  checked against the English's.

## The bars, fixed before anything is built

Written 2026-12-09. There is nothing to measure; each step passes or not on these:

- every reader-visible string, on the page, its stats sub-page and the day files, exists in all
  nine languages (a test walks the catalog and the data);
- the English page is unchanged by steps 1 to 3, word for word: the tests that pin English text
  pass untouched;
- every text passes the fact check (both parts) in every language;
- at 390, 720 and 1280 px, light and dark, in every language: no sideways scroll, no text cut
  (German's long words, Chinese and Japanese fonts);
- a fresh no-finance reader per language, given that language's page text, answers this
  question in English, rightly by the English's answer: what does the page say happens next, and
  how sure is it?
- the owner approves the English words; the other languages pass on the checks above, as no
  native speaker reads them (said in Results).

## The steps

| # | Step | Done when |
| --- | --- | --- |
| 1 | The frame | The chips, `?lang=`, `<html lang>`, `Intl` formats; the page's own strings (about 80, the region and market names, hints, labels, the History and Stats text) in the nine catalogs. Bars above, for these strings. |
| 2 | The built texts | The Python's sentences (the tested forecasts, the basket and USDA lines, the sayings, the kinds, the charts, the stats sub-page) from facts and per-language templates. Bars above. |
| 3 | The studies | The 11 study sections written natively in eight more languages, about 3,300 words each. Bars above; the owner approves the English, unchanged. |
| 4 | The forecasts | The evening job writes and checks every new guess in nine languages; the front pull request carries them; a failed check holds the guess back. Two evenings run end to end. Bars above. |

Each step is its own pull request, reviewed by the goldfish before it is built.

## How you know it is right

- **A number changed in writing.** Part 1 of the fact check reads every number in each language.
- **A claim turned round** ("higher" written as "lower", a market named wrong). Part 2 reads the
  claim back with no fact sheet in sight.
- **A language left behind.** A missing key fails the tests; a guess missing a language is held.
- **A page that breaks in one language.** The width checks run in each.

## What this step does not do

- No new markets, regions or forecasts; Ukraine as a market waits on its own step.
- Source links stay in their own language (English news articles stay English).
- The docs, specs and the scoreboard stay in English.
- No native speaker's review: if the owner finds one, a later step adds it.

## Technical details

- `src/fortuneteller/words/*.json` (data, not a package); `predicts.html` reads the chosen
  language's catalog from the data block.
- Babel added for Python's number and date formats.
- Glossary: *language*, *fact sheet*, *native write-up*, *fact check*. `docs/schema.md`: the
  words files. Tests: `tests/test_languages.py`.
