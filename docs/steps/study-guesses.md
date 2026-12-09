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
| [Sports](sports-results.md), ice hockey, a national team's loss | **up**: 410 up of 669 days that moved (61%), against the same weekday's usual 53%; chance 0.0000; walk-forward 229 right of 583 graded (39%), doesn't hold | the team's country's main index higher at its next close than at its last close before the game |
| [Softs after events](softs-after-events.md), orange juice after a Florida landfall | **up** over the week: 8 of 11 up; chance 0.0054; too few (11) to test walk-forward | orange juice futures (`OJ=F`) higher five closes after the landfall's first close than at the close before it |

Left out, by the owner's choice: hockey wins (*about the same*: the ledger holds only *up* and
*down*), and German petrol after OPEC+ (*can't say*: its closest cell, chance 0.011, missed the
0.01 bar).

## The way to reach it

The hard part: these answers did not hold going forward (hockey's losses were right 39% of the
time walk-forward, under a coin), and the page must not let them pass for forecasts. Each guess is
headed *our guess from our studies* and carries, in a line under it, its study's count as written
above and "this did not hold when tested going forward"; it is never stated as a forecast.

- **No model:** the guess is the study's answer, copied. `guesser` is `study`, `prompt` the study's
  name (`hockey-loss`, `oj-landfall`), `statement` and `reasoning` built from fixed templates in
  each page language ([step 96](languages.md)'s catalogs).
- **Hockey, the events:** every game of the 2027 men's IIHF World Championship (top division, about
  64 games, in Germany in May), read each evening from the tournament's Wikipedia page by the
  parser that built [step 94](sports-results.md)'s seed. A game decided after the index's last
  close of the day counts for the next close, by step 94's keying. A tie ends no game at this
  tournament, so every game has a loser.
- **Hockey, the markets:** each losing country's index from step 94's table (`SPORT_INDEXES`);
  a country with none there (Czechia, Slovakia, Latvia, Kazakhstan and others) gets no guess.
  Finland's index there (`^OMXHPI`) has no close after 2015; at the build a current Finnish index
  that Yahoo serves is named by a dated amendment, or Finland gets no guess. Several losses keyed
  to one index and one close make one guess, not several.
- **Orange juice, the events:** a hurricane's first landfall in Florida, by [step 90](softs-after-events.md)'s box, entered
  by hand from the National Hurricane Center's public advisory that announces it
  (`fortuneteller study-guess landfall --at <time> --source <advisory URL>`), between June and
  November. A week holding one of `OJ=F`'s roll days, by step 90's roll rule, gets no guess, as
  the study left such spans out.
- **On the page:** a new market for each index and for `OJ=F`, each with a region (the countries
  without one under *World markets*) and its name in all nine catalogs; the guess in Today and
  History like the others; Stats counts *study* guesses as their own kind.
- **Graded** as every guess is (`grade_guesses`): *came true* if the close at the end is above the
  close at the start, by the closes in the store, which the evening load fetches for these markets
  from the first event of each tournament or season.

## The rule, fixed before anything is measured

Written 2026-12-09. The step makes guesses, it does not test a link; its bars are on the build and
on what the guesses show.

- **Built by 2027-04-30** and run through the 2027 World Championship and the 2027 hurricane season.
- **Every event gets its row or a named reason:** after the tournament, every game of the
  Wikipedia page is in the evening's log as a guess or as one of: no index, same index and close
  as another, the index closed. Every Florida landfall the NHC announces gets a row or *roll week*.
- **Before its span:** every row's `stated` time is before its first close counted; a row written
  after it is a bug and voided.
- **Never as a forecast:** a test renders a *study* guess and finds its label, its study's count
  and "did not hold" in all nine languages, and no tested-forecast mark.
- **Read after the tournament** (in June 2027) and after the season (in December 2027): the hockey
  guesses' share right and the orange juice guesses', each with its count, against the share the
  same index or `OJ=F` rose over all spans of the same length in the same year. No bar: with at most
  about 30 hockey guesses and 0 to 3 landfalls a season, none can hold.
- **Expected outcome:** about 20 to 30 hockey guesses (64 games, a loser each, about half from
  countries with an index, fewer after merging those that share a close), right about half the time,
  within a few of the index's own up share; 0 to 2 orange juice guesses.

## The steps

| # | Step | Done when |
| --- | --- | --- |
| 1 | The build (April 2027) | `study-guess hockey` and `study-guess landfall` write ledger rows; the markets in the evening load, with a region and a name in nine languages; tests with made-up games, closes and a landfall cover the keying, the merge, the roll week, the *before its span* check and the page's label in all nine. |
| 2 | The tournament (May 2027) | The evening runs `study-guess hockey` each day of the World Championship; after the final, the log accounts for every game; the reading in Results. |
| 3 | The season (June to November 2027) | Every Florida landfall entered within a day of its NHC advisory; after November, the reading in Results. |

## How you know it is right

- **A guess written after its span began:** the *before its span* bar, tested with a game that
  ended after the close.
- **One loss counted twice:** two losses on one index and close give one row.
- **A study guess passing for a forecast:** the page test in all nine languages.
- **A missed game:** the log after the tournament accounts for every game on the page.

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
