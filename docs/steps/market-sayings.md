# Old market sayings, graded

> Step 83 of the [Roadmap](../roadmap.md), the first of six domains viewers feel, chosen
> 2026-12-04 by the owner ([why](../decisions.md#2026-12-04-six-domains-viewers-feel-after-open-prices-and-china-by-the-owner)).
> Terms are in the [Glossary](../glossary.md): *holds*, *saying*, *chance rate*.

## The goal

**In plain words:** five old sayings about the US stock market, each checked against what the
S&P 500 actually did in every year since 1970. Each is shown with how often it came true and how
often it would have come true by chance alone.

At the end: the five sayings' records, measured from the S&P 500's stored closes, shown in the US
part of the predictions page. A saying that *holds* is said to hold; one that does not is said
not to. Nothing is forecast by this step.

## The way to reach it

- **The source.** The S&P 500's daily closes already in the project's store, the database the
  evening's jobs fill (its row `SPY / ES` holds the index itself, Yahoo's `^GSPC`, not the fund),
  1970-01-02 to the latest evening. Only the Super Bowl's winners are new: 60 games, kept in code.
- **What makes it hard: a saying that says "up" is right most years for free.** The S&P 500 rose
  in most years since 1970, so a saying that calls a rise is often right without knowing
  anything. Each saying is therefore graded against its own *chance rate*, how often a claim of
  its shape comes true in the same years without the saying, not against 50%. Every move is a
  percent change, close to close:

| Saying | The claim, each year *Y* | Graded years | Chance rate |
| --- | --- | --- | --- |
| **Santa Claus rally** | The S&P 500 rises over the last 5 trading days of December *Y* and the first 2 of January *Y*+1, from the close before them to the close of the 7th | 1970 to 2025, 56 | the share that rose of every run of 7 trading days, each from a close to the 7th close after it, from the first window's start close (December 1970) to the last window's end close (January 2026); the windows themselves included |
| **January barometer** | February to December goes the way January went: last close of January *Y* to last close of December *Y*, against last close of December *Y*−1 to last close of January *Y* | 1971 to 2025, 55 | *p·q + (1−p)(1−q)*, *p* the share of the graded years' Januaries that rose and *q* of their Februaries-to-Decembers |
| **Sell in May** | May to October gains less than the November to April after it: last close of April *Y* to last close of October *Y*, against last close of October *Y* to last close of April *Y*+1 | 1970 to 2025, 56 | 50%: both halves are six months, so a market's rise favours neither |
| **Super Bowl indicator** | The year's close is above the last year's if the Super Bowl played in *Y* was won by an NFC team or by the Pittsburgh Steelers, the Indianapolis (formerly Baltimore) Colts or the Cleveland Browns, the old NFL's teams now in the AFC; below it otherwise | 1971 to 2025, 55 | *p·q + (1−p)(1−q)*, *p* the share of the graded years that rose and *q* of their games won by such a team |
| **Presidential cycle** | The year before a presidential election (1971, 1975 … 2023) closes above the year before it | 14 | the share of all years from 1971 to 2025 that closed up |

  A window whose percent move is exactly 0 (or, for the two comparisons, whose two moves are
  exactly equal) is *unchanged* and left out of every count, the chance rates' too. The graded
  years end at 2025 for every saying; 2026's windows end after the latest close, and a later year
  is added only by a dated amendment.
- **Seen before this rule was written,** stated so nothing is hidden: only the store's first and
  last S&P 500 dates and its count of closes were looked up (1970-01-02 to 2026-12-02, 14,352). No
  saying was counted. The sayings' records are widely published, and the expected outcome below
  draws on that general knowledge, not on any count of these closes.

## The rule, fixed before anything is measured

Written 2026-12-05.

- **Holds:** at least 30 graded years, right in at least 60% of them, and a one-sided binomial
  test of the right count against the saying's chance rate giving p < 0.01. Under 30 graded years
  is *too few*. This is the glossary's *holds* with the chance rate in place of 50%
  ([why](../decisions.md#2026-12-05-sayings-graded-against-their-chance-rate)).
- **Chance across five:** four sayings can be tested (the presidential cycle has 14 years); at
  p < 0.01, at most about 0.04 would pass by chance alone (a binomial test of whole counts passes
  a little less often than its p).
- **Expected outcome:** the Santa Claus rally holds; the January barometer, Sell in May and the
  Super Bowl indicator do not; the presidential cycle is too few. The Santa Claus rally's
  published record is well above the S&P 500's ordinary week; the barometer's published record
  counts January in the year it predicts, which this rule does not; Sell in May's lead is
  published as about two years in three, at the edge of the bar: over 56 years at 50%, 38 right
  gives p = 0.005 and holds, 37 gives p = 0.011 and does not, so this guess is the least sure;
  the Super Bowl indicator's record is known to have broken down after the 1990s, though a
  strong start could still carry it, so this guess is the next least sure.
- **If a verdict differs from this,** Results says so plainly and the page shows what the code
  gives.

## The steps

| # | Step | Done when |
| --- | --- | --- |
| 1 | The code | Tests with made-up closes, each with its expected start and end close written in the test: the Santa window when 25 December falls on a weekday and when Christmas week holds a weekend, and a January whose first trading day is the 3rd; Sell in May where May to October falls and November to April rises, counted right, and where May to October rises 10% (100 to 110) and November to April 9.1% (110 to 120), counted wrong, though in points both rise 10; an unchanged window left out of the record and the chance rate; a chance rate of *p·q + (1−p)(1−q)* worked out on 4 made-up years; a saying right in 45 of 56 against a chance rate of 0.6 holding, and in 40 of 56 not. |
| 2 | The records | The five records from the store printed by `fortuneteller sayings`: for each year, the window's start and end dates and closes and whether it was right; and for each saying its graded years, right count, chance rate, p and verdict. A recount, `sayings_recount.py`, reads the same closes with its own code, written from this spec's table without the code's, and prints the same per year; the two equal in every year. All 60 Super Bowl winners read by hand off Pro-Football-Reference's Super Bowl page, each counted or not as the code counts it. Everything in the evidence, `docs/steps/market-sayings.txt`. |
| 3 | The page | The US part of the predictions page (its region *US*, step 80) shows each saying in one line: what it says in plain words, right in *n* of *m* years, right by chance in about *c* of *m*, and whether it holds, does not hold, or is too few, *c* rounded to a whole year. At 390 and 1280 px, light and dark, no overflow in that part; a fresh no-finance reader, given the lines, names the sayings that hold as the lines say, and says that a saying right in most years can still not hold because it would come true about as often by chance; the owner approves the words, printed in full. |

## How you know it is right

- **A window a day off.** The recount finds each window by its own code; the two must agree on
  every year's start and end close, not only the totals.
- **A drift taken for skill.** The chance rate of an "up" saying is near the share of up spans;
  a saying right in 70% of years when the chance rate is 68% must not hold, and the test for a
  saying right in 40 of 56 against 0.6 is in step 1.
- **A winner miscounted.** The Steelers and Colts play in the AFC; counting them as AFC would
  flip their years (the Steelers' six wins, the Colts' two). All 60 winners are checked by hand,
  each against the rule, the Chiefs' of 1970 (AFL: not counted) and the Colts' of 1971 (counted)
  among them.
- **Points taken for percent.** Sell in May compared in index points would let recent years
  outweigh early ones; the made-up test where May to October rises 10% and November to April 9.1% has
  both halves rising 10 points, so only the percent reading counts it wrong.
- **A comparison read backwards.** Sell in May is right when May to October gains *less*; a
  test with made-up closes where May to October falls and November to April rises must count
  it right.

## What this step does not do

- No call is made from a saying, live or on the page, and no saying is weighed into a guess; a
  saying that holds is shown with its record only. Calling one ahead of its window is a later
  question under the rule that a call is made from the actual once it lands.
- No S&P 500 closes before 1970 are fetched, so the presidential cycle stays too few.
- No other market and no other saying.

## Technical details

- `study.py`: the windows, the five records and the binomial test against a chance rate
  (`stats.binomial_tail`, the one-sided binomial against a rate; *named 2026-12-05, at the build: the spec first named `stats.binomial_p`, which tests against 50% only*); `SUPER_BOWLS`, a tuple of (year played, winner, counted), from
  Pro-Football-Reference's list of Super Bowls, 1967 to 2026.
- `__main__.py`: `fortuneteller sayings` prints each saying's graded years, right count, chance
  rate, p and verdict; the evening's page gets the same lines.
- Tests in `tests/test_sayings.py`; the recount and its output in `docs/steps/market-sayings.txt`.

## Results

Steps 1 and 2 measured 2026-12-05 ([evidence](market-sayings.txt): the code's years and records
by `fortuneteller sayings`, section 1; the recount by `sayings_recount.py`, section 2; the
percentages, chance counts, unchanged years, fewest right that would hold and the closes by
`sayings_derived.py`, section 3; the Super Bowl winners by hand, section 4; the tests, section 5). Step 3, the page, done the same day: section 6.

**In plain words:** none of the five sayings holds. Four were tested; each came true in 64% to
73% of years, and each more often than chance would give, by 4 to 9 years in 55 or 56, but not by
enough to rule chance out. Chance is above a half for three of them (0.55 to 0.58) because the
S&P 500 rose in most years and over most runs of 7 trading days; for Sell in May, which compares
two halves of the year, chance is a half by the rule, not measured. The Santa Claus rally comes closest: right in
41 of 56 years where chance gives about 32, one short of the 42 that would hold. The expected
outcome was wrong for it. The presidential cycle, right in 12 of 14, has too few years to test.

| Saying | Graded years | Right | Right by chance (rate) | p | Verdict |
| --- | --- | --- | --- | --- | --- |
| Santa Claus rally | 56 | 41 (73%) | 32.2 (0.5759) | 0.0115 | does not hold |
| January barometer | 55 | 36 (65%) | 30.4 (0.5527) | 0.082 | does not hold |
| Sell in May | 56 | 36 (64%) | 28.0 (0.5) | 0.022 | does not hold |
| Super Bowl indicator | 55 | 36 (65%) | 31.7 (0.5759) | 0.148 | does not hold |
| Presidential cycle | 14 | 12 (86%) | 10.4 (0.7455) | 0.268 | too few |

- **Verdicts against the rule:** each saying with 30 graded years or more is right in at least
  60%, but none has p < 0.01 against its chance rate, so none holds; the presidential cycle has
  14 graded years, under 30: too few. No window was unchanged (section 3).
- **Expected outcome:** met for four of five, not for the Santa Claus rally, expected to hold and
  missing p < 0.01 at p = 0.0115 (42 right of 56 would have held, section 3). Sell in May, called the least
  sure guess, was rightly expected not to hold, and fell further from the bar than the rule's
  edge suggested: 36 right, where 38 holds.
- **Chance across five:** four tested, at most 0.04 expected to pass by chance; none passed.
- **The recount** equals the code in every year of every saying: the same closes, moves and
  right or wrong (section 2). The Santa Claus rally's and the Super Bowl's chance rates agree to
  four places by coincidence: 0.57586 and 0.57587, from different counts.
- **The closes:** every year but 2001 has 250 to 254; the three gaps over four days are market
  closures (section 3), so no window is a day off for a missing close.
- **The Super Bowl winners:** all 60 equal Pro-Football-Reference's (section 4).
- **Tests:** `tests/test_sayings.py`, 10 tests, each by name in section 5: the Santa window
  with Christmas on a weekday and on a weekend with January starting on the 3rd, each with its
  start and end close days written in the test; Sell in May's falling half and its
  points-against-percent case; an unchanged window left out of the record and of the Santa and
  barometer chance rates; the barometer's chance rate on 4 years; 45 and 40 of 56 against 0.6;
  under 30 too few; the old NFL's teams now in the AFC counting; and two of the page's lines
  (step 3). Step 1's tests give the window's close days, not the close values: the made-up closes
  are 100 but on the days named, so the days carry the check.
- **The page (step 3):** the five lines, as printed in the evidence (section 6), under "This
  year" in the US and All regions; hidden under Japan, the one other region measured, and under
  every region but US and All by the code (`drawSayings`). At 390 and 1280 px, light and dark, the page's `scrollWidth` equals its
  `clientWidth` and nothing in `#sayings` overflows (section 6). A fresh no-finance reader said
  none holds, and that the Santa Claus rally, right in 41 of 56, meets 30 years and 60% but fails
  because 41 is not far enough above the 32 chance gives, the point that a saying right in most
  years can still not hold; that the presidential cycle
  has too few years, and that the page says nothing of this December; it asked how chance is
  worked out and what "far more often" means, so the intro now says both; a second reader read
  the new intro rightly and found "trading days" unclear, reworded (section 6). The owner approved
  the words on 2026-12-05, printed in full in the console.
