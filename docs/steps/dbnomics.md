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

Step 1, run 2026-12-04 ([evidence](dbnomics-step1.txt): the script, its full output, the
harvester's two requests and replies). The rule above was revised at the spec's review, in the
spec's pull request (#564), merged before the probe ran. Every number below comes from
`python -I probe.py <raw-dir>` (the script is section 3 of the evidence, its output section 1):
each country's verdicts are its `count:` line; Germany's 215 its `not food:` line; China's
series per dataset, Germany's 54 foods and 6 drinks (codes `CC13-011…` and `CC13-012…`) and
the Swiss 74 by provider are tallies of the listing above those lines.

*Reading the rule, 2026-12-04:* two reasons for leaving a series out are not in the rule's
words but follow from them: "urban households only" and "rural households only" (China), as
not nationwide, and "not food" (Germany's 215 and China's tobacco and alcohol), as not a kind
of food.

| Country | Close the gap (bar: 5) | Short but current | Expected | Verdict |
| --- | --- | --- | --- | --- |
| China (NBS, copied 2026-06-28) | 0 | 11 kinds, 2025-02 to 2026-02, 0 spans called each | none, none | **Gap open**; the 11 were not expected |
| Germany (Destatis, copied 2026-12-03) | 0 | 60 products monthly (54 foods, 6 drinks), 2015-01 to 2026-10, 4 to 6 spans called; the same 60 yearly, 2015 to 2025, 4 or 5 called | none, more than nine | **Gap open**, as expected |
| Switzerland | 0 | 0 | none | **Gap open**, as expected |

- **China.** The 23 yearly kinds (`A_A090301`) have no value at all on DBnomics, not only
  after 2015 as the spec guessed. The monthly food dataset (`M_A010103`) holds 15 series: food
  as a whole, 11 kinds of food (grain, meat, eggs, pork, beef, milk …), tobacco and alcohol
  (left out, not food), and one empty (meat, poultry and products); the 14 with values have 13
  months each, 2025-02 to 2026-02. They pass "current"
  by the rule (a 2026 value) but stop in February: the grain series' page says DBnomics
  retrieved it on 2026-03-15, though the provider's index date is 2026-06-28. The
  urban and rural datasets (16 series) are left out by the rule.
- **Germany.** Destatis's products start in 2015-01 on DBnomics, so the checklist's 1991 is not
  copied; 215 of the 275 series are not food or drink (COICOP 01). 4 to 6 spans called each,
  where 30 are needed.
- **Switzerland.** The only Swiss provider is SECO, with GDP alone. The search "switzerland
  consumer price" finds 74 datasets, all copies (OECD 30, Eurostat 21, ILO 7, IMF 3 and others);
  none counts.
- **The harvester: a route, against the expected outcome.** econ-data-harvester does not ask
  the old address (`easyquery.htm`, which still answered 403 on 2026-12-04) but NBS's new data
  platform (`data.stats.gov.cn/dg/website/publicrelease/web/external/`). From the laptop it
  answered **200** with NBS's index tree (3.5 MB), and a second request for the national eggs
  index (same month a year before = 100) answered 200 with 382 monthly values, **1995-01 to
  2026-10**, unbroken. By the yearly test (`called_changes` in the script) that series calls 23
  spans, under 30. Only eggs was read; the tree names the other kinds (grain, meat, pork …),
  their lengths unread. The spec allowed
  one request; the second was needed to show "a value". By the rule this changes no verdict: it
  is named as a route for a later step.

**In plain words:** DBnomics does not close any of the three gaps. Its copy of China's bureau
has a year of kinds of food, stopping in February; its copy of Destatis has 60 food and drink
products, but only from 2015, so too short to forecast; it has nothing Swiss of its own. The
surprise is China's bureau itself: its new data platform answers us, unlike the old one. The
one kind read there, eggs, runs monthly from 1995 to October 2026, current, but 7 years short
of a forecast; the other kinds are listed, not yet read.

Step 2, the hand check, done 2026-12-04 on DBnomics's own pages, in Chrome. The checks below
were first tried at 09:50 and failed with error 500 while the API answered "rate_limited", and
done once it answered again:

| Series | DBnomics's page | The script | |
| --- | --- | --- | --- |
| China, grain (`NBS/M_A010103/A01010302`), the earliest-first of the 11, tied | 2025-02 = 98.7 to 2026-02 = 99.6; "retrieved by DBnomics on March 15, 2026" | 98.7, 99.6 | equal |
| Germany, rice (`DESTATIS/61111BM005/DG.CC13-01111.PREIS1`), the first of the 60, tied | 2015-01 = 92.5 to 2026-10 = 129.1; the page lists periods from 1991-01, all "NA" before 2015 | 92.5, 129.1 | equal |
| Switzerland, the search "switzerland consumer price" | "74 datasets found" | 74 | equal |

Each of the three notes in [the checklist](../extending.md#a-new-countrys-food-basket-the-checklist)
(a, e, f) gains a dated line.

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
