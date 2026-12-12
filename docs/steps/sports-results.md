# A country's stock market after its team wins or loses

> Step 94 of the [Roadmap](../roadmap.md), the sixth of six domains viewers feel, chosen 2026-12-04
> by the owner ([why](../decisions.md#2026-12-04-six-domains-viewers-feel-after-open-prices-and-china-by-the-owner));
> its events chosen 2026-12-08 by the owner
> ([why](../decisions.md#2026-12-08-big-sports-events-matches-then-hosting-by-the-owner)). Step 95,
> hosting the Olympics and the World Cup, follows. Terms are in the [Glossary](../glossary.md):
> *span*, *base rate*, *kind*, *placebo*, *holds*, *hole*, *chance line*, *same-weekday base*,
> *shootout*, the four answers. Part 1 is [what follows](what-follows.md), whose rules this step
> keeps unless it says otherwise.

## The goal

**In plain words:** the day after a country's national team wins or loses a big match, does its
stock market move differently from an ordinary day of the week? And the Monday after the Super
Bowl, or the day after a Canadian team plays a US one in a North American final? A known study
says markets fall after a loss; this step tests it on free data, by the project's rules.

At the end: `fortuneteller follows --event sports` prints one table, a row per set of matches and
kind over the day, and the predictions page's Studies tab, under All (the region chip that shows
every region) and the regions of the countries it measures, says in one section what followed.

## The way to reach it

- **The sets of events,** each a row of a seed, `data/seed/sports.csv` (`day`, `set`, `team`,
  `kind`), written by `scripts/sports_results.py`: *amended 2026-12-09, step 2, before the table
  was run:* with `against`, the other team (empty for the Super Bowl), which the two-of-one-index
  rule needs, and a hockey game that ended level kept as two rows of kind `tie`, in no cell:

  | Set | Events | Kinds | Source |
  | --- | --- | --- | --- |
  | Soccer | Each team's match at the men's FIFA World Cup and the UEFA European Championship since 1974 | win, draw, loss | martj42's *international_results* (`results.csv`, `shootouts.csv`, CC0) |
  | Ice hockey | Each team's game at the men's Olympic tournament and the IIHF World Championship (top division) | win, loss | found by step 1 |
  | Basketball | Each team's game at the men's Olympic tournament, the FIBA World Cup and EuroBasket | win, loss | found by step 1 |
  | Baseball | Each team's game at the World Baseball Classic, from 2006 | win, loss | found by step 1 |
  | Canadian finals | Each game of an NHL, NBA or MLB final between a Canadian and a US team, the Canadian team's | win, loss | found by step 1 |
  | Super Bowl | Each Super Bowl, the S&P 500 | one kind | found by step 1 |

  - A soccer match level after extra time and decided on penalties is a win for the shootout's
    winner and a loss for the other (`shootouts.csv`); any other level match is a draw.
  - A game between two teams of one index (two Canadian teams in a final; England against
    Scotland) is left out; England alone stands for the FTSE 100. In a game between a team with
    an index and one without, only the first's event is kept. A game between two teams with
    indexes is two events, a win in one cell and a loss in another, on two markets.
- **The market: each team's country's main index** from Yahoo, fetched each run, not stored:

  | Team | Index | Team | Index | Team | Index |
  | --- | --- | --- | --- | --- | --- |
  | Germany | `^GDAXI` | Brazil | `^BVSP` | South Korea | `^KS11` |
  | France | `^FCHI` | Portugal | `PSI20.LS` | Austria | `^ATX` |
  | Spain | `^IBEX` | Belgium | `^BFX` | United States | `^GSPC` |
  | Italy | `FTSEMIB.MI` | Sweden | `^OMX` | Turkey | `XU100.IS` |
  | Netherlands | `^AEX` | Denmark | `^OMXC25` | Japan | `^N225` |
  | England | `^FTSE` | Switzerland | `^SSMI` | Australia | `^AXJO` |
  | Mexico | `^MXX` | Canada | `^GSPTSE` | | |

  Step 1 adds the other sports' teams to this table only where Yahoo has a main index; a team
  without one is left out and counted. The names are the sources' own.
  *Amended 2026-12-09, step 1:* added Finland `^OMXHPI` (1990-08-17), Norway `OSEBX.OL`
  (2013-03-05), Greece `GD.AT` (1997-07-01), Israel `TA35.TA` (1992-10-08), Taiwan `^TWII`
  (1997-07-02), China `000001.SS` (1997-07-02) and New Zealand `^NZ50` (2003-01-02). The table
  maps a country, so each holds for every set, soccer too. West Germany is Germany's `^GDAXI`;
  Great Britain, in sports other than soccer, the `^FTSE`. Russia, Argentina, Poland, Czechia,
  Slovakia, Hungary and the Baltic states have no history on Yahoo and are left out, as are
  countries no longer in being (the Soviet Union, Czechoslovakia, Yugoslavia, East Germany).
- **The span: the day after.** The sources give dates, not kick-off times. An event's span is keyed
  on its market's first close on a day after the event's date and runs from the close before it,
  as part 1's day (*c* = 1 close); an event whose close before would fall before its index's
  first close is left out and counted.
- **Each event against its own market, pooled by set:** step 20's rule for companies
  ([CEO scandals](ceo-scandals.md), `follow_scandals`): each event's outcome (up, about the same
  or down, *about the same* under its base's cut, the lower third of the base's absolute moves)
  against its own base's rates, and the chance of each outcome's count from those rates
  together (`stats.poisson_binomial_tail`, the exact chance when each event has its own rate),
  and its walk-forward, on the index's own day moves, not in excess of another. One change: an
  event's base is its index's day spans keyed on the **same weekday** in the 504 closes
  (`BASE_CLOSES`, about two years) before, since a weekend match is read on a Monday and Mondays
  differ; for the Super Bowl, always a Monday, that is every Monday of the S&P 500 in that
  window. The placebo moves each key 5 closes earlier and later, not part 1's 10, so it usually
  lands on the same weekday; a placebo key on another weekday, on another event's key close or
  on a hole is skipped. Part 1's other rules hold: two events on one market within a span, the
  later left out; the answer; the bars.
- **Events are not independent.** Both sides of a match, and a tournament's many games on days
  when world markets move together, enter one set; the chances treat them as independent, so a
  set's answer is weaker than its chance says, as part 1 says of a run of holds. Results prints
  how many key closes carry more than one event.
- **Unlike step 83's Super Bowl indicator,** which grades the year by who won, this reads the
  Monday after, whoever won.
- **Seen before this rule was written:** the soccer seed's size (836 World Cup and 371 European
  Championship matches since 1974); its 919 team-matches on the indexes above after their first
  closes, 457 wins, 168 draws and 294 losses with 67 shootouts read, and 387 before an index's
  first close; each index's first close on Yahoo (`^GSPC` 1970-01-02, `^GSPTSE` 1979-06-29,
  `PSI20.LS` 2013-04-30, `^OMX` 2008-11-20, `^OMXC25` 2016-12-19, the others 1984 to 1997;
  Argentina's, Poland's and Russia's indexes have no history there). No move was measured.
  Generally known, and stated so: Edmans, García and Norli (*Journal of Finance*, 2007) found a
  country's market fell on the day after its soccer team lost, most after elimination games,
  with no matching rise after wins, and a like effect for some other sports.

## The rule, fixed before anything is measured

Written 2026-12-08.

- **The bars,** part 1's, unchanged: an answer needs a chance under 0.01 and at least 10 events
  (else *too few*); a set and kind holds walk-forward with at least 30 graded, right on at least
  60% and 10 points above their mean base rate, and a chance under 0.01 of as many right. One span,
  the day; 12 cells at most (soccer 3, four sets of 2, the Super Bowl 1). Chance line: 12 × 3 ×
  0.01 = 0.36 answers on all history.
- **Expected outcome.** Arithmetic first: soccer's cells have 457, 168 and 294 events before the
  non-overlap rule; the Super Bowl about 56, one a year from 1971, under 30 graded once the first
  10 are spent, so it cannot hold; the Canadian finals about 100 games from 1980 (some 15 Stanley
  Cup finals, the Raptors' 6 in 2019, the Blue Jays' 12 in 1992–93), split into wins and losses.
  The other three sets' counts come with step 1. The guesses, not arithmetic: soccer losses do
  not answer *down* (the study's next-day fall is small against a day's spread, and three
  outcomes thin it); the Super Bowl Monday and the Canadian finals give no answer; no cell
  answers; none holds walk-forward; no more answers than the chance line plus 2.
- **Step 1 stops a set** that has no free source giving every game's date, teams and result for
  every tournament the table names in its years (the Canadian set: every game of each final),
  checked against a second source on three games each, the first, a middle and the last
  tournament's final. The set is left out and Results says so; the rest go on. A set that
  passes but is small is not stopped: the bars say *too few*.
  *Amended 2026-12-09, step 1's finds* ([evidence](sports-results.txt), section 1): every set
  passes. The sources: the Super Bowl, ice hockey, baseball and the Canadian finals from
  Wikipedia (CC BY-SA 4.0); basketball from Wikipedia from 1983 and FIBA's history pages for
  EuroBasket 1971 to 1981, whose Wikipedia pages carry no dates. Where a check found a source
  wrong, the seed takes the other: the 1982 Stanley Cup's game 2 on May 11 (the NHL), five
  EuroBasket games' dates or scores (FIBA). A hockey game that ended level (185 ties, before
  shootouts) has neither kind and is left out and counted; a shootout's winner wins, as in
  soccer. A game not played (8 basketball walkovers) or not finished (1988's suspended Stanley
  Cup game) is left out. The Canadian finals hold 115 games in 20 finals, not about 100.
  *Amended 2026-12-08, before any game was counted:* a tournament's years, for ice hockey and
  basketball, run from 1970, the first year an index on the table has closes (`^GSPC`
  1970-01-02); baseball's from 2006 and the finals' from 1979, the TSX's first close. "Every
  game" is checked by number: for each tournament, the games read with a date, both teams and a
  result against the game count its source page gives; fewer read stops the set.
- **If the outcome differs,** Results says so plainly and the page states what the code gives.

## The steps

| # | Step | Done when |
| --- | --- | --- |
| 1 | The sources | For ice hockey, basketball, baseball, the Canadian finals and the Super Bowl: a source named with its licence and the years it covers; three games each read off it and off a second source, equal; the teams added to the index table where Yahoo has one, each index's first close printed. A set without one is stopped by the rule. In the evidence, `docs/steps/sports-results.txt`; the spec amended with a date for the sources found. |
| 2 | The table | Tests with made-up results and closes: a shootout read as a win and a loss, a level match a draw, a two-of-one-index game left out, a Saturday match keyed on Monday's close against Mondays, an event before its index's first close left out, the placebo moved 5 closes, a match between two indexed teams entering the win and loss cells once each. `sports_results.py` writes the seed; `follows --event sports` prints each set and kind's counts, answer, chance, placebo and walk-forward, the chance line, and `--each` a line per event (day, set, team, kind, index, close before, key close, move). A recount, `sports_recount.py`, reads the seed and the same Yahoo replies with its own code; `diff` against `--each` prints nothing. Three events read by hand off the source and Yahoo's page: Germany's loss of 2018-06-27, Canada's Stanley Cup game of 2011-06-15, the Super Bowl of 2020-02-02. Results, status, changelog and roadmap in the same change. |
| 3 | The page | The Studies tab gains a section saying, from Results, what holds or that nothing does, with its counts. At 390, 720 and 1280 px, light and dark, no sideways scroll; a fresh no-finance reader says whether wins and losses told what markets did and why, an answer right when it matches Results; the owner approves the words, printed in full. |

## How you know it is right

- **The weekend taken for a loss.** Against all days, a Monday after a weekend match would show
  the Monday effect; the same-weekday base and the test of a Saturday match catch it.
- **A shootout read as a draw.** Without `shootouts.csv`, every knockout decided on penalties would
  be a draw; the test feeds one.
- **A team mapped to the wrong index.** The recount reads the same table, so it cannot see one;
  step 2 prints each ticker's name as Yahoo gives it beside the team, checked by hand against the
  table, and the hand check reads three events' closes off Yahoo's page.
- **A match read on its own day.** Matches in Asia or Qatar kick off during Europe's trading hours,
  so part of a European reaction falls on the match day and is missed; counted in Results, and
  noted in [precision](../precision.md).

## What this step does not do

- No stage of a tournament (the soccer source has none), no women's games, no club football.
- No call on any market: if a cell holds, a later step decides.
- Hosting the Olympics and the World Cup: step 95.

## Technical details

- `scripts/sports_results.py` writes `data/seed/sports.csv`, registered as the other seeds.
- `study.py`: the sets, the index table, the same-weekday base beside `follow_scandals`, used with
  raw index moves. `__main__.py`: `follows --event sports`, with `--each`; refused with `--long`,
  `--mortgage`, `--pump`, `--country` or `--net`.
- Tests in `tests/test_sports_results.py`.

## Results

Step 2 measured 2026-12-09 ([evidence](sports-results.txt): the seed by `sports_results.py seed`,
section 2; the table and each game's line by `follows --event sports --each`, section 3; the
recount by `sports_recount.py`, section 4; three events by hand, section 5; the indexes' histories,
section 6; events sharing a key day and the matches in Asia, section 7).

**In plain words:** for soccer, basketball, baseball, the Canadian finals and the Super Bowl, the
counts of days a team's country's market rose, held or fell after a win, a draw or a loss were
never far enough from that market's usual same weekday to say anything; the nearest, soccer
losses, leaned towards falls, as a 2007 study found, but not far enough (chance 0.015, the bar
0.01), and baseball, the finals and the Super Bowl had too few to test forward. Ice hockey alone
answered: after a loss its countries' markets rose on 410 of the 669 days that moved, 61%,
against a usual 53% on those weekdays; after a win they barely moved more often than usual. Neither
held when tested forward, and most of those games are played in a few weeks of spring, many on
the same day, so they count the same market days many times over. Nothing here tells what a
market will do after a game.

| Set | Win | Draw | Loss |
| --- | --- | --- | --- |
| Soccer | can't say, 450 (0.14) | can't say, 166 (0.074) | can't say, 310: 90 up, 109 same, 111 down (0.015) |
| Ice hockey | **about the same**, 1,031: 358, 387, 286 (0.0051); 111 graded, 43 right, doesn't hold | — | **up**, 1,033: 410, 364, 259 (0.0000); 583 graded, 229 right, doesn't hold |
| Basketball | can't say, 850 (0.10) | — | can't say, 679 (0.25) |
| Baseball | can't say, 125 (0.39) | — | can't say, 138 (0.32) |
| Canadian finals | can't say, 57 (0.059) | — | can't say, 56 (0.040) |
| Super Bowl | can't say, 55, one kind (0.28) | — | — |

Each cell: the answer, the events kept, the chance in brackets.

- **Against the guesses, written first:** soccer losses do not answer *down* (111 down against
  90 up, chance 0.015, over the 0.01 bar), as expected; the Super Bowl and the Canadian finals
  give no answer, as expected; *no cell answers* was wrong: two do, both ice hockey; none holds
  walk-forward, as expected, both failing the 60% bar (hockey wins 43 right of 111 graded, 39%;
  losses 229 of 583, 39%) and 10 points above the base too, against the base over all their
  events (0.34 *about the same* for wins, 0.35 up for losses, section 3; the walk-forward column
  prints the graded counts, not their own base); *corrected 2026-12-12, the results review: this
  read "the 60% bar alone"*; answers on all history 2, against 0.36 by chance, within
  the chance line plus 2.
- **What the hockey answers tested** (part 1's rule, `rates_answer`): *up* on the events that
  moved, against each one's up share among its base's moves: losses 410 up of 669 that moved,
  the bases' mean up share 0.53 (0.35 up to 0.31 down); wins *about the same* on all 1,031, 387,
  against each base's rate, a mean 0.34.
- **The two answers are weaker than their chances say,** as the rule warned: 972 key closes (an
  index and a day) carry more than one line, holding 2,033 of the 6,015 lines with a move; hockey
  losses' 1,320 lines fall on 530 key days, 813 of them on days with three or more, and 1,710 of
  the 2,725 hockey lines with a move are games of May (section 7). Neither answer's placebo, 5
  closes either way onto the same weekday, gave the same answer ("-" in the table).
- **Arithmetic:** 15,213 rows, one per team per game (soccer 2,414, hockey 6,244 with 370 ties,
  basketball 5,878, baseball 502, Canadian finals 115, Super Bowl 60). With a move 6,015; no
  index 6,262; before the index's first close 2,760; no close near 176, 174 of them Finland's
  (section 3's tally); one index 0. A line with a move is kept unless overlapped or its index has
  too short a history for a base, a hole (section 7). Finland's Yahoo history has no closes from
  2014-05-19 to 2015-06-05 and none after 2015-12-18 (section 6); step 1's "to 2026-12-08"
  counted bars with no close and the day's quote.
- **Matches in Asia:** of the 964 soccer lines with a move, 65 were at the 2002 World Cup and 66
  at the 2022 one, played while Europe's markets were open (section 7; [precision](../precision.md)).
- **Each index's name as Yahoo gives it** is printed beside its team (section 3) and matches the
  table: the FTSE 100 for England and Great Britain, the DAX for Germany and West Germany.
- **The recount** equals `--each` on all 15,213 lines (section 4); the three events read by hand,
  off the source and Yahoo's page, equal it to the cent (section 5).
- **The World Series boxes left out** in 1992, 1993 and 2025 (section 2) are each page's
  *Composite box*, the series' totals, not a game; every game of those series is read with its
  date.
- **Tests:** `tests/test_sports_results.py`, 6 tests, passing (section 8): a Saturday game keyed on Monday against
  Mondays; a game between two teams of one index left out; a game before its index's history
  left out and counted; a weekday pattern alone giving no answer, the placebo keeping the
  weekday; a game between two indexed teams in the win and loss cells once each; a shootout a win
  and a loss, a level match a draw.


**Step 3, the page,** built 2026-12-12 ([evidence](sports-results.txt), sections 9 and 10). The
Studies tab gains *Stock markets after a national team wins or loses*: from the table above
(`follows --event sports`, section 3), the 15,213 results gathered and the 4,950 the cells hold;
that no group passed the 0.01 bar, with soccer losses' counts and chance; hockey's two answers,
each with its walk-forward counts (229 right of 583, 43 of 111) against the 60 in 100 asked; and
that nothing here tells what a market will do after a game. The owner approved the English,
printed in full in the console, on 2026-12-12, and approved a rewording the same day, after the
first reader and the results review; it is written in the eight other languages, held by
`tests/test_languages.py` to the English's numbers, tags and placeholders, read by no reader. It
shows under All and every country region, the countries whose indexes the table reads (China's
SSE Composite among them); not under World markets, which says it has no studies yet.

- **No sideways scroll:** `test_the_studies_tab_holds_the_five_sections_under_their_regions`
  passes at 390, 720 and 1280 px, light and dark (section 10): the section under All, the US,
  the euro area, the UK, Germany, Canada, Switzerland, Japan and China, none under World
  markets, which says so. The page's width is checked in each region; the pump table's fit
  under All and Germany.
- **The reader:** two fresh no-finance readers, each given the English alone (section 9). The
  first, on the approved words, said wins and losses did not tell, and why, matching Results;
  it found hard the definition of *about the same*, *trading day*, the two bases (53% and 35%),
  how the forward guess was made, and 583 set beside 669 (583 is of the 1,033 losses, not of
  the 669 that moved). The second, on the rewording, also said no, and why: no group passed its
  bar, soccer losses' lean turns up by luck 1.5 times in 100, and hockey's guesses were right 39
  in 100 against 35 and the 60 asked. Met; its hard spots (the bases switching, what *right*
  means for *about the same*, why 12 groups set the line) stay as the owner approved them.
