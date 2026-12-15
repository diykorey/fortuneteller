# Five new guesses a day

> Step 70 of the [Roadmap](../roadmap.md). The owner's choice of 2026-12-02, after seeing no new
> guess on the public page since 2026-11-25
> ([why](../decisions.md#2026-12-02-five-new-guesses-a-day-on-the-page-by-the-owner)). Terms are in
> the [Glossary](../glossary.md): *front page*, *our guess*, *area*, *staying card*, *front pull
> request*, *news guesser*.

## The goal

**In plain words:** every day the public page shows five new guesses from that day's news, in
five different kinds of market where the day's guesses allow it, so a reader coming back finds
something new each day.

At the end: each day's proposal (`docs/predicts/front-next.csv`, from `fortuneteller draft`)
holds the staying cards and five new guesses of the day. The page shows the day's five as full
cards under the tested forecasts, and the earlier guesses still open in a list folded shut below
them.

## The way to reach it

- **Why none got in.** Since [step 61](front-by-area.md) the proposal adds a guess only in an
  area that no tested forecast and no staying card holds, and a card stays until its last day.
  On 2026-11-25 the six cards held stocks, currencies, energy, interest rates, food and gold,
  some to 2026-12-31 or 2027-03-31, and the two tested forecasts held stocks and homes. Of the
  111 news guesses in `docs/predicts/our-guesses.csv` on 2026-12-02, 6 were ever shown, the last
  made 2026-11-25; 42 of the 111 span a quarter and 41 a year (counted by `counts.py`, in the step 1 evidence).
- **The pool:** the news guesser's guesses, as the proposal takes them now (the grounded
  guesser's stay off; a hand-made row, filed under the news guesser, may join), that are
  *open* (not graded, last day not passed on New York's day), not yet on the page, and stated on
  the newest day any such guess was stated, up to today. Only that day: older days' guesses are
  never drawn on, so a day with fewer than five in its pool shows them all.
- **The order,** as `front_guesses` ranks now: a *promoted* tag first (a tag whose record of
  the news guesser's guesses holds, [the guess ledger](guess-ledger.md)), then confidence high,
  medium, low, none; then the soonest last day; then the ledger's order.
- **The day's five:** going down that order, the first guess of each area not yet picked, until
  five areas have one; if the pool spans fewer than five areas, the next guesses in order, of any
  area, fill the five. Staying cards and tested forecasts no longer block an area.
- **Up to 50 made a day,** as the [guess ledger](guess-ledger.md) already allows. That rule
  does not change.
- **On the page:** the tested forecasts first, then the newest day's guesses as full cards, then
  "*Earlier guesses, still open (N)*", folded shut, each line its market, way, end date and the
  day made, opening to the card. A guess stays on the page until its last day, as now, and every
  one shown is scored.
- **What stays:** the 14:00 New York draft, the owner's time to reword or remove, the 18:00
  merge as it stands ([step 58](publishing-schedule.md)); withdrawn cards; the tallies.

## The rule, fixed before anything is shown

This step measures nothing; it changes which guesses the page shows. Written 2026-12-02.
*Amended 2026-12-02, before the build, with the spec's goldfish review (15:30) and its first
reading of the code (15:37):* the expected outcome said "five rows, in at least four areas" and
now names the areas by the pool; step 1's page bars got their measures and the first real draft
became step 2; the pool takes hand-made rows as the proposal does now, where it first said none.

- **The proposal:** on a day whose pool spans at least five areas, the five new rows are in five
  areas; with fewer, five rows still, from as many areas as there are; with fewer than five in
  the pool, all of them. Rows already on the page are never proposed twice.
- **Expected outcome, written first:** the first real draft (the 14:00 New York draft on the
  first day after this merges) proposes five new rows, in five areas if its pool spans five or
  more, else in every area it spans. Its pool spans at least four areas. The basis: the news
  guesses of each day from 2026-11-27 to 2026-12-01 (7 to 23 a day) spanned 4 to 6 areas
  (the same script). If the pool spans fewer than four, Results says so and the rule
  still decides.

## What this step does not do

- It does not change how guesses are made, graded or tallied, or the tested forecasts.
- It does not change which guessers' rows may reach the page: the grounded guesser's stay off.

## The steps

| # | Step | Done when |
| --- | --- | --- |
| 1 | The proposal and the page | Tests: a pool in seven areas gives five rows in five areas, the higher-ranked in each; a pool of six guesses in two areas gives five rows; a pool of three gives three; an older day's guess is never picked; a row on the page is not proposed again; a staying card does not block its area. The page, rendered at 390 and 1280 px light and dark: the newest day's guesses as full cards and the rest in the folded list, each open card once; `scrollWidth` equals `clientWidth` for the page, and no element in the guesses' list has `scrollWidth` above its `clientWidth` + 1. |
| 2 | The first real draft | Its rows, with area, confidence, last day, guesser and day stated, printed in Results against the expected outcome. |

## Results

**Step 1, 2026-12-02: the proposal and the page pass.** Everything is in
[`five-a-day-step1.txt`](five-a-day-step1.txt). The tests, `uv run pytest tests/test_our_guesses.py
tests/test_publishing_schedule.py`, pass (85), with new ones for each case in step 1's row: seven
areas give five rows in five areas, the better in each; six guesses in two areas give five; three
give three; an older day's guess is not picked; a shown one is not proposed again; a staying card
blocks no area.

- **On the real files** (part 2), `draft_front` for 2026-12-02 keeps the 6 cards on the page and
  adds 5 of 2026-12-01's 23 news guesses, in five areas: stocks, energy, currencies, interest
  rates and inflation, gold. That day's pool spans six areas (part 1); bitcoin, crypto's best,
  ranked below gold, both low confidence to 2027-03-31, gold first in the ledger (part 2). This is a preview on 2026-12-01's guesses, not the expected outcome's first real
  draft, which step 2 reads.
- **The page, measured in Chrome** (part 3, `measure.js`), rendered with that proposal, not yet
  published; dark forced by the page's own dark rules: 375 of 375 px at 390 and 1265 of 1265 at
  1280, light and dark; 7 full cards (the 2 tested forecasts and the day's 5), "*Earlier guesses,
  still open (6)*" folded below, each of the 13 cards once, and no element cut off (0 in each).
- **What it means in plain words:** once this is merged, each draft puts five of the
  day's guesses on the page, the highest-ranked of each kind of market, in five kinds where it can
  (*corrected 2026-12-15:* this read "the day's five highest-ranked guesses"); the older ones still
  open fold below, a tap away. Step 2 reads the first real draft.

**Step 2, read 2026-12-15: the first two drafts each put five new guesses on the page, in every
area their pool spans, four.** Everything is in [`five-a-day-step2.txt`](five-a-day-step2.txt).
The step merged at 09:21 New York on 2026-12-02, before that day's draft, so the first draft it
made is 2026-12-02's, while the expected outcome's "first day after this merges" is 2026-12-03's;
both are read (`five_first.py`). It was due then and is read late; the drafts are read from their commits.

| Stated | Market | Area | Way | Confidence | Last day | Guesser |
| --- | --- | --- | --- | --- | --- | --- |
| 2026-12-02 | `SXXP` | stocks | up | medium | 2027-01-15 | news |
| 2026-12-02 | `DXY` | currencies | up | medium | 2027-02-12 | news |
| 2026-12-02 | `BRN` | energy | down | low | 2027-01-15 | news |
| 2026-12-02 | `UST10Y / ZN` | interest rates and inflation | down | low | 2027-02-26 | news |
| 2026-12-02 | `ITB` | stocks | down | medium | 2027-01-29 | news |
| 2026-12-03 | `UST10Y / ZN` | interest rates and inflation | down | medium | 2027-09-30 | news |
| 2026-12-03 | `USDJPY` | currencies | down | medium | 2027-09-30 | news |
| 2026-12-03 | `SPY / ES` | stocks | up | medium | 2027-11-30 | news |
| 2026-12-03 | `BTC` | crypto | down | low | 2027-06-30 | news |
| 2026-12-03 | `UST2Y / ZT` | interest rates and inflation | down | medium | 2027-09-30 | news |

- **The expected outcome held, on both days:** five new rows; pools of 12 and 9 guesses, each in
  four areas, the fewest expected; the new rows in all four. The fifth is the next guess in order. The areas are
  the code's (`AREAS`), which files `ITB`, US homebuilders' shares, under stocks; the glossary's list
  names the areas, not each market's. Were `ITB` under homes, 2026-12-02's pool would span five areas
  and the rule would pick the same five rows, one in each.
- **The pick, made again apart from the code's:** the day's news guesses ranked by confidence,
  then last day, the first of each area, then the next in order: the same five rows on both days.
  This ranking leaves promoted tags out, so it shows only that none changed the pick. No row was
  already on the page.
- **The page** (`five_page.py`, each page as its front pull request merged, rendered in Chrome
  with its clock at 19:00 New York of the evening, not the live page, see the amendment below): the day's five as full cards beside the 2 tested
  forecasts, and "*Earlier guesses, still open*" folded shut with the other 6, then 11, open rows;
  no guess in both.
- **What it means in plain words:** the rule works as written: the page of each evening holds five new
  guesses. Both days' news reached only four kinds of market, so two of the five shared one.

## How you know it is right

- **The proposal, by hand:** the first real draft's new rows are listed with their market, area,
  confidence, last day, guesser and day stated, and checked against `our-guesses.csv`: each is
  the news guesser's, from the pool's day; no guess of that pool ranks above a picked one in its
  area; the areas are distinct where the pool allows. Each market's area is read against the
  glossary's list of areas by eye, not only through `AREAS`.
- **The page:** the published page, read after the first draft merges: the full cards are the
  newest day's guesses on `front.csv`, the folded list holds every other open row of `front.csv`
  (a withdrawn one included, as it is still shown), and no card is in both. *Amended 2026-12-15, at
  the reading:* the live page has been rebuilt since, so each evening's page is rendered from its
  merge's commit, with the clock set to that evening.

## Technical details

- **Code:** `__main__.py`: `front_proposal` picks the day's five (`front_guesses` keeps its
  order; the area rule becomes a first pass, not a limit). `predicts.html`: the newest day's
  guesses as cards, the rest folded. The glossary's *area*, *front page*, *front pull request*
  and *staying card* change with it.
