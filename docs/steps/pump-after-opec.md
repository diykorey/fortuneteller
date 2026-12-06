# US pump prices after OPEC+ decisions

> Step 85 of the [Roadmap](../roadmap.md), the third of six domains viewers feel, chosen
> 2026-12-04 by the owner ([why](../decisions.md#2026-12-04-six-domains-viewers-feel-after-open-prices-and-china-by-the-owner));
> its UK and German parts split off 2026-12-06 ([why](../decisions.md#2026-12-06-fuel-and-heating-in-three-steps-by-the-owner)).
> Terms are in the [Glossary](../glossary.md): *span*, *base rate*, *kind*, *placebo*, *holds*,
> *key reading*, the four answers.

## The goal

**In plain words:** when OPEC+ announces its oil output and the oil market reads it as less oil
(*oil up*) or more (*oil down*), what did a gallon of petrol and of diesel cost at US pumps over
the next week, month and three months, counted from the first pump price after the oil market
has read the news? The project so far reached the pump only through a gasoline fund (UGA,
[step 24](opec.md)).

At the end: `fortuneteller follows --event opec --pump` prints [part 1](what-follows.md)'s table
for the week, the month and the quarter on the two pump prices, its columns those of `follows`
today, and the US part of the predictions page gains one section saying what followed.

## The way to reach it

- **The source.** EIA's weekly US retail prices, regular petrol (FRED `GASREGW`, from 1990-08-20)
  and diesel (FRED `GASDESW`, from 1994-03-21), in dollars a gallon, asked of FRED's API with the
  project's free FRED key each run, as the mortgage rate is ([step 84](mortgage-after-fed.md)); not
  kept in the project's database. A reading is the price at 8 a.m. local time on a Monday
  ([EIA's method](https://www.eia.gov/petroleum/gasdiesel/gas_proc-methods.php)), dated by FRED
  that Monday.
- **The key reading starts after the kind is known.** An announcement's kind is oil futures' move
  over its day, read at Brent's first close after the word (step 24's *reaction close*: the
  word's day at 08:00 New York, or the next trading day for a weekend). *Amended 2026-12-06,
  after a first run:* the first run's code read the reaction close from Brent's stored closes,
  which start on 2007-07-30, so it measured only the 80 announcements after them and left out
  ones this spec counts below, 67 on petrol and 54 on diesel; the rule above needs no Brent price, so before 2007-07-30 the reaction close's day is the
  first weekday on or after the word's day, the kind still the source's. That run's table is in
  the evidence beside the full one; no pre-2007 reaction day falls on a Friday market holiday,
  where the two could differ. Step 57's R3 retired
  spans that hold the close reading the kind: they say only what the kind says. So the **key
  reading** is the first reading dated after the reaction close's day, as the mortgage's is the
  first after the decision's day ([the glossary](../glossary.md)); its spans run from it to the
  reading 1, 4 or 13 later. The pump's move between the word and the key reading is not counted.
  Results prints how many announcements fall on each weekday.
- **The kinds, the events, the rules: step 24's and part 1's, counted in readings as step 84
  counts them.** The 169 announcements of `data/seed/opec.csv` and their kinds; those whose key
  reading is before a series' first are left out. The bars: an answer needs a chance under 0.01
  and at least 10 events; a cell holds when at least 30 walk-forward answers are graded, at least
  60% are right, 10 points above the mean base rate, and their chance is under 0.01. The
  non-overlap rule (an announcement whose span starts before the last kept one's ends is left
  out); the base, every span of that length keyed on or after the kind's first kept key reading,
  and its cut (the lower third of absolute moves is *about the same*); the placebo moved by 2
  readings, or the span's length if longer; a hole when two readings are more than 10 days apart;
  the chance line, the answers chance alone would give in this table. A move is in percent of the
  price (`pct`).
- **No year.** OPEC+ speaks about four times a year, and a 52-reading span keeps at most one
  announcement a year, so at most 36 in 1990 to 2025 for both kinds together: under 30 graded for
  either. The quarter keeps at most one in 13 readings, about 140 at most; how many a kind keeps
  there is not known before measuring.
- **Seen before this rule was written:** the two series' first and last dates and counts (petrol
  1,888 readings to 2026-11-30, diesel 1,707), every one dated a Monday; the announcements in each
  series' range (petrol 83 *oil up*, 64 *oil down*; diesel 77 and 57, before overlap). No pump
  move was measured. Step 24, after step 57's fix: from the reaction close, UGA and the other
  markets about chance.

## The rule, fixed before anything is measured

Written 2026-12-06.

- **The bars:** part 1's, as above; a cell holds only by them.
- **Expected outcome.** Arithmetic first: no year cell, as above. The guesses, not arithmetic: the
  pump catches up with the oil day over the next week or two, so at least one of the four week
  cells answers with the kind (*up* after *oil up*, *down* after *oil down*), and none of the
  twelve cells holds walk-forward; the month and the quarter give *can't say* or *too few*; no
  more answers in the whole table than the chance line plus 2.
- **If the outcome differs,** Results says so plainly and the page states what the code gives.

## The steps

| # | Step | Done when |
| --- | --- | --- |
| 1 | The table | Tests with made-up Monday readings and Brent closes: the key reading is the first dated after the reaction close's day, for a Wednesday, a Monday and a Sunday announcement; spans of 1, 4 and 13 readings; a move in percent; the gap 10 days and the placebo's shift 2; the base starting at the kind's first kept key reading; an announcement whose span starts inside a kept one's left out. `follows --event opec --pump` prints every kind, span and series with its counts, base, answer, chance line, placebo and walk-forward; `--each` a line per announcement with its reaction day, key reading and each span's end and move; `--pump` refused with another event, `--long` or `--after-the-day`. A recount, `pump_recount.py`, reads FRED replies saved the same day and the seed's days with its own code and prints the same lines; `diff` against `--each` prints nothing. Six announcements' key and week-end readings read by hand off FRED's tables on the day: 1990-12-13 (petrol's first), 1994-03-26 (diesel's first, a Saturday), 2008-09-10, 2016-11-30, 2020-04-12 (a Sunday) and 2025-12-01 (a Monday, the last stored). `follows --mortgage --each` unchanged, `diff` of its output before and after empty. Evidence in `docs/steps/pump-after-opec.txt`, the recount's script in it; Results, status, changelog and roadmap in the same change. |
| 2 | The page | The US part of the predictions page gains one section on pump prices after OPEC+, saying, from Results, what holds or that nothing does, with each kind's counts on the week. At 390 and 1280 px, light and dark, no overflow, shown under the United States and All only; a fresh no-finance reader, given the words, says whether OPEC+'s announcements told what pump prices did next as the words say; the owner approves the words, printed in full. |

## How you know it is right

- **The kind's own close counted.** A key reading on or before the reaction close's day would put
  the oil move that names the kind in the span; the tests of a Wednesday and a Monday
  announcement, the recount and the hand check catch it.
- **A base from the series' first reading.** The test of the base's start catches it; the cut and
  the rates would shift with no other sign.
- **A price read as a rate.** A move in cents or basis points would show in the recount, which
  prints the prices.
- **The mortgage changed.** The weekly code serving two series must leave the mortgage's output
  as it was.

## What this step does not do

- No call on pump prices, live or on the page: if a cell holds, a later step decides.
- No UK heating cap and no German pump price: step 86 and a later step.
- No store row, no `instruments.csv` row.

## Technical details

- `study.py`: step 84's weekly machinery serves both series; for OPEC+ the day a key reading
  follows is Brent's reaction close's day. `__main__.py`: `follows --pump`, with `--event opec`
  only. The glossary's *placebo* gains the weekly shift.
- `tests/test_pump_after_opec.py`.

## Results

Step 1 measured 2026-12-06 ([evidence](pump-after-opec.txt): the table and each line by
`follows --event opec --pump --each`, section 1; the recount by `pump_recount.py`, the weekdays,
the lines not measured and the gap, section 2; twelve readings by hand off FRED, section 3; the
mortgage unchanged, section 4; the first run, section 5; the tests, section 6). Step 2, the page,
done 2026-12-06: the US part's section *Pump prices after OPEC+*, a fixed text in `predicts.html`
shown under the United States and All; at 390 and 1280 px, light and dark, no overflow, hidden
under the other countries; a fresh no-finance reader answered rightly that the announcements did
not tell what pump prices did next, and named as unclear what traders expected, the size of
*barely moved*, which twelve cases, the 56 against 77 and why 1 in 100; the owner approved the
words. *Amended 2026-12-06,* the owner choosing to fix them: the words now say what traders
expected, name the twelve cases, give *changed very little* as the smallest third of weekly
changes, leave those out of the 56, and say that among twelve cases one passes 5 in 100 by luck
nearly 1 time in 2; two more fresh readers' gaps were fixed the same way, and the layout
re-checked at 390 and 1280 px, light and dark, with no overflow.

**In plain words:** after OPEC+ announcements the oil market read as less oil or as more, US
petrol and diesel prices went up, stayed about the same or went down over the next week, month
and three months in shares that differ from those of any span of that length by no more than
luck could give under the 0.01 bar. No cell answers: all twelve are *can't say*. The closest, diesel over the week after *oil up* (77
announcements: 34 up, 21 about the same, 22 down), leans *up*: 34 of the 56 that moved went up,
where about 0.49 of the moved base spans did; the chance of 34 or more is 0.052, short of the
0.01 an answer needs. Next, diesel over the month after *oil up* (chance 0.085) and petrol over
the week after *oil down* (27 of 43 that moved went down, chance 0.089).

Each cell: its answer, the announcements kept, and the chance of its likeliest answer (section 1).

| Kind | Fuel | Week | Month | Quarter |
| --- | --- | --- | --- | --- |
| Oil up | Petrol | can't say, 82, 0.43 | can't say, 77, 0.38 | can't say, 48, 0.43 |
| Oil down | Petrol | can't say, 64, 0.089 | can't say, 63, 0.18 | can't say, 40, 0.42 |
| Oil up | Diesel | can't say, 77, 0.052 | can't say, 72, 0.085 | can't say, 44, 0.17 |
| Oil down | Diesel | can't say, 57, 0.17 | can't say, 56, 0.29 | can't say, 36, 0.27 |

- **Arithmetic, as written first:** no year span, so no year cell. Holds.
- **The guesses:** that at least one week cell answers with the kind was **wrong**: none answers.
  That none holds walk-forward holds: one answer is graded in the whole table (diesel's month
  after *oil up*, wrong), against the 30 a cell needs. The month and the quarter *can't say*, as expected. Answers on all history: 0,
  against 0.4 by chance.
- **The first run** (section 5) read the reaction close from Brent's stored closes alone, from
  2007-07-30, so it measured 2007 to 2025 only; there, diesel answered *up* after *oil up* over
  the week (chance 0.0052) and the month (0.0043), graded 5 and 24 times, too few to hold. No
  verdict depends on the fix: nothing holds in either run. The full run is the spec's population,
  and the 2007-on answers are not a finding.
- **Left out:** announcements before each series' first reading (petrol 22, diesel 35); one hole,
  petrol's 1990-12-13 inside FRED's missing weeks of 1990-12-10 to 1991-01-14. The weekdays:
  44 Wednesday, 40 Thursday, 24 Tuesday, 18 Friday, 15 Monday, 15 Sunday, 13 Saturday.
- **The recount** equals the code's 338 lines (section 2); by hand, eleven rows of readings, ten
  equal to the code's and one the hole (section 3); `follows --mortgage --each` is unchanged (section 4).
- **Tests:** `tests/test_pump_after_opec.py`, 8, by name in section 6: the key reading after the
  reaction close for a Wednesday, a Monday and a Sunday announcement; the weekday rule before
  Brent's first close; spans of 1, 4 and 13 readings in percent with the gap and the shift; the
  base from the first kept key and an overlap left out; an announcement in a gap a hole; `--pump`
  refused off OPEC, with `--long` and with `--after-the-day`.
