# Cocoa, sugar and orange juice futures after events

> Step 90 of the [Roadmap](../roadmap.md), the third of three ways into chocolate, sugar and
> orange juice. The way was chosen 2026-12-07 by the owner, after [step 89](soft-seasons.md) found
> no free per-contract prices: the front month, with every span that holds a roll left out
> ([why](../decisions.md#2026-12-07-softs-after-events-from-the-front-month-by-the-owner)).
> Terms are in the [Glossary](../glossary.md): *front month*, *roll*, *roll day*, *kind*, *span*,
> *base rate*, *first reaction day*, *placebo*, *chance line*, *holds*, *NASS*, *HURDAT2*,
> *Storm Events database*, *ICE Futures US*.

## The goal

**In plain words:** when a crop report says there will be fewer oranges, or a hurricane or a hard
freeze hits Florida, what does the orange juice future do over the next day and week? And the
sugar and cocoa futures after their own crop reports? Each kind of event is graded by
[part 1](what-follows.md)'s rules, as OPEC+'s announcements were ([step 24](opec.md)).

At the end: `fortuneteller follows --event softs` prints the table, and a section on the Studies
tab gives what it found. Nothing is forecast by this step.

## The way to reach it

- **The prices: Yahoo's front month, fetched each run.** `CC=F` (cocoa), `SB=F` (sugar No. 11)
  and `OJ=F` (orange juice): the daily closes Yahoo gives for ICE's front-month contract, as
  `KC=F` is read for coffee ([coffee](coffee.md)). A contract's *settlement* is the price ICE sets
  at each day's close; its *last trading day* is the last day it trades before delivery. The
  command fetches the series, as step 85 fetches its pump prices. They are not added to the
  store's markets, so no other table changes. Step 1 records each series' first date and its gaps
  of more than four days.
- **The rolls, found and left out.** Each contract's last trading day comes from ICE's rule on its
  contract page, quoted in the evidence. Its delivery months come from
  [step 89's evidence](soft-seasons.txt). Step 1 checks that Yahoo's series rolls on the rule's
  roll days: their median absolute move must be at least 20% above the median on the days just
  before and just after them, as coffee's was (1.92% against 1.31% to 1.42%,
  [Precision](../precision.md)). If it is not, step 1 looks for the days the series actually
  jumps, and the rule is amended, with a date, before step 2. **An event whose span holds a roll
  day's move is left out and counted**, for that future and span only.
- **Which events go with which future.** The Florida events (orange forecasts, hurricanes,
  freezes) go with orange juice only. Sugar's report goes with sugar, and cocoa's with cocoa, if
  one passes. Cells are future × kind × span: orange juice has four kinds, sugar two and cocoa at
  most two, over two spans, so 16 cells at most.
- **The spans: part 1's day and week, from the close before.** A span of *c* closes runs from the
  close before the event's first reaction day to the *c*-th close from that day: the day is 1
  close, the week 5. A span with two consecutive closes more than 4 days apart is skipped. The
  kinds come from the reports, not from a price, so no close reads the kind, and the run from the
  close before is judged; part 1's `--after-the-day` run is not used. A month would hold a roll
  too often: orange juice rolls six times a year, so about 6 × 21 / 252, half of all month spans,
  would hold one; cocoa (five rolls) about 42%, sugar (four) about 33%. A week holds one about
  12%, 10% and 8% of the time.
- **The events: from published lists nobody here picks.** Each date and kind is copied by hand
  from its source, as the Super Bowl winners were in [step 83](market-sayings.md). A kind comes
  from the source's own numbers or its own type, never from a price. A change from the previous
  forecast stands in for a surprise: no free record of what traders expected exists, and the
  previous forecast is the last number the market had.
  - **Florida's orange crop forecasts,** NASS's monthly all-orange forecast for Florida, October
    to July, up to ten a season. *Fewer oranges* is a forecast below the season's previous one,
    *more oranges* one above it. The season's first forecast is compared with the last forecast
    of the season before. An unchanged forecast is neither kind: it is left out and counted. Each
    report's hour comes from NASS's release schedule.
  - **Hurricanes hitting Florida:** the [weather](weather.md) flow's events, already stored from
    HURDAT2 with their hour: each storm's first US landfall as a hurricane. Only those in Florida
    are kept: the landfall point below 31.0°N and east of 87.63°W (the Perdido River, Florida's
    border with Alabama). That box takes in a strip of Georgia and Alabama, so every landfall
    within 0.5° of its northern edge is checked by hand against the NHC's report on the storm,
    and kept only if the NHC names Florida. The kind is weather's, *landfall*. **Known misses,
    written now:** the market reads the forecast track days before landfall, so much of a storm's
    move falls before its event day. A storm that first came ashore elsewhere and then crossed
    Florida is not kept.
  - **Freezes in Florida's citrus belt,** from the Storm Events database: every episode typed
    *Frost/Freeze* in any of the five Florida counties with the most orange trees, as named by the
    edition of NASS's *Florida Citrus Statistics* current on 2026-12-07. An episode that begins
    within 7 days of the first day of the event before it joins that event, so a cold spell's
    nights are one event. An event is dated by its first episode's begin date and time, in New
    York time. One kind, *freeze*. Step 1 records the year the database first types *Frost/Freeze*.
  - **Sugar's crop report:** USDA's twice-yearly *Sugar: World Markets and Trade*, its world
    production forecast for the marketing year it names. *Less sugar* is a forecast below the
    previous report's for the same year; *more sugar* above it. A year's first forecast is
    compared with the previous report's figure for the year before. Unchanged is left out and
    counted. The hour comes from the report's release page.
  - **Cocoa's crop report:** whatever free dated forecast of world production step 1 finds. Its
    kind rule, in the same shape as sugar's, is written by a dated amendment before step 2. If
    none passes, cocoa has no cells, and no nearby report stands in.
- **A list passes** when it is free, needs no account, dates every event, and gives a kind for
  each from its own numbers or type. A source that needs a key, such as NASS's Quick Stats API, is
  listed with what it would give, and the key is for the owner to decide. NASS's free report
  archive is probed as well.
- **The hours.** Each future's settlement time comes from ICE's page. Yahoo's close is compared
  with the last 5-minute bar before that time on the 20 latest days, as coffee's was, and must be
  within a median 1%. An event's first reaction day is part 1's: an event after a future's
  settlement, or on a weekend or a holiday, reacts at the next trading day's close. Results lists
  every event that reacts on a later day than its own.
- **Part 1's rules, unchanged, for daily closes.** An answer needs a chance under 0.01 and at
  least 10 events, else *too few*. No two counted spans overlap. The base is every span of that
  length keyed on any close of the future, roll spans left out, and its cut is the lower third of
  absolute moves. The placebo moves each event's key close 10 closes earlier and 10 later. A cell
  holds when at least 30 walk-forward answers are graded, at least 60% are right, 10 points above
  the mean base rate, and their chance is under 0.01. The chance line is the number of the cells'
  answers chance alone would give, as `follows` prints it. Moves are in percent.
- **Seen before this rule was written:** step 89's evidence (delivery months; no free per-contract
  history), and the weather flow's spec (79 US landfalls since 1970, not counted by state). No
  price, no event date and no count was looked up for this step. Every count below is a guess.

## The rule, fixed before anything is measured

Written 2026-12-07.

- **Arithmetic first:** 30 graded walk-forward needs about 40 events of a kind on a future, as in
  [step 24](opec.md). Up to ten orange forecasts a season over some 25 seasons gives up to about
  250, enough for both kinds if they split evenly. The guesses, not counted: Florida hurricane
  landfalls since 2000 number under 40, as do freeze events, so both are *too few* walk-forward,
  though their day may still answer. Sugar's report, twice a year, gives about 50 since 2000, about
  25 a kind: *too few* walk-forward.
- **Expected outcome, guesses:**
  - Orange juice on the day: *up* after *fewer oranges*, *down* after *more oranges*. Over the
    week: *can't say* for both.
  - Orange juice after *landfall* and *freeze*, on the day and the week: *can't say* or *too few*,
    because the move comes before the event's day.
  - Sugar: *can't say* or *too few* in all four cells. Cocoa: no free report found.
  - Walk-forward: nothing holds.
  - No more answers across the cells than the chance line plus 2.
- **Amended 2026-12-07, after step 1's probe and before any event or move was counted:**
  1. *Oranges:* NASS's forecasts became quarterly from the 2025-26 season (January, April, July
     and October), and some reports are missing or give maturity only (October 2013, November
     2023, October 2025). Each season's forecasts are those NASS published, so "the season's
     previous one" is the previous published forecast, whatever its month. The arithmetic stays
     about 250 since 2000. NASS's "12 noon" is read as 12:00 New York, before orange juice's
     14:00 close, so a forecast reacts on its own day.
  2. *Sugar:* the free circulars start in May 2007 (ESMIS to May 2025; FAS's own site since), so
     about 40 reports, about 20 a kind: *too few* walk-forward, and the day can answer only with
     10 or more of a kind. No release hour is printed; 12:00 New York, USDA's custom, is used.
     **Known miss:** a circular released after sugar's 13:00 close is read a day early. A
     circular moved from its due day (November 2025, to 2025-12-16) is dated by its release.
  3. *Freezes:* the database types *Frost/Freeze* from 1996; it spells DeSoto "DE SOTO". The five
     counties, from *Florida Citrus Statistics 2024-25*: Polk, Highlands, DeSoto, Hardee and
     Hendry. Storm Events records some freezes by forecast zone rather than county; a zone is
     kept when its name is one of the five counties.
  4. *Cocoa:* no free list passes (ICCO's forecasts are sold by subscription), so cocoa has no
     cells, as the rule says. The cells are orange juice's 4 kinds and sugar's 2, over 2 spans:
     12.
  5. *The close check:* cocoa's 20 latest days straddle a day when Yahoo's 5-minute feed had
     moved to the March contract and its daily series had not (from 2026-11-13); its check is
     taken on the 20 days before, to 2026-11-12. ICE states no settlement time; each session's
     close (cocoa 13:30, sugar 13:00, orange juice 14:00 New York) is taken as it, as coffee's
     was.
- **If a list fails** for a future, that future goes on without it, and Results says so. If no
  list passes for any future, the step stops as *not buildable from free data*.
- **If the outcome differs,** Results says so plainly, and the page says what the code gives.

## The steps

| # | Step | Done when |
| --- | --- | --- |
| 1 | The probe | In `docs/steps/softs-after-events.txt`: each event list with its source, the pages read, the pass rule marked, and its count by kind; the five counties, as read from NASS; each series' first date and gaps; ICE's last-trading-day rules and settlement times, quoted; the roll days, with each future's median absolute move on them and on the days either side, against the 20% bar; the settlement check against its 1% bar. Every amendment it needs written, dated, before step 2. |
| 2 | The code and the table | `follows --event softs` prints every cell, with the events left out for a roll, for overlap and for holes, and the chance line. Tests with made-up closes cover: a span holding a roll day left out; an event after settlement reacting on the next day; *fewer oranges* read from two forecasts, and an unchanged one left out; an October forecast compared with the July before. A recount by separate code gives the same counts and answer in every cell. Hand checks: five orange forecasts (one of them an October), five landfalls and five freeze events against their sources, plus every landfall near the box's edge. Every other `follows` output unchanged byte for byte. |
| 3 | The page | A section on the Studies tab. No overflow at 390, 720 and 1280 px, light and dark. A fresh no-finance reader says, for each kind, what orange juice (or sugar, or cocoa) did and whether it is enough to go by, as the table says; the owner approves the words, printed in full. Status, roadmap, changelog and glossary updated. |

## How you know it is right

- **A roll taken for news.** A test with made-up closes puts a roll day inside an event's week; the
  event must be left out of the week and kept on the day.
- **A kind read from the price.** The kinds are copied from the reports before any price is
  fetched, and the evidence lists every event's kind beside the numbers it came from.
- **A forecast compared with the wrong one.** The season's first forecast is compared with the last
  of the season before; the hand checks include an October.
- **An event in the wrong place or on the wrong day.** Five landfalls and five freezes are checked
  by hand, and every landfall near the Florida box's edge.
- **A late report on the wrong day.** Every event that reacts on a later day than its own is
  listed.

## What this step does not do

- No per-contract prices, and no month or year span.
- No events from news or from any list picked here, and no stand-in report for a crop with none.
- No call on a live event: like every flow, a trigger would be a later step.

## Technical details

- `study.py`: `SOFT_SERIES`, the roll days, and `follow_softs`, built as `follow_pump` is.
- The event lists are saved in `data/seed/` (`florida_oranges.csv`, `florida_freezes.csv`, and a
  sugar or cocoa list if it passes). The hurricanes are the stored `weather` events.
- `__main__.py`: `softs_follows`, beside `pump_follows`, and `--event softs`.
- Tests in `tests/test_softs_after_events.py`.

## Results

Step 1 probed 2026-12-07 ([evidence](softs-after-events.txt): the lists, section 1; the series,
section 2; ICE's rules, section 3; the roll days, section 4; the close check, section 5, each
script's command printed above its output and the scripts at the end).

**In plain words:** three of the four event lists are free and pass: Florida's orange forecasts
(about 250 since 2000), freezes in the citrus belt (from 1996) and the world sugar report (about
40 since 2007). Cocoa's forecasts are sold, so cocoa is left out. Yahoo's three series start in
2000 and 2001, jump on the days ICE's rules give, and close at ICE's closing time.

- **The lists:** oranges, freezes and sugar pass all four parts of the rule; cocoa fails free and
  no account. NASS's Quick Stats API needs a key; it is not needed, the free archive having every
  report since October 1996.
- **The series** (section 2): cocoa 6,753 closes from 2000-01-03, sugar 6,714 from 2000-03-01,
  orange juice 6,329 from 2001-09-17, with 19, 18 and 16 gaps of more than four days, at
  holidays and 9/11.
- **The rolls** (section 4, `rolls.py`): on ICE's rule days the median absolute move is cocoa
  1.74% against 1.37% the day before and 1.04% after (1.27 times the larger), sugar 3.48% against
  1.68% and 1.44% (2.08), orange juice 2.13% against 1.65% and 1.01% (1.29): each passes the 20%
  bar. Scanning 25 closes before to 3 after (`roll_scan.py`), the rule day is each series' largest.
- **The close** (section 5, `settle.py`): Yahoo's close against its last 5-minute bar before
  ICE's close, a median 0.08% for sugar and 0.41% for orange juice over the 20 latest days, and
  0.27% for cocoa over the 20 days to 2026-11-12 (amendment 5); each under the 1% bar.
