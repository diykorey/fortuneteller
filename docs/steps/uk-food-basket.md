# The UK's food basket

> Step 67 of the [Roadmap](../roadmap.md#next-steps-in-order), asked for 2026-12-01 by the owner:
> "We need food basket logic for each supported country … I want predict prices on food
> products … If possible we can track each product separately if not predict food basket price"
> ([Decisions](../decisions.md)). The first country after the US; it follows
> [the US food basket](food-basket.md) in every rule not named here. Terms are in the
> [Glossary](../glossary.md).

## The goal

**In plain words:** what bread, milk, cheese, bananas and beef cost in UK shops, item by item, and
whether each will cost more a year from now; and the same for UK food prices as a whole. As for
the US, the page says it only where the item's own past, tested year by year, says so.

When this step is done, `fortuneteller forecasts` prints a row per UK item and one for UK food as
a whole, and the predictions page's *The food basket* has a UK part, a line per item, built as the
US lines are.

## The way to reach it

- **The items: ONS's average prices.** The Office for National Statistics published UK average
  prices of goods each month in its consumer price dataset `mm23`, until January 2025. On
  2026-12-01, the file (`mm23.csv`, ONS's consumer price indices dataset) held 61 average price
  series, 46 of them running to 2025-01. Of those 46, 37 are foods, listed in
  [uk-food-items.csv](uk-food-items.csv) with each one's series and first month. The 9 left out
  are fuels, cigarettes, and drinks sold by the glass or pint. No item price was published after
  2025-01. Prices are in pence; the page shows pounds. Each series is ONS's four-letter series
  ID (its CDID), such as CZNT for milk. An item starts at the first month in the list: oranges
  were priced per kilo before 1988-02 and each after, so they start at 1988-02.
- **Joined forward by its own index.** For every item, `mm23` also has the narrowest CPI index
  that covers it, from 2015-01 to 2026-10: *Whole milk* for milk, *Bread* for the loaves, *Fresh or
  chilled fruit* for bananas. The pairs are in the same file. After 2025-01, an item's price is
  its January 2025 price times the index's rise since then. This is the **joined price**. The
  item's own prices are kept wherever they exist, so every span that ends by 2025-01 is the item's
  own.
- **The join is checked first, on the years both exist.** For each January-to-January year from
  2015 to 2025 that has both, the item's own 12-month change and its index's must go the same way,
  up or down; a change of exactly 0 on either side counts as not the same. The join passes with
  at least 8 such years (lamb, starting 2015-02, has 9 years, so 8 of 9). Its size is checked too:
  over 2015-01 to 2025-01 (lamb from 2016-01), the item's own rise and the index's rise may differ
  by at most a third, as a ratio (0.75 to 1.33). An item that fails either is still tested on its
  own prices up to 2025-01, with its verdict and counts printed. On the page it has no forecast:
  "*its price is no longer published*", with its last own price and month.
- **UK food as a whole: RPI food.** The Retail Prices Index (RPI) is the UK's older measure of
  prices in shops, kept by ONS beside CPI. `mm23`'s series CCYY gives the 12-month change, in
  percent to one decimal, of its food part every month from 1948-06 to now. A span's direction is the sign of the
  change at its end month; a change of 0.0 is a span with no change, left out. The cutting, the
  test (12-month spans that do not overlap, 5 to start, 30 forecasts, 60% right, p below 0.01) and
  the gaps are the US basket's. The line shows the latest 12-month change in percent,
  not a price.
- **Source:** ONS's time series pages, one series each
  (`https://www.ons.gov.uk/economy/inflationandpriceindices/timeseries/<cdid>/mm23/data`, JSON),
  read and cached as FRED's are. ONS is a new source: it is free and needs no key.
- **On the page:** the UK part sits under the US part, with its own short intro. The intro says
  the prices are in pounds and when ONS stopped publishing item prices. A joined item's line says
  "*… £1.62 in October 2026, carried forward from January 2025 by ONS's index for bread*". The
  page's other sections are unchanged.

## The rule, fixed before anything is measured

- **Per series:** the US basket's verdicts (*holds*, *doesn't hold*, *too few*), counts and
  forecast now. The join check is printed before them: each item's 10 years and how many agree.
- **By chance:** 38 series × 0.01, about 0.4, would hold by luck alone; a rough guide, as in the
  US basket, since food prices move together.
- **Expected outcome, written first:**
  - The 8 items starting in 1995 or later have 31 spans or fewer: all *too few*.
  - 28 to 34 of the 37 items pass the join check; 3 to 9 fail. Those that fail are among the 7
    fruits on *Fresh or chilled fruit* and the 9 vegetables on *other vegetables*, whose index is
    broad.
  - Of the 29 items starting by 1991, new potatoes (161 months missing, sold in season) fall to
    *too few*, and so may iceberg lettuce (36 spans, 31 forecasts at most). 0 to 5 hold, all *up*.
    In the US, 1 of 32 did.
  - RPI food holds *up*.
  - No item holds *down*.

## The steps

| # | Step | Done when |
| --- | --- | --- |
| 1 | The join, the test and the forecasts | `fortuneteller forecasts` prints, per item, its years agreeing of years checked, its size ratio, pass or fail, then the verdicts. Tests on made-up series: a price joined forward by its index, own prices kept where they exist, a failed join with no forecast but its verdict kept, a 0 change counted as not the same, RPI food's direction from its 12-month change, and 0.0 left out. By hand from `mm23.csv`: the join check of milk, of lamb, and of the item nearest the bar; the verdict of white sliced loaf. |
| 2 | The page's UK part | The US basket's step 2 bars: 390 and 1280 px, light and dark, nothing overlapping or cut off, no sideways scroll. A fresh reader with no financial training, given the lines for milk, a white loaf and one item with no forecast (one that failed its join, or if none failed, one with too few
years), says for each whether a forecast is made, over what months, and if not why; all three right. The owner approves the words, printed in full in the console. |

## Results

None yet.

## How you know it is right

- Three joined prices are recomputed by hand from `mm23.csv`: January 2025's price times the index
  rise to October 2026.
- Each of the 37 pairs is read against the item: the index named for it covers that food, by its
  title. A wrong pair that still passes the direction check is the error this catches.
- Milk's, the white sliced loaf's and cheddar's price on the page are compared, in pounds, with
  the same item's price at one UK supermarket's website on the day, looked at by hand: each within
  half to double. This catches pence shown as pounds or a slipped unit.
- An item whose own prices exist for a span is never given a joined price for it: tested.
- RPI food's latest 12-month change on the page equals the figure in ONS's October 2026
  consumer price bulletin. Five of its span directions are recounted from `mm23.csv`, a different
  file from the time series pages the code reads.

## What this step does not do

The other countries: each gets its own spec, one per pull request, products first and the basket
as the fallback ([Decisions](../decisions.md)). No forecast over a month. No front-page card. No
price from the shopping prices comparison tool, which ONS fills with product types, not these
items.

## Technical details

- **Files:** [uk-food-items.csv](uk-food-items.csv), committed, read by the code.
  `docs/predicts/basket.csv` keeps the UK's forecasts with the US's, each market named with its
  country.
- **Code:** `sources.py` reads one ONS series; `study.py` gets the UK list and the join, beside
  `FOOD_SERIES`. No new package.
