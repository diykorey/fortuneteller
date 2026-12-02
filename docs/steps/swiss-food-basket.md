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
  went the same way in all 20 years from 2005 to 2025, and the ratio of their levels stayed
  between 1.0645 and 1.0669 ([evidence](swiss-food-spec.txt)). The join's outcome below is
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

Written 2026-12-02.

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
