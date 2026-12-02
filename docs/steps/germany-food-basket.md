# Germany's food basket

> Step 69 of the [Roadmap](../roadmap.md#next-steps-in-order). The owner asked on 2026-12-01 for a
> food basket for every supported country, "all of them one by one", and on 2026-12-02 chose to
> skip the euro area and start with Germany
> ([Decisions](../decisions.md#2026-12-01-the-food-basket-for-each-country-products-first-by-the-owner)).
> Germany is the third country after [the UK](uk-food-basket.md) and
> [Canada](canada-food-basket.md); Switzerland and China follow. It follows
> [the US food basket](food-basket.md) in every rule not named here. Terms are in the
> [Glossary](../glossary.md).

## The goal

**In plain words:** whether food in German shops, as a whole, will cost more a year from now. As
for the other countries, the page says so only where Germany's own past, tested year by year,
says so.

When this step is done, `fortuneteller forecasts` prints a row for German food. The predictions
page's *The food basket* has a Germany part, with one line.

## The way to reach it

- **Only food as a whole, because no free source has each kind of food over enough years.** The
  test needs at least 30 forecasts, so about 35 years of a series. Checked on 2026-12-02:
  - Eurostat's index per kind of food for Germany (its HICP) starts in 1996: about 25 forecasts.
  - Destatis, Germany's statistics office, has an index per kind of food from 1991, about 30
    forecasts at best. Its database no longer answers without a registered account.
  - Germany publishes no average shop prices of single products.

  So, by the decision's fallback, Germany gets its basket only: food as a whole.
- **Two sources, joined as the UK's items are.** The OECD's index of German food prices (its Main
  Economic Indicators, on FRED as `DEUCPIFODMINMEI`, 2010 = 100, not seasonally adjusted) runs
  from 1956-05 to 2018-05 and then stops. The Bundesbank, Germany's central bank, publishes the
  German CPI's food index (series `BBDP1/M.DE.N.VPI.C.C2C011.I20.A`, 2020 = 100, not seasonally
  adjusted) from 1995-01 to now, free and with no key. After 2018-05, the OECD index is carried
  forward by the Bundesbank index's rise since 2018-05: the joined price, as defined for the UK.
  The Bundesbank republishes Destatis's index; Destatis computes it.
  Every span that ends by 2018-05 is the OECD's own.
  *Amended 2026-12-02, after step 1's first run:* the OECD's series is read from the OECD itself
  (its prices dataset, key `DEU.M.N.CPI.IX.CP01.N._Z`, 2015 = 100), not from FRED. The first
  check below failed on FRED's copy: 30 of its months, all from 2015-06, differ from the OECD's
  own by up to 0.47 points, and it lacks 35 months before 1960. The OECD's own starts at 1955-01
  with none missing, so the spans are cut from 1955-01, not 1956-05. The first run's result is
  kept in the evidence (part 3): right 51 of 60, *holds up*, the join 10 of 10. Where this spec
  says 1956-05 elsewhere, the code now starts at 1955-01; the expected outcome stays as written.
  The first check below then compares FRED's copy against the OECD's own, and fails as written
  (the reason for this change).
  A month the Bundesbank marks *Estimated
  value* (its first, early figure for the latest month) is left out until it is final.
- **West Germany before 1991.** Before German unity, a German index is most likely West
  Germany's. Step 1 reads the OECD's own notes for this series; if they say so, the page's intro
  says "West Germany until 1990", and the spans across 1990 and 1991 are tested as they come,
  since the OECD gives one chained series.
- **The join is checked first,** by the UK's rule on the years both exist: for each January to
  January year from 2008 to 2018, the two indexes' 12-month changes must go the same way, with a
  change of exactly 0 counting as not the same. The join passes with at least 8 of the 10 years,
  and with the OECD index's rise over 2008-01 to 2018-01 within a third of the Bundesbank's. Each
  rise is the 2018-01 value divided by the 2008-01 value, and the ratio of the two rises must be
  0.75 to 1.33, as in the UK's code. If it fails, the OECD index is still tested on its own up to 2018-05, its
  verdict and counts printed, and the page gives no forecast: "*the older series stopped in
  2018*".
- **The test:** the US basket's, unchanged. 12-month spans that do not overlap, cut forward from
  1956-05; the first 5 only start the count; *holds* with at least 30 forecasts, at least 60% right
  and p below 0.01.
- **On the page:** a Germany part under Canada's, with its own short intro and one line, shown as
  Canada's basket is, for instance: "*Food (CPI): up 1.8% over the 12 months to October 2026.
  Likely to be higher in October 2027 than in October 2026. Tested on 63 past years …*" (numbers
  made up), or why there is no forecast. The intro's words are printed in full for the owner before the page is published.

## The rule, fixed before anything is measured

- **Per series:** the join check (years the same way of years checked, the ratio, pass or fail),
  then the US basket's verdict, counts and the forecast now.
- **Expected outcome, written first:**
  - The join passes, with at least 9 of the 10 years the same way and a ratio from 0.9 to 1.1.
    Both are indexes of the same thing, German food in shops, so they should differ little.
  - German food has at least 60 forecasts: 1956-05 to 2026-05 is 70 spans, less the 5 that start
    the count, 65, and a few may be lost to a tie (no forecast) or a span with no change. It holds
    *up*, right at least 75% of the time: food in German shops rose in most years, as in the US,
    UK and Canada, where food as a whole was right 80% or more.
    *Amended 2026-12-02, before measuring, with the goldfish review:* "right at least 45 times
    in 60" became "at least 75%", the same bar at 60 forecasts.
  - It does not hold *down*.

## What this step does not do

- It does not test any kind of food on its own, and it does not register for Destatis's database.
- It does not build the euro area, which the owner chose to skip.
- It does not change the US, UK or Canada parts.

## The steps

| # | Step | Done when |
| --- | --- | --- |
| 1 | The join, the test and the forecast | `fortuneteller forecasts` prints the join check and a row for German food. Tests on a made-up Bundesbank reply: months read oldest first, an *Estimated value* month left out. The checks in *How you know it is right* pass. |
| 2 | The page's Germany part | 390 and 1280 px, light and dark: the page scrolls exactly its frame's width and no text box in the Germany part is cut off, measured. A fresh reader with no financial training, given the Germany intro and its line, says whether a forecast is made, over what months, and about what; right. The owner approves the words, printed in full in the console. |

## Results

**Step 1, 2026-12-02: German food holds *up*, right 56 of 66, and the join passes 10 of 10.**
Every expected outcome is *right*. The first check fails as written, on FRED's copy, and that
failure is why the code now reads the OECD itself (the amendment above); the others pass, but for
the OECD's notes on West Germany, which were not found. *Holds* means the yearly guess (each year, the way
most earlier years went) was right at least 60 times in 100 over at least 30 years, and far more
often than a coin would be (p below 0.01). Everything below is in
[`germany-food-basket-step1.txt`](germany-food-basket-step1.txt): the lines printed by `uv run
fortuneteller forecasts` (part 1); the recount printed by its script, `de_recount.py`, whose text
is there too (part 2); the first run, on FRED's copy (part 3); and Destatis's press release (part
4). The tests, `uv run pytest tests/test_germany_food_basket.py`, pass (4). The command's last
line counts every pair it prints: 163 pairs, 44 hold, 1.6 by chance. Its one stderr line, that
StatCan held back Canada's shop prices that day, does not touch Germany (#529).

- **The join: 10 of 10 years the same way, ratio 1.00.** *Right*, against at least 9 and 0.9 to
  1.1.
- **Forecasts: 66.** *Right*, against at least 60. The 71 spans from 1955-01 have no month
  missing and none unchanged; 60 rose, 11 fell.
- **German food holds *up*: right 56 of 66 (85%), p 3.5e-09.** *Right*, against at least 75%.
- **It does not hold *down*.** *Right.*
- **The checks** (part 2, `de_recount.py`):
  - *The OECD series, from the OECD itself:* the code now reads it, so this check compares FRED's
    copy against it instead. 680 of FRED's 710 months equal the OECD's within 0.1 points, rescaled
    to FRED's 2010 = 100. The other 30 run from 2015-06 to 2018-05, FRED's last three years,
    off by up to 0.47. FRED's copy also lacks 35 months from 1956-07 to 1959-12, and the OECD's
    has none missing. Why the last three years differ is not in either download; a revision of
    those years by Destatis after FRED's copy was made is the likely cause, not shown. The
    Januaries 1995 to 2018 go the same way in the OECD and the Bundesbank in 23 of 23, against at
    least 20.
  - *What the series covers:* the OECD's download names it *food and non-alcoholic beverages*.
    Its 12-month change to October 2026, 0.2% (printed by the script), is the figure Destatis's
    table gives for that group, while the Bundesbank's series, after 2018-05, is food alone. So
    the joined line is food and drink to 2018-05 and food after; the join check found the two
    going the same way in every year from 2008 to 2018. The OECD's notes on West Germany before
    1991 are not in the download, so the page will not say it.
  - *The join, recomputed from the Bundesbank's website CSV* (a different file from the reply the
    code reads): 10 of 10, ratio 0.9955. Joined months, recomputed: 2018-06 105.9804 and 2022-01
    117.2922, equal from both Bundesbank files; 2026-10 150.1297, from the web service alone,
    since the website file ends at 2026-06. The command does not print joined months; the test
    checks the joining.
  - *The verdict, recomputed:* spans 71, up 60, down 11, right 56 of 66, p 3.5e-09, *holds*, now
    *up*: all equal the command's. The OECD's Januaries 1960, 1990 and 2010 (30.38, 68.49, 88.52)
    are FRED's (34.07, 76.82, 99.30, part 3 of the first recount's run) divided by the same
    1.12173 each: one series, on a different base year.
  - *Against another source:* the joined 12-month change to October 2026, 0.4% (printed by the
    script), equals the food change in Destatis's press release of November 2026 for October,
    0.4% (part 4).
- **What it means in plain words:** food in German shops cost more than a year before in 60 of
  the 71 years since 1955, and the yearly guess was right 56 times in 66. The guess now is *up*:
  food is likely to cost more in October 2027 than in October 2026. As for the other countries,
  this mostly says that prices in general rise. Step 2 puts it on the page.

**Step 2, 2026-12-02: the page's Germany part passes all three checks, on its final words.**
Everything below is in
[`germany-food-basket-step2.txt`](germany-food-basket-step2.txt): the line as the page builds it,
by `render_basket4.py`, whose text is there too (part 1); the widths (part 2); the reader (part 3);
the approval (part 4).

- **Widths, measured in Chrome** by `measure-de.js` (its text in the evidence): the page's width
  equals its frame's, 375 of 375 px at 390 and 1265 of 1265 at 1280 (each frame less its 15 px
  scroll bar), light and dark (dark forced by the page's own dark rules), and nothing in the
  Germany part cut off (0 in each). The part shows its one line, with a forecast. The intro then
  read "went the same way" where it now reads "rose or fell together"; the words are the same
  length within a line.
- **The reader, right, twice:** a first reader, given "the two went the same way", and a second,
  fresh, given the final words, each said: a forecast is made, for October 2026 to October 2027,
  about food in German shops as a whole, not one product; and food rose 0.4% over the last 12
  months. The first was unsure of "went the same way", which became "rose or fell together"; the
  other words they asked about are explained in the page's general part, not given to them.
- **The owner approved the words**, printed in full in the console, on 2026-12-02.
- **What it means in plain words:** once merged, the evening's page has a Germany part: food in
  German shops as a whole is likely to cost more in October 2027 than in October 2026.

## How you know it is right

- **The OECD series, from the OECD itself:** the script reads the OECD's own download of German
  food prices (its data explorer, not FRED) and checks every month to 2018-05 against FRED's,
  within 0.1 index points, and reads the OECD's notes on what the series covers: food or food and
  drink, and West Germany or not before 1991. Then every January from 1995 to 2018, not only the
  10 checked, is compared between the OECD and the Bundesbank, the 12-month change going the same
  way in at least 20 of the 23.
- **The join, recomputed:** a script reads FRED's and the Bundesbank's downloads (the Bundesbank's
  as its own CSV file, not the reply the code reads) and recomputes the 10 years, the ratio, and
  three joined months: 2018-06, 2022-01 and the latest, each the OECD's 2018-05 value times the
  Bundesbank's rise since 2018-05. All must equal the command's.
- **The verdict, recomputed:** the same script recomputes the spans, right, forecasts and verdict
  from the joined series. By hand: the Januaries 1960, 1990 and 2010 of the OECD index against
  FRED's page.
- **Against another source:** the latest final month's 12-month change on the page equals the
  change for food in Destatis's press release for that month, which gives one decimal, within 0.1
  points.

## Technical details

- **Code:** `sources.py` gains readers for the Bundesbank's and the OECD's CSV replies. `study.py`'s join check
  takes the years it checks, so the UK's 2015 to 2025 and Germany's 2008 to 2018 use the same
  function. `__main__.py` adds German food to the yearly test and the basket lines, as it does the
  UK's RPI food.
