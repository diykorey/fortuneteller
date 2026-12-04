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
institutions (94 providers) into one API with no account. This step finds out, by a rule written first, whether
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

- **A series closes a gap** when all hold:
  - *The country's own office:* its DBnomics provider is the country's statistics office (`NBS`,
    `DESTATIS`, or a Swiss one, the BFS); a copy of Eurostat, the OECD or the IMF does not
    count, since the baskets read those already.
  - *One kind of food or product,* nationwide, an index (its name says so); a region's series, a
    weight or a whole category the basket already shows is left out, each with its reason.
  - *Current:* a value for a month in 2026, or, yearly, for 2025.
  - *Long enough:* the *yearly test* run on its values calls at least 30 spans, counted by the
    script as the test counts them (the first 5 only start the count; a tie, an unchanged span
    or a span with a missing month calls nothing). A monthly start in 1991-01 gives 35 spans,
    so only an unbroken series from 1991 or earlier can reach 30.
- **A gap is closed** when at least five such series exist for the country. Five is chosen here,
  not derived: enough that the row is more than one line. With fewer, each one is named, and the
  gap stays open.
- **Short but current:** a series that passes the first three tests but calls fewer than 30
  spans. These are counted apart. They could be shown with the year's change and no forecast, as
  Germany's nine Eurostat kinds are, and Results gives each country's count.
- **The harvester** does not change a verdict. If its address answers the laptop with figures
  (HTTP 200 and a value), Results names it as a route for a later step; if it answers 403, as
  NBS's own API did ([China's basket](china-food-basket.md)), it is noted as no route.
- **Expected outcome:**
  - *China:* no gap closed and no short but current kind. The yearly kinds are empty after 2015
    on DBnomics (eggs, read). The monthly food datasets are a guess, unread: food as a whole,
    which China already has.
  - *Germany:* no gap closed. Destatis's products start in 2015 on DBnomics (rice, read), so
    about 6 spans are called and 30 are needed. The yearly `61111BJ005` is unread. More than
    Eurostat's nine are short but current; the count is not guessed, since the 275 series
    include ones the rule leaves out. The checklist's note a says Destatis has products from
    1991 in its own database. The probe shows whether DBnomics copies that far back.
  - *Switzerland:* no Swiss statistics office among DBnomics's providers, so nothing counts;
    copies of Eurostat or the OECD that the search finds are listed and left out.
  - *The harvester:* its address is NBS's own data site, and it answers 403 as before.

## What this step does not do

- No code, no new source in the baskets, no page change. A closed gap or a useful short set is
  built in a later step, the owner's choice.
- No paid service; no other country.

## The steps

| # | Step | Done when |
| --- | --- | --- |
| 1 | The probe | The script and its full output in the evidence: each series' provider, name, first and last period with a value, count of values, spans called and the rule's verdict or reason left out. Each country's count of series that close its gap, and of short but current ones, in Results against the expected outcome. The harvester's address, and its reply's HTTP status and first 200 characters. |
| 2 | The hand check and the notes | For China and Germany, the series with the earliest first value: its first and last values read off DBnomics's web page, equal to the script's to the digit (a mismatch is said in Results, with why). For Switzerland, the search's count of results on DBnomics's page, equal to the script's. Each of the three gaps' notes in the checklist gains a dated line: "closable" with the count, for a later step, or what DBnomics has and why it does not close the gap. |

## Results

None yet.

## How you know it is right

- **By hand:** step 2's three checks, read off DBnomics's own pages, against the script's.
- **A wrong dataset would show:** a series that is a region's, or a weight, has a name saying so;
  the script prints each series' name, and the count names which were left out and why.
- **A stale copy would show:** every series' last period is printed; DBnomics's indexed date for
  each provider (when it last copied that office) is printed beside it.
- **A mirror would show:** each series' provider is printed, and only the country's own office
  counts.
- **Holes would show:** spans are counted on the values themselves, so a series with years of
  "NA" in the middle calls fewer spans, whatever its first and last periods.

## Technical details

- **Calls:** `GET /v22/series/<provider>/<dataset>?observations=1&limit=1000&offset=…`, and
  `GET /v22/search?q=…` for Switzerland; the replies saved with the evidence.
- **Evidence:** `docs/steps/dbnomics-step1.txt`.
