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
  - *chosen*: the host vote's date, local to the vote (the IOC session's vote; FIFA's Executive
    Committee vote or, from 2018, its Congress's), for every Summer and Winter Olympics and men's
    World Cup awarded from 1970 to 2024;
  - *held*: the opening day, local to the host: the Games' opening ceremony, the World Cup's
    first match, from 1970 to 2026.

  Each row is checked against a second source, Olympedia for the Olympics and FIFA's own
  tournament pages for the World Cup, every row, not a sample.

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
  out and counted. Why 1,260: a base from 504 closes holds 253 year spans that all overlap,
  about two years' moves in all; 1,260 holds about five years'. No same-weekday base: a span of a month or more is not one weekday's. The
  placebo moves each key part 1's 10 closes or the span's length if longer, either way. Part 1's
  other rules hold: two events of a kind on one index within a span, the later left out.
- **Events are not independent.** Two host votes fell on one day (2017's for Paris and Los
  Angeles; 2024's for the French Alps and Salt Lake City), and years in which every market rose
  or fell carry several events; the chances treat them as independent, so an answer is weaker
  than its chance says. Two checks, each pass or fail, for a cell that answers: the answer is
  re-run leaving out each calendar year's events in turn, and each of the three games (Summer,
  Winter, World Cup) in turn; a cell whose chance rises to 0.01 or more when any one is left out
  is printed *one year* or *one games*, not as the hosts', and Results names which.
- **Who is left out.** Only hosts whose index Yahoo carries with five years before the event are
  measured, mostly rich countries' markets; Results lists every host left out and why, and the
  page says the answer is for the hosts measured.
- **Seen before this rule was written:** nothing measured. From the hosts as generally known and
  step 94's first closes on Yahoo, about 26 host votes and 25 to 29 openings, estimated and not
  counted, have five years of their index before them; the host votes for Seoul, Barcelona, Sydney, Athens, Beijing 2008,
  France 1998 and every opening before 1980 do not. Generally known, and stated so: Veraros,
  Kasimati and Dawson (*Applied Economics Letters*, 2004) found Athens's market rose on the day
  Athens won the 2004 Games; Greece's index on Yahoo starts in 1997, so that vote is left out.

## The rule, fixed before anything is measured

Written 2026-12-12.

- **The bars,** part 1's, unchanged: an answer needs a chance under 0.01 and at least 10 events
  (else *too few*); a cell holds walk-forward with at least 30 graded, right on at least 60% and
  10 points above their mean base rate, and a chance under 0.01 of as many right. Five cells;
  chance line: 5 × 3 × 0.01 = 0.15 answers on all history.
- **Expected outcome.** Arithmetic first: the walk-forward answers only from the 11th event, so
  a cell needs at least 40 counted events to reach 30 graded. Step 1 prints each cell's count;
  every cell under 40 **cannot hold**, and with the estimate above that is all five, so the step
  can at most answer on all history, which the page states as a study, never a forecast. The
  guesses, not arithmetic: no cell answers; no more answers than the chance line plus 2, as
  part 1 reads it.
- **Step 1 stops a kind** whose rows are fewer than the source list's count of Games and World
  Cups in its years, or any of whose rows differ from the second source in date or host. The
  kind is left out and Results says so.
  *Amended 2026-12-12, step 1's finds* ([evidence](hosting.txt)): both kinds pass, 48 rows each,
  every count equal to the calendar's (section 1).
  - **The second sources:** FIFA's tournament pages load by script and give nothing to a plain
    read, so the World Cup's are RSSSF's pages (each first match, and each vote to 1992) and,
    for the votes from 1996, one report of each, its own day's or FIFA's media release.
  - **Where the two differ, a third settles it,** named in the evidence; a row no third settles
    stays as Wikipedia gives it and is named. Four votes differed: 1980's (23 October 1974) and
    1992's (17 October 1986) settled for the second source; Montreal 1976 and France 1998 not
    settled, and neither can be measured (section 2). Every other row equals its second source.
  - **The vote that chose the host who held them:** Innsbruck's of 4 February 1973 after Denver
    handed back the 1976 Winter Games, Mexico's of 20 May 1983 after Colombia the 1986 World Cup;
    Los Angeles 1984 the IOC session's of 18 May 1978, which a postal vote confirmed in October.
    The three countries playing one 2030 World Cup match each (Argentina, Paraguay, Uruguay) are
    not hosts here; none has an index on the table.
  - **Counted** (section 3): the *chosen* cells 25 events each with 1,260 closes before them,
    *held* quarter before 27 and year after 23; every cell under 40, so **none can hold**.
  *Amended 2026-12-13, step 2, before any move was measured:*
  - **A holiday is not a hole.** Part 1 makes a span with over 4 days between two closes a hole;
    over a month or more that drops every span holding a holiday closure (Christmas in Europe,
    24 to 29 December; Golden Week; the Lunar New Year). Seen first, spans only, no move read:
    that rule drops 94 to 100% of the year spans and 30 to 78% of the quarter spans on every host
    index but the S&P 500 (5% and 1%), the TSX (65%, 16%) and Milan (72%, 28%), so the year cells
    would be the United States'. This step's hole is a gap of over 10 days instead
    (`HOST_GAP_DAYS`, the weekly series' `WEEKLY_GAP_DAYS`), for the keys, the spans, the bases
    and the placebo alike; then no index loses over 4% of its year spans but Shanghai (41%, its
    Spring Festival closures of over 10 days to 2001). Real closures stay holes: Athens's of
    June and July 2015, Tokyo's of 2019, Seoul's of 2017.
  - **Yahoo's repeated bar.** On 2026-12-12 Yahoo sent ^AXJO's and ^NZ50's bar of 2026-12-11
    twice, the second later that day with the same close. The price reader now drops a bar
    repeating its day's close and still refuses two different closes on one day.
  - **Counted under this rule** (`host_lines`, statuses only): *chosen* month and quarter 25 kept
    each, year 24 (the 2026 World Cup's vote for the United States, 2018-06-13, left out within a
    year of Los Angeles's, 2017-09-13; Beijing's of 2001 a hole, over Shanghai's 2002 Spring
    Festival, and short too); *held* quarter before 27, year after 23 (four 2026 openings open).
    Every cell at least 10, under 40: each can answer, none can hold.
- **If the outcome differs,** Results says so plainly and the page states what the code gives.

## The steps

| # | Step | Done when |
| --- | --- | --- |
| 1 | The sources | `hosting.py` writes the seed; the evidence, `docs/steps/hosting.txt`, prints each kind's rows by count against the source list's; `diff` of the seed against the second source's dates and hosts prints nothing; each host's index with its first close; each cell's count of events with 1,260 closes before them. Anything found amends the spec with a date. |
| 2 | The table | Tests with made-up events and closes: a vote on a Saturday keyed on Monday's close; a quarter before an opening ending on the last close before it; an event with under 1,260 closes before it left out and counted; two co-hosts on two indexes, two events; a second event of a kind on one index within a year left out of the year cell only; a year span past the last close neither counted nor left out. `follows --event hosting` prints each cell's counts, answer, chance, placebo and walk-forward, the chance line, and `--each` a line per event (day, games, country, kind, index, span, close before, end close, move). A recount, `hosting_recount.py`, reads the seed and the same Yahoo replies with its own code; `diff` against `--each` prints nothing. The leave-one-year-out and leave-one-games-out checks, tested on made-up events where one year makes the answer. Three events read by hand off Yahoo's page (*amended 2026-12-13:* off Yahoo's chart reply for each one day, the history page now opening the summary), each close equal to the cent: London's vote of 2005-07-06 over the month, Atlanta's opening of 1996-07-19 over the year after, Brazil's 2014 World Cup over the quarter before. Results, status, changelog and roadmap in the same change. |
| 3 | The page | The Studies tab gains a section saying, from Results, what holds or that nothing does, with its counts. At 390, 720 and 1280 px, light and dark, no sideways scroll; a fresh no-finance reader says whether hosting told what markets did and why, an answer right when it matches Results; the owner approves the English, printed in full; the eight other languages held by `tests/test_languages.py` to the English's numbers, tags and placeholders. |

## How you know it is right

- **The world's year taken for the host's.** A host's index that rose in 1995 rose with every
  market; the per-event base (the same index's own five years) does not remove a world year. The
  leave-one-year-out check fails such an answer, and the placebo, a span either way, prints *the
  period*.
- **A date one day off.** A vote announced in the evening, or an opening read as the first event
  rather than the ceremony, shifts a key by a close; every row's `diff` against the second
  source fails it, and the key is the first close on a day after the local date, as the test
  feeds.
- **A host mapped to the wrong index.** `--each` prints each index's name as Yahoo gives it
  beside the country; any that is not the table's fails step 2.

## What this step does not do

- No losing bids, no Euros, no Commonwealth Games, no women's World Cup.
- No call on any market: nothing can hold, by arithmetic.

## Technical details

- `scripts/hosting.py` writes `data/seed/hosting.csv`, registered as the other seeds;
  `scripts/hosting_recount.py` recounts it.
- `study.py`: `HOST_BASE_CLOSES`, the host spans, `follow_hosting` beside `follow_sports`, reusing
  step 94's index table (`SPORT_INDEXES`) and per-event rule (`follow_kept`). `__main__.py`: `follows --event hosting`, with `--each`;
  refused with the options `--event sports` refuses.
- Tests in `tests/test_hosting.py`.

## Results

Step 2 measured 2026-12-13 ([evidence](hosting.txt): spans per index under each gap, section 4;
the table and each event's lines by `follows --event hosting --each`, section 5; the recount by
`hosting_recount.py`, section 6; three events by hand, section 7).

**In plain words:** for the hosts measured (mostly rich countries' markets, listed below), we
can't say whether hosting moves a host's stock market. Over the month, quarter and year after a
host vote (25, 25 and 24 votes), and the quarter before and year after an opening (27 and 23
openings), the hosts' markets rose, stayed about the same or fell more or less often than over
the same span in their own five years before, by up to 11 points in 100, but with so few events
gaps that size come by chance 18 to 41 times in 100, so no span answers. Nothing here can be
forecast: with these counts no span could have passed the walk-forward test.

| Cell | Events | Up / about the same / down | Base up / same / down | Answer | Chance |
| --- | --- | --- | --- | --- | --- |
| *chosen*, month | 25 | 10 / 11 / 4 | 0.42 / 0.33 / 0.25 | can't say | 0.1780 |
| *chosen*, quarter | 25 | 14 / 7 / 4 | 0.46 / 0.33 / 0.21 | can't say | 0.2337 |
| *chosen*, year | 24 | 10 / 9 / 5 | 0.50 / 0.33 / 0.17 | can't say | 0.1955 |
| *held*, quarter before | 27 | 11 / 8 / 8 | 0.42 / 0.33 / 0.24 | can't say | 0.4108 |
| *held*, year after | 23 | 11 / 8 / 4 | 0.44 / 0.33 / 0.23 | can't say | 0.2308 |

- **Each verdict against the bars:** every cell has at least 10 events, so it could answer; each
  chance is 0.01 or more, so each is *can't say*. With no answer, the placebo, the
  leave-one-year-out and the leave-one-games-out checks have nothing to test. The walk-forward
  grades nothing in any cell (no earlier events ever answered) and could not have reached 30:
  every cell is under 40 events. All counts and chances from `follows --event hosting`
  (section 5).
- **Against the expected outcome:** as guessed, no cell answers: 0 answers against a chance line
  of 0.15 (`follows --event hosting`'s *by chance* line), within the chance line plus 2; and none
  can hold, by arithmetic.
- **Each host's index** as Yahoo names it (`follows --event hosting`'s head, section 5) is the
  table's: S&P 500, S&P/TSX Composite, FTSE 100, DAX, CAC 40, IBEX 35, FTSE MIB, Nikkei 225,
  KOSPI, SSE Composite, IBOVESPA, IPC Mexico, S&P/ASX 200, Athens's Composite, ATX, PSI and the
  Oslo Børs Benchmark.
- **Left out** (`follows --event hosting --each`'s lines, section 5): hosts with no index on the table: the Soviet Union (1980),
  Yugoslavia (1984), Argentina (1978's opening), South Africa (2010), Russia (2014, 2018), Qatar
  (2022), Morocco (2030's vote) and Saudi Arabia (2034's vote). Hosts whose index has under 1,260
  closes before: the votes for Montreal, Innsbruck 1976, Lake Placid, Seoul, Calgary, Mexico
  1986, Italy 1990, Barcelona, Albertville, Lillehammer, France 1998, Sydney, Korea 2002, Athens,
  Turin and Beijing 2008 (also a hole in the year cell); the openings from 1970 to 1994 but Los
  Angeles 1984, Lake Placid, Calgary and the United States' 1994 World Cup. The year after a vote
  leaves out the United States' 2026 World Cup vote (2018-06-13), within a year of Los Angeles's
  (2017-09-13); four 2026 openings have no year after yet. The answer is for the hosts measured:
  mostly the United States, Canada, western Europe, Japan, Korea, China, Brazil, Mexico and
  Australia.
- **The tests on made-up events** (`uv run pytest -v tests/test_hosting.py`, section 9): all
  nine pass, the leave-one-year-out and leave-one-games-out checks among them.
- **The recount** (`hosting_recount.py`) equals `--each` on all 241 lines (section 6); the three events read by hand
  equal it to the cent (section 7). *Amended 2026-12-13:* Yahoo's history page now opens the
  quote's summary, so the hand reads are off Yahoo's chart reply for each one day, in the browser.

**Step 3, the page,** built 2026-12-13 ([evidence](hosting.txt), sections 8 and 10). The Studies
tab gains *Stock markets in countries that host the Olympics or the World Cup*: the 49 votes and
47 openings `hosting.py seed` wrote (section 1) and, from the table
above, that no span answers, with the month after a vote's counts, its base and its chance, why
no span could hold walk-forward, and that nothing here tells what a host's market will do. The
owner approved the English, printed in full, on 2026-12-13; it is written in the eight other
languages, each holding the English's digits and tags (`tests/test_languages.py`). It shows under
All and the regions of the hosts measured (the United States, the euro area, the UK, Germany,
Canada, China and Japan); not under Switzerland or World markets, which hold no host measured.

- **No sideways scroll:** `test_the_studies_tab_holds_the_five_sections_under_their_regions`
  passes at 390, 720 and 1280 px, light and dark, by `uv run pytest -v tests/test_predicts.py -k
  the_studies_tab` (section 10).
- **The reader:** a fresh no-finance reader, given the first English draft alone, said hosting did
  not tell: host markets rose, held or fell about as often as usual, and there were too few cases
  to find anything but a large effect (section 8). That matches Results: met. It found hard how 49
  votes and 47 openings relate, the definition of *about the same*, what *usual* is, the lean's
  chance, the walk-forward's 30 and 40, why 1997 leaves Athens out, and why the checks count 23 to
  27; each is reworded in the English the owner approved. Of its three doubts, the first
  finding's heading now says only a large effect could have shown; the hint now says the vote day
  itself is not measured; and *Nothing here tells what a host's market will do* stays, as every
  study's last line where nothing holds.
