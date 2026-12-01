# Canada's food basket

> Step 68 of the [Roadmap](../roadmap.md#next-steps-in-order). The owner asked on 2026-12-01 for a
> food basket for every supported country, "all of them one by one"
> ([Decisions](../decisions.md#2026-12-01-the-food-basket-for-each-country-products-first-by-the-owner)).
> Canada is the second country after the US, following [the UK](uk-food-basket.md); the euro
> area, Germany, Switzerland and China follow. It follows [the US food basket](food-basket.md) in
> every rule not named here. Terms are in the [Glossary](../glossary.md).

## The goal

**In plain words:** whether beef, milk, bread, eggs, apples and the rest will cost more in
Canadian shops a year from now, food by food, and food bought in shops as a whole. As for the US
and the UK, the page says so only where the food's own past, tested year by year, says so.

When this step is done, `fortuneteller forecasts` prints a row per Canadian food and one for food
bought in shops. The predictions page's *The food basket* has a Canada part, built as the UK part
is.

## The way to reach it

- **Item prices are too short, so each food is tested on its own index.** Statistics Canada
  (StatCan) publishes average shop prices of about 110 products each month, in table 18-10-0245,
  from 2017-01. Its older table, 18-10-0002, ran from 1995-01 to 2022-02 with different products
  and sizes. Even if the two were put end to end, January 1995 to January 2026 is 31 yearly spans,
  26 forecasts after the 5 that start the count: below the test's 30. StatCan's Consumer Price
  Index (CPI), table 18-10-0004, not seasonally adjusted, has an index for each kind of food:
  fresh milk, butter, eggs, bread, apples, beef, coffee. Each runs every month from its first month
  (1949-01 to 1985-01) to 2026-10, with no month missing. Each index is tested as the US basket
  tests a price: 12-month spans that do not overlap, the first 5 only start the count, then *holds*
  with at least 30 forecasts, at least 60% right and p below 0.01. An index starting 1985-01 has
  41 spans, so 36 forecasts; at 36, p below 0.01 needs 26 right (72%), so the 60% bar does not bind.
  *Too few* means fewer than 30 forecasts, as in the US basket, not the raw-move sense in the
  glossary.
- **The foods:** 39 of the CPI's narrowest food indexes under *Food purchased from stores*,
  listed in [canada-food-items.csv](canada-food-items.csv) with each one's StatCan series number
  (its vector) and first month. There are 48 such indexes. The nine left out are named *Other …*
  or *All other …* (other dairy products, other fresh fruit) and name no food a reader would know.
  *Other edible fats and oils* is kept, as cooking oil. Restaurant meals are left out. *Food
  purchased from stores* itself, from 1961-01, is Canada's basket.
- **A price beside the index.** For 36 of the 39 foods, a product in table 18-10-0245 shows what
  that kind of food costs now: *Milk, 2 litres* for fresh milk, *White bread, 675 grams* for
  bread, rolls and buns. The pairs are in the same list. The price is shown with its own month,
  which may be a month before the index's, and is never tested. Ice cream, confectionery,
  non-alcoholic beverages and the basket have no product, so their line shows the index's latest
  12-month change in percent instead, as RPI food's does in the UK part.
- **Source:** StatCan's web data service, one request for every series
  (`https://www150.statcan.gc.ca/t1/wds/rest/getDataFromVectorsAndLatestNPeriods`, JSON), asking
  for enough months to reach 1949. It is read once per run and kept for that run, as FRED's
  series are. StatCan is a new source: it is free and needs no key. The indexes use 2002 = 100.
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
  - No index is *too few*. Each has at least 36 forecasts unless two Januaries carry the same
    index value, and few do at one decimal.
  - 20 to 32 of the 39 foods hold, all *up*. The basis: an index averages many products and
    shops, so it moves more steadily than one product's price. In the US, all three CPI food
    indexes held, against 1 of 32 single products; in the UK, RPI food held, against 10 of 29
    single products. Canada's 39 are narrower than those indexes but wider than a product.
  - Of the foods that don't hold, at least two in three are among these 12, whose prices swing
    with harvests and world markets: apples, oranges, bananas, potatoes, tomatoes, lettuce,
    coffee, sugar and syrup, margarine, cooking oil, fresh or frozen beef, fresh or frozen pork.
  - *Food purchased from stores* holds *up*.
  - No food holds *down*.

## What this step does not do

- It does not forecast a product's own price. The forecast is the index's, and the product's
  price is shown as an example only.
- It does not join tables 18-10-0002 and 18-10-0245, and it does not use provinces or cities.
- It does not change the US or UK parts.

## The steps

| # | Step | Done when |
| --- | --- | --- |
| 1 | The test and the forecasts | `fortuneteller forecasts` prints a row per food and one for the basket. Tests on a made-up StatCan reply: months read oldest first, empty values left out, many series from one reply. The checks below pass. |
| 2 | The page's Canada part | 390 and 1280 px, light and dark: the page scrolls exactly its frame's width and no text box in the Canada part is cut off, measured. A fresh reader with no financial training, given the lines for fresh milk, bread, the basket (shown in percent) and one food with no forecast (if every food holds, one with the fewest forecasts instead), says for each whether a forecast is made, over what months, and if not why; all four right. The owner approves the words, printed in full in the console. |

## Results

None yet.

## How you know it is right

- **Every verdict, recomputed:** a script reads StatCan's full download of table 18-10-0004 (a
  different file from the web service the code reads), finds each food's series there by its
  name, checks the vector equals the list's, and recomputes every food's spans, right, forecasts
  and verdict. All 40 must equal the command's. By hand: fresh milk's verdict, the verdict of the
  food nearest the bar (the lowest p among those that don't hold), and bread's Januaries 1990,
  2008 and 2022 against the table.
- **Every example price:** each of the 36 shown prices equals table 18-10-0245's download for that
  product and month. Each pair is read against its index's name: the product is a kind of that
  food.
- **Against a shop:** milk, bread and eggs are checked against one Canadian supermarket's website
  on the day, the store named in Results, within half to double of the shown price.

## Technical details

- **Files:** [canada-food-items.csv](canada-food-items.csv), committed. The code keeps the same
  list in `study.py`, as the UK list is kept.
- **Code:** `sources.py` gains a reader for StatCan's web service. `__main__.py` adds the Canadian
  series to the yearly test and the basket lines, as it does the UK's.
