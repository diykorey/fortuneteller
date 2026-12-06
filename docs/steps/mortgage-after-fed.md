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
  first week's move; the recount finds each key by the rule above, and the hand check reads six (*amended 2026-12-05*: five before, six named in step 1).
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

Step 1 measured 2026-12-05 ([evidence](mortgage-after-fed.txt): the table and each decision's
lines by `follows --mortgage --each`, section 1; the recount by `mortgage_recount.py` and the
weekdays, section 2; six decisions by hand off FRED, section 3; the tests, section 4). Step 2, the
page, done 2026-12-06: the US part's section *Mortgage rates after the Fed*, a fixed text in
`predicts.html` shown under the United States and All; at 390 and 1280 px in light mode no
overflow, hidden under Germany; a fresh no-finance reader answered rightly that the decisions did
not tell what the rate did next, and the gaps they named (usual against what, no counts for cuts
and raises, why 1 in 100) were fixed in the words; the owner approved the words.

**In plain words:** after the Fed cut, held or hiked, the 30-year mortgage rate went up, stayed
about the same or went down over the next week, month, quarter and year in shares no test can tell from those of any span of
that length. No kind of decision and no span gives an answer: every cell is *can't say* or *too
few*. The closest, holds over a week (184 decisions: 41 up, 69 about the same, 74 down), leans
*down*: 74 of the 115 that moved went down, where about 0.55 of the moved base spans did; the
chance of 74 or more is 0.023, short of the 0.01 an answer needs.

| Kind | Week | Month | Quarter | Year |
| --- | --- | --- | --- | --- |
| Cut (40) | can't say, 40 kept | can't say, 32 | can't say, 13; 6 cycles, too few | too few, 3 |
| Hold (184) | can't say, 184 | can't say, 181 | can't say, 82; 27 cycles, can't say | can't say, 20; 13 cycles |
| Hike (52) | can't say, 52 | can't say, 52 | can't say, 19; 5 cycles, too few | too few, 8 |

- **Arithmetic, as written first:** cuts and hikes over the quarter and the year are *too few
  cycles* (6, 2, 5 and 6 cycles among their kept decisions, all under 10); no year cell reaches 30
  graded walk-forward. Both hold.
- **The guesses:** nothing holds walk-forward on the week or the month, as expected. That holds
  could reach 30 graded there was wrong: no cell is graded at all, as no answer as of any decision
  passes 0.01. Holds
  do **not** answer *down* over the year: 20 kept, 5 up, 6 the same, 9 down, chance 0.45, *can't
  say*; the expected outcome was wrong there. Answers on all history: 0, against 0.3 by chance,
  within the chance line plus 2.
- **No hole:** every cell has 0 holes: no decision's span crosses a gap of more than 10 days.
- **The key reading:** 170 of 276 decisions are on a Wednesday, 88 on a Tuesday, 9 on a
  Thursday, 4 on a Friday, 3 on a Monday and 2 on a Sunday (section 2). For the 106 not on a
  Wednesday, the key reading's week runs past the decision, so the first days of the reaction are
  inside it and missed, not counted.
- **The recount** equals the code's per-decision lines for all 276 decisions, the kind aside
  (section 2); the six read by hand off FRED equal them (section 3).
- **Tests:** `tests/test_mortgage_after_fed.py`, 6 tests, by name in section 4: the key reading
  for a Wednesday, Tuesday, Friday and Thursday decision; a decision's day read in New York; the
  week from the key reading and the base from the first key on; a 14-day gap a hole and a
  Wednesday-dated holiday reading not; the spans of 1, 4, 13 and 52 readings with a gap of 10 days
  and a placebo shift of 2, cycles over the quarter and the year only; `--mortgage` with `--long`
  refused.
