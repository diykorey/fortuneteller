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
  HICP for Switzerland of the same scope (`CP01`, from 2004-12, to 2026-10) where step 69's join
  check passes on the ten Januaries 2015 to 2025. On 2026-12-02 the two went the same way in all
  20 years from 2005 to 2025, their ratio 1.0645 to 1.0669 ([evidence](swiss-food-spec.txt)).
- **Nine kinds of food** from Eurostat's HICP, the same codes and page names as Germany's
  ([step 72](germany-foods.md)), from 2004-12: 21 spans, 16 called at most, so no forecast; the
  year's change shown.
- **The code:** Germany's Eurostat reading becomes a function of the country, its second
  caller; the OECD reading is step 69's.
- **Shop prices, none.** The Swiss statistics office (BFS) publishes its detailed index only as
  Excel files, and no free file of average shop prices was found.

## The checklist

| # | Feature | Switzerland |
| --- | --- | --- |
| 1 | Food as a whole | this step, food and drinks (as Germany's OECD part) |
| 2 | Each food | partly: 9 kinds, no forecast (16 tested at most; 30 needed, about 2040) |
| 3 | A shop price shown | ✗ none found free; BFS's detail is Excel only |
| 4 | The year's change in words | this step |
| 5 | A stopped series carried on | this step: the OECD's, to 2025-12 |
| 6 | A failed join explained | this step, as Germany's words |
| 7 | One outage, one gap | this step: Eurostat failing leaves the kinds out, and the whole line on the OECD alone, ending 2025-12, gets no forecast |
| 8 | The currency named | — no prices |
| 9–14 | Intro, fold, kept and graded, page checks, reader, owner's words | this step |
| 15–16 | Tests, and the outage tested | this step |

## The rule, fixed before anything is measured

Written 2026-12-02.

- **Expected outcome:** the join passes (at least 8 of 10 Januaries the same way, the ratio of
  rises 0.75 to 1.33). Food and drinks as a whole *holds up*, as every food index tested so far
  has (the US, the UK, Canada, Germany), with at least 75% right. The nine kinds are *too few*.
- **If it does not hold,** the line says why, as other lines do, and Results says so.

## The steps

| # | Step | Done when |
| --- | --- | --- |
| 1 | The lines | Tests: the join on made-up series; Eurostat failing. The verdict, the join and the nine lines printed against a recount apart from the code. |
| 2 | The page | As Germany's step 2: widths at 390 and 1280 px light and dark, a no-finance reader, the owner's approval of the words; the checklist updated. |

## How you know it is right

- **The recount:** a script apart from the code joins the two downloads and gives the verdict,
  the join and the nine changes; they equal the code's.
- **By hand:** the OECD's Januaries 1960 and 2000 against FRED's copy of it, as step 69 did.

## Technical details

- **Code:** `study.py`: `SWISS_FOOD`, `SWISS_OECD_LAST`, `SWISS = "Switzerland: "`.
  `__main__.py`: `eurostat_kinds(geo, prefix)` from Germany's, and `swiss_food()`.
  `predicts.html`: a `switzerland` part.
