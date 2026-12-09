# Guesses from our studies

> Step 98 of the [Roadmap](../roadmap.md). Asked for 2026-12-09 by the owner
> ([why](../decisions.md#2026-12-09-guesses-from-our-studies-by-the-owner)): "can we generate
> predictions based on our studies?", then option *a* of four: the two studies' *up* answers only,
> this spec now, the build in April 2027. Terms are in the [Glossary](../glossary.md): *our
> guess*, *guesser*, *answer*, *holds*, *walk-forward*, *span*, *kind*, *region*, *study guess*.

## The goal

**In plain words:** when a country's ice hockey team loses at the World Championship, the page
guesses its stock market up the next trading day; when a hurricane comes ashore in Florida, it
guesses orange juice up over the next week. Those are what our studies found after such events,
but neither finding held when tested going forward, so each is shown as *our guess from our
studies*, never as a tested forecast, kept before its span starts and scored apart.

At the end the code, not a model, writes a ledger row on the event's day for each of the two
answers below, and the page shows it like any other guess, with its own label and tally.

| Study | Its answer | The guess, on the event's day |
| --- | --- | --- |
| [Sports](sports-results.md) (step 94), ice hockey, a national team's loss | **up**: 410 up of 669 days that moved (61%), against the same weekday's usual 53%; chance 0.0000; walk-forward 229 right of 583 graded (39%), doesn't hold. Pooled over every country's games at the Olympics and World Championships since 1970 | the team's country's main index higher at its *key close* (its first close on a day after the game's date) than at the close before it, step 94's span |
| [Softs after events](softs-after-events.md) (step 90), orange juice after a Florida hurricane landfall | **up** over the week: 8 of 11 up; chance 0.0054; too few (11) to test walk-forward | orange juice futures (`OJ=F`, Yahoo's front month) higher at the fifth close counting the landfall's first reaction day as the first, than at the close before that day, step 90's week |

Left out, by the owner's choice: hockey wins (*about the same*: the ledger holds only *up* and
*down*), and German petrol after OPEC+ (*can't say*: its closest cell, chance 0.011, missed the
0.01 bar).

## The way to reach it

The hard part: these answers did not hold going forward (hockey's losses were right 39% of the
time walk-forward, under a coin), and the page must not let them pass for forecasts. Each guess is
headed *our guess from our studies* and carries, in a line under it, its study's count as written
above, said to be pooled over all countries for hockey, and "this did not hold when tested going
forward"; it is never stated as a forecast.

The words used here: the *ledger* is `docs/predicts/our-guesses.csv`, one row per guess, its
`stated` the time the row is written; the *evening job* is the daily run on the owner's laptop at
18:00 New York that writes and grades guesses and the page ([step 58](publishing-schedule.md));
`grade_guesses` is its grading; the *catalogs* are step 96's word lists, one per page language.

- **No model:** the guess is the study's answer, copied. `guesser` is `study`, `prompt` the study's
  name (`hockey-loss`, `oj-landfall`), `statement` and `reasoning` built from fixed templates in
  each page language ([step 96](languages.md)'s catalogs).
- **Hockey, the events:** every game of the 2027 men's IIHF World Championship (top division, about
  64 games, in Germany in May), read each evening from the tournament's Wikipedia page by the
  parser that built [step 94](sports-results.md)'s seed. Keyed as step 94 keys it, by the game's
  date. The tournament's games end by about 23:00 German time, before the evening job (midnight
  German time), and the row is written in that run, before any index's key close: the guess is
  made before the close it is graded on. Overtime and a shootout decide every game here, so every
  game has a loser; the parser takes the loser from the final score, shootout included.
- **Hockey, the markets:** each losing country's index from step 94's table (`SPORT_INDEXES`);
  a country with none there (Czechia, Slovakia, Latvia, Kazakhstan and others) gets no guess.
  Finland's index there (`^OMXHPI`) has no close after 2015; at the build a current Finnish index
  that Yahoo serves is named by a dated amendment, or Finland gets no guess; step 94's count holds
  almost no Finnish game (its index had no closes), so a Finnish guess copies the pooled answer.
  Several losses keyed to one index and one key close make one guess: the first game's, by start
  time; the others are logged as *same index and close*.
- **Orange juice, the events:** a hurricane's first landfall in Florida, by [step 90](softs-after-events.md)'s box, entered
  by hand from the National Hurricane Center's public advisory that announces it
  (`fortuneteller study-guess landfall --at <time> --source <advisory URL>`), between June and
  November. Only a storm that is a hurricane at landfall, as step 90's kind requires, and whose
  advisory names Florida. The command refuses a landfall entered after its first reaction day's
  close (logged *late*), and a week holding one of `OJ=F`'s roll days, which the command finds by
  step 90's roll rule (logged *roll week*), as the study left such spans out.
- **On the page:** a new market for each index and for `OJ=F`, each with a region (the countries
  without one under *World markets*) and its name in all nine catalogs; the guess in Today and
  History like the others; Stats shows the *study* guesses in a row of their own, never added to another guesser's.
- **Graded** as every guess is (`grade_guesses`): *came true* if the close at the end is above the
  close at the start, by the closes in the store, which the evening load fetches for these markets
  from the first event of each tournament or season.

## The rule, fixed before anything is measured

Written 2026-12-09. The step makes guesses, it does not test a link; its bars are on the build and
on what the guesses show.

- **Built by 2027-04-30** and run through the 2027 World Championship and the 2027 hurricane season.
- **Every event gets its row or a named reason:** after the tournament, the games in the evening
  job's log equal the tournament's game count as the IIHF's own schedule gives it, a source apart
  from the parser; each is a guess or one of the closed list *no index*, *same index and close*,
  *no key close* (the index had no close on the next five weekdays), *void*. Five games are
  checked by hand against the IIHF's game sheets: winner, loser, date. Every Florida hurricane
  landfall the NHC announces gets a row or *late* or *roll week*.
- **The table:** before the tournament, every team in its field is checked by hand against
  `SPORT_INDEXES` (step 94's country-to-index table, in `study.py`): the index named, or none.
- **Before its key close:** every row's `stated` time is before the close it is graded on (the key
  close; for orange juice, before the first reaction day's close); a row found written after it
  is a bug, marked *void* in `grade`, kept, and counted in no tally.
- **Never as a forecast:** a test renders a *study* guess and finds its label, its study's count
  and "did not hold" in all nine languages, and no tested-forecast mark.
- **Read after the tournament** (in June 2027) and after the season (in December 2027), by
  `excess_record` ([step 55](guesses-vs-base-rate.md)) on the *study* guesses: right, counted (once per market and week, step 55's rule, so a
  tournament's two weeks count each index at most twice), and
  *expected*, the sum of each guess's base rate (its market's share of up spans of the same length
  over the 252 closes before it, as every guess's `base_rate` is filled). **The bar:** the
  guesses beat their base rate if right exceeds expected with a one-sided p under 0.01, step 55's
  test; *too few* is written under 30 counted, which this season cannot reach.
- **Expected outcome,** written now: 20 to 30 hockey guesses (about 64 games, a loser each,
  about half of them from countries with an index, fewer after merging), 10 to 20 of them
  counted, right within 4 of expected; *too few*. 0 to 2 orange juice guesses (0 to 3 Florida hurricane
  landfalls a season, less any late or in a roll week).

## The steps

| # | Step | Done when |
| --- | --- | --- |
| 1 | The build (April 2027) | `study-guess hockey` and `study-guess landfall` write ledger rows; the markets in the evening load, with a region and a name in nine languages; tests with made-up games, closes and a landfall pass on: a game's key close and its close before (weekday, Friday, holiday); the loser of an overtime and a shootout game; two losses on one index and close giving one row, the first game's; a landfall late and one in a roll week refused; the fifth close of the week counting the reaction day; a row written after its key close voided; the label, count and "did not hold" on a study card in all nine languages. |
| 2 | The tournament (May 2027) | The table checked by hand before the first game; the evening job runs `study-guess hockey` each day of the World Championship; after the final, the log's games equal the IIHF's count, each with a row or a reason from the closed list, five checked by hand; `excess_record`'s line in Results. |
| 3 | The season (June to November 2027) | Every Florida hurricane landfall the NHC announced has a row, or *late* or *roll week*, its advisory's URL in `source`; after November, `excess_record`'s line in Results. |

## How you know it is right

- **A guess written after its span began:** the *before its span* bar, tested with a game that
  ended after the close.
- **One loss counted twice:** two losses on one index and close give one row.
- **A study guess passing for a forecast:** the page test in all nine languages.
- **A missed game:** the log's count against the IIHF's own schedule, not the parser's page.
- **The wrong loser or index:** five games by hand, the field against the table by hand, and the
  overtime and shootout tests.

## What this step does not do

- No hockey wins, no German petrol, no other study; no model writes these guesses.
- No guess on women's or junior tournaments, the Olympics (none in 2027) or club hockey.
- No change to the studies' findings or to the tested forecasts.

## Technical details

- Modify: `__main__.py` (`study-guess` command; the templates; the markets and regions); the
  catalogs (the markets' names, the label, the study lines); `predicts.html` (the label and the
  study line); `scripts/sports_results.py` (its Wikipedia parser shared with the command, moved into
  `study.py` once it has two callers); tests in `tests/test_study_guesses.py`.
- Data: the tournament's Wikipedia page, CC BY-SA, as step 94 read it; NHC advisories, public.
