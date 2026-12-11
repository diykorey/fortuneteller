# Adding an event type, an expectation source or a country

> How to plug something new in without touching what works. The design and why it is shaped this
> way: [event flows](steps/event-flows.md). Proved by `tests/test_event_flows.py`, which plugs in a
> made-up flow and source and runs every command on them.

## A new event type

Write one class in `src/fortuneteller/flows.py` and add it to `EVENT_FLOWS`.

```python
class GdpFlow:
    event_type = "Other macro data (GDP/PMI/PCE/retail/claims)"  # a row of data/seed/event_types.csv
    country = UNITED_STATES       # a row of data/seed/countries.csv: the origin country
    zone = NEW_YORK               # the release's time zone: release times and dates are read in it
    type_code = 4                 # the leading digit of its event ids; unique per flow
    cli_name = "gdp"              # --event gdp
    label = "GDP"                 # three letters keep the reports aligned
    surprise_rule = SurpriseRule(  # or None: the event gets prices and raw move, no surprise
        combinations=(("gdp", TREND_12M),),       # the first one gives the verdict
        expected_sign={"SPY / ES": 1, "UST10Y / ZN": 1, "DXY": 1, "GC / XAU": 0, "VIX": -1},
        noticeable=0.2,           # hit-rate cut-off and slope step, in the measure's unit
        step="0.2pp",
        compared=(),              # pairs of baselines judged side by side on the reports they share
    )

    def events(self, api_key: str) -> EventBatch:
        """Fetch, parse and check the release history; refuse rather than return something wrong."""

    def actuals(self, events, api_key: str) -> list[Actual]:
        """Each stored event's first-published value per measure, with its unit."""
```

From there, with no other change:

- `load-releases` stores its events, all-or-nothing with the other flows.
- `load-prices` measures every instrument around them, and `raw-move --event gdp` compares those
  days with ordinary days, which now exclude GDP days too.
- `load-surprises` asks every expectation source about its actuals (the 12-month trend works on any
  measure), and `surprise --event gdp` gives its verdict.

Fetching and parsing the outside source go in `src/fortuneteller/sources.py`, as for the others.

The same event type from another country is another flow: the same `event_type`, its own
`country`, `zone`, `type_code` and `cli_name`. Its events are stored and read apart from the US's;
`EVENT_FLOWS` refuses two flows sharing a (type, country) pair, a type code or a name. Its 12-month
trend and its `surprise` report use its own events only, even with the same measure names as the
US's ([country-aware events](steps/country-aware-events.md)). A market outside New York gives its
`PriceSeries` its own close time and `zone`.

A lesser release sets `lesser = True` ([jobless claims](steps/jobless-claims.md), the first): its days
are no other flow's shared or busy days, and its own tables keep only the days it has alone.

Another office's statements are one more `StatementFlow`
([scheduled statements](steps/scheduled-statements.md)): its calendar, its title prefix and the
holders with their last day in office.

## A new expectation source

Write one class in `src/fortuneteller/expectations.py` and add it to `EXPECTATION_SOURCES`.

```python
class Consensus:
    name = "consensus"            # stored as surprises.baseline
    label = "the consensus"       # how reports name it

    def expectations(self, events, actuals, api_key: str) -> list[Expectation]:
        """One Expectation per actual it has a forecast for: same event, measure and unit, and
        known_at, naive UTC, when the forecast was made."""
```

Every expectation is checked before a surprise is computed: its event is stored and has a surprise,
an actual exists for its measure, the units match, and it was known strictly before the
announcement. One failure refuses the whole load and names it. A missing expectation is not a
failure; that event simply has no row from this source.

To give the new source the verdict for an event, put its combination first in that flow's
`surprise_rule`; anywhere else in the rule, it is shown as context.

## A new country's food basket: the checklist

Every country's food basket on the predictions page is held to the features below. A new
country's spec copies the list and says, for each feature, *done*, *not needed* or *not possible*
with the reason. When a step adds a feature to any country, it adds a row here and a mark for
every country in the same change; a country without it gets *not yet* until a step gives it or a
reason says why not. Asked for by the owner on 2026-12-02.

✓ done · — not needed · ✗ not possible (reason below) · ○ possible, not yet

| # | Feature | US | UK | Canada | Germany | Switzerland | China |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | **Food as a whole:** a line for all food, tested over the year | ✓ 3 CPI lines | ✓ RPI | ✓ CPI, food bought in shops | ✓ CPI | ✓ CPI, food and drinks | ✓ CPI, no forecast before 2030 |
| 2 | **Each food:** a line per product or kind of food, each tested on its own | ✓ 52 products | ✓ 37 products | ✓ 39 kinds | partly: 9 kinds, no forecast before 2031 (a) | partly: 9 kinds, no forecast before 2040 (e) | partly: 11 kinds, no forecast before 2030 at the earliest (f) |
| 3 | **A shop price shown:** a real product's latest price beside its line | ✓ | ✓ to January 2025, then worked out (g) | ✓ an example product | ○ b | ✗ e | ✗ f |
| 4 | **The year's change in words:** a line with no price says how much it rose or fell over 12 months, not an index number | ✓ c | ✓ RPI | ✓ | ✓ | ✓ | ✓ China's published |
| 5 | **A stopped series carried on:** joined forward by an index, only where a join check passes | — | ✓ ONS prices to 2025 | — | ✓ OECD to 2018 | ✓ OECD to 2025 | — |
| 6 | **A failed join explained:** no forecast, and the line says why | — | ✓ | — | ✓ | ✓ | — |
| 7 | **One outage, one gap:** a source that fails leaves out only what it feeds, named on stderr | ✓ per product | ✓ per product | ✓ prices apart from indexes; ✗ d | ✓ one line | ✓ kinds apart from the whole | ✓ one line |
| 8 | **The currency named:** in the intro or beside the price | ✓ $ | ✓ £ | ✓ Canadian dollars | — no prices | — no prices | — no prices |
| 9 | **An intro in plain words:** the source named, what an index or CPI is | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| 10 | **The rest folded:** lines without a forecast folded below, each with why; hidden when empty | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| 11 | **Kept and graded:** each forecast kept in `basket.csv` and graded at its end | ✓ | ✓ | ✓ | ✓ | ✓ | — no forecast yet |
| 12 | **Page checks:** 390 and 1280 px, light and dark, nothing cut off | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| 13 | **A no-finance reader** understands the intro and lines | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| 14 | **The owner approved the words,** printed in full | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| 15 | **Tests:** the parsing and the join where there is one, with fake replies | ✓ `test_stated_forecasts.py` | ✓ | ✓ | ✓ | ✓ | ✓ |
| 16 | **The outage, tested:** a test that a failed source leaves out only what it feeds, and names it (row 7) | ✓ one food | ✓ one product | ✓ the prices apart | ✓ Germany whole | ✓ Eurostat, OECD | ✓ OECD |
| 17 | **Another forecaster's record:** an official forecaster's own forecasts shown, graded against what happened ([step 75](steps/usda-food-forecasts.md)) | ✓ the USDA's | ○ | ○ | ○ | ○ | ○ |
| 18 | **In every page language:** each line's name, example product and index name a `food.` key, its sentences `basket.` keys, written in all nine catalogs; a new item or sentence ships in all nine in the same change ([step 96](steps/languages.md), row 3c) | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |

**Why not, and whether it could be:**

- **a. Germany, each food,** partly done 2026-12-02 ([step 72](steps/germany-foods.md)):
  Eurostat's nine kinds of food (HICP, 2018 classification) from 1996, shown with the year's
  change; 25 tested years at most, where 30 are needed, so the first forecast comes in 2031 at the
  earliest (milk and oils, 20 tested, about 2036). Single products: Destatis has an index per product from 1991, but its database needs a
  registered account.
  *2026-12-04* ([step 78](steps/dbnomics.md)): DBnomics copies 60 of Destatis's food and drink
  products without an account, monthly to 2026-10 but only from 2015, so 4 to 6 spans called
  where 30 are needed; they could be shown with the year's change, no forecast.
- **b. Germany, a shop price.** Germany publishes no average shop prices of single products. Not
  possible from a public source.
  *2026-12-04* ([step 81](steps/open-prices.md)): **closable, 8 of 9 kinds.** Open Prices,
  shoppers' receipts, has a price in each of September to November 2026 from at least 2 shops for
  8 kinds (not oils and fats), also when only places tagged as shops count; the 14 read by hand
  agree with their receipts and tags. Building it: count shops only, leave out offers, and say it
  is one shop's price, not Germany's.
- **c. US, the year's change,** done 2026-12-02 (#535), approved by the owner. The three CPI
  lines gave an index ("index 322.9 in October 2026"); they now give the change on the same month
  a year before, matched by date. October 2025 has no US figure, so until November 2026's lands
  they give September's and say why. Matching by date now guards Canada and Germany too.
- **d. Canada, indexes in one request.** If StatCan refuses the indexes, Canada is left out.
  Asking each index apart would not help: all 39 come from one table, 18-10-0004, and StatCan
  refuses a whole table at a time, as it did the prices' table on 2026-12-02.
- **e. Switzerland, each food and shop prices** ([step 73](steps/swiss-food-basket.md)):
  Eurostat's nine kinds of food from 2004-12, shown with the year's change; 16 tested years at
  most, so no forecast before 2040 at the earliest (sugar, 10 tested, about 2046). The statistics office (BFS) publishes its detail only
  as Excel files, and no free file of average shop prices was found on 2026-12-02.
  *2026-12-04* ([step 78](steps/dbnomics.md)): DBnomics has no Swiss price office; the 74
  datasets its search finds are copies of the OECD, Eurostat and others.
  *2026-12-04* ([step 81](steps/open-prices.md)): Open Prices has 68 Swiss prices from
  September to November 2026, a price every month for 1 kind of 9 (ready meals); 5 are needed.
- **f. China, each food and shop prices** ([step 74](steps/china-food-basket.md)): China's
  statistics bureau (NBS) publishes its detail on a data site whose API answered 403 Forbidden on
  2026-12-03, and the OECD's dataset has no kinds of food for China.
  *2026-12-04* ([step 78](steps/dbnomics.md)): DBnomics's copy has 11 kinds of food, but only
  2025-02 to 2026-02. **Possible:** NBS's new data platform (the route econ-data-harvester uses)
  answered the laptop with the national eggs index monthly, 1995-01 to 2026-10, unbroken; 23
  spans called, 30 needed. Only eggs was read; a later step could read the other kinds from it.
  *2026-12-05* ([step 82](steps/china-foods.md)): partly done: 11 kinds from NBS's new data
  platform, shown with the year's change, no forecast before 2030 at the earliest.
- **g. The UK, a shop price after January 2025** ([step 81](steps/open-prices.md)): *2026-12-04*:
  Open Prices has 75 UK prices from September to November 2026, none of the 37 products every
  month (5 needed), and 3 of the 5 read by hand were wrong (a £90 tin of tomatoes, plain flour
  matched as self-raising). Not enough.

## Checking the change

Run every report with `main`'s code and with the change on one database: anything already measured
must come out byte-identical. `docs/schema.md` gets the new `event_type`, measure or baseline value
in the same change.
