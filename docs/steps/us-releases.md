# The US releases with forecasts

> Step 64 of the [Roadmap](../roadmap.md#next-steps-in-order), chosen 2026-11-27 by the owner
> from a review of possible sources, after [the 2-year yield](two-year-yield.md)
> ([Decisions](../decisions.md)). Built as [jobless claims](jobless-claims.md) were built: lesser
> flows from TradingView's calendar, each against its forecast. Terms are in the
> [Glossary](../glossary.md): *lesser release*, *days alone*, *noticeable*, *kind*, *holds*, the
> four answers, *PPI*, *JOLTS*, *Michigan sentiment*, *housing starts*, *durable goods orders*.

## The goal

**In plain words:** five more US reports come with a forecast. They cover prices factories charge,
job openings, how confident shoppers feel, new homes started, and orders for long-lasting goods.
When one comes in above or below its forecast, what do markets do, and does any of it repeat
well enough to call?

At the end: five flows, `ppi`, `housing`, `durable`, `jolts` and `umich`, each with `raw-move`,
`surprise`, `predict` and `follows --event <flow>`, a trigger kind (*above*, *as expected*,
*below*) and a place on the page's *Ask the fortune teller*, as claims has. A link on one that
holds walk-forward is called by the morning job if it lands at 08:30. (*Amended 2026-11-28, in
step 1, before any table was read:* `live` calls only a flow whose measure has a Nasdaq consensus
row the morning job asks for (`called_live`); a TradingView forecast is not read live. So a link
on these five that holds is graded walk-forward and shown, not called; calling it is a step of its
own.)

## The way to reach it

- **TradingView's US calendar,** the quarters `load-releases` already fetches for ISM and claims,
  one row per flow. Read 2026-11-28 from the cached quarters to 2026-09-30, releases with an
  actual and a forecast:

  | Flow | Row | Event type | Releases, first forecast | Hour (New York) | Printed step | Median miss | Noticeable from | Signs |
  | --- | --- | --- | --- | --- | --- | --- | --- | --- |
  | `ppi` | `PPI MoM` | `CPI / inflation surprise` | 160, 2013-03-14 | 08:30 | 0.1 pp | 0.2 pp | 0.1 pp | CPI's |
  | `housing` | `Housing Starts` | `Real-estate / housing data` | 153, 2013-03-19 | 08:30 | 0.001 m | 0.111 m | 0.074 m | the jobs report's |
  | `durable` | `Durable Goods Orders MoM` | `Other macro data (GDP/PMI/PCE/retail/claims)` | 163, 2013-03-26 | 08:30 | 0.1 pp | 1.2 pp | 0.8 pp | the jobs report's |
  | `jolts` | `JOLTs Job Openings` | `Other macro data (GDP/PMI/PCE/retail/claims)` | 143, 2014-07-08 | 10:00 | 0.001 m | 0.21 m | 0.14 m | the jobs report's |
  | `umich` | `Michigan Consumer Sentiment Prel` | `Other macro data (GDP/PMI/PCE/retail/claims)` | 140, 2015-02-13 | 10:00 | 0.1 points | 2.3 points | 1.5 points | the jobs report's |

  *Noticeable from* is two thirds of the median miss against TradingView's forecast, rounded to
  the report's printed step, as for claims and [the German surveys](germany-calendar.md). The
  actual is rounded to that step before its kind is read. *m* is millions of jobs or homes, at an
  annual rate for homes; *pp* is percentage points. The threshold is read from every release's
  miss, as claims' and the surveys' were: it sets which surprises count, not any verdict, and no
  market's move was looked at. Each flow's events carry its own row as their measure, so two
  flows under one event type stay apart, as ISM's and claims' do. (*Amended 2026-11-28, in step
  1:* wrong. A flow is its event type and country, so each of the five needs a type no US flow
  has: `ppi` is `Producer prices`, a new seed row, not `CPI / inflation surprise`, which is CPI's;
  `housing` keeps `Real-estate / housing data`; `durable`, `jolts` and `umich` each get a new row
  in their step.) Loaded from 2013-01-01, as ISM;
  a release with no forecast has no kind and is in no surprise or `follows` table.
  *Amended 2026-11-28, in step 2, before `housing`'s table was read:* housing starts' median miss
  was read wrong. TradingView shows 52 of them, from 2013 to 2017, in thousands (one, 2015-07-17,
  labelled millions all the same), the rest in millions; the 0.111 above is the median of the two
  mixed. Read in millions, a shown value above 100 taken as thousands (`thousands_above` on the
  row; the calendar's scale label is wrong on 2015-07-17 and its raw forecast count on 2014-10-17,
  so neither is used), the 155 releases with a forecast to 2026-09-30 miss by a median 0.058 m, so
  *noticeable from* is 0.039 m, not 0.074 m. No other row mixes scales.
- **First prints.** In the cached quarters the actual is the figure first published, not a
  revision: it differs from the next release's *previous* (TradingView's revised figure) on 154 of
  157 housing starts, 149 of 162 durable goods and 145 of 147 job openings; producer prices are
  revised less often (47 of 160). Claims found TradingView's open quarter carrying revised
  figures ([jobless claims](jobless-claims.md)); a quarter is cached only once it is over.
- **Which row, of several.** The headline PPI, not core: it has more forecasts (160 against 157)
  and starts four months earlier. Michigan's preliminary reading, not the final one: the
  preliminary is the news, and the final shares its day with core PCE on 75 of its 140 releases, so it would rarely be
  alone. Housing
  starts, not building permits, which are released at the same minute and have fewer forecasts
  (112). Each row stands for its whole release, as industrial production does for China's.
- **Signs, from a reason written first.** Producer prices are inflation news, so they take CPI's
  signs (`EXPECTED_SIGN`): hotter means the yields, the dollar, VIX and the breakeven up, the
  S&P 500, the DAX, the Euro Stoxx 50 and homebuilders down. The other four are growth news, so
  they take the jobs report's (`NFP_EXPECTED_SIGN`), as ISM does: stronger means the yields and
  the dollar up, stocks unsigned. The markets added since take theirs from these, as for every flow
  ([more outcomes](more-outcomes.md)). No sign comes from a result.
- **The hours.** The code places each release by its hour, so each market reacts at its first
  close after it. 08:30 and 10:00 New York are before New York's closes and Frankfurt's 17:30, so
  those react the same day, as for ISM; Tokyo's close has passed, so it reacts the next day.
  Releases from 2013 to 2015 in summer are stamped an hour late (09:30 or 11:00), still before
  those closes, so the reaction day is the same. JOLTS and Michigan land after the morning job
  (08:30 to 09:00 New York), so a link on them cannot be called live, as ISM's cannot.
- **Lesser, all five,** as claims: each day stays an ordinary day for every flow outside the five,
  so no such flow's base or row changes. Each table keeps only its days alone: no release that day
  of a flow that is not lesser, and none of another of the five built so far. So each new flow
  takes the days it shares out of the earlier ones' tables too. Counted by hand 2026-11-28
  against CPI, the jobs report, retail sales, GDP's advance print, core PCE, ISM and the Fed, a
  day matched by its New York date, the expected headers after each step (releases alone: above /
  as expected / below) are:

  | After step | `ppi` | `housing` | `durable` | `jolts` | `umich` |
  | --- | --- | --- | --- | --- | --- |
  | 1 | 125: 60 / 18 / 47 | | | | |
  | 2 | 119: 55 / 18 / 46 | 124: 35 / 53 / 36 | | | |
  | 3 | 118: 55 / 18 / 45 | 123: 34 / 53 / 36 | 125: 48 / 44 / 33 | | |
  | 4 | 118: 55 / 18 / 45 | 119: 32 / 51 / 36 | 125: 48 / 44 / 33 | 123: 44 / 49 / 30 | |
  | 5 | 103: 46 / 17 / 40 | 110: 29 / 47 / 34 | 125: 48 / 44 / 33 | 119: 43 / 47 / 29 | 60: 17 / 21 / 22 |

  The code's count may differ by the flows the hand count left out (the ECB, the BoE, euro-area
  inflation and the other flows that are not lesser) and by the cached quarters ending at
  2026-09-30. Each step runs the new flow's header before its table and writes any difference
  here with a dated amendment, naming the days that make it. Only then is the table read.

  *Amended 2026-11-28, in step 1, before `ppi`'s table was read:* `follows: 147 producer price
  releases 2013-03-14 … 2026-11-13: 67 above, 20 as expected, 60 below`, against the hand count's
  125, with 162 loaded (2 after 2026-09-30). The hand count misread the rule. The header keeps a
  release that is alone in any market, and `follows` leaves it out in each market where it is
  shared, as for Canada and China. So of the releases on a day with a flow that is not lesser, the
  header keeps 21 on a retail sales day (alone in Coinbase, ether or bitcoin, before their first
  close), 6 on a Fed day and 3 on an ECB day (the decisions reaching some closes a day later), and
  leaves out 10 on a retail sales day and 6 on an ECB day. The later headers in the table are read by the same rule
  in their steps. Also: on 2026-01-14, after the shutdown, October's and November's producer
  prices came out at one time; as for claims' weeks, the day is one event, November's, the one
  with a forecast.

  *Amended 2026-11-28, in step 2, before `housing`'s table was read:* `follows: 150 housing starts
  releases 2013-03-19 … 2026-11-18: 44 above, 51 as expected, 55 below`, against the hand count's
  124, with 155 loaded and 154 with a forecast; and `ppi`'s 146: 66 / 20 / 60, against 119. Read by
  step 1's rule: of housing's releases on a day with a flow that is not lesser, the header keeps 13
  on a Fed day, 9 on a CPI day, 2 on an ECB day and 1 on a jobs day, and leaves out 3 on an ECB
  day (2021-12-16, 2023-03-16, 2025-04-17). Six days have both releases. Only 2023-02-16 is
  left out of both headers. The other five are alone where a market has no close near them:
  Coinbase, ether or bitcoin before their first close (2014-02-19, 2015-02-18, 2016-02-17,
  2020-02-19), Brent on 2014-02-19, and Shanghai on its New Year holiday (2015-02-18,
  2024-02-16). So
  `ppi`'s header loses one release, 147 to 146.

  *Amended 2026-11-28, in step 3, before `durable`'s table was read:* `follows: 146 durable goods
  releases 2013-03-26 … 2026-11-25: 57 above, 52 as expected, 37 below`, against the hand count's
  125, with 165 loaded, every one with a forecast; `housing`'s 149: 43 / 51 / 55, against 123; and
  `ppi`'s 146 unchanged, against 118. Read by step 1's rule: of durable goods' releases on a day
  with a flow that is not lesser, the header keeps 12 on a core PCE day, 6 on an ECB day, 3 on a
  Fed day, 3 on a GDP day and 1 on a CPI day, and leaves out 19, on days shared in every market
  with core PCE (11), GDP (7), the ECB (4) or the Fed (1), some with two. It shares three days with
  the other two. 2026-04-29, with housing starts and the Fed, is left out of both headers, so
  `housing` loses one, 150 to 149. 2026-02-18, with housing starts, is kept in both: Shanghai is
  on its New Year holiday. 2019-03-13, with producer prices, is kept in both: Coinbase has no close
  yet. So `ppi` keeps 146, though its tables change in every market but Coinbase.

  *Amended 2026-11-28, in step 4, before `jolts`'s table was read:* `follows: 123 job openings
  releases 2014-07-08 … 2026-11-03: 46 above, 48 as expected, 29 below`, against the hand count's
  123: 44 / 49 / 30, with 148 loaded and 143 with a forecast; `housing` 149, `durable` 146 and
  `ppi` 146 unchanged, against 119, 125 and 118. The count is the same but the set is not. It adds
  2026-11-03, *above*, after the cached quarters. It leaves out 20 days shared in every market:
  with the euro area's flash inflation (11, a flow the hand count left out), ISM (11), the Fed
  (2023-02-01, 2023-11-01, 2024-05-01), the ECB (2026-02-05), and core PCE and durable goods
  (2026-03-13), some with two. Step 1's rule keeps 3 on an ISM day, 2 on a flash inflation day,
  1 on a retail sales day and 1 on an ECB day. It shares four days with housing starts
  (2017-03-16, 2018-03-16, 2019-12-17, 2020-01-17); all four stay in both headers, since Coinbase
  has no close yet, but leave housing's tables in every other market. 2019-06-11's producer prices
  share Frankfurt's and Zurich's close with the day before's job openings, those markets shut on
  Whit Monday, so `ppi`'s tables change there.

  *Amended 2026-11-28, in step 5, before `umich`'s table was read:* `follows: 108 Michigan
  sentiment releases 2015-02-13 … 2026-10-09: 29 above, 44 as expected, 35 below`, against the
  hand count's 60, with 142 loaded, every one with a forecast; and after it `ppi` 141: 63 / 20 /
  58, `housing` 144: 41 / 49 / 54, `durable` 146 unchanged and `jolts` 122: 46 / 47 / 29, against
  103, 110, 125 and 119. Read by step 1's rule: Michigan's Friday falls on another release's day
  more often than any of the five's, and the header keeps 48 releases on such a day because
  Coinbase or ether has no close yet, or Shanghai is shut. It keeps 19 on a producer price day,
  21 on a retail sales day, 8 on a housing starts day, 7 on a CPI day, 6 on a job openings day,
  3 on a jobs report day and 1 on a Fed day, some with two. It leaves out 34, shared in every
  market: with the jobs report (7, the last 2026-11-06, so the header ends at 2026-10-09), retail
  sales (10), housing starts (6), producer prices (5), CPI (4), job openings (2), core PCE (2), the
  ECB (1) and durable goods (1), some with two. Those shared days leave the other flows' headers
  too: `ppi` loses five (2022-12-09, 2023-08-11, 2024-07-12, 2024-10-11, 2025-04-11), `housing`
  five (2021-04-16, 2024-08-16, 2025-05-16, 2025-07-18, 2026-07-17), and `jolts` one
  (2021-11-12). Durable goods' one shared day, 2026-03-13, was already out on core PCE's.
- **The bars, unchanged:** rung 1's `raw-move` (*moves*: a median move ratio ≥ 1.10 to ordinary
  days and p < 0.01); step 4's `surprise` (*tracks*: rank correlation p < 0.01 and the expected
  way on ≥ 60% of noticeable surprises); `predict`'s walk-forward (*holds*: right on ≥ 60% of ≥ 30
  predictions, p < 0.01); and [step 17's](what-follows.md) `follows` over every market and its
  spans (the day, the week, the month), from the close before and from the reaction close
  (`--after-the-day`). An answer needs 10 events of a kind and chance < 0.01; a cell *holds* with
  ≥ 30 graded walk-forward, each after ten earlier, right on ≥ 60% and 10 points above their mean
  base rate.

## The rule, fixed before anything is shown

- The sources, the rows, the thresholds, the signs, the hours and every bar above, unchanged by
  what a run shows.
- **Expected outcome, written first:**
  - The headers above, or the difference amended with its date before the table is read.
  - Arithmetic, not a finding: a cell needs 40 events of its kind to hold (30 graded, each after
    ten). After step 5 only `ppi` *above* and *below*, `housing` *as expected*, `durable` *above*
    and *as expected*, and `jolts` *above* and *as expected* have 40; no `umich` cell can hold.
  - `raw-move`: *moves* in the 2-year and the 5-year on PPI's and JOLTS' days, as producer prices
    and job openings are read for the Fed's next move and the short yields carry it; on housing
    starts', durable goods' and Michigan's days, no more than 2 markets *move* (38 markets at
    p < 0.01 give 0.4 by chance).
  - `surprise`: on each flow, at most 2 markets *track* (0.4 by chance).
  - `predict`, walk-forward: nothing *holds*, so no live call is added.
  - `follows`, on all history: no more answers than the chance line it prints plus 2, for each
    flow and each run (ten checks).
- **Every existing row unchanged.** On a copy of the store, every other flow's `raw-move`,
  `surprise`, `predict` and `follows` output (both runs), and the scoreboard's `data.json`, are
  compared before and after each flow is added, with the lines and entries naming the new flow
  and the chance lines dropped. The diff must be empty for every flow outside the five; the five
  built before change only by the days the new one shares, their headers as in the table.

## The steps

| # | Step | Done when |
| --- | --- | --- |
| 1 | Producer prices: `ppi`, a TradingView row, a surprise rule, the flow, its trigger kind and *Ask*; `Producer prices` in `event_types.csv` | Tests: the surprise is the actual less the forecast, *above* from 0.1; a day shared with CPI is left out of its table; a 09:30 stamp reacts on that day's New York close; a `ppi` trigger of kind *above* gets `follows`' answers for *above*; *Ask*'s `ppi` cells are as many as `follows --event ppi`'s lines, each with the same counts. The header equal to the one above, or amended; the comparison's diff empty; the scoreboard's rebuild time here, under the evening job's `TimeoutStartSec` of 60 minutes ([the evening score](evening-score.md)) |
| 2 | Housing starts: `housing` | As step 1, *above* from 0.074 m (*amended 2026-11-28:* 0.039 m, see *The way to reach it*); a day shared with `ppi` left out of both tables, and `ppi`'s header after step 2 as above; the diff empty outside the five |
| 3 | Durable goods: `durable` | As step 2, *above* from 0.8 pp |
| 4 | Job openings: `jolts` | As step 2, *above* from 0.14 m; a 10:00 release reacts on that day's New York close |
| 5 | Michigan sentiment: `umich` | As step 2, *above* from 1.5 points |
| 6 | Results here, in [MVP results](../mvp-results.md) and the roadmap row | Each verdict against the expected outcome, with every number its bar needs and the command that prints it |

**Step 1, done 2026-11-28.** The tests pass. The comparison was run on a copy of the store from
07:31 that day, with `ppi` loaded into the copy (162 releases, 2013-03-14 to 2026-11-13; 162
surprises, every release with a forecast).
- **The header:** `follows --event ppi` prints the amended one above, 147: 67 / 20 / 60.
- **The diff:** with `ppi`'s lines and the chance lines dropped, it is empty, apart from one thing.
  In `data.json` the jobs report's consensus for 2026-12-04 is TradingView's in the second run,
  not Nasdaq's: the same 90, but Nasdaq's page did not answer on that fetch. Fetched again, it
  gives Nasdaq's 90. `expectations.py` is not changed. The page's *Ask* gains `ppi`'s cells; the
  scoreboard counts 46 events, from 45.
- **The rebuild:** 1,051 s with `ppi` against 1,018 s before (`scoreboard`'s `rebuild` line), both
  timed while the test suite ran beside them, under the evening job's 60 minutes.
- **By hand**, against the BLS's first release:

  | Release | Month | BLS | Ours | Forecast | Kind |
  | --- | --- | --- | --- | --- | --- |
  | 2013-03-14 | February 2013 | +0.7% (finished goods, the headline before 2014) | 0.7 | 0.7 | *as expected* |
  | 2020-05-13 | April 2020 | −1.3% (final demand) | −1.3 | −0.5 | *below* |
  | 2026-11-13 | October 2026 | +0.3% (final demand) | 0.3 | 0.4 | *below* |

- **First prints:** 47 of 160 releases' actuals differ from the next release's *previous*, as
  counted before the step (*First prints* above); the three above equal the BLS's first release.
- **The seed row:** `Producer prices,3,both` in `data/seed/event_types.csv` (the amendment above);
  the technical details' "no new row" was written before it.

**Step 2, done 2026-11-28.** The tests pass. The comparison was run on the copy with `ppi`, with
`housing` loaded into it (155 releases, 2013-03-19 to 2026-11-18; 154 surprises, 2026-01-09's
without a forecast; every actual and forecast stored between 0.88 and 1.80 million).
- **The header:** `follows --event housing` prints the amended one above, 150: 44 / 51 / 55, and
  `follows --event ppi` 146: 66 / 20 / 60.
- **The diff:** with `ppi`'s and `housing`'s lines and the chance lines dropped, it is empty.
  Step 1's jobs consensus is Nasdaq's again in both runs. *Ask* gains `housing`'s cells; the
  scoreboard counts 47 events, from 46.
- **The rebuild:** 1,086 s (`scoreboard`'s `rebuild` line), timed while the test suite ran
  beside it, under the evening job's 60 minutes.
- **The scale:** see the amendment in *The way to reach it*. Neither TradingView's scale label nor its raw
  counts can be trusted: the label says millions for 2015-07-17's 1,174 thousand, and the raw
  forecast count for 2014-10-17 is 1,010,000,000. A shown value above 100 is read as thousands,
  which puts all 158 cached rows between 0.87 and 1.81 million.
- **By hand**, against the Census Bureau's first release, read from the day's reports (census.gov
  refuses the fetch):

  | Release | Month | Census | Ours | Forecast | Kind |
  | --- | --- | --- | --- | --- | --- |
  | 2013-03-19 | February 2013 | 917,000 ([Calculated Risk](https://www.calculatedriskblog.com/2013/03/housing-starts-increase-to-917-thousand.html)) | 0.917 | 0.880 | *as expected* (+0.037) |
  | 2020-05-19 | April 2020 | 891,000 ([HUD](https://archives.hud.gov/news/2020/pr20-068.cfm)) | 0.891 | 0.927 | *as expected* (−0.036) |
  | 2026-11-18 | October 2026 | 1,309,000 ([NAHB](https://www.nahb.org/news-and-economics/press-releases/2026/11/single-family-starts-post-modest-rebound-amid-challenging-conditions)) | 1.309 | 1.245 | *above* (+0.064) |

- **First prints:** 154 of 157, as counted before the step; the three above equal the Census
  Bureau's first release.

**Step 3, done 2026-11-28.** The tests pass. The comparison was run on step 2's copy, with
`durable` loaded into it (165 releases, 2013-03-26 to 2026-11-25; 165 surprises, every release
with a forecast; actuals from −18.2% to 22.6%, the large ones aircraft months).
- **The header:** `follows --event durable` prints the amended one above, 146: 57 / 52 / 37;
  `housing` 149: 43 / 51 / 55; `ppi` 146: 66 / 20 / 60.
- **The diff:** with the three flows' lines and the chance lines dropped, it is empty. *Ask* gains
  `durable`'s cells; the scoreboard counts 48 events, from 47.
- **The rebuild:** 1,112 s (`scoreboard`'s `rebuild` line), timed while the test suite ran
  beside it, under the evening job's 60 minutes.
- **The threshold:** read again from the 163 releases with a forecast to 2026-09-30, the median
  miss is 1.2 pp, as above; every row is in percent, so *above* stays at 0.8 pp.
- **By hand**, against the Census Bureau's advance report:

  | Release | Month | Census | Ours | Forecast | Kind |
  | --- | --- | --- | --- | --- | --- |
  | 2013-03-26 | February 2013 | +5.7% ([Census](https://census.gov/manufacturing/m3/historical_data/pressreleases/adv/2013/feb13adv.pdf)) | 5.7 | 2.5 | *above* (+3.2) |
  | 2020-04-24 | March 2020 | −14.4% ([First Trust](https://ftportfolios.com/Commentary/EconomicResearch/2020/4/24/new-orders-for-durable-goods-declined-14.4percent-in-march)) | −14.4 | −11.9 | *below* (−2.5) |
  | 2026-11-25 | October 2026 | +0.2% ([MHW](https://www.mhwmag.com/nuts-bolts/equipment-investment-off-to-a-slightly-slower-than-expected-start-to-q4/)) | 0.2 | 0.6 | *as expected* (−0.4) |

- **First prints:** 149 of 162, as counted before the step; the three above equal the Census
  Bureau's advance report.
- **The seed row:** `Durable goods orders,3,both` in `data/seed/event_types.csv`, as amended in
  step 1.

**Step 4, done 2026-11-28.** The tests pass. The comparison was run on step 3's copy, with `jolts`
loaded into it (148 releases, 2014-07-08 to 2026-11-03; 143 surprises, the rest without a
forecast; every actual between 4.64 and 11.55 million).
- **The header:** `follows --event jolts` prints the amended one above, 123: 46 / 48 / 29; the
  other three's are as in step 3.
- **The diff:** with the four flows' lines and the chance lines dropped, it is empty. *Ask* gains
  `jolts`'s cells; the scoreboard counts 49 events, from 48.
- **The rebuild:** 1,135 s (`scoreboard`'s `rebuild` line), timed while the test suite ran
  beside it, under the evening job's 60 minutes.
- **The hour:** 137 releases are stamped 10:00 New York and 11, in the summers of 2014 and 2015,
  11:00. Both are before Frankfurt's close, so both react on that day's close, as tested.
- **The threshold:** read again from the 143 releases with a forecast to 2026-09-30, the median
  miss is 0.21 m, as above; every row is in millions, so *above* stays at 0.14 m.
- **By hand**, against the BLS's first release:

  | Release | Month | BLS | Ours | Forecast | Kind |
  | --- | --- | --- | --- | --- | --- |
  | 2014-07-08 | May 2014 | 4.6 million ([BLS](https://www.bls.gov/news.release/archives/jolts_07082014.htm)) | 4.64 | 4.53 | *as expected* (+0.11) |
  | 2020-06-09 | April 2020 | 5.0 million, 5.046 to the thousand ([BLS](https://www.bls.gov/news.release/archives/jolts_06092020.htm), [Haver](https://www.haver.com/articles/archive-economy-u-s-jolts-the-job-market-shuts-down-in-april)) | 5.046 | 5.0 | *as expected* (+0.046) |
  | 2026-11-03 | September 2026 | 7.523 million ([Elliott Wave Monitor](https://elliottwavemonitor.com/en/us-jolts-job-openings-rise-to-7523-million-beating-forecast-by-423000/)) | 7.523 | 7.1 | *above* (+0.423) |

- **First prints:** 145 of 147, as counted before the step; the three above equal the first
  release.
- **The seed row:** `Job openings,3,both` in `data/seed/event_types.csv`, as amended in step 1.

**Step 5, done 2026-11-28.** The tests pass. The comparison was run on step 4's copy, with `umich`
loaded into it (142 releases, 2015-02-13 to 2026-11-06; 142 surprises; every actual between 46.3
and 102.4 points).
- **The headers:** `follows --event umich` prints the amended one above, 108: 29 / 44 / 35; `ppi`
  141: 63 / 20 / 58; `housing` 144: 41 / 49 / 54; `durable` 146: 57 / 52 / 37; `jolts` 122: 46 /
  47 / 29.
- **The diff:** with the five flows' lines and the chance lines dropped, it is empty. *Ask* gains
  `umich`'s cells; the scoreboard counts 50 events, from 49.
- **The rebuild:** 1,160 s (`scoreboard`'s `rebuild` line), timed while the test suite ran
  beside it, under the evening job's 60 minutes.
- **The hour:** 132 releases are stamped 10:00 New York, seven 11:00 and one 10:30, all before
  Frankfurt's close, so each reacts on that day's close, as tested.
- **The threshold:** read again from the 140 releases with a forecast to 2026-09-30, the median
  miss is 2.3 points, as above, so *above* stays at 1.5 points.
- **By hand**, against the University of Michigan's preliminary reading:

  | Release | Month | Michigan | Ours | Forecast | Kind |
  | --- | --- | --- | --- | --- | --- |
  | 2015-02-13 | February 2015 | 93.6 ([Bond Buyer](https://www.bondbuyer.com/news/preliminary-february-u-of-mich-index-at-936-vs-981-in-january)) | 93.6 | 98.1 | *below* (−4.5) |
  | 2020-04-09 | April 2020 | 71.0 ([Floor Daily](https://www.floordaily.net/flooring-news/consumer-sentiment-posts-203-decline-in-early-april)) | 71.0 | 75.0 | *below* (−4.0) |
  | 2026-11-06 | November 2026 | 51.0 ([Floor Daily](https://www.floordaily.net/flooring-news/consumer-sentiment-rose-6-3-to-51-in-early-november/)) | 51.0 | 48.0 | *above* (+3.0), shared with the jobs report |

- **The seed row:** `Consumer sentiment survey,3,both` in `data/seed/event_types.csv`, as amended
  in step 1.

## How you know it is right

- **The rows:** a test serves each row through the patched calendar, and the flow's events carry
  its event type, its hour and TradingView's forecast. A row with no actual is not stored.
- **The kinds:** a release exactly at its threshold is *above* or *below*; one a step under is
  *as expected*; the actual is rounded to its step first.
- **Alone:** a release on a CPI day, and one on another of the five's day, is in no table of its
  flow; every other flow's tables are unchanged (the empty diff).
- **By hand:** for each flow, three releases (its first, one in 2020 and its last). The actual is
  read against the agency's own first release for that month (the BLS for producer prices and job
  openings, the Census Bureau for housing starts and durable goods, the University of Michigan),
  not TradingView's page; the forecast and the kind are written down beside it.
- **First prints:** the share of releases whose actual differs from the next release's
  *previous*, per flow, written in its step; a flow where they always agree is checked against
  the agency's release, as claims were against FRED.

## What this step does not do

No new market. No core PPI, building permits, Michigan's final reading or inflation expectations,
new or existing home sales, or the regional Fed surveys. Nothing before TradingView's first
forecast, and no second consensus to check its forecasts against. No change to the bars, the
signs of other flows or the front page's areas.

## Technical details

- **`sources.py`:** five `TradingViewRow`s, country `US`, zone New York, from 2013-01-01 (JOLTS
  and Michigan from their first forecast's year).
- **`flows.py`:** five `SurpriseRule`s with `predicted_from=TRADINGVIEW_FORECAST` and
  `alone=True`, `ppi` with CPI's signs and the others with the jobs report's; five
  `TradingViewFlow`s with `lesser=True`, added to the flows list.
- **`__main__.py`:** each flow's plain name. **`data/seed/event_types.csv`:** no new row. (*Amended
  2026-11-28, in step 1:* a row each for `ppi`, `durable`, `jolts` and `umich`; see *Which row*.)
- **Docs, each step:** this spec's note, `docs/schema.md` (the event types filled), the glossary,
  status, the changelog. **Results:** here, `docs/mvp-results.md`, the roadmap row.

## Results

*2026-11-28.* Every number is in [the evidence](us-releases-steps.txt). It holds each command's
whole output for the five flows, then each step's comparison: the files that differ, `data.json`'s
remaining differences and the scoreboard's lines with their rebuild time. The run used step 5's
copy of the store (closes to 2026-11-27), with all five flows loaded one per step. The judged
tables are step 5's. The hand count is the table in *The way to reach it*.

**In plain words:** five more US reports with a forecast were added: producer prices, housing
starts, durable goods orders, job openings and Michigan's consumer sentiment. Each was counted in
each market only on the days it has to itself there. None gives a lean that holds when replayed
in order, so none is called. Each gives about as many answers on all history as chance would,
and no more than chance plus 2, from the close before and from the day's close alike. The
expected outcome was wrong for one measure: producer prices and job openings were expected to
move the 2-year and 5-year yields more than usual, and on their days those yields move no more
than on other days. The count of releases each market would have, which only sets which cells
can be tested, was also wrong for four of the fifteen pairs of flow and kind.

- **The sources, the rows, the thresholds, the signs, the hours and the bars, unchanged by what a
  run showed: right.** Every change is a dated amendment, made before the table it touches was
  read (git: each step's commit):
  - *Housing starts' threshold:* 0.039 m, not 0.074 m, amended in step 2. TradingView mixes
    thousands and millions, and the spec's median miss came from the mixed rows.
  - *The event types:* a new row each for four flows, amended in step 1.
  - *The live call:* amended in step 1 (*The goal*). `live` reads no TradingView forecast, so a
    link on these five that held would be shown, not called.
  - *The headers:* one amendment per step, each naming the days.
  - The other four thresholds were read again in their steps and stand.
- **The headers: right, as amended,** each with its date and the days named before its table was
  read (*The way to reach it*). After step 5, from `follows --event <flow>`:

  | Flow | Header | The hand count's |
  | --- | --- | --- |
  | `ppi` | 141: 63 / 20 / 58 | 103 |
  | `housing` | 144: 41 / 49 / 54 | 110 |
  | `durable` | 146: 57 / 52 / 37 | 125 |
  | `jolts` | 122: 46 / 47 / 29 | 119 |
  | `umich` | 108: 29 / 44 / 35 | 60 |

  The hand count misread step 1's rule, so it counts too few: the header keeps a release alone in
  any market.
- **The arithmetic: wrong for four of the fifteen pairs of flow and kind, not a finding.** The
  expected outcome names seven pairs with a cell of 40 events and eight without. The largest *n*
  of each pair's cells (`follows --event <flow>`), against that:
  - `ppi` *above*, 44, as expected; *below*, at most 39, expected 40.
  - `housing` *below*, 44, not expected; *as expected*, at most 37, expected 40.
  - `durable` *above* 45 and *as expected* 43, as expected.
  - `jolts` *as expected*, 45, as expected; *above*, at most 38, expected 40.
  - `umich`: none, as expected.

  The cause is a release that is alone in the header but shared in most markets, since a cell
  counts only its own market's lone releases. `ppi` *below*, for one, is 58 in the header and at
  most 39 in a market. One cell reached 30 graded: durable goods *above*, gold over the week. It
  was right on 7 of 30, 23% against the bar's 60%, so *doesn't hold*.
- **`raw-move`: wrong for producer prices and job openings, right for the other three.**
  - Producer prices' 96 days: the 2-year's median move 2.0 bp against 2.0 bp, ratio 1.00,
    p 0.99; the 5-year's 1.00, p 0.51; both *doesn't*. Job openings' 113 days: 1.00, p 0.999,
    and 0.96, p 0.57, both *doesn't*.
  - Housing starts: no market *moves* (0 of 38). Durable goods: none. Michigan's 60 days:
    one, aerospace and defence stocks (ITA, 1.44, p 0.0076), within the bar of 2.
  - Outside the bar, recorded: job openings' days *move* the FTSE 100 (1.35, p 0.0100).
- **`surprise`: right.** No market *tracks* on any flow (0 of 38 each). The nearest is producer
  prices and the 2-year: rank correlation 0.30, p 0.0013, but the expected way on 52% of 73
  noticeable surprises, *unclear*.
- **`predict`, walk-forward: nothing holds, right.** Every row of `predict --event <flow>` is
  *doesn't hold* or *too few*, so no live call is added.
- **`follows`, on all history: no more answers than chance plus 2, right,** in all ten checks.
  Answers from the close before, then from the reaction close (`--after-the-day`), against the
  chance line (`follows`' last line):

  | Flow | Answers | Chance |
  | --- | --- | --- |
  | `ppi` | 11 and 7 | 9.9 |
  | `housing` | 7 and 5 | 10.3 |
  | `durable` | 5 and 3 | 10.3 |
  | `jolts` | 3 and 2 | 10.2 |
  | `umich` | 9 and 9 | 10.1 |

  `ppi`'s 11, from the close before, is the only count above its chance line, within the limit of
  11.9. Its answers on all history, such as the TSX up on the day after *above* from the reaction
  close (21 up of 42, chance 0.0037), are not graded walk-forward.
- **Every existing row unchanged: right** (the evidence's comparisons). At each step, every other
  flow's output file is byte for byte the same. `data.json` differs only in the five's entries and
  the chance totals. Step 1's one
  exception, the jobs report's consensus fetched from TradingView when Nasdaq did not answer, was
  Nasdaq's again in step 2's run. The five built earlier changed only by the days the new one
  shares, as each step's amendment names.
- **The rebuild:** 1,160 s after step 5, from 1,018 s before step 1 (`scoreboard`'s `rebuild` line).
  It stays under the evening job's 60 minutes.
