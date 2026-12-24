# Germany's kinds of food

> Step 72 of the [Roadmap](../roadmap.md). The owner's ask of 2026-12-02 to cover each missing
> feature where it applies ([the checklist](../extending.md#a-new-countrys-food-basket-the-checklist),
> row 2). Terms are in the [Glossary](../glossary.md): *HICP*, *Eurostat*, *long run*.

## The goal

**In plain words:** the Germany part of the predictions page shows nine kinds of food, each with
how much its prices changed over the last year and why it has no forecast yet.

At the end: nine lines under Germany's food as a whole, each from Eurostat's HICP for Germany,
folded with "why" as other countries' lines without a forecast are.

## The way to reach it

- **The source.** Eurostat's HICP for Germany in its 2018 classification (dataset
  `prc_hicp_minr`, unit `I25`, 2025 = 100, the codes `CP0111` to `CP0119`). On 2026-12-02 its
  free API answered with all nine from 1996-01 to 2026-10, 370 months each, none missing
  ([evidence](germany-foods-spec.txt)). Step 69 named Eurostat's older dataset (from 1996, about
  25 forecasts); this one starts the same month.
- **The nine and their page names,** each Eurostat's label made plain and as wide as it, but for
  two: "Bread and cereals" for Eurostat's cereals and cereal products, bread being the main one,
  and vegetables' name leaving out plantains and cooking bananas, a small part in Germany:
  `CP0111` Bread and cereals; `CP0112` Meat; `CP0113` Fish and seafood; `CP0114` Milk, cheese
  and eggs; `CP0115` Oils and fats; `CP0116` Fruit and nuts; `CP0117` Vegetables, potatoes, beans
  and lentils (*amended 2026-12-02, at the page check:* "pulses" at first, a word the reader did
  not know); `CP0118` Sugar, sweets and desserts; `CP0119` Ready meals and other foods.
- **Too few years to forecast, and why it is still worth showing.** The test is
  [step 65's](food-basket.md) over the year: 12-month spans on a fixed grid from the first month
  (the *yearly grid*), the first 5 only start the count, and a forecast needs at least 30 called
  (*too few* below that: the verdict word of `study.long_run_months`, not the glossary's event
  sense). From 1996-01 there are 30 spans to 2026-01, so 25 are called, fewer by one for each
  tie (a tie calls nothing). One span is added each January: with no more ties, 30 called needs
  the span to 2031-01, read in early 2031; a kind with fewer called needs a year more for each. Each line says why, as the US and UK lines with short series do.
- **The year's change:** the latest month's index over the same month a year before, minus one,
  in percent to 0.1, matched by date; where that month a year before is missing, the latest
  month that has one, named, as `year_change` does since
  [#535](https://github.com/diykorey/fortuneteller-old/pull/535) (the US lines).
- **The page.** The nine lines go in Germany's fold, the folded list each country part keeps
  under its forecasts, headed "The other 9, with no forecast and why". The
  intro's sentence "its price index for each kind of food starts too late to test, so there is
  one line" changes to say the kinds are shown without a forecast; the new words are printed in
  full for the owner before publishing.
- **A failed Eurostat call** is named on stderr and leaves the nine out; food as a whole stays.

## The rule, fixed before anything is measured

Written 2026-12-02. Nothing is forecast here, so the only outcome is what the page says.
*Amended 2026-12-02, before building, with the spec's goldfish review:* "at most 25 called"
became 25 less its ties, the months compared were named, and "fewer months" became fewer than
370. *Amended 2026-12-02, at results:* an unchanged span, left out as in every yearly test,
lowers the count as a tie does (fruit's 24).

- **Expected outcome:** nine lines, each *too few* with 25 called less its ties and unchanged
  spans, none with a
  forecast; each line's year's change equals the one the recount works out from the same reply,
  to 0.1 point, for October 2026 on October 2025.
- **The recount,** `de_kinds.py`, written for this step and shown in the evidence: it reads the
  saved reply with its own code, prints for each code Eurostat's own label, its months, its
  year's change and its spans, without the code's table of page names. So a page name set
  against the wrong code shows as a label that does not match.
- If any of the nine has fewer than 370 months or a gap, Results names it and the line shows
  what the code gives.

## What this step does not do

- No forecast for any kind of food, and no change to the line for food as a whole.
- No Destatis (it needs an account) and no shop prices (Germany publishes none).

## The steps

| # | Step | Done when |
| --- | --- | --- |
| 1 | The nine lines | Tests: a reply in Eurostat's JSON shape read into nine series; a failed call leaves them out and named; a line reads "*name*: up *x*% over the 12 months to *month*. No forecast: only *n* past years could be tested, and 30 are needed. …", as other too-few lines do. The real reply's nine lines, their verdicts and changes printed against the recount, each within 0.1 point, each page name beside Eurostat's label. |
| 2 | The page | At 390 and 1280 px, light and dark, the page's `scrollWidth` equals its `clientWidth` and no element in the Germany part has `scrollWidth` above its `clientWidth` + 1; a fresh no-finance reader, given the intro and the vegetables and ready meals lines, says rightly that there is no forecast, why, and the year's change; the owner approves the words, printed in full. The checklist: row 2 for Germany becomes "partly: 9 kinds, no forecast until 2031", row 10 "✓". |

## Results

**Steps 1 and 2, 2026-12-02: done; the nine kinds are on Germany's part, as expected.**
Everything below is in [`germany-foods-step1.txt`](germany-foods-step1.txt), with its scripts.

- **The expected outcome, met:** nine lines, each *too few*, none with a forecast. Called: 25 for
  bread and cereals, fish, vegetables, sugar and ready meals; 24 for fruit (29 spans, one
  unchanged); 23 for meat; 20 for milk and for oils (ties). Each 370 months, none missing.
- **The recount, met:** `de_kinds.py`, apart from the code, against `de_code.py`, the code, gives the same year's change to 0.1
  point for all nine (October 2026 on October 2025: from oils' −9.3% to vegetables' +8.8%), the
  same called and the same years risen; each page name stands beside Eurostat's own label, and
  each label matches its name (part 1 against part 2).
- **By hand, met:** Eurostat's SDMX interface, a second way in, gives vegetables 95.49 and 103.91
  (+8.8%) and ready meals 100.07 and 101.14 (+1.1%), as the lines say. *Amended 2026-12-02, at
  results:* the SDMX interface stands in for the data browser page, which needs a browser.
- **The page, met:** rendered by `render_all.py` with today's code on the published page's data,
  served on localhost: 375 of 375 px at 390 and 1265 of 1265 at 1280, light and dark (dark forced
  by the page's own dark rules), nothing in the Germany part cut off (`measure-kinds.js`); food
  as a whole with its forecast, and the fold "The other 9, with no forecast and why".
- **The reader, met:** given the intro and the vegetables and ready meals lines (then "potatoes
  and pulses"), they said no forecast for vegetables, why (25 years tested, 30 needed, figures
  from 1996), and up 8.8%; they also named Eurostat. They were unsure why 30 years are needed
  (the page's general part says so) and why the 2008 to 2018 agreement matters, and did not know
  "pulses", now "beans and lentils"; the renamed line was not read again. Ready meals' line drew
  no question.
- **Tests, met:** `uv run pytest tests/test_germany_foods.py tests/test_germany_food_basket.py`,
  8 passed: a reply in Eurostat's JSON shape read by code, a reply that is not Eurostat's an
  error, the nine too few on 25 called with the vegetables line's words, and Eurostat failing
  leaves the kinds out and is named on stderr.
- **The owner approved the words,** printed in full, on 2026-12-02.
- **What it means in plain words:** Germany's part now shows nine kinds of food with last
  year's change, such as vegetables up 8.8% and oils down 9.3%; none can be forecast before
  2031, and milk and oils, with 20 called, not before about 2036.

## How you know it is right

- **The recount:** `de_kinds.py` reads the saved reply without the code's parser and gives each
  kind's months, its year's change and its span count; they equal the code's.
- **By hand:** two kinds' (vegetables and ready meals) October 2026 and October 2025 values read
  through Eurostat's SDMX interface (*amended 2026-12-02, at results:* in place of its data
  browser page, which needs a browser; the same database by another way in, so it checks the
  reading, not the source), and the change worked out from them.

## Technical details

- **Code:** `sources.py`: `fetch_eurostat_hicp(geo)` and `parse_eurostat_months(payload)`.
  `study.py`: `GERMANY_KINDS`, the nine codes and their page names. `__main__.py`:
  `germany_food` adds the nine with `year_change`. `predicts.html`: the intro's words.
