# The USDA's food forecasts, graded and shown

> Step 75 of the [Roadmap](../roadmap.md). The owner's choice of 2026-12-03, option 3 of four:
> grade the forecasts that [step 65](food-basket.md)'s step 3 found, then show them
> ([why](../decisions.md#2026-12-03-the-usdas-food-forecasts-graded-then-shown-by-the-owner)).
> Terms are in the [Glossary](../glossary.md): *ERS*, *Food Price Outlook*, *forecast range*,
> *prediction interval*.

## The goal

**In plain words:** each month the US Department of Agriculture forecasts how much food prices
will change this year and next. This step counts how often those forecasts came true, and puts
the latest ones on the predictions page with that count.

At the end: `fortuneteller usda-record` prints, for each of ERS's 22 food groups, how often its
forecast made a year ahead held the year's change; the US part of the page shows each group's
forecast for next year beside that record.

## The way to reach it

- **The files,** ERS's own, CSV, from the [Food Price Outlook](https://www.ers.usda.gov/data-products/food-price-outlook)
  page ([step 65's evidence](food-basket-step3.txt)):
  - *As first published* (`/media/6456/…previously-published-estimates.csv`), 2003-01 to 2023-08:
    1-point *forecast ranges* (a low and a high end), and from 2022-07 also *prediction intervals*.
  - *The historical series* (`/media/6464/historical-consumer-price-index-cpi-forecast-series.csv`),
    2002-07 to 2026-11: ERS's current method, a midpoint and a 95% *prediction interval*. Before
    2023 these are not what ERS published but what its current method would have said from the
    data then available (ERS's words on the page).
  - *What happened* (`/media/6462/annual-percent-changes-in-selected-consumer-price-indexes-1974-through-2025.csv`):
    each group's change of the yearly average on the year before, to 0.1 point, 1974 to 2025.
    ERS's forecasts are of the same thing, the change of the yearly average, to 0.1 point.
  - *The groups* match by name: a forecast file's name, with " & " read as " and ", must equal one
    of the 22 names of the changes file exactly; a name that matches none fails step 1.
  - *Read* means each row parsed into its group, the month and year it was made, the year it
    forecasts, and its low end, middle and high end (the middle only where the file gives one).
- **The forecast graded:** for each group and year, the first forecast made for that year, a year
  ahead: July of the year before (August 2006 for 2007 in the first file, which has no July 2006). Its range or interval
  *held* when its low end ≤ the year's change ≤ its high end. Later forecasts of the same year are
  not graded; they lean on months already seen.
  - *First file:* the forecast ranges of 2004 to 2023, 20 years. 2024's forecast has no range,
    only an interval, so it is left out.
  - *Second file:* the intervals of 2003 to 2025, 23 years. In 2023-09 ERS revised the whole
    series (to make its random draws repeatable, by its revision history), so only 2025's, made
    2024-07, was published as it stands; the other 22 years are the current method's worked out
    afterwards. This record is the method's, not ERS's published one, and is called so wherever
    it is shown.
- **The way:** each graded forecast's middle (the midpoint, or the range's middle) says up or
  down; it is *right* when the year went that way. Set beside it is the plain guess, as
  [step 65](food-basket.md) calls a year: the way most of the group's years from 1974 to the year
  before went. Food prices rise in most years, so the two mostly say the same; the way is
  therefore judged only on the years they *differ*, where ERS is right or the plain guess is. A
  year with a change of 0.0, a middle of 0.0, or a plain guess tied (as many years up as down)
  counts for neither.
- **Pooled** means summed over the 22 groups. The groups overlap (all food holds food at home and
  food away from home; meats hold beef and pork), so a pooled count is not 506 separate tests; it
  is given only to set beside ERS's own figure, with all food's alone beside it.
- **On the page:** in the US part, under the food basket, a fold (a list closed until clicked, as
  [step 72](germany-foods.md)'s) "The USDA's own forecasts": one
  line per group, its forecast for next year from the latest month of the second file (midpoint
  and interval), and its two records. All food's line is shown above the fold. The page is
  rendered by the evening job ([step 58](publishing-schedule.md)); a failed ERS download leaves
  the fold out, named on stderr as "USDA forecasts: *file*: *error*". *Amended 2026-12-29:* a
  failed download keeps the lines the page already had ([why](#the-fold-kept-when-ers-refuses-2026-12-29)).
- **[The checklist](../extending.md#a-new-countrys-food-basket-the-checklist)** gains row 17, *Another forecaster's record*: the US ✓ by this step; the five
  others ○ (not looked for).

## The rule, fixed before anything is measured

Written 2026-12-03, before any graded count was worked out. The expected outcomes come from
ERS's own count ([Technical Bulletin 1957](https://www.ers.usda.gov/sites/default/files/_laserfiche/publications/104491/TB-1957.pdf),
2022): for 2011 to 2020, about 16% of the old 1-point ranges made a year ahead held the year's
retail food change, and about 86% of the new 95% intervals. Here there are 22 groups, the
volatile ones among them (eggs, fresh vegetables, beef), and 20 or 23 years, so the bands are set
wider than ERS's figure on each side and both sit on its side of 50% and of 95%.

**The bars** are the checks of The steps: the counts equal the recount's in every group, the hand
checks agree, and the page's checks pass. The outcomes below are what is expected; one outside
its band does not stop the step, but Results says so and why, and the page states the counts as
they are.

- **Expected outcome:**
  - The first file's ranges hold in 10% to 25% of the 440 (22 groups × 20 years).
  - The second file's intervals hold in 80% to 95% of the 506 (22 × 23; *amended 2026-12-03,
    at step 1:* 498, see Results); fewer than 95%, as
    ERS found.
  - The way, second file: on the years where ERS's middle and the plain guess differ, pooled,
    ERS is right in more than half. Fewer than 5 such years in all food alone.
- **Each group's verdict** is its counts, never a percentage alone: "held *n* of 20" (as
  published), "held *n* of 23" (the current method's, worked out afterwards but for 2025), and
  "where they differ, ERS right *n* of *k*". No group gets a forecast of ours from
  this; the page states ERS's forecast as ERS's.
- **If an outcome falls outside its band,** Results says so and why, as other steps do; the page
  is built all the same, with the counts as they are.

## What this step does not do

- No forecast of ours from ERS's, and no change to the basket's own lines or tests.
- No producer price forecasts (the PPI files), and no forecasts made later in the year graded.
- No other country's official forecasts looked for.

## The steps

| # | Step | Done when |
| --- | --- | --- |
| 1 | The record | Tests in `tests/test_usda_forecasts.py`, on made-up files: each of the three files read as The way says, the names matched; the first forecast of a year picked; *held* at both ends inclusive; a 0.0 year counts for neither way; a failed download leaves the record out and is named on stderr. `usda-record` on the real files prints the 22 groups' counts and the pooled ones; each equals the recount's. The verdicts written here, against the expected outcome. |
| 2 | The page | The page's `scrollWidth` equals its `clientWidth` at 390 and 1280 px, light and dark, and no element of the fold has `scrollWidth` above `clientWidth` + 1; one fresh subagent with no financial training, given the fold's intro and the lines for all food and eggs, gives for each the USDA's middle for next year and its two counts, all four right, and says the current method's count was mostly worked out afterwards; the owner approves the words, printed in full. The checklist gains row 17. |

## Results

**Step 1, 2026-12-03: the ranges as first published held 69 of 440, the current method's
intervals 444 of 498; where ERS's way and the plain guess differed, ERS was right 22 of 128.**
Every count here is printed by `fortuneteller usda-record` on ERS's three files as downloaded at
20:53 EET that day, and equals the recount's in every group (`usda_recount.py`, its own parsing;
every one of the 44 group names matched the changes file); both outputs, the hand checks and the
scripts are in [the evidence](usda-forecasts-step1.txt). The 7 tests of
`tests/test_usda_forecasts.py` pass.

- **As first published, 2004 to 2023: held 69 of 440 (15.7%),** in the expected 10% to 25%.
  All food held 3 of 20; the most, food away from home, 9 of 20; dairy and food at home 0 of 20.
  ERS's own figure for 2011 to 2020 was about 16%.
- **By the current method, 2003 to 2025: held 444 of 498 (89.2%),** in the expected 80% to 95%,
  and under 95%, as ERS found. *Amended 2026-12-03, at step 1:* the rule's 506 (22 × 23) is 498,
  and processed fruits and vegetables' count is "of 15", not "of 23": the file has no forecast a
  year ahead of it for 2003 to 2010 (empty cells), so it is graded 15 years. All food held
  19 of 23; meats and pork 23 of 23; the lowest share, sugar and sweets, 17 of 23. All but 2025's are
  the method's worked out afterwards, as ERS says.
- **The way, current method: not as expected.** Where ERS's middle and the plain guess differed,
  ERS was right 22 of 128, fewer than half (expected: more than half); all but 2025's are the
  method's worked out afterwards. In all 128 the middle said *down* where the plain guess said
  *up*, and the year rose in 106 (the recount's split by way): eggs
  right 5 of 23 such years, fresh vegetables 3 of 17, dairy 6 of 17, fresh fruits and vegetables
  0 of 11. All food differed in 1 year (expected fewer than 5), and ERS was wrong in it. In the
  first file the two differed in 6 years in all, ERS right in 1.
- **By hand:** all food, eggs, fresh vegetables and beef and veal, for 2007 and 2010 (first file)
  and 2020 and 2025 (second), each row's made month, ends, middle, the year, held, its way, the
  plain guess and the year's way printed by `usda_hand.py`. All 8 ranges missed (all food 2007:
  2.5 to 3.5, the year 4.0), each way up as the plain guess's; all 8 intervals held (eggs 2025:
  −29.5 to 22.2, the year 21.9). Eggs 2020 and 2025 and fresh vegetables 2020 had a middle below
  zero where the plain guess said up, in a year that rose; fresh vegetables 2025's middle (−0.6)
  and the year (−0.4) both fell. These 16 rows are a check on the reading; the code prints
  counts, so they are set against the per-group counts only in total.
- **Cells left out:** 795 cells, counted by the recount the files leave empty or write as text ("to 3.5" for beef and
  veal's range of October to December 2010). None but processed fruits and vegetables' 2003 to
  2010 touches a graded forecast: the rest are forecasts of the same year, or forecasts made in
  2025 for 2025 and 2026, empty in every group for some months.
- **What it means in plain words:** across its 22 food groups, the USDA's old one-point ranges a
  year ahead caught the year's price change about 1 time in 6 (all food alone, 3 years in 20).
  Its current method's much wider ranges catch it about 9 times in 10, though all but the last
  year were worked out afterwards. When that method's best single guess said a group's prices
  would fall, where most past years rose, prices rose in 106 of 128 such years.

**Step 2, 2026-12-03: the page shows each group's forecast for 2027 beside its two records;
every check of the done-when passes.** The evidence is in [step 2's file](usda-forecasts-step2.txt), with the scripts that print each
figure: `usda_lines.py`, `usda_build.py`, `widths.js` and `uv run pytest -q tests/test_usda_forecasts.py`.

- **What shows:** the page's US part gains a fold, "The USDA's own forecasts": two paragraphs on
  what was graded, then one line per group, all food first and the other 21 under a "more" fold.
  Each line is the group's latest forecast for next year by the current method (made November
  2026, for 2027), its best guess and range, and its two counts from step 1. On the saved files
  all food reads "best guess +3.0% in 2027 (range −0.7% to +6.9%). Narrow range right 3 of 20
  years; wide range right 19 of 23." The 22 lines' counts sum to 69 of 440 and 444 of 498,
  step 1's. A file that fails to download left the fold out, until [2026-12-29](#the-fold-kept-when-ers-refuses-2026-12-29), and is named on stderr.
- **Widths:** at 390 and 1280 px, light and dark, the page's `scrollWidth` equals its
  `clientWidth` (375 and 1265 inside a borderless frame of that width) and no element of the fold
  overflows, every fold opened.
- **Readers:** two fresh subagents with no financial training, given the intro and the lines for
  all food and eggs, each gave both groups' middle and two counts, all four right, and said the
  current method's count was mostly worked out afterwards. The words they found unclear were
  reworded between them.
- **The owner:** the words were printed in full; the owner answered "Proceed", taken as approved
  as they are.
- **Tests:** the 9 tests of `tests/test_usda_forecasts.py` pass, 2 of them new for the page. The
  checklist in `docs/extending.md` gains row 17, *another forecaster's record*, ticked for the US
  only.
- **What it means in plain words:** anyone reading the US part now sees what the USDA expects
  food prices to do next year, group by group, and how often its ranges were right before.

### The fold kept when ERS refuses, 2026-12-29

Since 2026-12-23 ERS's server has answered 403 to the laptop: on 2026-12-29 to all three files,
under our name and under Python's own, so it is not the name that EIA's refused. The runner is
still answered. The page therefore lost the fold each time the laptop wrote it and had it back
each weekday evening the runner did: the pages of 2026-12-23 to 12-25 and 12-28 alternate, and
those of 2026-12-26 and 12-27, a weekend, have none. The page now keeps the lines it had when a
download fails, still named on stderr; nothing is sent under a browser's name.
The commands and what they printed are in [the evidence](usda-forecasts-kept.txt). The lines come back
with the runner's next page. If the runner is refused too, they stay as they were, so a new month's
forecasts would be missed: the log line is the sign.

## How you know it is right

- **The recount:** a script apart from the code reads the three files, saved with the evidence,
  with its own parsing, and prints the same counts; a mismatch in any group fails step 1. It also
  prints every forecast file's name beside the changes file's name it matched, so a wrong match
  shows.
- **By hand:** four groups (all food, eggs, fresh vegetables, beef and veal), each for 2007 and
  2010 in the first file and 2020 and 2025 in the second: the row picked, its made month, its
  ends and middle, the year's change, and whether it held and its way, read off the files.
- **A wrong quantity would show by hand:** a forecast compared with December on December instead
  of the yearly average would disagree with the changes file in the hand checks.

## Technical details

- **Code:** `sources.py`: `fetch_ers(path)`, `parse_ers_forecasts(text)`, `parse_ers_changes(text)`.
  `study.py`: `usda_record(forecasts, changes, years)`. `__main__.py`: `usda-record`, and the
  page's lines from the evening job. `predicts.html`: the fold in the US part.
- **Docs:** this spec, status, the changelog, roadmap row 75, the glossary, the checklist's row
  17, and the decision.
