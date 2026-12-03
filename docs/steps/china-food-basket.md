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
  (`CHN.M.N.CPI.IX.CP01.N._Z`), monthly from 1993-01; on 2026-12-03 it ran to 2026-10, 406
  months, none missing ([evidence](china-food-spec.txt)). Read by step 69's
  `parse_oecd_months`.
- **Too few years, by the count alone.** On [step 65](food-basket.md)'s yearly grid from 1993-01
  there are 33 spans to 2026-01; the first 5 only start the count, so 28 at most are called,
  where 30 are needed: no forecast. With no ties, 30 called comes with the span to 2028-01, read
  in early 2028. The line shows the year's change (`year_change`, as Germany's kinds).
- **No kinds of food, no shop prices.** China's statistics bureau (NBS) publishes its detail on
  its data site, whose API answered 403 Forbidden on 2026-12-03 ([evidence](china-food-spec.txt));
  no other free monthly source of Chinese food prices by kind was found. Neither is shown.
- **One source.** The OECD failing leaves China's part out, named on stderr.

## The checklist

| # | Feature | China |
| --- | --- | --- |
| 1 | Food as a whole | this step, no forecast before 2028 |
| 2 | Each food | ✗ NBS's API refuses automated requests |
| 3 | A shop price shown | ✗ the same |
| 4 | The year's change in words | this step |
| 5–6 | A stopped series carried on; a failed join explained | — one series, no join |
| 7 | One outage, one gap | this step: the OECD failing leaves the part out |
| 8 | The currency named | — no prices |
| 9–14 | Intro, fold, kept and graded, page checks, reader, owner's words | this step; kept and graded has nothing to keep until a forecast |
| 15–16 | Tests, and the outage tested | this step |

## The rule, fixed before anything is measured

Written 2026-12-03, with only the months counted.

- **Expected outcome:** one line, *too few*, with 28 called less ties and unchanged spans, and
  no forecast; its year's change, October 2026 on October 2025, equal to the recount's to 0.1
  point.
- **If it has 30 called or more** (it cannot, by the count), Results says why and the line
  shows what the code gives.

## What this step does not do

- No kinds of food, no shop prices, no NBS figures, and no new event flows (China's events are
  [China's step](china.md)).

## The steps

| # | Step | Done when |
| --- | --- | --- |
| 1 | The line | Tests in `tests/test_china_food_basket.py`: the OECD's reply read into the line with its year's change; the OECD failing leaves it out and named. The real line's verdict, called and change printed against a recount apart from the code, equal to 0.1 point and in every count. |
| 2 | The page | As [step 73](swiss-food-basket.md)'s step 2: the page's `scrollWidth` equals its `clientWidth` at 390 and 1280 px, light and dark, and no element of the China part has `scrollWidth` above `clientWidth` + 1; a fresh no-finance reader, given the intro and the line, says rightly whether it is forecast, why, and its last change; the owner approves the words, printed in full. The checklist gains a China column, as the table above. |

## How you know it is right

- **The recount:** a script apart from the code reads the saved reply, runs the yearly test and
  works out the year's change.
- **By hand:** October 2026 and October 2025 read off the saved reply, and the change worked out.

## Technical details

- **Code:** `study.py`: `CHINA_FOOD`, `CHINA = "China: "`. `__main__.py`: `china_food()`, and
  China in `basket_words`' prefixes. `predicts.html`: a `china` part.
