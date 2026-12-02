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
  110 news guesses made since, none was proposed. 42 of the 111 news guesses so far span a
  quarter and 41 a year.
- **The day's five.** From the news guesser's guesses that are open, not yet on the page, and
  stated on the newest day the ledger holds up to today, five are picked. The order is the one
  the proposal uses now: a tag whose record holds first, then higher confidence, then the soonest
  end. First the best in each area, until five areas have one; if fewer than five areas have a
  guess that day, the best of the rest fill the five. Old cards and tested forecasts no longer
  block an area. A day with fewer than five such guesses shows them all.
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

- **The proposal:** on a day whose newest guesses span at least five areas, the five new rows are
  in five areas; with fewer, five rows still, from as many areas as there are; with fewer than
  five open unshown guesses, all of them. Rows already on the page are never proposed twice.
- **Expected outcome, written first:** the first draft after this merges proposes five new rows,
  in at least four areas. The basis: the news guesses of each of the last five days, 2026-11-27 to
  2026-12-01 (7 to 23 a day), spanned 4 to 6 areas. It is checked on the first real draft.

## What this step does not do

- It does not change how guesses are made, graded or tallied, or the tested forecasts.
- It does not change the grounded guesser's or hand-made guesses, which stay off the page.

## The steps

| # | Step | Done when |
| --- | --- | --- |
| 1 | The proposal and the page | Tests: a day with guesses in seven areas gives five rows in five areas; a day with guesses in two areas gives five rows; a day with three open guesses gives three; a row on the page is not proposed again; an old card does not block its area. The page, rendered at 390 and 1280 px light and dark, shows the day's cards and the folded list, scrolls exactly its frame's width, and cuts off no text box, measured. The first real draft after the merge meets the expected outcome, its rows printed in Results. |

## How you know it is right

- **The proposal, by hand:** the first real draft's five rows are listed with their areas,
  confidence and end dates, and each is checked against the day's guesses in
  `our-guesses.csv`: no open guess of that day ranks above a picked one in its area, and the
  areas are distinct where the day allows.
- **The page:** the published page, read after the first merge, shows five new cards and the
  folded list with the earlier open guesses' count equal to the open rows of `front.csv` less
  five.

## Technical details

- **Code:** `__main__.py`: `front_proposal` picks the day's five (`front_guesses` keeps its
  order; the area rule becomes a first pass, not a limit). `predicts.html`: the newest day's
  guesses as cards, the rest folded.
