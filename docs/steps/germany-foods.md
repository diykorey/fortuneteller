# Germany's kinds of food

> Step 72 of the [Roadmap](../roadmap.md). The owner's ask of 2026-12-02 to cover each missing
> feature where it applies ([the checklist](../extending.md#a-new-countrys-food-basket-the-checklist),
> row 2). Terms are in the [Glossary](../glossary.md): *HICP*, *Eurostat*, *long run*.

## The goal

**In plain words:** the Germany part of the predictions page shows nine kinds of food (bread and
cereals, meat, fish, milk and eggs, oils and fats, fruit, vegetables, sugar and sweets, ready
meals), each with how much its prices changed over the last year and why it has no forecast yet.

At the end: nine lines under Germany's food as a whole, each from Eurostat's HICP for Germany,
folded with "why" as other countries' lines without a forecast are.

## The way to reach it

- **The source.** Eurostat's HICP for Germany in its 2018 classification (dataset
  `prc_hicp_minr`, unit `I25`, 2025 = 100, the codes `CP0111` to `CP0119`). On 2026-12-02 its
  free API answered with all nine from 1996-01 to 2026-10, 370 months each, none missing
  ([evidence](germany-foods-spec.txt)). Step 69 named Eurostat's older dataset (from 1996, about
  25 forecasts); this one starts the same month.
- **Too few years to forecast, and why it is still worth showing.** On the yearly grid from
  1996-01 there are 30 spans to 2026-01; the first 5 only start the count, so at most 25 are
  called, where 30 are needed. Each line says so, as the US and UK lines with short series do.
  The first forecast can come around 2031. The line still gives what a reader can use now: the
  year's change, matched by date (as [#535](https://github.com/diykorey/fortuneteller/pull/535)
  does).
- **The page.** The nine lines go in Germany's fold, "The other 9, with no forecast and why". The
  intro's sentence "its price index for each kind of food starts too late to test, so there is
  one line" changes to say the kinds are shown without a forecast; the new words are printed in
  full for the owner before publishing.
- **A failed Eurostat call** is named on stderr and leaves the nine out; food as a whole stays.

## The rule, fixed before anything is measured

Written 2026-12-02. Nothing is forecast here, so the only outcome is what the page says.

- **Expected outcome:** nine lines, each *too few* with at most 25 called, none with a forecast;
  each line's year's change equals the one the recount (`de_kinds.py`, apart from the code)
  works out from the same reply, to 0.1 point.
- If any of the nine has a gap or fewer months than expected, Results names it and the line
  shows what the code gives.

## What this step does not do

- No forecast for any kind of food, and no change to the line for food as a whole.
- No Destatis (it needs an account) and no shop prices (Germany publishes none).

## The steps

| # | Step | Done when |
| --- | --- | --- |
| 1 | The nine lines | Tests: a reply in Eurostat's JSON shape read into nine series; a failed call leaves them out and named; each line's words. The real reply's nine lines, their verdicts and changes printed against the recount. |
| 2 | The page | 390 and 1280 px, light and dark, nothing cut off; a no-finance reader given the intro and two lines; the owner's approval of the words, printed in full. The checklist's row 2 updated. |

## How you know it is right

- **The recount:** `de_kinds.py` reads the saved reply without the code's parser and gives each
  kind's months, its year's change and its span count; they equal the code's.
- **By hand:** one kind's October 2026 and October 2025 values read off Eurostat's own data
  browser page, and the change worked out from them.

## Technical details

- **Code:** `sources.py`: `fetch_eurostat_hicp(geo)` and `parse_eurostat_months(payload)`.
  `study.py`: `GERMANY_KINDS`, the nine codes and their page names. `__main__.py`:
  `germany_food` adds the nine with `year_change`. `predicts.html`: the intro's words.
