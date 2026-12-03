# Switzerland's food basket

> Step 73 of the [Roadmap](../roadmap.md). The owner's order of countries for the food basket,
> 2026-12-01: Canada, the euro area (skipped), Germany, Switzerland, China
> ([why](../decisions.md#2026-12-01-the-food-basket-for-each-country-products-first-by-the-owner)).
> Held to [the country checklist](../extending.md#a-new-countrys-food-basket-the-checklist).
> Terms are in the [Glossary](../glossary.md): *HICP*, *COICOP*, *join check*, *yearly grid*.

## The goal

**In plain words:** the predictions page gets a Switzerland part: food and drinks in Swiss shops
as a whole, tested over the year from 1955, and nine kinds of food with the year's change.

At the end: a Switzerland part on the page, as Germany's is, built by the same code.

## The way to reach it

- **Food and drinks as a whole.** The OECD's index for Switzerland, food and non-alcoholic
  drinks (`CHE.M.N.CPI.IX.CP01.N._Z`), from 1955-01 to 2025-12, joined forward by Eurostat's
  HICP for Switzerland of the same scope (`CP01`, food and non-alcoholic drinks, from 2004-12,
  to 2026-10; Eurostat publishes the HICP of the countries outside the EU that trade within its
  single market, Switzerland among them), where the *join check* passes on the ten year-on-year
  changes of the Januaries 2015 to 2025, as Germany's in
  [step 69](germany-food-basket.md) (the check itself is the UK's, step 67). The join is at
  2025-12, the OECD's last month: from there each month is the OECD's December 2025 times
  Eurostat's rise since.
- **Already seen, so not a prediction:** writing this spec, the two downloads were compared: they
  went the same way in all 20 years from 2005 to 2025, and the ratio of their levels was 1.0645
  to 1.0669 in the three Januaries printed ([evidence](swiss-food-spec.txt)). *Amended
  2026-12-02, at results:* over all 21 Januaries 2005 to 2025 it stayed between 1.0626 and
  1.0725 (`ch_recount.py`). The join's outcome below is
  therefore a check, not an expected outcome.
- **Nine kinds of food** from Eurostat's HICP, the same codes and page names as Germany's
  ([step 72](germany-foods.md)), from 2004-12. On the yearly grid from 2004-12 there are 21
  spans to 2025-12; the first 5 only start the count, so 16 at most are called, where 30 are
  needed ([step 65](food-basket.md)'s test): no forecast, and the year's change shown. 30 called
  would need 14 more spans, about 2040.
- **The code:** Germany's Eurostat reading becomes a function of the country, its second
  caller; the OECD reading is step 69's.
- **Shop prices, none.** The Swiss statistics office (BFS) publishes its detailed index only as
  Excel files ([opendata.swiss](https://ckan.opendata.swiss/dataset/landesindex-der-konsumentenpreise-lik-2023)),
  and a web search on 2026-12-02 for its average prices found no file of them.
- **If Eurostat fails:** the OECD's series alone ends at 2025-12; its last span ends then, so a
  forecast made from it would start in the past. The line then gives no forecast, and says
  Eurostat did not answer.

## The checklist

| # | Feature | Switzerland |
| --- | --- | --- |
| 1 | Food as a whole | this step, food and drinks (as Germany's OECD part) |
| 2 | Each food | partly: 9 kinds, no forecast (16 tested at most; 30 needed, about 2040) |
| 3 | A shop price shown | ✗ none found free; BFS's detail is Excel only |
| 4 | The year's change in words | this step |
| 5 | A stopped series carried on | this step: the OECD's, to 2025-12 |
| 6 | A failed join explained | this step, as Germany's words |
| 7 | One outage, one gap | this step: Eurostat failing leaves the kinds out and the whole line without a forecast (above); the OECD failing leaves the whole line out |
| 8 | The currency named | — no prices |
| 9–14 | Intro, fold, kept and graded, page checks, reader, owner's words | this step |
| 15–16 | Tests, and the outage tested | this step |

## The rule, fixed before anything is measured

Written 2026-12-02. *Amended 2026-12-02, before building, with the spec's goldfish review:* the
test and the counts of spans and called added to the expected outcome, and the join moved from
the expected outcome to a check, as seen already; no whole-line number had been worked out then.

- **The test:** step 65's over the year: *holds* needs at least 30 called, at least 60% right and
  p < 0.01 against a coin; *now up* when more past years rose than fell.
- **Expected outcome:** food and drinks as a whole, from 1955-01, gives about 70 spans and at
  least 60 called, and *holds up* with at least 75% right, as every whole-food index has so far:
  the US's three, the UK's RPI food, Canada's food bought in shops and Germany's food
  ([the checklist](../extending.md#a-new-countrys-food-basket-the-checklist), row 1). The nine
  kinds are *too few*, 16 called less ties and unchanged spans.
- **The join check** (seen already, above) must still pass in the code: at least 8 of the 10
  Januaries the same way, and the OECD's rise from 2015-01 to 2025-01 over Eurostat's within
  0.75 to 1.33.
- **If it does not hold,** the line says why, as other lines do, and Results says so.

## What this step does not do

- No Swiss shop prices, no Excel files read, and no new event flows (Swiss events are
  [step 54](switzerland.md)'s).

## The steps

| # | Step | Done when |
| --- | --- | --- |
| 1 | The lines | Tests in `tests/test_swiss_food_basket.py`: the join on made-up series, the line forecast; Eurostat failing gives no forecast and names it; the OECD failing leaves the line out. The real verdict, the join and the nine lines printed against the recount, equal to 0.1 point and in every count. |
| 2 | The page | As [step 72](germany-foods.md)'s step 2: the page's `scrollWidth` equals its `clientWidth` at 390 and 1280 px, light and dark, and no element of the Switzerland part has `scrollWidth` above `clientWidth` + 1; a fresh no-finance reader, given the intro and two lines, says rightly whether each is forecast, why, and its last change; the owner approves the words, printed in full. The checklist gains a Switzerland column, as the table above. |

## Results

**Steps 1 and 2, 2026-12-02: done. Food and drinks holds up, right 47 of 65 (72%), under the
75% expected; the nine kinds are too few, as expected.** Everything below is in
[`swiss-food-step1.txt`](swiss-food-step1.txt), with its scripts.

- **Food and drinks as a whole, partly as expected:** joined, 1955-01 to 2026-10, 71 spans
  (about 70, met), 65 called (at least 60, met), 47 right: 72.3%, p = 0.00021, so it *holds* by
  step 65's test (at least 60% and p < 0.01) and is *now up*: likely higher in October 2027
  than in October 2026. **The 75% expected is not met** (72.3%); the forecast stands, as the
  test, not the expectation, decides it. From `ch_recount.py` and `ch_code.py`, equal.
- **The nine kinds, met:** each *too few*, called 16 (bread and cereals, milk, fruit, ready
  meals), 15 (meat, fish), 14 (oils), 11 (vegetables), 10 (sugar), each 16 at most less ties and
  unchanged spans; 263 months each from 2004-12, none missing. Changes from vegetables' +5.2% to
  meat's −1.7%, equal in the recount and the code to 0.1 point, as are the spans, up, down,
  called and right of each; the recount prints Eurostat's own label beside each code, and each
  matches its page name.
- **The join, met:** 10 of 10 Januaries 2015 to 2025 the same way, rise ratio 1.004 (0.75 to
  1.33); in the code "10 of 10, ratio 1.00", joined.
- **The seam, by hand, met:** the OECD's December 2025 is 104.8207 and Eurostat's December 2025
  and January 2026 98.26 and 99.08: 104.8207 × 99.08 / 98.26 = 105.695, as the joined series.
- **Tests, met:** `uv run pytest tests/test_swiss_food_basket.py`, 4 passed: the join on
  made-up series priced on from December 2025 with the nine kinds; Eurostat failing gives only
  the whole line to 2025-12 with "the newer one could not be read today" and names it on stderr;
  the OECD failing leaves the whole line out and the kinds in; a failed join gives no forecast
  and says why.
- **The page, met:** rendered by `render_all.py` with today's code on the published page's data,
  served on localhost and measured by `measure-swiss.js`: 375 of 375 px at 390 and 1265 of 1265 at 1280, light and dark (dark
  forced by the page's own dark rules), nothing in the Switzerland part cut off; one forecast and
  the fold "The other 9, with no forecast and why".
- **The reader, met:** all five answers right (the forecast, why to read little into it, no
  forecast for vegetables and why, up 5.2%, where the figures come from). They were unsure which
  "two" rose or fell together, so the intro now names the OECD's and Eurostat's figures and says
  why it matters; the changed sentence was not read again. Their other doubts are in the words
  every country's lines share.
- **The owner approved the words,** printed in full, on 2026-12-02.
- **What it means in plain words:** Switzerland now has a part on the page: food and drinks
  likely to cost more in October 2027 than a year before, right in 47 of 65 past years, which
  says little since prices rose in 51 of 71 years anyway; and nine kinds of food with last
  year's change, such as vegetables up 5.2%, without a forecast before 2040 at the earliest
  (about 2046 for sugar, with 10 called).

## How you know it is right

- **The recount:** a script apart from the code joins the two downloads and gives the verdict,
  the join and the nine changes; it prints each code with Eurostat's own label, not the page
  names, so a name set against the wrong code shows.
- **The seam, by hand:** the joined months 2025-12 and 2026-01 printed with both sources' values,
  and January 2026 worked out by hand from the OECD's December 2025 and Eurostat's two months.

## Technical details

- **Code:** `study.py`: `SWISS_FOOD`, `SWISS_OECD_LAST`, `SWISS = "Switzerland: "`.
  `__main__.py`: `eurostat_kinds(geo, prefix)` from Germany's, and `swiss_food()`.
  `predicts.html`: a `switzerland` part.
