# The unemployment rate after layoff filings

> Step 93 of the [Roadmap](../roadmap.md), the fifth of six domains viewers feel, chosen
> 2026-12-04 by the owner ([why](../decisions.md#2026-12-04-six-domains-viewers-feel-after-open-prices-and-china-by-the-owner));
> its source chosen 2026-12-08 by the owner
> ([why](../decisions.md#2026-12-08-layoff-news-from-companies-own-filings-by-the-owner)).
> Terms are in the [Glossary](../glossary.md): *8-K / EDGAR*, *Item 2.05*, *span*, *base rate*,
> *kind*, *cycle*, *placebo*, *holds*, *key reading*, *hole*, the four answers.

## The goal

**In plain words:** in a month when more US companies than a year before filed that they will
cut jobs or close sites, did the unemployment rate go up over the next month, quarter or year?
It is the question a worker asks on reading of layoffs.

At the end: `fortuneteller follows --event layoffs` prints, in one table, [part 1](what-follows.md)'s
rows for the month and [part 2](what-follows-long.md)'s for the quarter and the year, on the US
unemployment rate alone, its columns those of `follows` today; the predictions page's Studies tab,
under the United States and All (the region chip that shows every region), says in one section what followed.

## The way to reach it

- **The filings.** A US-listed company files an 8-K under **Item 2.05** within four business days
  of committing to an exit or disposal plan, such as cutting jobs or closing a site, when it
  expects material costs; the item began on 2004-08-23 (the SEC's rule 33-8400, effective that
  day). The filings are read from EDGAR's
  full-text search (`efts.sec.gov/LATEST/search-index`), the phrase `"Item 2.05"` and form 8-K,
  one calendar month a query, 100 hits a page, one request a second.
  - **What is counted:** a filing whose own `items` field lists `2.05`, whatever its text says
    (the September 2004 probe had 97 hits for the phrase, 70 listing the item); form `8-K` only,
    not `8-K/A`; one per accession number, as a filing matches through several documents; dated
    by its `file_date`.
  - **Why the phrase:** the search refuses a query without text, so a filing whose text never
    writes "Item 2.05" is missed. The check below measures how many.
  - `scripts/layoff_filings.py` writes them, one row a filing (`accession`, `file_date`, `cik`),
    to `data/seed/layoff_filings.csv`, registered as the other seeds are. The client names itself
    `research-client admin@example.com`, as the project's other EDGAR scripts do; if the SEC
    refuses it, the owner is asked, and no personal address is sent.
- **The kind of a month** *M*, from 2005-09 (the first whose month a year earlier is whole):
  - *more* when its count is at least 1.25 times that of *M* − 12, *fewer* when at most 0.8
    times, else *as many*; a month whose *M* − 12 has no filing is left out.
  - **Why a year earlier:** filings bunch at year's end and in results seasons, and the number of
    listed companies shrank over twenty years; a month against the same month a year before
    removes both, where a trailing average would flag most Januaries.
- **The market: the US unemployment rate**, BLS's monthly rate, seasonally adjusted, FRED
  `UNRATE`, asked of FRED's API with the project's free key each run, as
  [step 84](mortgage-after-fed.md)'s rate is; not kept in the database. A move is in percentage
  points, the rate's own tenths.
- **Which reading is the key.** The rate for a month is surveyed in the week holding its 12th and
  published early the next month. A month's kind is known when it ends, before its own rate is
  out. **The key reading of *M* is the rate for *M* − 1**, the last surveyed before *M*'s first
  filing; its spans run 1, 3 and 12 readings on, to the rates for *M*, *M* + 2 and *M* + 11.
  Filings after the 12th of *M* can move the rate only from *M* + 1 on: the month's span misses
  them, the quarter's and the year's hold them.
- **Part 1 and part 2 unchanged, counted in monthly readings:** the non-overlap rule; the base,
  every span of that length keyed on or after the kind's first kept key reading, and its cut
  (*about the same* is a move under the lower third of the base's absolute moves, or zero); the
  answer; the walk-forward and its bars; over the quarter and the year, each cycle also counted
  once.
  - **A hole:** a span any of whose months has no reading. BLS published no rate for October 2025,
    in the government's shutdown; FRED gives it as ".".
  - **The placebo** moves each key by 1 reading earlier and 1 later, or the span's length if
    longer (3, 12), so a placebo span shares no move with the real one. Every month has a kind,
    so a placebo key landing on another month is not skipped, as part 1's landing on a decision
    is; the moved span keeps its month's kind.
  - **A cycle** is a run of consecutive months of one kind.
  - The glossary's *span*, *key reading*, *hole* and *placebo* gain these monthly sizes.
- **The period.** *More* months bunch in 2008–09 and 2020, when the rate rose; the placebo and the
  cycles are the guard, as for the Fed's cuts.
- **Seen before this rule was written:** the 8-K counts of two months by the probe (November 2008,
  96 hits for the phrase, 95 listing the item; October 2025, 21 and 21) and the September 2004
  one above; the rate's first and last month asked for and its missing month (2004-01 to 2026-11,
  275 readings, October 2025 missing). No move was measured. Generally known, and stated so: the
  rate rose from about 5% to 10% in 2008–09 and jumped in April 2020.

## The rule, fixed before anything is measured

Written 2026-12-08.

- **The bars,** part 1's and part 2's, unchanged: an answer needs a chance under 0.01 and at
  least 10 events (else *too few*); a cell is answered walk-forward only with 10 earlier kept
  months; it holds with at least 30 graded, right on at least 60% and 10 points above their mean
  base rate, and a chance under 0.01 of as many right; over the quarter and the year an answer
  also stands counting each cycle once, with at least 10 cycles (else *too few cycles*).
- **Expected outcome.** Arithmetic first, not a finding: 255 months from 2005-09 to 2026-11 at
  most; on the month all but the two touching October 2025 kept, 253 across three kinds; on the
  quarter and the year, at most one kept span touches October 2025 each. Over the year, at most
  one kept span in 12 readings, about 21 across all kinds: no year cell reaches 30 graded. Over
  the quarter, about 85 kept across three kinds: 30 graded needs 40 kept of one kind (10 earlier
  before the first answer), nearly half, every one answered: none is expected to. The guesses,
  not arithmetic: *more* is between a fifth and a third of the months, in at least 10 cycles;
  *more* answers *up* on all history over the month and over the quarter, both marked *the
  period* by the placebo; no cell holds walk-forward; and no more answers than the chance line
  plus 2.
- **The count is complete enough:** of every Item 2.05 8-K that five companies filed, by their
  own filing lists on EDGAR (`data.sec.gov/submissions/CIK….json`), at least 95% are in the
  seed; else the step stops and Results says so. The five, chosen for layoffs in the news before
  their lists were read: Circuit City (CIK 104599), Ford (37996), General Motors (the old company
  40730 to 2009, the new 1467858 after), Intel (50863), Meta (1326801). Results prints how many
  each filed; under 10 across them, more companies are added by a dated amendment before the
  check is read.
- **If the outcome differs,** Results says so plainly and the page states what the code gives.

## The steps

| # | Step | Done when |
| --- | --- | --- |
| 1 | The table | Tests with made-up hits and readings: a hit without `2.05` in `items`, an `8-K/A` and a second document of one filing not counted; a month against a year earlier *more* at 1.25 times, *fewer* at 0.8, *as many* between, left out against zero; the key reading the rate for *M* − 1, spans of 1, 3 and 12 readings; a span over a "." a hole; the placebo moved by 1, 3 and 12; a run of *more* months one cycle. `layoff_filings.py` writes the seed and prints each month's count; `follows --event layoffs` prints every kind and span, its counts, base, answer, chance line, placebo and walk-forward, and `--each` a line per month (count, kind, key reading, each span's end reading and move). A recount, `layoffs_recount.py`, reads the seed and the same FRED reply with its own code and prints the per-month lines; `diff` against `--each` prints nothing. For every month, the hits fetched equal the total the search reports. The five companies' check, filing by filing, at least 95% found. Three months read by hand, each exactly equal: the count of 8-Ks listing Item 2.05 among the month's hits on EDGAR's search page, one per filing, and the two readings off FRED's page, for 2008-11, 2020-04 and 2023-01. The evidence holds the seed's count by year. All in the evidence, `docs/steps/unemployment-after-layoffs.txt`. Results, status, changelog and roadmap in the same change. |
| 2 | The page | The Studies tab, under the United States and All, gains a section on the unemployment rate after layoff filings, saying from Results what holds or that nothing does, with its counts. At 390, 720 and 1280 px, light and dark, `scrollWidth` equals `clientWidth`, measured as step 87 measured it; a fresh no-finance reader, given the section, says whether months of more layoff filings told what the rate did next and why, an answer right when it matches Results; the owner approves the words, printed in full. |

## How you know it is right

- **A filing counted twice, or one that is not a layoff.** Counting hits, not accession numbers,
  or the phrase, not the item, would inflate busy months; the tests feed both, and the recount
  reads the seed's rows.
- **Filings missed by the phrase or the pages.** The five companies' own lists, from 2004 to
  2026, catch a search that misses filings; 95% is the bar. A page lost in a busy month would
  make it *fewer*; the hits fetched must equal the total the search reports, month by month.
- **The search's coverage drifting by year.** It would make false *more* or *fewer* months; the
  recount shares the seed and cannot see it. The seed's count by year, in the evidence, is set
  beside the five companies' years; a year with none of their filings found is named in Results.
- **The season taken for layoffs.** A trailing average would make every January *more*; the test
  of the kinds is against a year earlier, and Results prints how many *more* months fall in each
  calendar month.
- **The rate's own month as the key.** Taking the rate for *M* as the key would drop the first
  half of *M*'s reaction and read a rate not yet published as known; the recount prints the key
  month beside each month, and the hand check reads three.
- **The shutdown's missing month read as zero.** A "." read as 0 would make a fall of 4 points
  and a rise; the test feeds one and checks the hole.
- **A trend taken for the filings.** *More* months bunch in two recessions; the placebo and the
  cycles must mark it, and it is in the expected outcome so it is not read as a finding.

## What this step does not do

- No call on the unemployment rate, live or on the page: if a cell holds, a later step decides.
- No other measure of layoffs (Challenger's counts, WARN notices, jobless claims), no job count
  read from a filing's text, no other country.
- No store row, no `instruments.csv` row: the rate is fetched each run.
- The rate is FRED's current vintage: BLS revises seasonal factors for five years each January,
  so a month's rate may differ by a tenth from what was first published; noted in
  [precision](../precision.md).

## Technical details

- `scripts/layoff_filings.py` (the search, its pages and the seed); `data/seed/layoff_filings.csv`
  registered in `tests/test_seed_data.py` and `data/seed/README.md`.
- `study.py`: the monthly kinds, key reading, spans of 1, 3 and 12, hole and placebo shift beside
  step 84's weekly ones. `__main__.py`: `follows --event layoffs`, its market the rate alone,
  refused with `--long`, `--mortgage` or `--pump`; `--each` adds a line per month.
- Tests in `tests/test_unemployment_after_layoffs.py`.

## Results

Step 1 measured 2026-12-08 ([evidence](unemployment-after-layoffs.txt): the seed by
`layoff_filings.py`, section 1; the table and each month's line by `follows --event layoffs
--each`, section 2; the recount by `layoffs_recount.py`, section 3; the seed by year, section 4;
the five companies by `company_check.py`, section 5; three months by hand, section 6; the kinds by
calendar month and their runs, section 7; the tests, section 8).

**In plain words:** in months with at least a quarter more filings by US companies that they
would cut jobs or close sites than in the same month a year before, the unemployment rate went
up, stayed the same or went down over the next month and quarter in shares no test can tell from
those of any month; over the year too few months were left to test. No kind and no span gives an
answer: every cell is *can't say* or *too few*. The closest, months of fewer filings over
the month (91 months: 7 up, 64 the same, 20 down), has a chance of 0.11, far from the 0.01 an
answer needs.

| Kind (months) | Month | Quarter | Year |
| --- | --- | --- | --- |
| More (68) | can't say, 68 kept: 13 up, 43 same, 12 down | can't say, 20; 14 cycles, can't say | too few, 5 |
| As many (94) | can't say, 94 | can't say, 33; 32 cycles, can't say | too few, 8 |
| Fewer (93) | can't say, 91 | can't say, 31; 24 cycles, can't say | too few, 8 |

- **Arithmetic, as written first:** 255 months, 2005-09 to 2026-11: 68 *more*, 94 *as many*, 93
  *fewer*, none without a kind. On the month, 253 kept and two holes, October and November 2025.
  Over the quarter 84 kept (20, 33, 31), over the year 21 (5, 8, 8): no cell reaches 30 graded,
  and none is graded at all, as no answer as of any month passes 0.01. The holes column counts
  every month whose span crosses October 2025, kept or not (4 over the quarter, 13 over the year),
  so it does not show how many kept spans touch it; the claim of at most one each is not checked.
- **The guesses:** *more* is 68 of 255 months, 27%, in 34 runs, within a fifth to a third and over
  10 cycles, as expected. *More* does **not** answer *up* over the month or the quarter: 13 up of
  68 (chance 0.14) and 4 of 20 (chance 0.23), *can't say*; the expected outcome was wrong there,
  so no placebo was needed. No cell holds, as expected. Answers on all history: 0, against 0.2 by
  chance, within the chance line plus 2.
- **The season:** *more* months fall in every calendar month, January to December 5, 5, 5, 6, 9,
  4, 4, 5, 6, 7, 7, 5, not bunched in January (section 7).
- **The years:** the seed's lowest year, 2021 (111 filings, against 269 in 2020 and 257 in 2022),
  stands behind the longest run of *more*: 15 of the 68 *more* months run unbroken from 2022-04
  to 2023-06, the 2022 ones against 2021's few filings (sections 4 and 7).
- **The count is complete enough:** of the five companies' 40 Item 2.05 8-Ks from 2004-09 to
  2026-11, 39 are in the seed, 97.5%, over the 95% bar: Circuit City 6 of 6, Ford 12 of 12,
  General Motors 9 of 9 and 8 of 8, Intel 4 of 5, Meta none filed. The one missed, Intel's of
  2025-04-24, is in none of the saved pages of hits (section 5). The window is the seed's months;
  Ford's of 2026-12-01 falls after them, and counted it would be 39 of 41, 95.1%. Years with none of their filings to check: 2011, 2014, 2022,
  2023 and 2026. The seed's count by year runs from 111 (2021) to 690 (2008) (section 4).
- **Every month's hits fetched equal** the total the search reported (section 1).
- **The recount** equals the code's per-month lines for all 255 months (section 3); the three months
  read by hand, counts and readings, equal them (section 6).
- **Found in the build:** the table's spans first ran from the rate for the month itself, one
  month late, while the per-month lines ran from the month before; in the first run, not kept in
  the evidence, the table's holes on the month (three) differed from the lines' (two), which
  showed it. The code was fixed to the rule as
  written, which did not change, with a test that a month's span holds the jump from the month
  before; the first run's table also had no answer.
- **Tests:** `tests/test_unemployment_after_layoffs.py`, 9 tests, by name in section 8.

Step 2, the page, done 2026-12-08 (section 9): the Studies tab's section *Unemployment after
layoff news*, a fixed text in `predicts.html`, shown under the United States and All. At 390, 720
and 1280 px, light and dark, the page's `scrollWidth` is at most its `clientWidth`. A fresh
no-finance reader answered rightly that months of more layoff news did not tell what the rate did
next; the points it found hard (the dates, the groups, the year, "barely moved", the bar) were
rewritten, and a second fresh reader answered the same. The owner approved the words.
