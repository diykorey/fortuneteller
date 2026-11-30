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
  *Amended 2026-11-30, before measuring:* kept in `docs/predicts/basket.csv` instead, with the
  same columns and the same keeping and grading. In `forecasts.csv`, rows of near-certain *up*
  would swamp the page's count of stated forecasts that came true. A row is graded from the
  latest price at or before its last month, as the home prices' row is.
- **The usual way.** An item that holds says what prices have generally done. The line says so
  in [what the page claims](honest-page.md)' words, with the count of past years the price rose.
  It is never written up as a finding: a food price that holds *up* mostly restates that prices
  in general rise. Only an item that does not hold, or holds *down*, says something of its own.
- **The page:** the section lists all 55 lines. An item with no forecast says why in plain words:
  "*only 8 years of prices*" (too few) or "*up and down too evenly to say*" (doesn't hold). The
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

None yet.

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
