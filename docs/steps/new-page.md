# The new page: countries, Today, History, Stats

> Step 80 of the [Roadmap](../roadmap.md), asked for 2026-12-04 by the owner: "we should have
> menu bar with name of countries, then another menu bar with three items Today, History, Stats
> … 4 cards with predictions … disclosure panels per day … History should provide older
> forecasts with summary was it successful or not … Stats should show diagram with success of
> our predictions" ([why](../decisions.md#2026-12-04-a-new-page-by-country-and-tab-by-the-owner)).
> Terms are in the [Glossary](../glossary.md): *region*, *area*, *thread*, *front page*, *base
> rate*, *the usual way*.

## The goal

**In plain words:** today the predictions page is one long scroll and the record lives on a
second page. The new page puts a row of regions at the top and three tabs under it: *Today*
(the day's guesses as up to four cards), *History* (every earlier day, opened one at a time,
and each market's guesses in order, where we held our view and where we changed it) and
*Stats* (how many we made, how many are still open, how many came true and did not, beside what
a plain guess would have scored). It measures nothing new: it shows grades already kept.

At the end: `docs/predicts/index.html` is the new page, and the owner has approved it.

## The way to reach it

This spec, not the owner's mock-up of 2026-12-04 (a private page built on that day's ledger),
is what the page must do; the mock-up showed the layout, and the owner's one change to it was to
keep earlier days on History only.

- **Regions, by a fixed table** (in the code, and in Technical details below). Each market is
  in exactly one; a market missing from the table stops the page from being written, so nothing
  falls into a region by default. A market's *area* (stocks, rates, food …) stays as it is.
- **The chips:** All, World markets, United States, Euro area, United Kingdom, Germany, Canada,
  Switzerland, China, Japan. They filter all three tabs. The address keeps the view:
  `#<region>-<tab>`, with regions `all world us euro uk germany canada switzerland china japan`
  and tabs `today history stats`; an unknown address opens `#all-today`.
- **Today shows only approved cards.** The cards are the rows of `front.csv` (the guesses the
  owner approves each evening, [front staging](front-staging.md)) stated on its latest day,
  not withdrawn, in the region, in their order in the file, which is the order
  [step 70](five-a-day.md) chose. The first four are cards; the rest are behind "Show all *n*".
  The date line: "Our guesses of *weekday, date*". A region with none that day says "No new
  guess for *region* today" and still shows *This year*. Cards from earlier days that are still
  open are on History, not Today.
- **This year,** under the cards: the region's stated forecasts (`forecasts.csv`) and its
  country's food basket, worded as the page words them now. Regions with neither leave it out.
- **History shows the ledger.** Every guess in `our-guesses.csv`, as the
  [stats page](https://diykorey.github.io/fortuneteller/predicts/stats/) already publishes:
  - *By day:* a panel per day, newest first, headed "*n* guesses · *r* came true · *w* did not ·
    *o* still open", where *n* = *r* + *w* + *o*; its guesses load when it opens.
  - *By market:* each market's *thread*, its guesses by the day made, then by span; each marked
    *said* (the first), *held* (the same way as the guess just before it in the thread, whatever
    the span) or *changed to*; every guess with its own grade.
  - A checked guess says **what happened**, from its stored closes: "we said down; it went up
    0.2%, from 24,089.6 to 24,129.5" (the change to one decimal, the closes as stored). The
    model's reading of why is a later step's.
- **One file per day.** `scoreboard` (the evening job's page writer) also writes
  `docs/predicts/days/<date>.json`, that day's ledger rows with the fields History shows.
- **Stats keeps the kinds apart.** A *kind* here is one source of predictions: news guesses,
  grounded guesses (each a `guesser` in the ledger; a guesser added later is its own kind),
  stated forecasts, the food basket, release-day calls. For each, four counts: *in all*, *still
  open* (not yet graded), *came true*, *did not*; in all = the other three added. Where the kind
  has base rates (the guesses), beside them: "a plain guess, the way the market usually goes,
  would have got about *x* of these *k* right", *x* the sum of the checked guesses' base rates,
  to one decimal; the others show their four counts alone. Under 30 checked, the kind adds "too
  few to judge". The [day-by-day](day-by-day.md) charts move into this tab.

## The rule, fixed before anything is built

Written 2026-12-04. The step measures nothing; these are what the page must pass.

- **Every market is in its right region**, tested against the table below: each market in
  `our-guesses.csv`, `front.csv`, `forecasts.csv` and the scoreboard is in the table, and the
  page puts it under that region and no other.
- **Nothing is added up across kinds**, tested: no count or chart on Stats sums two kinds.
- **A wrong guess is never hidden:** a thread or a day shows every guess in it, and none carries
  one grade for all its guesses. Tested on a fixture with a wrong guess among right ones.
- **"Too few to judge" under 30 checked**, tested at 29 and 30.
- **The words pass a reader:** one fresh reader with no finance background, given the page at
  390 px, answers four questions: what each tab is for; what the first card says will happen,
  and by when; what "still open" means; on Stats, whether we did better than a plain guess. It
  passes when all four answers match the page.
- **Nothing is cut off:** at 390, 720 and 1280 px, light and dark, the page's `scrollWidth`
  equals its `clientWidth` on each tab.
- **Expected outcome:** all six pass, the reader's first time or after one round of fixes.

## What this step does not do

- No new guess, grade, market or model; no change to how guesses are made or approved.
- No "our reading" text; it is a later step if the owner wants it.

## The steps

| # | Step | Done when |
| --- | --- | --- |
| 1 | The page, the chips, Today | Tests: the region table against every market in the four files; the card pick on a fixture (the latest day's approved, open cards of the region in file order, at most four, the rest counted); the empty-region line; the address parsed, an unknown one opening `#all-today`; *This year* filtered by region. The page built from the real files, its widths measured, the reader's four answers in Results, the owner's approval. |
| 2 | History | Tests: a day file holds exactly that day's ledger rows; the day heading's counts add up; a thread's said / held / changed to on a fixture; a wrong guess shown in its thread and day; "what happened" worded and rounded as above. The real day files written; widths measured. |
| 3 | Stats | Tests: each kind's four counts and base-rate sum on a fixture; no sum across kinds; "too few to judge" at 29 and 30. On the built page, each kind's counts against a count made apart, by `grep`, from its own file (*amended 2026-12-04, before step 3 was measured:* by a short Python script reading each file, kept in the evidence, as the ledger's fields hold line breaks). The old stats page linking to the tab. |

## Results

**Step 1, 2026-12-04: the page, the chips, Today.** Built and tested (`uv run pytest
tests/test_predicts.py`): the code's region table equals the one above, market by market, 39 of
them, and every market in the four files has one; Today's pick, the empty region's line, the
address and the basket's regions each pass on fixtures. On the page built from 2026-12-03's data,
every tab under All, the United States and Japan, at 390, 720 and 1280 px, light and dark: 54
measured, none wider than its frame. The reader: three of the four answers right; the fourth,
whether we did better than a plain guess, cannot be answered until step 3 builds Stats. Three
things the reader found were fixed. Evidence: [`new-page-step1.txt`](new-page-step1.txt). The
owner approved the built page's words 2026-12-04.

**Step 2, 2026-12-04: History.** Built and tested (`uv run pytest tests/test_predicts.py`): a
day file holds exactly its day's rows; a day's heading counts add up under each region; a thread
marks said, held and changed to whatever the span; "what happened" is worded and rounded as above
(including under 0.1% and no move); a wrong guess among right ones shows in its day and its
thread. On the real ledger, 195 guesses over 12 days: History by day and by market under All, the
United States and Japan, at 390, 720 and 1280 px, light and dark, 36 measured, none wider than its
frame; one day, one thread and each region's total match the ledger by hand. Evidence:
[`new-page-step2.txt`](new-page-step2.txt). The owner approved the words 2026-12-04.

**Step 3, 2026-12-04: Stats.** Built and tested (`uv run pytest tests/test_predicts.py`): each
kind's four counts and base-rate sum by region on fixtures, in all being the other three added; a
kind's rows its own, the void left out, no count summing two kinds; "too few to judge" at 29 and
not at 30; each kind's counts in Chrome at 390, 720 and 1280 px, light and dark. On the real
files, every kind's counts under All, and the live calls' under the United States, equal a count
made apart from each file (by the script in the evidence file, not `grep`: the ledger's fields
hold line breaks). The charts draw each kind in its own section from its own rows
(`tests/test_day_by_day.py`), so none sums two kinds. The day-by-day charts moved into the tab; the old
stats page links to it. The reader, on all three tabs: four of four answers right, the fourth
being "too few to judge yet", as the page says. Evidence:
[`new-page-step3.txt`](new-page-step3.txt).

**The final page, 2026-12-04**, built from 2026-12-03's data after every fix above: every region,
every tab and both History views, at 390, 720 and 1280 px, light and dark, 240 measured, none
wider than its frame (`new-page-step3.txt` holds the command). A fresh reader on its three tabs:
four of four right, the fourth being "can't tell: one checked, too few to judge", as the page
says. It still found the kind names alike, a near-empty chart, and the chart tables' "The
numbers" headings unclear; those are left for the owner.

**Verdict:** all six bars pass: every market in its region, no sum across kinds, no wrong guess
hidden, "too few to judge" under 30, the reader's four answers, no sideways scroll. Not quite as
expected on the reader: the full page was read three times, with fixes after the first two, one
round more than the expected outcome allowed. The owner approved steps 1 and 2's words
2026-12-04, and left step 3's to a choice among options, made 2026-12-04: the kinds named Quick
guesses from the news, Guesses checked against the past, Long-run forecasts, Food prices and
Report-day calls; "Of the k we could check, we got r right. Always guessing the market's usual way
would have got about x right."; "Too early to tell: k checked, 30 needed."; Today's date line
"*day*: our picks of the day. All *n* guesses are under History."; "Show *m* more"; the chart
tables under "Show the numbers in a table", and a note under a mostly empty chart. Remeasured
after: 240 views, none wider than its frame.

**In plain words:** the new page has its countries and its tabs. Today shows the guesses we
chose, four at a time; History every guess we made, by day or by market, with its grade once
checked (one of 195 so far); Stats each kind's counts kept apart, and for the guesses what a plain
guess would have scored. Every kind is still too few to judge.

## How you know it is right

- **By hand:** on the built page, under three regions (All, United States, Japan): one day's
  panel against its rows in `our-guesses.csv`; one thread against the same; Today's cards
  against `front.csv`.
- **A misfiled market would show:** the region test fails, since it compares with the table,
  not just "some region".
- **A misleading total would show:** the no-sum test, the counts made apart from each file, and the
  reader's fourth answer.

## Technical details

- **The region table** (by symbol, as in `data/seed/instruments.csv`):
  - World markets: `BTC`, `ETH`, `GC / XAU`, `BRN`, `KC`, `CORN`, `WEAT`, `SOYB`
  - United States: `SPY / ES`, `COMP`, `UST10Y / ZN`, `UST5Y / ZF`, `UST2Y / ZT`, `DXY`, `VIX`,
    `T5YIE`, `ITA`, `ITB`, `XLE`, `XLU`, `UGA`, `UNG`, `COIN`, `ALL`, `US home prices`
  - Euro area: `EURUSD`, `SX5E`, `SXXP` · Germany: `DAX` · United Kingdom: `GBPUSD`, `UKX`
  - Canada: `USDCAD`, `TSX` · Switzerland: `USDCHF`, `SMI` · China: `USDCNY`, `SHCOMP`
  - Japan: `USDJPY`, `NKY`
  - The food basket by its country's part (US, UK, Canada, Germany, Switzerland, China).
- **A day file:** a JSON array, one object per ledger row of that day: `market`, `horizon`,
  `direction`, `first`, `last`, `statement`, `reasoning`, `guesser`, `grade`, `move`,
  `base_rate`.
- **Files:** `src/fortuneteller/predicts.html` rewritten; `scoreboard` writes
  `docs/predicts/days/*.json`; `stats.html`'s charts move into the Stats tab.
- **Evidence:** `docs/steps/new-page-step1.txt` (widths, the reader's answers), one per step.
