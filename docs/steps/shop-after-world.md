# Chocolate, sugar and orange juice: shop prices after world prices

> Step 88 of the [Roadmap](../roadmap.md), the fourth of six domains viewers feel, chosen
> 2026-12-04 by the owner ([why](../decisions.md#2026-12-04-six-domains-viewers-feel-after-open-prices-and-china-by-the-owner));
> the first of its three ways, chosen 2026-12-07 by the owner
> ([why](../decisions.md#2026-12-07-chocolate-sugar-and-orange-juice-three-ways-by-the-owner)).
> Terms are in the [Glossary](../glossary.md): *IMF commodity price*, *Sugar No. 16*, *BLS
> average price*, *holds*, *always up*.

## The goal

**In plain words:** when cocoa, sugar or oranges cost more on the world market over a year, did
chocolate and sweets, sugar, or orange juice cost more in US shops over the year after? If one
pair's past says so more often than chance and more often than "prices always go up", the page
says which way its shop price goes by next year; otherwise it says that the world price did not
tell.

At the end: `fortuneteller shop-after-world` prints, for each of three pairs, every year's world
change, the guess, the shop change and whether the guess was right, then the counts, the chance
and *always up*'s count, and the guess for the year ahead; the page's Studies tab, under the
United States and All, has one section with the three pairs.

## The way to reach it

- **The sources, all from FRED** with the project's free key, fetched each run and not kept in
  the database, as [step 84](mortgage-after-fed.md)'s rate is. Each world price is the IMF's
  monthly average in US dollars; each shop price is the US Bureau of Labor Statistics' (BLS),
  not seasonally adjusted.

  | Pair | World price (IMF) | Shop price (BLS) |
  | --- | --- | --- |
  | Chocolate | cocoa, `PCOCOUSDM` | candy and chewing gum index, `CUUR0000SEFR02` |
  | Sugar | US raw sugar, No. 16, `PSUGAUSAUSDM` | sugar and sweets index, `CUUR0000SEFR` |
  | Orange juice | oranges, `PORANGUSDM` | frozen orange juice concentrate, average price of a 12 oz can, `APU0000713111` |

  - **Why US sugar, not world sugar:** US sugar is shielded by import quotas, so US refiners pay
    the US price (No. 16), not the world one (No. 11). One world price per pair, chosen now.
  - *Amended 2026-12-07, after step 1:* the juice series is the average price of frozen orange
    juice concentrate sold in 12 oz cans, quoted per 16 ounces (FRED's title), not the price of a
    can; the series is the same.
  - **Why oranges for juice:** the IMF has no juice price. Its orange price is a price of fresh
    oranges, the fruit concentrate is made from, a weaker link than the other two; Results says
    so beside its counts.
- **What makes it hard: a drift.** Shop prices rise in most years whatever happens to their
  ingredients, so a guess of *up* is right most of the time without knowing anything. *Always
  up*, guessing that the shop price rises every year, is the comparison, as for
  [Ofgem's cap](ofgem-cap.md), and a pair holds only if its rule beats it.
- **The years.** For each pair, its *anchor* is its shop series' latest month (October 2026 for
  both indexes, July 2026 for juice). The years are the 12-month spans counted back from the
  anchor, so none overlap: for a month *M* 12, 24, 36 … months before the anchor, the world
  change is from *M* − 12 to *M* and the shop change from *M* to *M* + 12. The count goes back to
  the earliest *M* whose four months (world at *M* − 12 and *M*, shop at *M* and *M* + 12) fall
  within both series. A year one of whose four months has no value is left out and counted: BLS
  published nothing for October 2025, in the government's shutdown.
- **The rule.** The guess is *up* when the world price at *M* is above its value at *M* − 12,
  otherwise *down*, an equal price too. It is right when the shop price at *M* + 12 has moved
  that way from *M*; an unchanged shop price counts as wrong for either. *Always up* is right
  when the shop price rose.
- **The guess for the year ahead:** the rule at *M* = the anchor, for the shop price 12 months
  later (October 2027, or July 2027 for juice), printed for every pair and shown only where the
  pair holds.
- **Seen before this rule was written:** each series' first and last month and its missing
  months (the four IMF series seen, cocoa, US and world sugar and oranges, 1992-01 to 2026-10,
  none missing; candy from 1997-12, sugar and
  sweets from 1935-01, juice from 1980-01, each missing only 2025-10 since 1992; candy and sugar
  to 2026-10, juice to 2026-07). No change was computed. Generally known, and stated so: cocoa's
  price roughly tripled in 2024 and chocolate cost more after; orange juice was dear in 2023 and
  2024 after Florida's hurricanes and citrus disease.

## The rule, fixed before anything is measured

Written 2026-12-07.

- **The bars, each pair apart:** a pair *holds* when at least 30 years are graded, the rule is
  right more often than a coin would be (one-sided binomial with a chance of 0.5 a year, as
  `ofgem` computes it: the chance of that many right or more below 0.01), and the rule is right
  at least 3 more times than *always up*. Under 30 graded, the verdict is *too few*. This is the
  glossary's *holds* with *always up* added for the drift; its 60% is left out because at 30
  years a chance below 0.01 already needs 22 right, 73%. The right counts this needs: 23 of 31,
  24 of 33. Three pairs are tested, each held to 0.01 alone, with no further cut: the chance that
  one of three passes by luck is under 0.03.
- **Expected outcome.** Arithmetic first: chocolate has 28 years (October 1998 to October 2025
  as *M*), less the 2 touching October 2025, so 26, under 30: *too few*, whatever its counts.
  Sugar has 33 years less 2, so 31; juice 33, none touching October 2025. The guesses, not
  arithmetic: *always up* is right on at least 26 of sugar's 31, since the sugar and sweets index
  rose in most years; the rule would need 29 or more to beat it by 3, and gets fewer: sugar does
  not hold. Juice: the rule right on 18 to 23 of 33, short of 24: it does not hold. No pair
  holds.
- **The series are the ones named:** the command prints each series' FRED title, units and
  seasonal adjustment before its years; each must match the table above (not seasonally
  adjusted, the product named), or the run stops.
- **If the outcome differs,** Results says so plainly and the page states what the code gives.

## The steps

| # | Step | Done when |
| --- | --- | --- |
| 1 | The table | Tests with made-up monthly series: the years counted back from the anchor, a year touching a missing month left out and counted, an equal world price guessed *down*, an unchanged shop price wrong, the counts, the chance and *always up*. `fortuneteller shop-after-world` prints each series' title, units and adjustment, then for each pair one line a year, `{pair}  M {M}  world {a} to {b}  guess {up/down}  shop {c} to {d}  {right/wrong/left out}`, then `right {n} of {m} graded; always up right {k}; chance {p}; {holds/does not hold/too few}` and the guess for the year ahead. A recount, `shop_recount.py`, reads the same FRED replies with its own code and prints the same lines; `diff` of the two prints nothing; both in the evidence, `docs/steps/shop-after-world.txt`. Three years read by hand off FRED's pages, their four values equal to the line's and its verdict following from them: chocolate *M* 2023-10, sugar 2008-10, juice 2024-07. Results gives each pair's line of counts against the expected outcome. Results, status, changelog and roadmap in the same change. |
| 2 | The page | The Studies tab, under the United States and All (the region chip that shows every region), gains a section with the three pairs, each with its record (right *n* of *m*, *always up* *k*) and its verdict, and the guess for the year ahead only where a pair holds. At 390, 720 and 1280 px, light and dark, `scrollWidth` equals `clientWidth`, measured as step 87 measured it; a fresh no-finance reader, given the section, says for each pair whether the world price told what the shop price did and why, an answer right when it matches the pair's verdict in Results; the owner approves the words, printed in full. |

## How you know it is right

- **Overlapping years.** Years counted forward from 1992 and cut each month would overlap and
  inflate the count; the recount counts back from the anchor in steps of 12, and the test checks
  the years' months.
- **A missing month read as zero.** FRED marks a missing month with "."; read as 0, October
  2025 would make a huge fall and a huge rise. The test feeds a "." and checks the year is left
  out.
- **The drift taken for a link.** A rule right 28 of 31 times looks strong; *always up* beside it
  shows whether it is the drift. The bar needs both.
- **A wrong series.** A seasonally adjusted index or another product under a similar id would
  pass the recount, which reads the same replies; the titles and adjustments printed and checked
  against the table catch it.
- **Shop and world swapped.** Guessing from the shop change and grading on the world one would
  still print a table; the hand check reads one year's four values per pair off FRED.

## What this step does not do

- No futures, no contract rolls: [steps 89 and 90](../roadmap.md).
- No other country, food or world price; no world sugar (No. 11) beside US sugar.
- No store row, no `instruments.csv` row, no live call or ledger guess.

## Technical details

- `study.py`: the three pairs as a tuple of a small NamedTuple (name, world id, shop id), the
  years from two monthly series and an anchor, the guess and the counts; the binomial chance is
  the one `ofgem` uses. `__main__.py`: `shop-after-world`, fetching each series as `follows
  --mortgage` fetches FRED's.
- Tests in `tests/test_shop_after_world.py`. The glossary gains *IMF commodity price*, *Sugar
  No. 16* and *BLS average price*.

## Results

Step 2, the page, done 2026-12-07: the Studies tab's section *Chocolate, sugar and orange
juice*, a fixed text in `predicts.html` shown under the United States and All, beside the
mortgage rate and pump prices. On the live data at 390, 720 and 1280 px, light and dark,
`scrollWidth` equals `clientWidth` on Studies (`measure_today.py`, evidence section 5). Two fresh
no-finance readers each answered for every pair as Results says: sugar and juice no link, chocolate
too few years, and why; *always up* as the guess that prices rise every year. The first's gaps
(US raw sugar beside world prices, "no" read as prices not rising, which year follows which, why
30) and the second's (sugar's count beside *always up*'s, "rarer by luck", 30 of what) were fixed
in the words; each reader's text is in section 5. The owner approved the words on 2026-12-07,
printed in full in the console.

Step 1 measured 2026-12-07 ([evidence](shop-after-world.txt): the table by `fortuneteller
shop-after-world --replies` on FRED's replies saved that day, section 1; the recount by
`shop_recount.py` and its empty diff, section 2; three years by hand off FRED's CSV download,
section 3; the tests, section 4).

**In plain words:** in none of the three pairs did a year's rise or fall in the world price tell
which way the US shop price went over the next year better than chance and better than guessing
that it rises. Sugar and sweets rose in 27 of 31 years whatever US sugar did; the rule, right 17
times, did worse than that. Juice came closest: right 21 of 33 years, one more than *always up*,
with a chance of 0.081, far from the 0.01 needed. Chocolate has too few years to judge (26), and
its rule was right 16 times against *always up*'s 22.

| Pair | Graded (left out) | Right | *Always up* right | Chance | Verdict | Expected |
| --- | --- | --- | --- | --- | --- | --- |
| Chocolate: cocoa → candy and gum | 26 (2) | 16 | 22 | 0.16 | too few | too few, 26: **as expected** |
| Sugar: US sugar → sugar and sweets | 31 (2) | 17 | 27 | 0.36 | does not hold | *always up* at least 26, the rule short of 29: **as expected** |
| Juice: oranges → frozen orange juice | 33 (0) | 21 | 20 | 0.081 | does not hold | right 18 to 23, short of 24: **as expected** |

- **No pair holds,** as expected. Each count above is printed by `fortuneteller
  shop-after-world` (section 1) and equal in the recount (section 2).
- **Juice's world price is fresh oranges,** not juice, the weakest link of the three, as the way
  above says; its record is the closest to an answer, and still not one.
- **The guesses for the year ahead,** printed by the same command (section 1) but not shown, as no pair holds: chocolate *down*
  by October 2027 (cocoa 5,954 to 5,742 dollars a tonne over the year to October 2026), sugar
  *up* (34.75 to 41.56 cents a pound), juice *down* by July 2027 (2.85 to 1.50 dollars a pound).
- **The series are the ones named:** each title, unit and adjustment printed matches the table
  as amended above, all not seasonally adjusted (section 1).
- **Seen before, checked:** FRED's replies list the IMF series' months from 1980-01, those up to
  1991-12 as "." with no value; their first value is 1992-01, as written. The code starts at the
  first value; the recount at first took the first listed month and went back to 1981, and was
  fixed to start where the series does (section 2).
- **By hand,** *amended 2026-12-07*: read off FRED's CSV download (`fredgraph.csv`, the file
  its series page offers), fetched with `curl` one month at a time, not its API: chocolate *M* 2023-10 (cocoa 2,243.63 to 3,691.61, candy 192.176 to 197.214),
  sugar 2008-10 (20.2791 to 21.6157; 190.515 to 196.747) and juice 2024-07 (2.929 to 4.4068;
  4.248 to 4.641), each equal to FRED's download and right (section 3).
- **Tests:** `uv run pytest -v tests/test_shop_after_world.py`, 9 passed (section 4): the years counted back
  without overlap, a missing month's two years left out, an equal world price *down* and an
  unchanged shop price wrong, the three bars at their edges, the guess ahead, and a wrong series
  stopping the run.
