# The 30-year mortgage rate after Fed decisions

> Step 84 of the [Roadmap](../roadmap.md), the second of six domains viewers feel, chosen
> 2026-12-04 by the owner ([why](../decisions.md#2026-12-04-six-domains-viewers-feel-after-open-prices-and-china-by-the-owner)).
> Terms are in the [Glossary](../glossary.md): *span*, *base rate*, *kind*, *cycle*, *placebo*,
> *holds*, *key reading*, the four answers.

## The goal

**In plain words:** when the Fed cuts, holds or hikes, what did the rate on a 30-year home loan do
over the next week, month, quarter and year? It is what a borrower feels, where the project so far
reached it only through stand-ins such as homebuilders' shares.

At the end: `fortuneteller follows --mortgage` prints, in one table, [part 1](what-follows.md)'s rows
for the week and the month and [part 2](what-follows-long.md)'s for the quarter and the year, on
the mortgage rate alone, its columns those of `follows` today, and the US part of the predictions page says in one line what followed.

## The way to reach it

- **The source.** Freddie Mac's weekly 30-year fixed rate, FRED `MORTGAGE30US`, asked of FRED's
  API with the project's free FRED key each run, as the page's US home prices are
  ([step 48](stated-forecasts.md)); it is not kept in the project's database.
- **What makes it hard: a weekly reading in daily machinery.** `follows` counts its spans in closes
  and calls two closes more than 4 days apart a hole, so every weekly pair would be a hole. For
  this series alone: spans of 1, 4, 13 and 52 readings for the week, month, quarter and year, and a
  hole when two readings are more than 10 days apart (a week missed).
- **Which days a reading covers.** Freddie Mac publishes on Thursday the average of a week ending
  the Wednesday before: until its change of 3 November 2022, its survey of lenders from Monday to
  Wednesday; since, the applications from the Thursday before to the Wednesday
  ([about the survey](https://freddiemac.com/pmms/about-pmms);
  [the 2022 change](https://freddiemac.com/research/insight/20221103-freddie-macs-newly-enhanced-mortgage-rate-survey)).
  FRED dates each reading by its release day, a Wednesday in a week whose Thursday is a holiday.
  - A decision on day *D*'s **key reading** is the first reading dated after *D*, on any weekday,
    scheduled or not; its spans run from it to the reading 1, 4, 13 or 52 later.
  - For a Wednesday decision, as nearly all scheduled ones since 1994 are, the key reading's week
    ends on *D* itself, the decision at 2 pm its last afternoon. For any other day, its week ends
    1 to 6 days after *D*: those days' reaction falls in the key reading, not in the spans, so it
    is missed, never counted twice. Results prints how many decisions fall on each weekday.
- **Part 1 and part 2 unchanged, counted in readings:** the Fed's kinds from FRED's target rate;
  the non-overlap rule; the base, every span of that length keyed on or after the kind's first
  kept key reading, and its cut; the answer; the walk-forward and its bars; over the quarter and
  the year, each cycle also counted once. Only the placebo's shift needs a weekly size: part 1
  moves each key by 10 closes, or the span's length if longer; here by 2 readings (two weeks, as
  10 closes are), or the span's length if longer. A move is in basis points, as the 10-year
  yield's (`bps`).
- **The drift.** The rate fell over most of 1994 to 2021 and rose after, so most spans of a period
  went one way whatever the Fed did. The base rate and the placebo are the guard.
- **Seen before this rule was written:** the series' first and last dates and count (1971-04-02 to
  2026-12-03, 2,906 readings) and the store's Fed decisions (276, 1994-02-04 to 2026-10-28). No
  move was measured. Generally known, and stated so: mortgage rates rose for months after the
  Fed's cut of September 2024.

## The rule, fixed before anything is measured

Written 2026-12-05.

- **The bars:** part 1's and part 2's, unchanged; a cell holds only by them.
- **Expected outcome.** Arithmetic first, not a finding: over the quarter and the year, cuts and
  hikes come from 6 and 7 cycles on the store of 2026-11-12 ([part 2](what-follows-long.md)),
  under 10, so at best *too few cycles*; only holds can answer there. Over the year, at most one
  kept decision in 52 readings, so at most 32 kept in 1994 to 2025 across all kinds, too few for
  30 graded walk-forward after the first answers: no year cell holds. The guesses, not
  arithmetic: on the week and the month, holds can reach 30 graded, but none holds walk-forward;
  holds answer *down* over the year, marked *the period* by the placebo, from the long fall to
  2021; and no more answers than the chance line plus 2, the glossary's reading of chance.
- **If the outcome differs,** Results says so plainly and the page states what the code gives.

## The steps

| # | Step | Done when |
| --- | --- | --- |
| 1 | The table | Tests with made-up weekly readings: the key reading is the first dated after a Wednesday decision, a Tuesday one and a Friday (unscheduled) one; spans of 1, 4, 13 and 52 readings; a 14-day gap a hole and a 7-day one not; a Thursday-holiday reading dated Wednesday kept. `follows fomc --mortgage` prints every kind and span, its counts, base, answer, chance line, placebo and walk-forward. A recount, `mortgage_recount.py`, reads the same FRED reply with its own code and prints each decision's day, weekday, key reading and each span's end reading and move; `diff` of its lines against the code's per-decision lines (`follows --mortgage --each`) prints nothing; both in the evidence, `docs/steps/mortgage-after-fed.txt`. Six decisions' key readings read by hand off FRED's page for the series: 1994-02-04 (a Friday), 2008-01-22 (a Tuesday, unscheduled), 2008-01-30, 2020-03-15 (a Sunday, unscheduled), 2024-09-18 and 2026-10-28. Results, status, changelog and roadmap in the same change. |
| 2 | The page | The US part of the predictions page gains one line on the mortgage rate after Fed decisions, saying, from Results, what holds or that nothing does, with its counts. At 390 and 1280 px, light and dark, no overflow; a fresh no-finance reader, given the line, says whether the Fed's decisions told what the mortgage rate did next as the line says, and why; the owner approves the words, printed in full. |

## How you know it is right

- **A key reading from after the move.** Taking the reading after the key as the key would drop the
  first week's move; the recount finds each key by the rule above, and the hand check reads five.
- **Every span a hole.** With the daily gap rule, every span would be left out and the table would
  print *too few* everywhere; the test of a 7-day gap not being a hole catches it.
- **A trend taken for the Fed.** A *down* after holds over the year must be marked *the period* by
  the placebo; it is in the expected outcome so it is not read as a finding.
- **Rates read as prices.** The move is in basis points, as the 10-year yield's; the recount
  prints the readings, so a move in percent of the rate would show.
- **A daily constant left in.** A placebo shifted by 10 readings, or a base starting in 1971, would
  pass the window tests; a test with made-up readings checks the shift of 2 and the base's first
  span.

## What this step does not do

- No call on the mortgage rate, live or on the page: if a cell holds, a later step decides.
- No other loan, no other country, no other event.
- No store row, no `instruments.csv` row: the series is fetched each run.

## Technical details

- `study.py`: the weekly spans, gap and placebo shift for this one series beside `SPANS` and
  `LONG_SPANS`; the key reading. `__main__.py`: `follows --mortgage`, with `--event fomc` only and
  without `--long` or `--after-the-day`, else refused as `--long` is; `--each` adds a line per
  decision. The glossary's *span* gains the weekly lengths.
- Tests in `tests/test_mortgage_after_fed.py`.

## Results

Not yet measured.
