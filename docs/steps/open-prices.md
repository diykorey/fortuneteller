# Open Prices: a shop price for Germany, Switzerland and the UK

> Step 81 of the [Roadmap](../roadmap.md). The owner's choice of 2026-12-04: a probe of Open
> Prices for an example shop price beside three countries' food lines, before China's kinds of food
> ([why](../decisions.md#2026-12-04-open-prices-and-chinas-kinds-of-food-after-gdelt-by-the-owner)).
> Terms are in the [Glossary](../glossary.md): *the food basket*, *joined price*, *Open Prices*,
> *ODbL*, *proof*.

## The goal

**In plain words:** row 3 of [the checklist](../extending.md#a-new-countrys-food-basket-the-checklist),
*a shop price shown*, is ✗ for Germany (note b: no official shop prices) and Switzerland (note e),
and the UK's prices stop in January 2025 and are worked out after it
([the UK's basket](uk-food-basket.md)). Canada's lines show, for comparison, one product's
average shop price for the latest month ([Canada's basket](canada-food-basket.md)). Open Prices
is a free database of shop prices sent in by shoppers, each with a photo of a receipt or price
tag. This step finds out, by a rule written first, whether it has a recent price, month after
month, for enough of each country's lines. It builds nothing.

At the end: each of the three countries' row 3 is closable by a later step, with the count of lines
that have a price, or its note gains a dated line saying what Open Prices has and why it is not
enough.

## The way to reach it

- **Open Prices** (`prices.openfoodfacts.org/api/v1/prices`, free, no key, run by Open Food Facts,
  data under the ODbL). Each price has a date, a currency, a shop (an OpenStreetMap place, or an
  online shop), a proof, and either a product with a barcode, whose Open Food Facts categories
  come with it, or a category alone (loose fruit, priced per kilo or per piece). Seen while
  orienting on 2026-12-04, before this rule was written, and stated here so nothing is hidden:
  - All prices: Germany 18,141, Switzerland 964, the UK 2,139.
  - Dated 2025-12-01 or later: Germany 8,188, Switzerland 244, the UK 553; dated 2026-09-01 or
    later, to 2026-12-04 and with online shops: Germany 1,754, Switzerland 69. The UK's count
    since 2026-09-01 did not answer in 120 seconds and is not known. Germany has 293
    category-only prices since 2025-12-01, Switzerland none.
  - One price read had no date and no currency, so the date is filtered on `date`, never on when
    the price was sent in.
  - Each category tag in [the table](open-prices-lines.csv) was checked to have a name in Open
    Food Facts's category list; 11 first guesses did not and were replaced before any price was
    counted. Milk (`en:milks`) sits under dairy, not under drinks; dairy drinks sit under both.
- **The lines.** Germany and Switzerland: their nine kinds of food, Eurostat's, with the names
  the page gives them ([Germany's kinds](germany-foods.md), [Switzerland's](swiss-food-basket.md)).
  The UK: its 37 ONS products, each with a size. *Reading the choice, 2026-12-04:* the owner's
  "kinds of food" fits Germany and Switzerland; the UK's lines are products, so the UK is matched
  product by product. Each line's Open Food Facts categories are in
  [`open-prices-lines.csv`](open-prices-lines.csv), fixed with this spec: `|` is *or*, `&` is
  *and*, `!` is *not*.
- **The probe** asks for each country's prices dated 2026-09-01 to 2026-11-30, 100 a page, each
  request with a 120-second limit, run in the background. Its raw replies stay on the laptop, out
  of the repository: they hold shoppers' nicknames, and the ODbL asks that a copy of the database
  be shared under the same licence. The evidence, `open-prices-step1.txt` and
  `open-prices-step2.txt` beside this spec, holds the script and its counts, and for each line
  with a price its newest one: product, size, price, date and shop's name. It never prints a
  shopper's nickname or a shop's address.

## The rule, fixed before anything is measured

Written 2026-12-04, before any price was matched to a line.

- **A price qualifies** when all of the tests below hold. They are applied in this order, and
  each one's count of prices left out is counted on what the ones before it left:
  1. *The country's:* the shop's country code is `DE`, `CH` or `GB`, its currency `EUR`, `CHF`
     or `GBP`.
  2. *A shop on the map,* not an online shop.
  3. *Dated* 2026-09-01 to 2026-11-30.
  4. *With a proof,* not marked discounted, and not marked a duplicate.
  5. *Of one line:* its categories match the line's in the table. A category-only price's tag is
     taken with its parents in Open Food Facts's list. In Germany and Switzerland, a product
     matching two kinds, or tagged a drink (`en:beverages`), counts for none and is counted
     apart.
  6. *The UK's size:* a line by the kilo or of a set size takes a product whose weight or volume
     is from a quarter to four times the line's size (a pint is 568 ml), or a category-only price
     per kilo; a line *each* takes a category-only price per piece, or a product with no weight
     or volume given. Germany's and Switzerland's kinds take any size: the later step would show
     one product with its own size, not an average.
- **A line has a price** when it has a qualifying price in each of September, October and November
  2026, from at least 2 different shops over the three months. A shown price is meant to be recent
  every month, as Canada's are; one shop alone could be one shopper's habit.
- **A country's row 3 is closable** when at least 5 of its lines have a price and its hand check
  (step 2) finds no mismatch. Five is chosen here, not derived, as in [step 78](dbnomics.md):
  enough that the row is more than one line. With fewer, each line that has one is named, and the
  gap stays open.
- **The hand check:** 5 qualifying prices per country (all, if fewer), drawn by the script as
  `random.Random(81).sample(prices, 5)` from the country's qualifying prices sorted by their id.
  Each one's page on Open Prices shows the same price, currency, date and shop; its proof photo,
  where public, shows that price (a photo not public is said, and checks nothing); its product's
  name is of its line, not a drink or another kind. One mismatch makes the country not closable,
  whatever its count, and Results says which and why.
- **The UK's prices, set against ONS's.** For each UK line with a price that has a joined price on
  the page, its newest price is scaled to the line's size (times the line's size over the
  product's; a per-kilo price times the line's kilos; a per-piece price as it is) and set against
  the joined price for October 2026. With at least 3 such lines, at least 80% of them within half
  to twice it; below that, Results says Open Prices's UK prices are not believable enough to show,
  whatever the count. With fewer than 3, the comparison is printed and not judged.
- **Expected outcome:**
  - *Germany:* closable, 8 or 9 of 9 kinds, from about 1,750 prices in the three months, online
    shops included.
  - *Switzerland:* not closable, 2 or fewer of 9, from about 70 prices in the three months for all
    kinds together.
  - *The UK:* not closable, fewer than 5 of 37. Each line needs a product of a near size every
    month, and the UK has 553 prices in a year, so a guess of 140 a quarter spread over all its
    foods.
  - *Against ONS's:* fewer than 3 lines, so not judged.

## What this step does not do

- No code, no page change. A closable row is built in a later step, the owner's choice.
- *For that later step,* stated now: an Open Prices price is one shopper's receipt at one shop,
  not an official average like Canada's or ONS's. Its line must say so (one shop, its name, the
  date), not read as the country's price, and the page names Open Prices and its licence.
- No other country; no paid source.

## The steps

| # | Step | Done when |
| --- | --- | --- |
| 1 | The probe | The script and its output in `open-prices-step1.txt`: for each country, the prices fetched and each test's count left out, in the rule's order, and the counts matching no line, two kinds or a drink; for each line, its qualifying prices and shops in each of the three months, whether it has a price, and its newest price. Each country's count of lines with a price, in Results against the expected outcome and the bar of 5; the UK's set against ONS's, each line's ratio printed. |
| 2 | The hand check and the notes | In `open-prices-step2.txt`: the 5 drawn prices per country, each with its three checks of the rule's hand check and the result. Each country's verdict in Results. Notes b and e of the checklist, and a new note g for the UK's row 3, gain a line dated with the day it is written: "closable, *n* of *m* lines" for a later step, or the count Open Prices has and the test it fails. |

## Results

Steps 1 and 2, run 2026-12-04 and 2026-12-05 ([step 1's evidence](open-prices-step1.txt): the
scripts and their full output; [step 2's](open-prices-step2.txt): every drawn price, read on its
page and its proof photo). The spec was merged (#575) before the prices were fetched. Every count
below is printed by `probe.py` (step 1's evidence, the command in its head): each country's verdict
by count is its `count:` line, the tests' counts its `left out by test` and `test 5` lines, each
line's months and shops its own line, the draw its `drawn for the hand check` lines. The hand
check's results are read by eye, each in step 2's evidence; no command prints them.

*Corrected 2026-12-05, at the results review:* the first run drew the hand check's prices from the
qualifying ones sorted by line, then id, not by id as the rule says. The draw was run again in the
rule's order (section 1a) and its new prices checked; the counts did not change.

*Amended 2026-12-05, after the hand check:* test 2 as written ("a place on the map, not an online
shop") let in a price whose proof is an advert and whose place is the state of Bavaria. 110 German
prices are filed under places that are not shops (93 under Bayern, a state boundary; 15 car parks,
a café, a charging point), 4 British (step 1, section 1c). The fetch asks by country code, so test 1
and test 2 as written left out almost nothing. Test 2 is read here also as *a place tagged as a
shop in OpenStreetMap* (section 1b), and both readings are reported; the verdicts are the same
under each.

| Country | Fetched | Qualifying (as written / shops only) | Lines with a price (bar: 5) | Hand check | Expected | Verdict |
| --- | --- | --- | --- | --- | --- | --- |
| Germany | 1,719 | 619 / 588 | **8 of 9** under each; oils and fats has none in November | every draw agrees, 14 prices read | closable, 8 or 9 | **Closable**, as expected |
| Switzerland | 68 | 26 / 26 | **1 of 9**, ready meals and other foods | every draw agrees, 8 prices read | not, 2 or fewer | **Not closable**, as expected |
| The UK | 75 | 9 / 9 | **0 of 37** | 3 of 5 with a mismatch | not, fewer than 5 | **Not closable**, as expected |

- **Germany.** Of 1,719 prices, the rule as written leaves out 1 by test 1 and none by tests 2 and
  3, which the fetch had already applied; 447 by test 4 (no proof, discounted or a duplicate);
  of the rest, 455 match no kind, 81 two kinds and 116 are drinks. Under each reading, each of the
  8 kinds has a price in all three months; over the three months, from 4 shops (meat, shops only)
  to 39 (bread and cereals). Meat is the thinnest: 7, 5 and 1 prices as written; 5, 2 and 1 shops
  only. The expected outcome's "about 1,750, online shops included" was counted to 2026-12-04;
  the fetch, to 2026-11-30 and by country code, gave 1,719.
- **Switzerland.** 26 qualifying prices; ready meals and other foods has a price in each month,
  from 7 shops. Of the 8 prices read by hand, 7 come from one Migros on 2026-09-14.
- **The UK.** 9 qualifying prices, in 7 of the 37 lines, none in all three months. The comparison
  with ONS's has no line with a price, so it is printed and not judged.
- **The hand check.** Germany's 14 prices and Switzerland's 8 agree on page, photo (all public)
  and name. Noted, none a mismatch by the rule: a German receipt dated a day before its price;
  two German prices on offer ("Discount Preis", "AKTION") not marked discounted; the Bavarian
  advert above; a Swiss price proved by a screenshot of the shop's app. The UK's 5 have 4 faults
  on 3 prices: chopped tomatoes entered at £90.00 where the receipt says £0.47, a tin matched as
  *tomatoes, a kilo*, plain flour matched as *self-raising flour*, and a light spread named
  *Butter*. The UK's table is too loose (`en:tomatoes`, `en:wheat-flours`); a later UK step would
  need narrower categories.

**In plain words:** shoppers send Open Prices enough German prices for a recent shop price in 8 of
Germany's 9 kinds of food, in each of the last three months, from at least 4 shops each; the 14
read by hand matched their receipts and tags, though some were offers not marked as such, and one
was an advert filed under a whole state, not a shop. A later step should count shops only and
should not take an offer for the usual price. Switzerland has a price every month for 1 kind of 9;
the UK for none of its 37 products, and 3 of the 5 UK prices read by hand were wrong.

## How you know it is right

- **A product in the wrong line.** A shopper's barcode can carry wrong categories in Open Food
  Facts (a chocolate milk under milk). The drink and two-kinds rules leave the obvious cases out,
  counted; the hand check reads 5 products' names per country, and one in the wrong line stops
  that country.
- **A price typed wrong.** A shopper's price can be a typo, or a price per kilo entered as a
  pack's. The hand check sets each drawn price against its proof photo, and the UK's prices are
  set against ONS's when 3 lines allow it. Five prices cannot catch a small share of errors; the
  later step shows one price with its photo's date and shop, so an error stays one line's.
- **A month that is not there.** A line with all its prices in one month would pass a count over
  the quarter; the rule asks for each month apart.
- **One shopper.** A line fed by one shop would pass month by month; the rule asks for two shops.
- **An online shop or another country.** Each is a test of its own, with its count left out.

## Technical details

- Prices: `GET /api/v1/prices?location__osm_address_country_code=XX&date__gte=2026-09-01&date__lte=2026-11-30&size=100&page=N`.
  A price's `product.categories_tags` hold its categories with their parents; a product's size is
  `product.product_quantity` in `product.product_quantity_unit` (`g` or `ml`); a category-only
  price has `category_tag` and `price_per` (`KILOGRAM` or `UNIT`); `location.type` is `OSM` or
  `ONLINE`; the shop is `location_id`; `proof_id`, `price_is_discounted` and `duplicate_of` as
  named.
- A category tag's parents: `world.openfoodfacts.org/api/v2/taxonomy?tagtype=categories&tags=…&fields=name,parents`,
  walked to the top. A tag unknown to the list comes back with no name; a top tag, with no parents.
- The UK's joined prices for October 2026: the page's UK lines as the evening job writes them, by
  `uk_food` in `src/fortuneteller/__main__.py`.
