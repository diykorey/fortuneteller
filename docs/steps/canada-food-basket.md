# Canada's food basket

> Step 68 of the [Roadmap](../roadmap.md#next-steps-in-order). The owner asked on 2026-12-01 for a
> food basket for every supported country, "all of them one by one"
> ([Decisions](../decisions.md#2026-12-01-the-food-basket-for-each-country-products-first-by-the-owner)).
> This is the second country, after [the UK](uk-food-basket.md). It follows
> [the US food basket](food-basket.md) in every rule not named here. Terms are in the
> [Glossary](../glossary.md).

## The goal

**In plain words:** whether beef, milk, bread, eggs, apples and the rest will cost more in
Canadian shops a year from now, food by food, and food bought in shops as a whole. As for the US
and the UK, the page says so only where the food's own past, tested year by year, says so.

When this step is done, `fortuneteller forecasts` prints a row per Canadian food and one for food
bought in shops. The predictions page's *The food basket* has a Canada part, built as the UK part
is.

## The way to reach it

- **Item prices are too short, so each food is tested on its own index.** Statistics Canada (StatCan)
  publishes average shop prices of about 110 products each month, in table 18-10-0245. That table
  starts in 2017-01. Its older table, 18-10-0002, ran from 1995-01 to 2022-02. Even joined, that
  is 31 Januaries, at most 26 forecasts, below the test's 30. StatCan's Consumer Price Index
  (CPI), table 18-10-0004, has an index for each kind of food: fresh milk, butter, eggs, bread,
  apples, beef, coffee. Each runs every month from 1949, 1961, 1971, 1978 or 1985 to now. Each
  index is tested as the US basket tests a price. The cutting, the test (12-month spans that do
  not overlap, 5 to start, 30 forecasts, 60% right, p below 0.01) and the gaps are the US
  basket's. An index starting 1985-01 has 41 spans, so 36 forecasts.
- **The foods:** the 39 narrowest food indexes in the CPI's *Food purchased from stores*, listed in
  [canada-food-items.csv](canada-food-items.csv) with each one's StatCan series number (its
  vector) and first month. They are the 48 narrowest indexes, less nine named *Other …* or *All
  other …* (other dairy products, other fresh fruit), which name no food a reader would know.
  *Other edible fats and oils* is kept, as cooking oil. Restaurant meals are left out. *Food purchased from stores* itself, from
  1961-01, is Canada's basket.
- **A price beside the index.** For 36 of the 39 foods, a product in table 18-10-0245 shows what
  that kind of food costs now: *Milk, 2 litres* for fresh milk, *White bread, 675 grams* for
  bread, rolls and buns. The pairs are in the same list. The price is shown with its month and is
  never tested. Ice cream, confectionery, non-alcoholic beverages and the basket have no product,
  so their line shows the index's latest 12-month change in percent instead.
- **Source:** StatCan's web data service, one request for every series
  (`https://www150.statcan.gc.ca/t1/wds/rest/getDataFromVectorsAndLatestNPeriods`, JSON). It is
  read and cached as FRED's is. StatCan is a new source: it is free and needs no key. The indexes
  use 2002 = 100.
- **On the page:** the Canada part sits under the UK part, with its own short intro. The intro
  says the prices are in Canadian dollars, and that each forecast is for a kind of food, with a
  product's price shown as an example. A line reads, for instance, "*Fresh milk: milk, 2 litres,
  $5.50 in September 2026. Likely to cost more in October 2027 than in October 2026 …*". The
  forecast's months are the index's.

## The rule, fixed before anything is measured

- **Per series:** the US basket's verdicts (*holds*, *doesn't hold*, *too few*), counts and the
  forecast now.
- **By chance:** 40 series × 0.01, about 0.4, would hold by luck alone. As in the US basket this
  is a rough guide, since food prices move together.
- **Expected outcome, written first:**
  - No index is *too few*: each has at least 36 forecasts unless many years tie, and an index at
    one decimal rarely ties.
  - 20 to 32 of the 39 foods hold, all *up*. An index averages many prices, so it moves more
    steadily than one product. In the US, all three CPI food indexes held. Those that don't hold
    are among the fresh fruit and vegetables (apples, oranges, bananas, potatoes, tomatoes,
    lettuce), coffee, sugar and syrup, and the fats and oils, whose prices swing with harvests
    and world markets.
  - *Food purchased from stores* holds *up*.
  - No food holds *down*.

## The steps

| # | Step | Done when |
| --- | --- | --- |
| 1 | The test and the forecasts | `fortuneteller forecasts` prints a row per food and one for the basket. Tests on made-up StatCan replies: months read oldest first, empty values left out, one request for many series. By hand from the downloaded table 18-10-0004: the verdict of fresh milk and of the food nearest the bar; three spans of bread against the table. Three example prices against the table 18-10-0245 download. |
| 2 | The page's Canada part | The UK part's step 2 bars: 390 and 1280 px, light and dark, measured. A fresh reader with no financial training, given the lines for fresh milk, bread and one food with no forecast, says for each whether a forecast is made, over what months, and if not why; all three right. The owner approves the words, printed in full in the console. |

## Results

None yet.

## How you know it is right

- The verdicts of two indexes are recomputed by hand from StatCan's full table download, a
  different file from the web service the code reads.
- Each of the 36 pairs is read against its index's name: the product is a kind of that food. A
  pair from the wrong food would put a misleading price beside a forecast.
- Three example prices are checked against a Canadian supermarket's website on the day, within
  half to double.

## Technical details

- **Files:** [canada-food-items.csv](canada-food-items.csv), committed. The code keeps the same
  list in `study.py`, as the UK list is kept.
- **Code:** `sources.py` gains a reader for StatCan's web service; `__main__.py` adds the Canadian
  series to `long_runs` and the basket, as `uk_food` does.
