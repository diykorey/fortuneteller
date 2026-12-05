# China's kinds of food

> Step 82 of the [Roadmap](../roadmap.md). The owner's choice of 2026-12-04, after Open Prices
> ([why](../decisions.md#2026-12-04-open-prices-and-chinas-kinds-of-food-after-gdelt-by-the-owner)):
> China's kinds of food from its statistics bureau's new data platform, shown with the year's
> change, no forecast until 30 spans are called. Terms are in the [Glossary](../glossary.md):
> *yearly test*, *yearly grid*, *called*, *tie*, *NBS*, *CPI*.

## The goal

**In plain words:** the China part of the predictions page shows, under food as a whole, eleven
kinds of food (grain, eggs, pork, fresh vegetables …), each with how much its prices changed over
the last year, as China's statistics bureau published it, and why it has no forecast yet.

At the end: eleven lines in China's fold (the folded list under China's forecasts, headed by the
code as "The other *n*, with no forecast and why"), as Germany's nine kinds are
([step 72](germany-foods.md)); the checklist's row 2 for China becomes *partly*.

## The way to reach it

- **The source.** NBS's new data platform (`data.stats.gov.cn/dg/website/`), the route
  [step 78](dbnomics.md#results) found: its index tree, and a POST per series asking for the
  national figure (`da` = `000000000000`) month by month. It answers with a `Referer` of its own
  page and `X-Requested-With: XMLHttpRequest`, as its page sends them; the old address still
  answers 403. No key and no account.
- **The figures are changes, not an index.** NBS publishes each kind as *the same month last year
  = 100* (`上年同月=100`): 110.1 means 10.1% dearer than a year before. So:
  - *the year's change* is NBS's own figure for its latest month less 100, to 0.1, as China's
    whole line shows China's published change ([step 74](china-food-basket.md)); where the
    latest month asked has no figure, the latest month that has one, named, as `year_change`
    does for the other countries;
  - *the yearly test* is run on the spans of the *yearly grid* from each kind's first month: the
    span ending in month *m* went up when *m*'s figure is above 100, down below it, and is
    *unchanged* at exactly 100; an unchanged span, and a span whose end month has no figure, is
    left out, the grid not moving. Each span is *called* the way more of the earlier spans went;
    a *tie* (as many earlier ups as downs) calls nothing; the first 5 only start the count. A
    forecast needs 30 called, then the glossary's *holds* bars; no kind reaches 30 here, so no
    *right* count is judged. A line's "past years" are its called spans, one per year.
- **Seen while orienting on 2026-12-05, before this rule was written,** and stated so nothing is
  hidden: the catalogue *national food CPI (same month last year = 100)* holds 15 series,
  matched to page names by NBS's full name with its spaces trimmed, exactly (each in the
  evidence, e.g. `粮食类居民消费价格指数 (上年同月=100)`); the
  first and last months with a figure, those two figures, and the count of figures of each were
  printed, nothing else ([evidence](china-foods-spec.txt); the figures printed then are not in it):

  | NBS's name | Page name | Months with a figure |
  | --- | --- | --- |
  | 粮食 grain | Grain | 1995-01 to 2026-10, 382 |
  | 畜肉 livestock meat | Meat, not counting poultry | 2016-01 to 2026-10, 130 |
  | 蛋 eggs | Eggs | 1995-01 to 2026-10, 382 |
  | 水产品 aquatic products | Fish and seafood | 1995-01 to 2026-10, 382 |
  | 鲜菜 fresh vegetables | Fresh vegetables | 1995-01 to 2026-10, 382 |
  | 鲜果 fresh fruit | Fresh fruit | 2003-01 to 2026-10, 286 |
  | 食用油 edible oil | Cooking oil | 2021-01 to 2026-10, 70 |
  | 猪肉 pork | Pork | 2011-01 to 2026-10, 102 of 190 months |
  | 牛肉 beef | Beef | 2021-01 to 2026-10, 70 |
  | 羊肉 mutton | Lamb | 2021-01 to 2026-10, 70 |
  | 奶 milk | Milk | 2005-01 to 2026-10, 174 of 262 months |

  Left out: food as a whole (1998-01 on; the OECD's from 1993 stays, step 74); meat, poultry and
  their products, whose last figure is more than 12 months before the newest series' (2015-12),
  the rule for any series that stops; cigarettes and alcohol (not food).
- **The page.** The eleven lines go in China's fold, headed as the other countries' folds are.
  China's intro, which says its website "does not answer programs like this one, so there are …
  no kinds of food here", changes to name NBS as the source of the kinds; the new words are
  printed in full for the owner before publishing. Meat and pork, beef and lamb are all shown,
  as NBS publishes them; the meat line's name says it leaves out poultry, which is all NBS's
  name 畜肉 (livestock meat) tells.
- **One outage, one gap.** NBS failing leaves the eleven out, named on stderr as
  "food basket: China's kinds of food: NBS: …"; food as a whole, from the OECD, stays. A kind NBS
  does not send is named and left out alone.

## The rule, fixed before anything is measured

Written 2026-12-05, after the months were counted and each series' first and last figures
printed (above); nothing else was worked out.

- **Expected outcome:** eleven lines, each *too few*, none with a forecast. By the count alone, at
  most: grain, eggs, fish and seafood, fresh vegetables 26 called (31 spans to 2026-01, less the
  first 5); fresh fruit 18; milk 16 less its missing months' spans; pork 10 less its missing
  months'; meat 5; cooking oil, beef, lamb 0. Ties and unchanged spans lower each, as eggs' 23 in
  [step 78](dbnomics.md#results). Any count below these bounds is within the expected outcome: nothing
  is forecast, so no point value is expected.
- **Each line's year's change** equals NBS's figure for October 2026 less 100, to 0.1, as the
  recount reads it from the same reply.
- **The recount,** `cn_kinds.py`, written for this step and shown in the evidence: it reads the
  saved replies with its own code and prints for each series NBS's own name, its months, its
  figure for the latest month and its spans called, without the code's table of page names. A
  page name set against the wrong series shows as an NBS name that does not match.
- **If any kind has 30 called or more** (it cannot, by the count), Results says why and the line
  shows what the code gives.

## What this step does not do

- No forecast, no shop prices, no change to the line for food as a whole, no regions or cities.
- No other country.

## The checklist

| # | Feature | China, after this step |
| --- | --- | --- |
| 2 | Each food | partly: 11 kinds, no forecast before 2030 at the earliest (grain, eggs, fish and seafood, fresh vegetables; cooking oil, beef and lamb about 2056) |
| 7 | One outage, one gap | ✓ NBS apart from the OECD |
| 10 | The rest folded | ✓ the eleven, each with why |
| 12–14 | Page checks, reader, owner's words | ✓ in step 2 |
| 15–16 | Tests, and the outage tested | ✓ in step 1 |

## The steps

| # | Step | Done when |
| --- | --- | --- |
| 1 | The eleven lines | Tests, with fake replies in NBS's shape: the tree read to the eleven series by NBS's names; a reply read into months with their figures; a span's way from a figure above, below or at 100, a missing month leaving its span out; NBS failing leaves the eleven out and named while food as a whole stays; a line reads "*name*: up *x*% over the 12 months to *month*. No forecast: only *n* past years could be tested, and 30 are needed.", then what the code adds to every too-few line, as Germany's do; with none called, "No forecast: no past year could be tested yet, and 30 are needed." The real replies' eleven lines, their called spans and changes printed against the recount's, each equal. |
| 2 | The page | At 390 and 1280 px, light and dark, the page's `scrollWidth` equals its `clientWidth` and no element in the China part has `scrollWidth` above its `clientWidth` + 1; a fresh no-finance reader, given the intro and the grain, meat and cooking oil lines, says rightly that there is no forecast, why, the year's change, and what the meat line holds; the owner approves the words, printed in full. Two kinds' (grain's and pork's) October 2026 figures read by hand off NBS's own page (data.stats.gov.cn, the national series), equal to the lines' (*added 2026-12-05, at the spec's review*). The checklist's rows for China as above, and note f gains a line dated with the day: "partly done: 11 kinds from NBS's new data platform, shown with the year's change, no forecast before 2030 at the earliest." The *China part* is the page's element `.country[data-country=china]`. |

## Results

Measured 2026-12-05 ([evidence](china-foods-step1.txt): the code by `cn_code.py`, the recount by
`cn_kinds.py`, both on the same saved replies; the hand check; the page checks; the readers'
answers; the tests). The most a count could be is the rule's bound; for pork and milk, the
yearly spans with a figure (`cn_gaps.py`, section 1c) less the 5 that start the count.

**In plain words:** China's part now shows eleven kinds of food, each with how much its prices
changed over the year to October 2026 as NBS published it, from fresh vegetables down 16.9% to
eggs up 10.1%. None has a forecast: the most tested is fresh vegetables with 26 past years of the
30 needed, and cooking oil, beef and lamb have none yet. This is the outcome the rule expected.

| Kind | Months with a figure | Called (most it could be) | Year's change | Verdict |
| --- | --- | --- | --- | --- |
| Grain | 1995-01 to 2026-10, 382 | 25 (26) | −0.5% | too few |
| Meat, not counting poultry | 2016-01 to 2026-10, 130 | 3 (5) | −2.7% | too few |
| Eggs | 1995-01 to 2026-10, 382 | 24 (26) | +10.1% | too few |
| Fish and seafood | 1995-01 to 2026-10, 382 | 23 (26) | −0.3% | too few |
| Fresh vegetables | 1995-01 to 2026-10, 382 | 26 (26) | −16.9% | too few |
| Fresh fruit | 2003-01 to 2026-10, 286 | 18 (18) | −3.8% | too few |
| Cooking oil | 2021-01 to 2026-10, 70 | 0 (0) | −1.1% | too few |
| Pork | 2011-01 to 2026-10, 102 of 190 | 3 (3: 8 of its 15 yearly spans have a figure) | −8.6% | too few |
| Beef | 2021-01 to 2026-10, 70 | 0 (0) | +8.7% | too few |
| Lamb | 2021-01 to 2026-10, 70 | 0 (0) | +5.8% | too few |
| Milk | 2005-01 to 2026-10, 174 of 262 | 8 (8: 13 of its 21 yearly spans have a figure) | −1.2% | too few |

- **Expected outcome:** met. Eleven lines, each *too few*, each count at or under its bound, none
  with a forecast (`cn_code.py`, section 1a).
- **Each line's year's change** equals NBS's October 2026 figure less 100 as the recount reads it,
  and each called count and "rose in" count equals the recount's, all eleven (sections 1a and 1b).
  Every figure came back with the national code `000000000000` (1b).
- **The hand check:** NBS's own page, the national food catalogue's column for 2026年10月, shows
  grain 99.5 and pork 91.4, the lines' −0.5% and −8.6%; the other nine in that column equal their
  lines too (section 2).
- **Tests:** `tests/test_china_foods.py`, 7 tests (`uv run pytest tests/test_china_foods.py`,
  section 5): the tree read by NBS's names, a reply read to
  months, another place's figure and a page not NBS's failing, a span's way against 100 with an
  unchanged and a missing month left out, the eleven built too few with the line's words, a series
  stopped over 12 months before left out and named, NBS failing named while food as a whole stays.
- **The page:** at 390 and 1280 px, light and dark, the page's `scrollWidth` equals its
  `clientWidth` and no element of `.country[data-country=china]` overflows; the part holds China's
  12 lines, food as a whole and the eleven (`measure.js` in Chrome, section 3). A fresh
  no-finance reader, given the intro and the grain, meat and cooking oil lines, said there is no
  forecast, that 30 tested years are needed and grain has 25, grain down 0.5%, and that the meat
  line leaves out poultry (section 4). It found one new clause ambiguous; it was reworded, and a
  second fresh reader read the new paragraph (section 4). It also found the wording every
  country's part shares ("the guess", "too few yet") unclear; that wording is not this step's and
  is left as it is.
- **The owner's approval of the words:** given 2026-12-05, the words printed in full in the console.

## How you know it is right

- **A name on the wrong series.** The recount prints NBS's own name beside each figure, without
  the code's table, so a page name set against the wrong series shows.
- **A change read the wrong way.** A figure of 95 is a fall of 5%, not a rise; the test of a span's
  way and the recount's change both read it, and the year's change must equal NBS's to 0.1.
- **The wrong place.** NBS's figures are asked by a region code; the request asks for the
  national code alone, and the recount prints the code each figure came back with; a figure with
  another code fails the test that reads a reply.
- **A month misread by both.** The code and the recount read the same replies, so a shared
  misreading of `dt` would pass them both; two kinds' figures are read by hand off NBS's own page
  (step 2), and the recount prints each latest figure's `dt` as NBS sent it.
- **A chained index's drift.** China reweights its basket every five years, and a chained index's
  change then differs from the published one ([step 74](china-food-basket.md)); reading NBS's
  published changes directly, there is no chain to drift.

## Technical details

- The index tree: `GET .../publicrelease/web/external/getCatalogsAndIndexTree?code=1` (monthly).
  The catalogue `全国食品类居民消费价格指数 (上年同月=100)` holds the series as nodes of
  `type` `indicator`, each with an `_id` and a `name`.
- A series: `POST .../getEsDataByIndicatorIdAndDa` with the JSON body `cid` (the catalogue's
  `_id`), `id` (the series' `_id`), `da` `000000000000`, `dt` "", `rootId` (the monthly tree's
  `_id`) and `dts`, the months asked (`199001MM` …). The reply's `data` holds one point per month
  asked: `dt`, `v` (the figure, or "" for none) and `code`.
- The page names are matched to NBS's names, not to its `_id`s, which may change when NBS
  rebuilds its tree.
