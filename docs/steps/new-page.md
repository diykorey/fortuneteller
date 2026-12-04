# The new page: countries, Today, History, Stats

> Step 80 of the [Roadmap](../roadmap.md), asked for 2026-12-04 by the owner: "we should have
> menu bar with name of countries, then another menu bar with three items Today, History, Stats
> … 4 cards with predictions … disclosure panels per day … History should provide older
> forecasts with summary was it successful or not … Stats should show diagram with success of
> our predictions" ([why](../decisions.md#2026-12-04-a-new-page-by-country-and-tab-by-the-owner)).
> Terms are in the [Glossary](../glossary.md): *region*, *area*, *thread*, *front page*, *base
> rate*.

## The goal

**In plain words:** today the predictions page is one long scroll and the record lives on a
second page. The new page puts a row of countries at the top and three tabs under it: *Today*
(the day's guesses as up to four cards), *History* (every earlier day, opened one at a time,
and each market's guesses in order, where we held our view and where we changed it) and
*Stats* (how many we made, how many are waiting, came true and did not, beside what the usual
way would have scored). It measures nothing new: it shows grades that are already kept.

At the end: `docs/predicts/index.html` is the new page, the owner has approved it, and the
mock-up's choices below are kept or amended with a date.

## The way to reach it

- **The mock-up** the owner approved on 2026-12-04 (a private page, built on the real ledger of
  that day) sets the layout; its one change, by the owner: earlier days are on History only.
- **Regions, not only countries.** Most markets belong to no country, so the chips are: All,
  World markets, United States, Euro area, United Kingdom, Germany, Canada, Switzerland, China,
  Japan. Each market has one *region*, in a table in the code: bitcoin, ether, gold and Brent are
  World markets; a currency pair or index goes to its country; every other market is the United
  States. (A market's *area*, stocks or rates or food, stays as it is.)
- **Today shows only approved cards.** The cards come from `front.csv`, the guesses the owner
  approves each evening ([front staging](front-staging.md)), never straight from the ledger. The
  first four of the region's approved cards, in the order [step 70](five-a-day.md) chose them
  (one per area); the rest behind "Show all N". Under All, up to four of the day's five. The
  date line names the day they were made. Below them, *This year*: the region's food basket and
  long-run forecasts, as the page shows them now.
- **History shows the ledger.** Every guess in `our-guesses.csv`, as the
  [stats page](https://diykorey.github.io/fortuneteller/predicts/stats/) already does: *By day*,
  a panel per day with "*n* guesses · *r* came true · *w* did not · *p* waiting", whose guesses
  load when it opens; *By market*, each market's *thread*, every guess with its own grade and
  marked *said*, *held* or *changed to*. A checked guess says **what happened**, from its stored
  closes ("we said down; it went up 0.2%, from 24,089.6 to 24,129.5"). The model's reading of
  why is a later step's.
- **One file per day.** The evening job writes `docs/predicts/days/<date>.json`, the day's
  guesses as History shows them, so the page stays small however long the ledger grows.
- **Stats keeps the kinds apart.** For each kind (news guesses, grounded guesses, stated
  forecasts, the food basket, release-day calls), four counts: in all, waiting, came true, did
  not; beside them the number the usual way would have got right on the same checked guesses
  (the sum of their base rates). Under 30 checked, the kind says "too few to judge". The
  [day-by-day](day-by-day.md) charts move here; the old stats page links to the new tab.
- **The address keeps the place:** `#us-today`, `#uk-history`, so a link opens the same view.

## The rule, fixed before anything is built

Written 2026-12-04.

- **Every market has a region**, tested: each market in `our-guesses.csv`, `front.csv`,
  `forecasts.csv` and the scoreboard maps to one of the nine regions (All holds them all).
- **Nothing is added up across kinds**, tested: no count or chart on Stats sums two kinds.
- **A wrong guess is never hidden:** a thread shows every guess, and no thread or day carries a
  single grade for all its guesses.
- **The words pass a reader:** a fresh reader with no finance background, given the page at
  390 px, says what each tab is for, what a card says and what "waiting" means, without help.
- **Nothing is cut off:** at 390, 720 and 1280 px, light and dark, the page's `scrollWidth`
  equals its `clientWidth` on each tab.
- **Expected outcome:** the page passes all five; the owner asks for at least one change of
  wording after seeing it with real data.

## What this step does not do

- No new guess, grade, market or model; no change to how guesses are made or approved.
- No "our reading" text; it is the next step if the owner wants it.

## The steps

| # | Step | Done when |
| --- | --- | --- |
| 1 | The page: chips, tabs, Today | Tests: the region table covers every market; the card pick (the region's approved cards in step 70's order, at most four) on a fixture. The page built from the real files; its widths measured; the reader's answers in Results; the owner's approval. |
| 2 | History | Tests: a day file holds exactly that day's ledger rows; a thread marks said / held / changed to; a checked row's "what happened" from its closes. The real days' files written; the widths measured. |
| 3 | Stats | Tests: each kind's four counts and its base-rate sum on a fixture; no sum across kinds. The page against the scoreboard's and the stats page's own counts on the same day, equal. The old stats page linking to the tab. |

## Results

None yet.

## How you know it is right

- **By hand:** on the built page, one day's panel against its rows in `our-guesses.csv`; one
  thread against the same; Stats' counts against the old stats page's on the same day.
- **A dropped market would show:** the region test fails before the page is written.
- **A misleading total would show:** the no-sum test, and the reader's account of Stats.

## Technical details

- **Files:** `src/fortuneteller/predicts.html` rewritten; the evening job (`scoreboard`) writes
  `docs/predicts/days/*.json`; `stats.html`'s charts move into the Stats tab.
- **Evidence:** `docs/steps/new-page-step1.txt` (widths, the reader's answers), one per step.
