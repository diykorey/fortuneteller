# Cocoa, sugar and orange juice futures: their seasons

> Step 89 of the [Roadmap](../roadmap.md), the second of three ways into chocolate, sugar and
> orange juice, chosen 2026-12-07 by the owner
> ([why](../decisions.md#2026-12-07-chocolate-sugar-and-orange-juice-three-ways-by-the-owner)).
> Terms are in the [Glossary](../glossary.md): *front month*, *roll*, *holds*, *chance rate*.

## The goal

**In plain words:** do the futures for cocoa, sugar and orange juice have seasons, months of the
year in which they usually rise or fall? Each would be graded as the
[old market sayings](market-sayings.md) were: its record over at least 30 years, against how
often a claim of its shape comes true by chance.

That grading needs each contract's own daily prices, so the step opens with a probe for them,
free. **If none is found, the step stops there** as *not buildable from free data*, and nothing
else in this spec is built.

## The way to reach it

- **The three futures,** all traded on ICE Futures US (formerly the New York Board of Trade):
  cocoa (`CC`), world raw sugar No. 11 (`SB`) and frozen concentrated orange juice (`OJ`). Sugar
  is No. 11, the contract the world trades on. Step 88 used No. 16, the US-only contract, because
  it set US shop prices, and the IMF publishes a monthly price for it. Neither reason applies to a
  season of the futures themselves. Each future has several contracts trading at once, one for
  each *delivery month*, the month its goods are due; cocoa for March 1996 is the contract
  delivered in March 1996, last traded shortly before it. A contract's code is the future's code,
  a letter for the month and the year, such as `CCH96`.
- **Why the front month will not do.** Yahoo's `CC=F`, `SB=F` and `OJ=F` stay on a contract until
  it expires, then jump to the next one. Each future's contracts expire in the same months every
  year, so the jumps fall in the same calendar months every year. A month's move would then be
  partly the gap between two contracts, landing in exactly the months graded. Coffee's way, the
  front month with its rolls measured and recorded ([coffee](coffee.md), *Its roll*), answers a
  day after an event, which a roll rarely touches. It cannot answer a month, which a roll touches
  every year it falls in. A season is therefore read from each contract's own prices: each day's
  move is taken within one contract, never across two. A month's move is the chain of its days'
  moves, each from the nearest contract not yet in its delivery month, the day before and the day
  itself read on that same contract.
- **The pass rule for a source,** fixed before any is probed. A source passes when it gives all
  four:
  1. daily settlement (or closing) prices for **each contract** of all three futures, expired
     contracts included;
  2. for every month of every year from 1996 to 2025, the contract that chain needs with a
     price on each of the month's trading days, so that every calendar month can be graded in 30
     years, the sayings' least. 1996 to 2025 are the 30 latest whole years; a source reaching
     further back is welcome, but not required;
  3. free: no payment of any kind;
  4. terms that allow this use: reading the prices and publishing records worked out from them,
     never the prices themselves.

  A source that asks for an account, even a free one, is listed with what it would give, and the
  account is for the owner to decide. No account is opened by this step.
- **The sources probed,** each named with what it gives, from its own page or reply:
  - **Yahoo:** recorded in [coffee](coffee.md) as serving no expired contracts. That record is
    cited, not re-checked.
  - **ICE's own data:** its Report Center's end-of-day settlements, and its terms for them.
  - **Stooq, Barchart, Investing.com and MarketWatch:** each one's per-contract pages and
    downloads.
  - **Nasdaq Data Link:** its listed ICE futures datasets, and whether each is free.
  - **CFTC:** listed for completeness. It publishes positions, not prices, so it is expected to
    fail rule 1.
  - **Any other source** found by three web searches, their words recorded: "cocoa futures
    historical data by contract", "sugar 11 expired contracts settlement history", and "orange
    juice futures contract history download". A free source each search's first page names is
    probed; the list ends there.
- **Each contract's delivery months** are taken from ICE's contract page for each future and
  quoted in the evidence. A roll month named from memory could miss.

## The rule, fixed before anything is measured

Written 2026-12-07.

- **The probe passes for a future** when at least one source passes all four rules for it. The
  step goes on for each future it passes for, and stops for the others; Results names both. It
  stops altogether when it passes for none.
- **Expected outcome:** the probe fails. Free per-contract history this deep is rare. Yahoo has
  none, and the exchanges sell theirs.
- **If the probe passes,** the claims come next, before any price is read: which months, and
  whether a year-long claim is graded too. They are written in a dated amendment to this spec,
  with each claim's chance rate. The tests across all three futures are counted there, with how
  many would pass at p < 0.01 by chance alone, and the expected outcome. The owner's option asked
  for the futures' "usual month-by-month and year-by-year moves"; which claims those become is
  the owner's choice, asked then. The bar is the sayings': at least 30 graded years, right in at
  least 60%, and p < 0.01 against the claim's chance rate.
- **If the probe fails,** Results says *not buildable from free data*, with each source's record.
  Status, roadmap and changelog close the step in the same change.

## The steps

| # | Step | Done when |
| --- | --- | --- |
| 1 | The probe | Each source above in the evidence, `docs/steps/soft-seasons.txt`, with the page or reply it was read from (no prices, no account details) and each of the four rules marked pass, fail or *needs an account*; ICE's delivery months for the three futures quoted; the probe's verdict. |
| 2 | The claims (only if step 1 passes) | A dated amendment fixing the claims, their chance rates, the number of tests and the expected outcome, chosen with the owner. |
| 3 | The code and the records (only if step 2 is done) | Code, tests with made-up contracts (a day's move never taken across two contracts), the records printed by one command, and a recount by separate code agreeing on every month of every year. |
| 4 | The page (only if step 3 is done) | A section on the Studies tab, its words read by a fresh no-finance reader and approved by the owner. |

## How you know it is right

- **A continuous series passed off as per-contract.** A source passes rule 1 only if it names the
  contract, by its code and delivery month, on each price. A series called *continuous*,
  *nearest* or *front* fails.
- **An expired contract missing.** For each future, the probe looks up one contract from 1996
  (for cocoa, March 1996). A source without it fails rule 2, however long its list of current
  contracts.
- **A source with gaps.** One old contract is not enough for rule 2. A source passing the 1996
  look-up is checked further: for each future, every contract the chain needs in three years
  (1996, 2008 and 2020) is looked up, and every month of those years must have its prices. Rule
  2 is marked pass only then, and the full check of all 30 years is step 3's first test.
- **Terms read too kindly.** The rule-4 verdict quotes the clause it rests on. If no clause can
  be found, the source fails rule 4, not passes.

## What this step does not do

- No switch to the IMF's monthly prices if the probe fails. They are world prices, not futures,
  and go back to 1992 with no rolls. That would be a different step, offered to the owner as an
  option, not taken.
- No verdict on [step 90](../roadmap.md), the futures after events. Its reactions span days, so
  its own probe can reuse this one's evidence, but it reaches its own verdict.
- No paid source and no account opened.

## Technical details

- Step 1 is a read-only probe of web pages. If it ends the step, no code is written.
- If the step goes on, the code follows step 88's: functions in `study.py` and `sources.py`, a
  subcommand in `__main__.py`, tests in `tests/test_soft_seasons.py`.

## Results

Step 1 probed 2026-12-07 ([evidence](soft-seasons.txt): each source with the pages read and its
four rules marked; the three searches; ICE's delivery months). The probe is pages read by hand,
so no command prints its figures; each comes from the page the evidence names. In the evidence,
a mark of *unknown*, *not examined* or *n/a* counts as not passing.

**In plain words:** no source we could read passes all four rules for cocoa, sugar or orange
juice: free, each contract's own prices, back to 1996, under terms that allow this use. Four
sources could not be read by an automated reader. The step is **not buildable from free data** for all three futures and stops
here, as expected.

- **Each source:** Yahoo has no expired contracts. ICE sells its history, and its terms bar
  derived works without written permission. Investing.com gives only a rolling series, and its
  terms bar using its data. CFTC publishes positions, not prices. Stooq, Barchart, MarketWatch and
  Nasdaq Data Link could not be read by an automated reader, and none had a terms clause that
  could be read, so each fails rule 4 by the spec's rule, not on what its terms were shown to
  say. Barchart is the nearest: search results show it has per-contract pages (one for July 1994
  cocoa) and downloads by contract, behind a membership, one download a day on its free tier.
  Whether it has March 1996 cocoa could not be confirmed. The three searches also named
  tradingcharts (charts, with no 1996 cocoa contract), TradingView (current contracts only), CME
  (dates, not prices), Portara/CQG (paid), and MRCI and RJO (no per-contract price history found);
  each fails.
- **Rule 2's look-up:** only cocoa's March 1996 contract was looked up by name; it was not
  found on any page that could be read. Sugar's and orange juice's 1996 contracts were not looked
  up by name, since no readable source had per-contract history at all. The further check was not
  run.
- **Delivery months,** from ICE's contract pages: cocoa March, May, July, September and December;
  sugar No. 11 March, May, July and October; orange juice January, March, May, July, September
  and November.
- **Expected outcome:** met; the probe fails for all three.
- **Not done, as the spec says:** no switch to the IMF's monthly prices. Step 90, the futures after
  events, reaches its own verdict; this evidence is its starting point.
