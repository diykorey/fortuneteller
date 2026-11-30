# Day by day

> Step 66 of the [Roadmap](../roadmap.md#next-steps-in-order), asked for 2026-11-30 by the owner:
> "We need page with stats where we could see diagram with stats per day correct predictions
> failed and in progress. And another diagram curve that show changes from day to day
> correctnest and not of predictions" ([Decisions](../decisions.md)). It adds to the stats page
> of [guesses against the base rate](guesses-vs-base-rate.md). Terms are in the
> [Glossary](../glossary.md).

## The goal

**In plain words:** two pictures of how our predictions are doing. The first shows, for each day
we made predictions, how many came true, how many did not, and how many are still waiting. The
second is a line that shows, day by day, what share of the predictions decided that day came true,
and what share of all those decided so far did.

When this step is done, the [stats page](https://diykorey.github.io/fortuneteller/predicts/stats/)
opens with a section, *Day by day*, holding both charts and a switch between the kinds of
prediction. The evening job redraws it with the rest of the page. This step measures nothing new:
it draws grades that are already kept.

## The way to reach it

- **The kinds, never added together.** The project scores its guesses apart from its tested
  forecasts (CLAUDE.md), so each kind is its own pair of charts, chosen by the switch:
  1. *News guesses*: rows of `docs/predicts/our-guesses.csv` with `guesser` = `news`;
  2. *Grounded guesses*: the same file, `guesser` = `grounded`;
  3. *Stated forecasts*: `docs/predicts/forecasts.csv`;
  4. *Food basket*: `docs/predicts/basket.csv` ([step 65](food-basket.md));
  5. *Live calls*: the rows of `data/calls.csv` with a direction. The scoreboard's grade maps
     *right* to came true, *wrong* to did not and *waiting* to still waiting; *void* is left out.
     A silent or small row has no direction and is not a prediction.

  The switch opens on news guesses, the kind with the most rows.
- **Chart 1, bars by the day made.** One bar per day a prediction was made: its `stated` day (a
  live call's release day). Stacked: *came true*, *did not*, *still waiting* (no grade yet). A
  row whose grade is `void`, the files' word for one that cannot be graded, is left out and
  counted in a line under the chart. Weekend rows count like any other.
- **Chart 2, lines by the day decided.** A prediction is decided on its last day (`last`; a live
  call on its release day), when that day's close settles it. The day is the one written in the
  row, a weekend or holiday included. Each day on which at least one
  prediction of the kind was decided and graded gets two points: the share of that day's
  predictions that came true, and the share of all predictions decided up to that day. A day with
  none decided has no point. Each point shows its counts on hover or tap: "*3 of 5 came true*".
- **Drawn on the evening, no new package.** The charts are inline SVG written by
  `write_stats`, from the same rows the page's tables read. The switch is a few lines of plain
  script; with script off, all five pairs show one under the other. Colours follow the page's
  light and dark themes, with *came true*, *did not* and *still waiting* told apart by more than
  colour (a label on each band's legend and its order in the stack).

## The rule, fixed before anything is measured

- **Counts:** for every kind and every day, the bar's three parts equal that day's rows by grade,
  void left out, and each day's two points equal that day's and the running *came true* of the
  rows decided by then.
- **Expected outcome, written first,** from the files on `main` at 9b84952 (2026-11-30). The
  evening's new rows add to them.
  - News guesses: 71 made from 2026-11-22 to 2026-11-29; 1 *did not*, 70 still waiting; the line
    a single day at 0%.
  - Grounded guesses: 47 made from 2026-11-23 to 2026-11-29, all still waiting, no line.
  - Stated forecasts: 3 still waiting, no line.
  - Food basket: none, or 1 still waiting (potato chips) once [step 65](food-basket.md)'s first
    evening has run.
  - Live calls: 6 with a grade, 3 came true and 3 did not, 1 void left out.
  - The charts say little before mid-December, when the first week- and month-long guesses end.

## The steps

| # | Step | Done when |
| --- | --- | --- |
| 1 | `write_stats` draws the two charts per kind, and the switch | Tests, on a made-up ledger of 3 days made and 3 days decided with void, waiting and graded rows: each day's bar parts and each day's two points equal the rows of that day; a row is placed on its `stated` and its `last` day, not its `first`; a kind with no rows prints "*None yet*" and no chart |
| 2 | The page published by the evening job, `docs/predicts/stats/index.html` | At 390 px and 1280 px wide, light and dark, no text cut off and no sideways scroll; a fresh reader with no financial training, shown the page, says what one bar and one point mean, both right, or the words are changed and asked again once; the owner approves the words, printed in full in the console |

## Results

**Step 1, 2026-11-30: built; the counts equal the files.** The three tests of step 1 pass
(`pytest tests/test_day_by_day.py`). The page, rendered from the files on `main` at 6926c8d
(which adds 2026-11-30's guesses to 9b84952's), was totalled from its own tables against the
files' rows:

- News guesses: 88 rows on 9 days made; 1 *did not*, 87 still waiting; one day decided,
  2026-11-27, at 0%. Grounded guesses: 51, all waiting, none decided. Stated forecasts: 3
  waiting. Live calls: 3 came true and 3 did not on 3 days, 1 void left out. Food basket: *None
  yet*, as step 65 had not yet had an evening.
- Against the expected outcome: *right* for every kind. The news and grounded counts are higher because the files gained 2026-11-30's guesses, as the expected outcome allowed.
- The colours were checked with the chart rules' validator: came true blue and did not orange
  pass the colour-blind check in light and dark (worst separation 26.6 and 27.5, against a floor
  of 8); green and orange, the list's colours, failed it (3.6), so the charts do not use them.
  Each band also has its label in the legend and its numbers in a table.
- Seen at 390 px (a frame of that width) and at desktop width: no sideways scroll; the axis
  labels were enlarged after the first look, when they were too small to read on a phone.

## How you know it is right

- The news guesses' bars on the first evening are recounted by hand from `our-guesses.csv`, a
  day at a time.
- The live calls' six graded rows are checked one by one against the scoreboard's grade.

## What this step does not do

No new grading: every grade comes from where it is made today. No chart mixing kinds, no chart by
market or tag (the tables below keep those), and no other page.

## Technical details

- **Code:** `write_stats` in `src/fortuneteller/__main__.py` and the template `stats.html`; the
  live calls' grades as the scoreboard computes them.
- **Docs:** this spec, roadmap row 66, status, the changelog, the Glossary (*day made*, *day
  decided*) and [Decisions](../decisions.md).
