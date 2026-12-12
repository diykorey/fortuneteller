# A country's stock market when it hosts the Olympics or the World Cup

> Step 95 of the [Roadmap](../roadmap.md), the second half of the sixth domain, chosen 2026-12-08
> by the owner ([why](../decisions.md#2026-12-08-big-sports-events-matches-then-hosting-by-the-owner));
> [step 94](sports-results.md), the matches, came first. Terms are in the [Glossary](../glossary.md):
> *span*, *base rate*, *kind*, *placebo*, *holds*, *hole*, *chance line*, *host vote*, the four
> answers. Part 1 is [what follows](what-follows.md), whose rules this step keeps unless it says
> otherwise.

## The goal

**In plain words:** when a country is chosen to host the Summer or Winter Olympics or the men's
soccer World Cup, does its stock market do better or worse than usual over the next month,
quarter or year? And over the quarter before the Games open, and the year after? Some studies
found a host's market rose on the news; this step tests it on free data, by the project's rules.

At the end: `fortuneteller follows --event hosting` prints one table, a row per kind and span, and
the predictions page's Studies tab, under All and the regions of the host countries it measures,
says in one section what followed.

## The way to reach it

- **The events,** a seed `data/seed/hosting.csv` (`day`, `games`, `country`, `kind`), written by
  `scripts/hosting.py` from Wikipedia (CC BY-SA 4.0), one row per host country:
  - *chosen*: the day of the host vote, the IOC session's or FIFA's vote or award, for every
    Summer and Winter Olympics and men's World Cup awarded from 1970 to 2024;
  - *held*: the Games' or the tournament's opening day, from 1970 to 2026.

  Co-hosts are a row each (Japan and South Korea in 2002; the United States, Canada and Mexico in
  2026); a host country's own index from [step 94's table](sports-results.md#the-way-to-reach-it)
  (the United States the S&P 500, Canada the TSX), a host without one there left out and counted.
- **The spans,** part 1's, in closes (*c*): after a host vote, the month (21), quarter (63) and
  year (252), keyed on the index's first close on a day after the vote and run from the close
  before it, as step 94's day; before the opening, the quarter (63) ending on the last close
  before the opening day; after it, the year (252) from that close. Five cells: *chosen* month,
  quarter and year; *held* quarter before and year after. A span ending after the index's last
  close is neither counted nor left out (2026's openings have no year after yet).
- **Each event against its own index,** step 20's rule as step 94 uses it (`follow_kept`): each
  event's outcome (up, about the same, down, *about the same* under its base's cut, the lower
  third of the base's absolute moves) against its own base's rates, the chance from those rates
  together (`stats.poisson_binomial_tail`), and the walk-forward, on the index's own moves. One
  change: an event's base is its index's spans of the same length lying in the **1,260 closes**
  (`HOST_BASE_CLOSES`, about five years) ending at its span's first close, not 504: a year span
  needs more than two years of spans for its cut. An event with fewer closes before it is left
  out and counted. No same-weekday base: a span of a month or more is not one weekday's. The
  placebo moves each key part 1's 10 closes or the span's length if longer, either way. Part 1's
  other rules hold: two events of a kind on one index within a span, the later left out.
- **Events are not independent.** Two host votes fell on one day (2017's for Paris and Los
  Angeles; 2024's for the French Alps and Salt Lake City), and years in which every market rose
  or fell carry several events; the chances treat them as independent, so an answer is weaker
  than its chance says. Results prints the events that share a year.
- **Seen before this rule was written:** nothing measured. From the hosts as generally known and
  step 94's first closes on Yahoo, about 26 host votes and 25 to 29 openings have five years of
  their index before them; the host votes for Seoul, Barcelona, Sydney, Athens, Beijing 2008,
  France 1998 and every opening before 1980 do not. Generally known, and stated so: Veraros,
  Kasimati and Dawson (*Applied Economics Letters*, 2004) found Athens's market rose on the day
  Athens won the 2004 Games; Greece's index on Yahoo starts in 1997, so that vote is left out.

## The rule, fixed before anything is measured

Written 2026-12-12.

- **The bars,** part 1's, unchanged: an answer needs a chance under 0.01 and at least 10 events
  (else *too few*); a cell holds walk-forward with at least 30 graded, right on at least 60% and
  10 points above their mean base rate, and a chance under 0.01 of as many right. Five cells;
  chance line: 5 × 3 × 0.01 = 0.15 answers on all history.
- **Expected outcome.** Arithmetic first: with about 26 events a cell and the first 10 spent
  before the walk-forward answers, no cell can reach 30 graded, so **none can hold**; the step
  can at most answer on all history, which the page states as a study, never a forecast. The
  guesses, not arithmetic: no cell answers; at most one does, by the chance line plus 1.
- **Step 1 stops a kind** whose source does not give, for every Games and World Cup in its
  years, the vote's or the opening's date and the host, checked by number against the list's
  own count and against a second source (the IOC's or FIFA's own page) on three events each,
  the first, a middle and the last. The kind is left out and Results says so.
- **If the outcome differs,** Results says so plainly and the page states what the code gives.

## The steps

| # | Step | Done when |
| --- | --- | --- |
| 1 | The sources | `hosting.py` writes the seed; the evidence, `docs/steps/hosting.txt`, prints each kind's rows by count against the source list's, three events each read off a second source, equal, and each host's index with its first close. The spec amended with a date for anything found. |
| 2 | The table | Tests with made-up events and closes: a vote on a Saturday keyed on Monday's close; a quarter before an opening ending on the last close before it; an event with under 1,260 closes before it left out and counted; two co-hosts on two indexes, two events; a second event of a kind on one index within a year left out of the year cell only; a year span past the last close neither counted nor left out. `follows --event hosting` prints each cell's counts, answer, chance, placebo and walk-forward, the chance line, and `--each` a line per event (day, games, country, kind, index, span, close before, end close, move). Three events read by hand off Yahoo's page: London's vote of 2005-07-06 over the month, Atlanta's opening of 1996-07-19 over the year after, Brazil's World Cup over the quarter before. Results, status, changelog and roadmap in the same change. |
| 3 | The page | The Studies tab gains a section saying, from Results, what holds or that nothing does, with its counts. At 390, 720 and 1280 px, light and dark, no sideways scroll; a fresh no-finance reader says whether hosting told what markets did and why, an answer right when it matches Results; the owner approves the words, printed in full, then in all nine languages. |

## How you know it is right

- **The world's year taken for the host's.** A host's index that rose in 1995 rose with every
  market; the per-event base (the same index's own five years) does not remove a world year. The
  placebo, a year either way, and the events sharing a year, printed, show it; Results says so.
- **A vote read on its own day.** IOC votes are often announced in the evening, Europe's time,
  after its markets close; keyed on the first close on a day after the vote, as the test feeds.
- **A host mapped to the wrong index.** `--each` prints each index's name as Yahoo gives it
  beside the country, checked by hand against the table.

## What this step does not do

- No losing bids, no Euros, no Commonwealth Games, no women's World Cup.
- No call on any market: nothing can hold, by arithmetic.

## Technical details

- `scripts/hosting.py` writes `data/seed/hosting.csv`, registered as the other seeds.
- `study.py`: `HOST_BASE_CLOSES`, the host spans, `follow_hosting` beside `follow_sports`, reusing
  `SPORT_INDEXES` and `follow_kept`. `__main__.py`: `follows --event hosting`, with `--each`;
  refused with the options `--event sports` refuses.
- Tests in `tests/test_hosting.py`.
