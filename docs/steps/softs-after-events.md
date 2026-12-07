# Cocoa, sugar and orange juice futures after events

> Step 90 of the [Roadmap](../roadmap.md), the third of three ways into chocolate, sugar and
> orange juice. The way was chosen 2026-12-07 by the owner, after [step 89](soft-seasons.md) found
> no free per-contract prices: the front month, with every span that holds a roll left out
> ([why](../decisions.md#2026-12-07-softs-after-events-from-the-front-month-by-the-owner)).
> Terms are in the [Glossary](../glossary.md): *front month*, *roll*, *kind*, *reaction close*,
> *answer*, *holds*.

## The goal

**In plain words:** when a crop report says there will be fewer oranges, or a hurricane or a hard
freeze hits Florida, what do the futures for orange juice, cocoa and sugar do over the next day and
week? Each kind of event is graded by the same rules as OPEC+'s announcements
([step 24](opec.md)) and the pump prices after them ([step 85](pump-after-opec.md)).

At the end: `fortuneteller follows --event softs` prints the table, and a section on the Studies
tab gives what it found. Nothing is forecast by this step.

## The way to reach it

- **The prices: Yahoo's front month, fetched each run.** `CC=F` (cocoa), `SB=F` (sugar No. 11)
  and `OJ=F` (orange juice), the daily closes Yahoo gives, as `KC=F` is read for coffee
  ([coffee](coffee.md)). They are fetched by the command, as step 85 fetches its pump prices, and
  are not added to the store's markets, so no other table changes. Step 1 records each series'
  first date and its gaps of more than four days.
- **The rolls, found and left out.** Each contract's last trading day comes from ICE's rule on its
  contract page, quoted in the evidence, and its delivery months from
  [step 89's evidence](soft-seasons.txt). A *roll day* is the first trading day after a contract's
  last trading day. Step 1 checks that Yahoo's series actually rolls then. On those days its move
  should differ from the days either side as coffee's does in [Precision](../precision.md). If a
  series rolls on other days, the rule is amended, with a date, before anything is measured. **An
  event whose span holds a roll day's move is left out and counted**, for that future and span
  only.
- **The spans: the day and the week, not the month.** The day is the reaction close against the
  close before; the week runs from the reaction close to the fifth close after it, as
  [part 1](what-follows.md) counts them. A month would hold a roll too often: orange juice rolls
  six times a year, so about 6 × 21 / 252 = half of all month spans would hold a roll; cocoa (five)
  about 42%, sugar (four) about 33%. A week holds one about 12%, 10% and 8% of the time.
- **The events: from published lists nobody here picks.** Each date and kind is copied by hand
  from its source, as the Super Bowl winners were ([step 83](market-sayings.md)). A kind comes
  from the source's own numbers, never from a price.
  - **Florida's orange crop forecasts,** USDA NASS's monthly all-orange forecast for Florida,
    October to July each season. *Fewer oranges* is a forecast below the season's previous one,
    *more oranges* one above it. The season's first forecast is compared with the last forecast
    of the season before it. An unchanged forecast is neither kind: it is left out and counted.
    Each report's hour is taken from NASS's release schedule.
  - **Hurricanes hitting Florida:** the [weather](weather.md) flow's landfalls, already stored
    from HURDAT2 with their hour: each storm's first US landfall as a hurricane. Only those whose
    point lies in Florida are kept: below 31.0°N and east of 87.63°W, the Perdido River, Florida's
    border with Alabama. One kind, *hurricane*, at the record's own hour. **Known misses, written
    now:** the market reads the forecast track days before landfall, so much of a storm's move
    falls before its event day. A storm that first came ashore elsewhere and then crossed Florida
    is not kept.
  - **Freezes in Florida's citrus belt,** from NOAA's Storm Events database: every episode typed
    *Frost/Freeze* in any of the five Florida counties with the most orange trees, as NASS's latest
    *Florida Citrus Statistics* names them. Episodes less than eight days apart are one event, on
    the first day. One kind, *freeze*. The hour is 08:00 New York, as the morning after a night's
    freeze.
  - **Sugar and cocoa crop reports:** USDA's twice-yearly *Sugar: World Markets and Trade*, its
    world production forecast against the previous one; and for cocoa, whatever free dated forecast
    of world production step 1 finds. If there is none, or none free, the step goes on without it,
    and no nearby report stands in for it.
- **A list passes** when it is free, needs no account, dates every event, and gives a kind for
  each from its own numbers. A source that needs a key, such as NASS's Quick Stats API, is listed
  with what it would give, and the key is for the owner to decide. The free report archive is
  probed as well.
- **The hours.** Each future's settlement time comes from ICE's page, and Yahoo's close is checked
  against it on recent days as coffee's was. An event after a future's settlement reacts on the
  next trading day. Results lists the events where that happens.
- **Part 1's rules, unchanged.** An answer needs a chance under 0.01 and at least 10 events. A
  cell holds when at least 30 walk-forward answers are graded, at least 60% are right, 10 points
  above the mean base rate, and their chance is under 0.01. The non-overlap rule, the base and its
  cut, the placebo, the chance line and a move in percent are all as [step 85](pump-after-opec.md)
  lists them. The base is each future's own closes over the same span, roll spans left out.
- **Seen before this rule was written:** step 89's evidence (delivery months; no free per-contract
  history), and the weather flow's spec (79 US landfalls since 1970, not counted by state). No
  price, no event date and no count was looked up for this step.

## The rule, fixed before anything is measured

Written 2026-12-07.

- **Arithmetic first:** 30 graded walk-forward needs about 40 events of a kind on a future, as in
  [step 24](opec.md). Florida's orange forecasts come about nine times a season, so 25 seasons
  give about 225, enough for both kinds if they split evenly. Hurricanes hitting Florida number
  some tens since 2000 at most, under 40: *too few* walk-forward, though their day can still
  answer. Freezes are counted in step 1; under 40 is *too few* as well. Sugar's world report
  comes twice a year: about 50 since 2000, about 25 a kind, *too few*.
- **Expected outcome:**
  - Orange juice on the day: *up* after *fewer oranges*, *down* after *more oranges*. Over the
    week: *can't say*.
  - Walk-forward: nothing holds.
  - Hurricanes and freezes: orange juice's day answers *up* for neither, because of the miss above
    (the move comes before the event's day). Both are *too few* walk-forward.
  - Cocoa: no free crop report found. Sugar: too few.
  - Over all the cells: no more answers than the chance line plus 2.
- **If a list fails** for a future, that future goes on without it and Results says so. If no
  list passes for any future, the step stops as *not buildable from free data*.
- **If the outcome differs,** Results says so plainly, and the page says what the code gives.

## The steps

| # | Step | Done when |
| --- | --- | --- |
| 1 | The probe | In `docs/steps/softs-after-events.txt`: each event list with its source, pages read, the pass rule marked, and its count by kind; the counties read from NASS; each series' first date and gaps; ICE's last-trading-day rules and settlement times, quoted; the roll days found, each future's median move on them against the days either side; every event that falls after a settlement. Any amendment it needs written, dated, before step 2. |
| 2 | The code and the table | `follows --event softs` prints each future's cells by kind and span, with the events left out for a roll and for overlap counted. Tests with made-up closes: a span holding a roll day left out, an event after settlement reacting on the next day, *fewer oranges* read from two forecasts, and an unchanged one left out. A recount by separate code gives the same answer in every cell. |
| 3 | The page | A section on the Studies tab. No overflow at 390, 720 and 1280 px, light and dark. A fresh no-finance reader says what each kind did; the owner approves the words, printed in full. |

## How you know it is right

- **A roll taken for news.** A test with made-up closes puts a roll day inside an event's week; the
  event must be left out of the week and kept on the day.
- **A kind read from the price.** The kinds are copied from the forecasts before any price is
  fetched, and the evidence lists every event's kind beside the numbers it came from.
- **A forecast compared with the wrong one.** The season's first forecast is compared with the last
  of the season before. Five are checked by hand against NASS's reports, among them an October.
- **A late report on the wrong day.** Every event after a future's settlement is listed, with the
  day it reacts on.

## What this step does not do

- No per-contract prices and no month or year span.
- No events from news or from any list picked here, and no stand-in report for a crop with none.
- No call on a live event: like every flow, a trigger would be a later step.

## Technical details

- `study.py`: `SOFT_SERIES`, the roll days, and `follow_softs`, built as `follow_pump` is.
- `sources.py`: the event lists, read from saved copies in `data/seed/` (`florida_oranges.csv`,
  `florida_freezes.csv`; the hurricanes are
  the stored `weather` events, and a sugar list if it passes).
- `__main__.py`: `softs_follows`, beside `pump_follows`, and `--event softs`.
- Tests in `tests/test_softs_after_events.py`.

## Results

Not yet measured.
