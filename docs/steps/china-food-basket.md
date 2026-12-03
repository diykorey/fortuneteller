# China's food basket

> Step 74 of the [Roadmap](../roadmap.md). The last country in the owner's order of 2026-12-01
> ([why](../decisions.md#2026-12-01-the-food-basket-for-each-country-products-first-by-the-owner)),
> "as its data allows". Held to [the country checklist](../extending.md#a-new-countrys-food-basket-the-checklist).
> Terms are in the [Glossary](../glossary.md): *yearly grid*, *CPI*.

## The goal

**In plain words:** the predictions page gets a China part: food in Chinese shops as a whole,
with how much its prices changed over the last year, and why it has no forecast yet.

At the end: a China part on the page, one line, built by the code the other countries use.

## The way to reach it

- **Food as a whole.** The OECD's index for China, food and non-alcoholic drinks
  (`CHN.M.N.CPI.IX.CP01.N._Z`: China, monthly, the CPI as an index, COICOP's `CP01`), monthly
  from 1993-01; on 2026-12-03 it ran to 2026-10, 406
  months, none missing ([evidence](china-food-spec.txt)). Read by step 69's
  `parse_oecd_months`.
- **Too few years, by the count alone.** The *yearly test* ([step 65](food-basket.md)): on the
  yearly grid from the first month, 1993-01, each 12-month span is *called* up or down by
  whichever way more of the earlier spans went; a *tie* (as many up as down) calls nothing, an
  *unchanged* span (ending where it started) is left out, and the first 5 spans only start the
  count. A forecast needs at least 30 called (*too few* below that). There are 33 spans to
  2026-01, so 28 at most are called: no forecast. With no ties, 30 called comes with the span to 2028-01, read
  in early 2028. The line shows the year's change (`year_change`, as Germany's kinds).
- **The change shown is China's own.** *Amended 2026-12-03, at step 1:* the index's change
  (−2.64% for October 2026) missed the OECD's own year-on-year figure (−2.9%) by more than 0.1
  point. Over 394 months the two agree to 0.1 point in 261; in 2016, 2020, 2021 and 2026 they
  differ by 0.5 to 0.7 on average (`cn_agree.py`), which fits China reweighting its basket every
  five years (2016, 2021, 2026): its published change
  follows the new weights, the chained index does not. The line shows the published figure
  (`CHN.M.N.CPI.PA.CP01.N.GY`, the one news reports give), for the index's latest month; where
  that month has none, the index's own change. The yearly test stays on the index.
- **No kinds of food, no shop prices.** China's statistics bureau (NBS) publishes its detail on
  its data site, whose API answered 403 Forbidden on 2026-12-03 ([evidence](china-food-spec.txt));
  the OECD's dataset has no kinds of food for China (`CHN.M.N.CPI.IX.CP011.N._Z`: "NoRecordsFound"),
  and Eurostat covers only Europe. Neither kinds nor shop prices are shown.
- **One source.** The OECD failing leaves China's part out, named on stderr as
  "food basket: China: Food (CPI): OECD: …", as the other countries' failures are.

## The checklist

| # | Feature | China |
| --- | --- | --- |
Marks as the checklist's: ✓ done (by this step) · — not needed · ✗ not possible.

| # | Feature | China |
| --- | --- | --- |
| 1 | Food as a whole | ✓ CPI, no forecast before 2028 |
| 2 | Each food | ✗ NBS's API refuses automated requests; the OECD has none |
| 3 | A shop price shown | ✗ the same |
| 4 | The year's change in words | ✓ |
| 5–6 | A stopped series carried on; a failed join explained | — one series, no join |
| 7 | One outage, one gap | ✓ the OECD failing leaves the part out |
| 8 | The currency named | — no prices |
| 9–10, 12–14 | Intro, fold, page checks, reader, owner's words | ✓ |
| 11 | Kept and graded | — nothing to keep until a forecast; then as the others |
| 15–16 | Tests, and the outage tested | ✓ |

## The rule, fixed before anything is measured

Written 2026-12-03, with only the months counted: no change or count of rises was worked out
before this.

- **Expected outcome:** one line, *too few*, with between 20 and 28 called (28 less its ties
  and unchanged spans; under 20 would mean many more ties than any food index so far), and no
  forecast. Nothing is forecast, so the year's change has no expected value: it must equal,
  to 0.1 point, the recount's and the OECD's own year-on-year figure for the same month, the
  latest the reply holds. *Amended 2026-12-03, at step 1:* the two did not agree (above); the
  line's change must now equal the published figure exactly, and the recount prints both.
- **If it has 30 called or more** (it cannot, by the count), Results says why and the line
  shows what the code gives.

## What this step does not do

- No kinds of food, no shop prices, no NBS figures, and no new event flows (China's events are
  [China's step](china.md)).

## The steps

| # | Step | Done when |
| --- | --- | --- |
| 1 | The line | Tests in `tests/test_china_food_basket.py`: a made-up OECD reply of 406 months rising 2% a year read into one line, *too few*, with its year's change of +2.0%; the OECD failing leaves it out and names "China" on stderr. The real line's verdict and its spans, up, down, called and right printed against the recount, equal in each; its change equal to the recount's and the OECD's year-on-year figure to 0.1 point. |
| 2 | The page | The page's width (`scrollWidth`) equals its visible width (`clientWidth`) at 390 and 1280 px, light and dark, and no element of the China part is wider than it shows by more than 1 px; a fresh no-finance reader, given the China intro and line, says it has no forecast, that too few years could be tested, and the change over the year; the owner approves the words, printed in full. The checklist gains a China column with the marks above. |

## Results

**Steps 1 and 2, 2026-12-03: done. One line, too few, as expected; the change shown is China's
published one, after the index's missed it.** Everything below is in
[`china-food-step1.txt`](china-food-step1.txt), with its scripts.

- **The expected outcome, met:** one line, *too few*, 26 called (between 20 and 28; 28 less 2
  ties, none unchanged), 18 right, 24 years up and 9 down of 33 spans, no forecast; 406 months,
  1993-01 to 2026-10, none missing. The recount (`cn_recount.py`) and the code (`cn_code.py`)
  give the same in each count; the recount prints the reply's own labels (China, food and
  non-alcoholic beverages, consumer price index) and its first span, 1993-01 to 1994-01.
- **The year's change, not met as first written:** the index gives −2.64% for October 2026 on
  October 2025, the OECD's own year-on-year figure −2.9%; 0.26 point apart, over the 0.1 bar.
  Amended at step 1 (above): the line shows −2.9%, equal to the published figure, as the
  amended bar asks.
- **When a forecast can come:** 30 called needs 4 more spans with no tie, the last to 2030-01,
  read in early 2030; *amended 2026-12-03, at results:* not 2028, which the spec gave from 28
  called before the 2 ties were counted.
- **Tests, met:** `uv run pytest tests/test_china_food_basket.py`, 4 passed: the line, too few,
  with its +2.0%; the OECD failing leaves China out and names it; China's published figure used
  for the same month; one for another month not used.
- **The page, met:** rendered by `render_all.py` with today's code on the published page's data,
  served on localhost and measured by `measure-china.js`: 375 of 375 px at 390 and 1265 of 1265
  at 1280, light and dark (dark forced by the page's own dark rules), nothing in the China part
  cut off. *Amended 2026-12-03, at step 2:* a country with no forecast shows its lines without a
  fold (no "The other 1"); the other five countries' parts measured unchanged. Measured before
  the intro's last rewording.
- **The reader, met:** all four right (no forecast and why, down 2.9%, from the OECD, why no
  single foods). They asked why 26 years when 1993 to 2026 is 33; the intro now says why, and
  "the line" became "the line below"; the reworded intro was not read again.
- **The owner approved the words,** printed in full with the choice of −2.9% over −2.6%, on
  2026-12-03.
- **What it means in plain words:** China now has a part on the page: food prices down 2.9%
  over the year to October 2026, with no forecast before 2030, as only 26 years can be tested.

## How you know it is right

- **The recount:** a script apart from the code reads the saved reply, prints its own labels
  (the reply's "Reference area" and "Expenditure", so a wrong series shows), runs the yearly
  test printing its first span's months (1993-01 to 1994-01, so a wrong grid shows) and works
  out the year's change.
- **A second figure:** the OECD's own year-on-year percent for China's food
  (`CHN.M.N.CPI.PA.CP01.N.GY`), a different measure in the same dataset, for the latest month;
  it must equal the line's change to 0.1 point.

## Technical details

- **Code:** `study.py`: `CHINA_FOOD`, `CHINA = "China: "`. `__main__.py`: `china_food()`, and
  China in `basket_words`' prefixes. `predicts.html`: a `china` part.
