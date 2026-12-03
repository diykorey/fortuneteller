# The food basket

> Step 65 of the [Roadmap](../roadmap.md#next-steps-in-order), asked for 2026-11-30 by the owner:
> "We should add all of them to predictions if possible each product from baskets separately"
> ([Decisions](../decisions.md)). It states forecasts as [stated forecasts](stated-forecasts.md)
> states US home prices', with *the usual way* of [what the page claims](honest-page.md). Terms
> are in the [Glossary](../glossary.md).

## The goal

**In plain words:** what eggs, bread, coffee, ground beef and milk cost in US shops, item by item, and
whether each will cost more a year from now. The page says it only where an item's own past,
tested year by year, says so, and shows how often that was right.

When this step is done, `fortuneteller forecasts` prints a row for each item and for three food
price indexes, and the [predictions page](https://diykorey.github.io/fortuneteller/predicts/) has a
section, *The food basket*, with a line per item: its latest price, and its forecast for the
coming 12 months with its record, or why there is none.

## The way to reach it

- **The items: BLS's average prices,** the US city average that the Bureau of Labor Statistics
  publishes each month with CPI, in dollars per dozen, pound or gallon. FRED carries them as
  `APU0000…`. On 2026-11-30, FRED's series search (`fred/series/search`, full text "average
  price U.S. city average") gave 160 monthly `APU0000` series. 60 of them have a value after
  2026-08, and 52 are food or drink; the other 8 are fuel and power. Those 52 are the items,
  listed with the indexes in [food-basket-items.csv](food-basket-items.csv): each series' first
  and last month, its months, its missing months and its whole 12-month spans, from FRED's
  observations that day. No item starts between 1992 and 1994. Each is named in plain words on the page, such as
  *Eggs, a dozen*.
- **The indexes:** CPI's food (`CPIUFDNS`, from 1913), food at home (`CUUR0000SAF11`, from 1947)
  and food away from home (`CUUR0000SEFV`, from 1953). They are unadjusted for the seasons, as
  the items are.
- **The test is step 48's, over the year only.** The span is 12 months, as for home prices,
  because food prices move with the seasons. The series is cut forward from its first month into
  12-month spans that do not overlap. Before each span, the forecast is the direction more of the
  earlier spans took (none before 5 of them). *Holds* means at least 30 forecasts, right on at
  least 60%, and a one-sided binomial p below 0.01 against a coin (rung 2). So a series needs at
  least 35 spans to be able to hold. **Gaps:** BLS skips months, and most items lack 2025-10, the month of the
  government shutdown. A span with no value at its first or last month is left out, as a span
  with no change is; the later spans stay on the same grid, from the first month. A missing month
  inside a span changes nothing.
- **The forecast stated:** for an item that holds, "*Eggs, a dozen: likely to cost more in the 12
  months after October 2026*", with its counts: from October 2026's price, the latest, to
  October 2027's. It is kept and graded in
  `docs/predicts/forecasts.csv` as the home prices' forecast is, about a year after it is made.
  *Amended 2026-11-30, while building step 1, before `forecasts` was first run:* kept in
  `docs/predicts/basket.csv` instead, with the same columns and the same keeping and grading. In
  `forecasts.csv`, rows of near-certain *up* would swamp the page's count of stated forecasts
  that came true. A row is graded from the latest price at or before its last month, as the home
  prices' row is.
- **The usual way.** An item that holds says what prices have generally done. The line says so
  in [what the page claims](honest-page.md)' words, with the count of past years the price rose.
  It is never written up as a finding: a food price that holds *up* mostly restates that prices
  in general rise. Only an item that does not hold, or holds *down*, says something of its own.
- **The page:** the section lists all 55 lines. An item with no forecast says why in plain words:
  "*only 8 years of prices*" (too few) or "*up and down too evenly to say*" (doesn't hold).
  *Amended 2026-12-01, after the step 2 reader and before the owner's approval:* the words are
  the counts instead: "*only 26 past years could be tested, and 30 are needed*" or "*tested on
  37 past years, the guess was right 22 times and wrong 15 times: not often enough to say*". An
  item can be too few with 46 years of prices, since five start the count and a tie gives no
  guess. A doesn't-hold item can lean one way, as bread does (28 right of 41), so "too evenly"
  would be untrue. The
  front page's cards are unchanged ([one card per area](front-by-area.md)); the basket's
  forecasts are not among them.
- **USDA, part 2, only if it can be read.** The USDA's food plans (the cost of a set basket, the
  Thrifty plan the measure behind food stamps) and its Food Price Outlook (a monthly forecast of
  food prices) are looked for in a machine-readable monthly history. If one is found, it gets a
  spec of its own; if not, that is written here and nothing else is done.

## The rule, fixed before anything is measured

- **Per series:** its verdict (*holds*, *doesn't hold*, *too few*), its counts and its forecast
  now, from `fortuneteller forecasts` the evening the step is built.
- **By chance:** the command prints 55 × 0.01, about 0.55, as it does for step 48's pairs. It
  is a rough guide, not a bar: food prices move together, and 20 series cannot hold at all.
- **Expected outcome, written first:**
  - The 20 items whose prices start in 1995 or later have 31 spans or fewer, fewer than the 35
    needed: all *too few*. Among them are whole milk, butter, yogurt and boneless chicken
    breast.
  - Of the 32 items starting by 1991, 15 to 25 hold, all *up*; fewer than 15 or more than 25,
    and this part of the expectation was wrong. Eggs, coffee and sugar, whose prices fall in many
    years, don't hold. Oranges (148 months missing) and strawberries (104) fall to *too few*.
  - The three indexes hold *up*.
  - No item holds *down*.

## The steps

| # | Step | Done when |
| --- | --- | --- |
| 1 | The 52 items and 3 indexes read from FRED by `forecasts` and the evening job, tested with gaps left out, and stated and graded like home prices | Tests: a span with a missing end month is left out; an item that holds is kept once in `basket.csv` (*amended 2026-11-30*). The verdicts written here, against the expected outcome |
| 2 | The page's section *The food basket* | At phone (390 px) and desktop width, light and dark, no line cut off or overlapping and no sideways scroll. A fresh reader with no financial training, given the lines for eggs, whole milk and ground chuck, says for each whether a forecast is made, over what months, and if not why; all three right. The owner approves the words, printed in full in the console |
| 3 | USDA's food plans and Food Price Outlook looked for on USDA's own sites (FNS, ERS) as a CSV or spreadsheet with at least 10 years of monthly values | Each found or not, with the pages looked at, written here; one found gets its own spec |

## Results

**Step 1, 2026-11-30: of the 32 items with 35 or more spans, 1 holds, against 15 to 25
expected; the three indexes hold.** Every number here, unless said otherwise, is a line of
`fortuneteller forecasts`, run that evening on a copy of the store with FRED's values. All 55
lines are in [the evidence](food-basket-step1.txt): each series' spans, the years it rose and
fell, its forecasts right of made, p, verdict and forecast now. A series makes no forecast in
its first five spans, nor in a span when its rises and falls so far are tied, nor in a span left
out for a missing month. So eggs, with 46 spans, made 35.

- **Holds, *up*:**
  - Potato chips (16 ounces), right 29 of 41, p 0.0058. It rose in 34 of its 46 years.
  - Food prices overall (CPI): rose in 91 years and fell in 20 of its 113 spans from 1913 (2 left
    out), right 86 of 106, p 3.1e-11.
  - Food at home: rose in 67, fell in 11, right 60 of 69, p 1.1e-10.
  - Food away from home: rose in all 73 of its spans from 1953, right 68 of 68, p 3.4e-21.
- **Doesn't hold (24 items).** The 25 items with 30 or more forecasts rose in 48% to 74% of
  their years. At 41 forecasts, holding needs 29 right, about 71% (p 0.0058; 28 of 41 gives
  0.014), and only potato chips got there. *Corrected 2026-12-01, by the results review: this
  line said 30 of 41, about 73%; the rule and the verdicts were always as now.* Eggs rose in 23 years and fell in 23 (right 14 of 35). White bread came nearest at 28
  of 41 (p 0.014). Each of the 24 is in the evidence.
- **Too few (27 items):**
  - The 20 items starting in 1995 or later, as expected. That includes whole milk (26 forecasts),
    butter (2), yogurt (3) and boneless chicken breast (15).
  - Seven of the 32, which fell below 30 forecasts for the reasons above: coffee 25 (41 months
    missing), iceberg lettuce 25 (44 missing), sirloin steak 27, chuck roast 29, lean ground beef
    28, beef for stew 26 and boneless ham 28.
  - Beer rose in 27 of 30 years, right 22 of 25 (p 7.8e-05), but has only 31 spans.
- **By chance:** about 0.55 of the 55 would hold by luck at p 0.01, and 4 hold: the three indexes
  and potato chips, each with p of 0.0058 or less. The command's own last line, 0.8, counts step
  48's pairs too.
- **Against the expected outcome:**
  - *Wrong* on the 32: 1 held, not 15 to 25.
  - *Wrong* that oranges and strawberries fall to too few. Both doesn't hold, with 35 and 37
    forecasts.
  - *Wrong* for coffee, which is too few, not doesn't hold.
  - *Right* that eggs and sugar don't hold, that the 20 late items are too few, that the three
    indexes hold *up*, and that no item holds *down*.
- **What it means in plain words:** food as a whole rose in price in 91 of the 111 years it moved
  since 1913, and eating out in every one of 73 years since 1953. A single item in the shop often
  did not. Among the items with 35 or more years of prices, only potato chips has a past steady
  enough to forecast. Some newer items rose steadily too, beer in 27 of 30 years, but have too few
  years to test. The other 51 get no forecast.

**The checks.**
- Step 1's two tests pass: a span missing its end month is left out and the grid stays, and an
  item that holds is kept once in `basket.csv` (`pytest tests/test_stated_forecasts.py`).
- Recounted by hand from FRED's values, outside the code, all equal to the command's:
  - eggs: 46 spans, 23 up, 23 down, right 14 of 35, p 0.91;
  - strawberries, which start 1980-04 and miss 104 months: 46 spans, 27 up, 17 down, right 22
    of 37, p 0.16;
  - potato chips: right 29 of 41, p 0.0058.
- Each plain name was written from its FRED title, all 55 ([the list](food-basket-items.csv)).
- The latest price on the page waits for step 2: done below.

**Step 2, 2026-12-01: the page's section, approved by the owner.** Every number below is in
[`food-basket-step2.txt`](food-basket-step2.txt), with the commands that print it and the
rendering script.
- **Words:** each of the 55 lines is written by `basket_words`. Its test, in
  `tests/test_stated_forecasts.py`, covers a forecast line, a too-few line, a doesn't-hold line
  and a CPI line; `uv run pytest tests/test_stated_forecasts.py` passed, 15 tests. The 4 forecasts
  are shown first (potato chips and CPI's three) and the other 51 in a fold.
- **Prices:** the page was rendered from FRED's values on 2026-12-01. Eggs ($2.32), whole milk
  ($4.10) and ground chuck ($6.73) each equal FRED's last observation, October 2026, fetched by
  hand from FRED's API.
- **Readers:** the first fresh reader with no financial training was given the lines for eggs,
  whole milk and ground chuck. It said for each that no forecast is made and why: eggs and chuck
  guessed right too seldom, milk had too few years tested. All three were right. The reader found
  "the way most earlier years went", "one at a time" and "CPI" unclear, and saw no cutoff. So the
  intro now states the test and its cutoff (30 years, 60 in 100, far better than a coin) and what
  CPI is, and the lines say "the guess was right". A second fresh reader, given the final words
  and potato chips' line too, was right on all four. Chips: a forecast, "cost more in October 2027
  than in October 2026", over the 12 months. Eggs, milk and chuck: no forecast, each for its
  reason. It still found the coin wording vague and "the usual way" an odd label. Both are left
  as the owner approved them.
- **Width:** at 390 px and 1280 px, light and dark, with the fold open, the page's scroll width
  equals its width (375 and 1265 inside the frames). No element of the section runs past the
  edge, no two of its lines, headings or paragraphs overlap, and none is clipped.
- **Owner:** approved the words, printed in full in the console, on 2026-12-01. The second reader
  read the same words.

**Step 3, 2026-12-03: the Food Price Outlook found, the food plans not.** The pages' answers,
the commands and the counts are in [the evidence](food-basket-step3.txt); the counts are
printed by its `usda_count.py` on the two files as downloaded that day.

- **The food plans (FNS): not found.** The monthly cost of food page answers 403 on both its
  hosts (`www.fns.usda.gov`, `www.fna.usda.gov`) to `curl` and to a fetch tool, and "Access
  Denied" to Chrome on this laptop. A web search names Excel files of monthly costs on that page,
  the Thrifty plan's from before 1999, but none could be opened, so none counts.
- **The Food Price Outlook (ERS): found,** as CSV on its own page, which answers 200. Two files
  of ERS's forecasts of the consumer price index for food. Each row is one figure (a midpoint or
  one end of a range) of the percent change forecast, in a month, for that year or the next:
  - *As originally published,* 2003-01 to 2023-08: each of its 22 items (24 names, 22 once "&"
    is read as "and") has a forecast in all 248 months; 16,676 rows.
  - *The historical series,* 2002-07 to 2026-11: each of its 22 items has a forecast in all 293
    months; 28,754 rows. Before 2023, ERS says, these are not the forecasts it made but the ones
    its current method would have made from the data then available.

  Each item has more than 10 years of monthly forecasts in either file, the bar. The items
  include all food, food at home, food away from home, eggs, beef and veal, dairy and fresh
  vegetables. As the step says, it gets its own spec.
- **What it means in plain words:** the USDA's own forecasts of food prices, as it published
  them each month from 2003 to 2023 and by its current method since, can be read by a program.
  The page with its food plans turned away every way it was tried, so they were not found.

## How you know it is right

- An item's latest price on the page equals FRED's last value of its series, checked by hand for
  three items.
- Two items' counts are recounted by hand from FRED's values: eggs, from its January values
  (it starts 1980-01, 46 spans), and strawberries, which start 1980-04 and miss 104 months, so the
  gap rule is exercised. The p of one holding item is recomputed by hand.
- Every item's name and unit on the page are checked against its FRED title, all 55.

## What this step does not do

No front-page card, no call on the CPI release day, no forecast over a month (the seasons decide
those) and no prices outside the US city average. No guess by the guessers about these items.

## Technical details

- **Code:** the item list as a tuple of series and plain names beside `HOME_SERIES` in
  `study.py`; `long_run` given months with a gap, or a month-wise twin of it; `home_prices`
  made to read any series. One FRED request per series each evening, through the retries of
  [step 46](loop-nets.md).
- **Files:** `docs/predicts/basket.csv` (one row per stated forecast, *amended 2026-11-30*), the predictions page's
  data and template.
- **Docs:** this spec, the roadmap row 65, status, the changelog, the Glossary (*average price*,
  *the food basket*) and [Decisions](../decisions.md).
