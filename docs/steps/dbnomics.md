# DBnomics for the food baskets' missing detail

> Step 78 of the [Roadmap](../roadmap.md). The owner's choice of 2026-12-03: a probe of DBnomics
> for the detail three food baskets lack, after the second price sources
> ([why](../decisions.md#2026-12-04-second-price-sources-before-dbnomics-and-gdelt-by-the-owner)).
> Terms are in the [Glossary](../glossary.md): *the food basket*, *yearly test*, *yearly grid*,
> *DBnomics*.

## The goal

**In plain words:** three countries' food baskets miss a row of
[the checklist](../extending.md#a-new-countrys-food-basket-the-checklist): China has no kinds of food,
Germany no single products with a long enough history, Switzerland no detail beyond Eurostat's
nine kinds. DBnomics is a free service that copies the statistics of about 90 official
institutions into one API with no account. This step finds out, by a rule written first, whether
it holds what each country lacks; it builds nothing.

At the end: each of the three gaps is closed by a source a later step can build on, or its note in
the checklist gains a dated line saying what DBnomics has and why it does not close the gap.

## The way to reach it

- **DBnomics** (`api.db.nomics.world/v22`, free, no key) lists 94 providers. Seen while
  orienting on 2026-12-04, before this rule was written, and stated here so nothing is hidden:
  - *China:* provider `NBS` (the statistics bureau), indexed 2026-06-28. Its yearly dataset
    `A_A090301` names 23 kinds of food (grain, eggs, fresh vegetables …); one series read,
    eggs, holds "NA" for each year from 2016 to 2025. Its monthly datasets (`M_A0101…`) hold
    the consumer price index by category, food among them.
  - *Germany:* provider `DESTATIS`, indexed 2026-12-03. Dataset `61111BM005`, the consumer
    price index by 5-digit product, monthly, 275 series; one read, rice, starts in 2015-01.
  - *Switzerland:* provider `SECO`, with GDP alone; no Swiss price provider seen.
- **The probe** reads, for each country, every series of the datasets that could hold its gap:
  China's `A_A090301` and each monthly `M_A0101…` dataset whose name holds "Food"; Germany's
  `61111BM005` and `61111BJ005` (yearly); for Switzerland, DBnomics's search for "Switzerland
  consumer price" across every provider. For each series it prints the first and last period
  with a value and the count of values. It is a script in the evidence, not code in the
  repository: nothing is built until a gap is closed.
- **econ-data-harvester** (`github.com/ata333djb/econ-data-harvester`) names NBS among its
  sources. Its code is read for the address it asks NBS's data at; that address is asked once
  from the laptop, the reply's status and first line kept.

## The rule, fixed before anything is measured

Written 2026-12-04, before any series but the three above was read.

- **A series closes a gap** when all hold: it is the country's own consumer price index for a
  kind of food or a single product (not a region's, not a weight); it has a value for a month
  in 2026 (a yearly series, for 2025); and it is long enough to forecast by the
  *yearly test*, at least 30 spans called once the first 5 have started the count: monthly from
  1991-01 or earlier (35 spans of the *yearly grid* to 2026-01), or yearly with 35 or more
  yearly changes.
- **A gap is closed** when at least five such series exist for the country, the count the
  checklist's *partly* rows started from; fewer, each is named and the gap stays.
- **Short but current** series (fresh, too short to forecast) are counted apart: they could be
  shown with the year's change and no forecast, as Germany's nine kinds are, and Results says
  how many each country has.
- **The harvester** closes nothing by itself: its route counts only if its address answers the
  laptop with the figures (HTTP 200 and a value), where NBS's own API answered 403.
- **Expected outcome:**
  - China: no gap closed. NBS's kinds are empty after 2015 on DBnomics; its monthly food
    series, if current, are food as a whole, which China already has.
  - Germany: no gap closed; Destatis's products start in 2015 on DBnomics (11 years, 30
    needed), but at least 100 short and current, more than Eurostat's nine.
  - Switzerland: none found.
  - The harvester: its address is NBS's own data site, and it answers 403 as before.

## What this step does not do

- No code, no new source in the baskets, no page change. A closed gap or a useful short set is
  built in a later step, the owner's choice.
- No paid service; no other country.

## The steps

| # | Step | Done when |
| --- | --- | --- |
| 1 | The probe | The script, its full output and the harvester's address and reply in the evidence; each country's count of series that close its gap and of short but current ones in Results, against the expected outcome; three series read by hand on DBnomics's own page (one each for China and Germany, the longest; and Switzerland's search page), their first and last values set beside the script's. Each gap's checklist note gains a dated line. |

## Results

None yet.

## How you know it is right

- **By hand:** the three series above, their first and last values read off DBnomics's web page
  for the series, against the script's.
- **A wrong dataset would show:** a series that is a region's, or a weight, has a name saying so;
  the script prints each series' name, and the count names which were left out and why.
- **A stale copy would show:** every series' last period is printed; DBnomics's indexed date for
  each provider is printed beside it.

## Technical details

- **Calls:** `GET /v22/series/<provider>/<dataset>?observations=1&limit=1000&offset=…`, and
  `GET /v22/search?q=…` for Switzerland; the replies saved with the evidence.
- **Evidence:** `docs/steps/dbnomics-step1.txt`.
