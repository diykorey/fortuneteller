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
  *Amended 2026-12-17, by the owner* ([why](../decisions.md#2026-12-17-all-kinds-counted-together-by-day-with-no-shared-score-by-the-owner)):
  a first choice, *All together*, on which the switch opens, adds every kind's rows and the oil
  expert's guesses (`guesser` = `oil`, which have no charts of their own) by the day made. It has
  chart 1 alone: the kinds are counted together, never scored together.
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
- **Expected outcome, written first,** from the files on `main` at 785d9f2 (2026-11-30). The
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

**Step 1, 2026-11-30: built; every day's bar and points equal the files.** Numbers below are
printed by the recount in [`day-by-day-step1.txt`](day-by-day-step1.txt), which names its
commands and holds both scripts: the page is rendered from `main` at 4e49a64 as the evening's
`write_stats` would write it, and each kind is counted again straight from its CSV, not by
`day_by_day`, then compared day by day with the page's tables.

- **Tests** (`uv run pytest tests/test_day_by_day.py`, 3 passed): one places 7 rows on their
  `stated` and `last` days, not their `first`, with a void and a waiting row; one checks that a
  kind with no rows prints *None yet* and no chart; one checks the switch and a point's hover.
- **Counts: met.** For all five kinds, every day's three bar parts and every decided day's two
  points equal the recount ("all equal"). News: 88 rows on 9 days made, 1 *did not* (made
  2026-11-22) and 87 waiting; 1 day decided, 2026-11-27, 0 of 1. Grounded: 51 waiting on 8 days.
  Stated forecasts: 3 waiting, made 2026-11-21. Food basket: *None yet*. Live calls: 3 days,
  points 1 of 2, then 1 of 3 and 3 of 6 so far; 1 void left out.
- **Expected outcome: right for every kind.** It was written from 785d9f2; 4e49a64 adds
  2026-11-30's evening, 17 news guesses and 4 grounded, all waiting, as the outcome allowed.
  Without that day, news is 71 with 1 *did not* and grounded 47, as expected; stated forecasts
  3; food basket none; live calls 3 and 3 with 1 void.
- **How you know it is right:** the news bars recounted from the CSV, day by day: equal. The
  live calls checked one by one against the scoreboard's grades (listed in the record): equal.
- **Not judged here, no bar was set:** the colours. Told apart by more than colour, as the rule
  asks: a legend, a gap between bands and a table. Beyond that, the chart rules' validator was
  run (record's last lines): blue and orange pass its colour-blind check (26.6 light, 27.5 dark;
  its floor is 8); the list's green and orange fail it (3.6), so they are not used. The page was
  also looked at once in a 390 px frame; the width, light and dark checks are step 2's bar.

**Step 2, 2026-11-30: the words; the page waits for the evening job.** Two fresh readers with no
financial training were each shown a 390 px screenshot of *Live calls* and the section's HTML.
- **First reader:** said what the 11-10 bar means (3 made, 2 came true, 1 did not) and what its
  dot means (2 of 3 that day, the line 3 of 6 so far): right. It found "void", "live calls",
  "decided" and the bare legend unclear.
- **Changes:** the words were changed. Each kind got a line saying what it is, void became "could
  not be judged fairly", "decided" became "the outcome was known", and the intro now says the
  charts sort the same predictions two ways.
- **Second reader:** asked again once, it read the bar and the dot right. Its legend wording was
  taken, and a line saying why live calls show the same days in both charts was added. Its wish
  for a note on tiny numbers was not taken, because the table shows the counts.
- **Owner:** approved the words, printed in full in the console, on 2026-11-30.
- **Published page, 2026-12-01: met.** The evening job published it at 01:38 EET (#514). A copy
  of https://diykorey.github.io/fortuneteller/predicts/stats/ was framed at 390 px and 1280 px.
  Light and dark were checked, with each of the five kinds switched on in turn. In every case the
  page's scroll width equals its width (375 and 1265 inside the frames) and no element of the
  section runs past the edge. Step 66 is done.

**All together, 2026-12-17: built, as the amendment above says.** On the files of 2026-12-16's evening
the chart holds 28 days: 19 came true, 12 did not, 658 waiting, 2 void left out; 2026-12-16 has the
most, 91. Each day's three counts equal a recount from the three CSVs and the scoreboard's
`data.json` by separate code. Test: `test_all_together_counts_every_kind_by_the_day_made_and_gives_no_score`.
- **The reader:** one fresh reader with no financial training, given the English words, said what the
  bar of 12-16 means and why there is no shared score: right. Unclear to it: which button is the
  "tested forecast", and "report-day calls"; left, as the kinds' names are unchanged here.
- **Owner:** approved the words, printed in full in the console, on 2026-12-17; written in the eight
  other languages, read by no reader.
