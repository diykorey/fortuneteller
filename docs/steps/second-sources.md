# Second price sources

> Step 77 of the [Roadmap](../roadmap.md). The owner's choice of 2026-12-03 and 2026-12-04: a
> second free source for the markets where one exists, so that a day Yahoo fails does not cost a
> release's call or a guess's grade
> ([why](../decisions.md#2026-12-04-second-price-sources-before-dbnomics-and-gdelt-by-the-owner)).
> Terms are in the [Glossary](../glossary.md): *daily bar*, *close-to-close return*, *flow*,
> *second source*, *way flip*. A *market* here is one row of `study.MVP_PRICE_SERIES`, the list
> of the 38 markets we store, each with its Yahoo ticker (or FRED series) and the time and zone
> of its close; `COMP` is the Nasdaq Composite index.

## The goal

**In plain words:** every price we store comes from Yahoo. When Yahoo fails in the evening load,
nothing is refreshed, so that release day's call and every guess ending that day wait or are lost
([the loop's safety nets](loop-nets.md) retry only for five minutes). This step finds a second
free source for each market that has one, checks that it gives the same closes, and lets the load
use it for the days Yahoo did not send.

At the end: when Yahoo fails for a market with a second source, `load-prices` keeps that market's
stored closes and adds the second source's closes for the days after them, each row's `source`
naming where it came from; the next load in which Yahoo answers replaces them, as every load does.

## The way to reach it

- **The sources,** each free, without an account (FRED's key is the one we have), checked from the
  laptop on 2026-12-04:
  - *FRED* for three US indices: `SP500` for `SPY / ES`, `NASDAQCOM` for `COMP`, `VIXCLS` for
    `VIX`. Each answered through 2026-12-02.
  - *Nasdaq's price history* (`api.nasdaq.com/api/quote/<symbol>/historical`, the site we read
    the calendar from) for the nine US funds (`ITA`, `XLE`, `CORN`, `WEAT`, `SOYB`, `UGA`, `UNG`,
    `XLU`, `ITB`) and the two companies (`COIN`, `ALL`). `XLE` answered through 2026-12-02.
  - *Kraken's* public daily candles (`api.kraken.com/0/public/OHLC`, interval 1440) for `BTC`
    (`XBTUSD`) and `ETH` (`ETHUSD`): 721 days, from 2024-12-13. Binance is not used: it refuses
    US addresses, where the runner works (decision of 2026-11-24).
  - *Frankfurter* (`api.frankfurter.dev`, the European Central Bank's reference rates) for
    `EURUSD`, `GBPUSD`, `USDJPY`, `USDCAD` and `USDCHF`.
  - *Stooq,* the owner's first choice, is not used: it answers with a script that checks for a
    browser, and we do not get past such checks. The other 17 of the 38 markets keep their one
    source: the eight other indices, gold, Brent, coffee, the 5- and 10-year yields and the
    dollar index from Yahoo, and the yuan, the 2-year yield and the breakeven from FRED.
- **The same moment:** a second source can stand in for Yahoo only if its close is taken at the
  same time as the market's in `study.MVP_PRICE_SERIES`: the index's or fund's close at 16:00 New
  York (the VIX's at 16:15, when its options stop trading), the UTC day's last price for crypto,
  and for a currency 00:00 London, the moment Yahoo stamps a pair's daily bar with. Each source's
  moment is read from its own documentation and quoted in Results. The ECB's rates are fixed at
  about 14:10 Frankfurt, so Frankfurter fails this before anything is measured; its closes are
  still compared, to show by how much the moment matters.
- **The check,** where the two meet: a release's move is its close-to-close return, from the
  last close before the release to the first close after it (the *reaction close*). With the
  fallback, the close before is Yahoo's (stored) and the reaction close the second source's. So
  for each market and each release in the window, the move is worked out again with the second
  source's reaction close in Yahoo's place, and counted as a *way flip* when its sign differs
  from Yahoo's own move's: up against down, or zero against either; both zero is not a flip.
  *Amended 2026-12-04, at step 1:* each move is rounded to six decimals before its way is read,
  as `release_move` rounds basis points (step 57, R9): Yahoo stores 63.64 as 63.6399993, so
  unrounded, a flat day on Yahoo read as a rise on Nasdaq, and `XLE`, equal on all 479 days,
  counted 18 flips. Found on the first run (its output in the evidence, 1a): no verdict of
  FRED's, Kraken's or Frankfurter's changed with it, and five of Nasdaq's eleven, over the 50
  flips allowed unrounded (`CORN` 130, `SOYB` 199, `UNG` 103, `XLU` 94, `WEAT` 65), pass.
- **The window:** the releases of every flow stored (CPI, jobs, Fed decisions and the rest) from
  2025-01-01 to 2026-11-30, the same for every source. Kraken's candles start 2024-12-13, so the
  window starts at the first whole year it covers. The command prints each market's number of
  moves.
- **The fallback** (this spec's step 2): `PriceSeries` gains the second source's name
  (*amended 2026-12-04, at step 2:* the names are kept in one table instead,
  `study.FALLBACKS`, the markets of `study.SECOND_SOURCES` that passed step 1, so the 38
  rows of `MVP_PRICE_SERIES` stay as they are);
  `sources.py` gains one fetcher and parser per source. *Yahoo fails for a market* when its
  fetch raises after the safety nets' retries, or its reply holds no close. Then its stored rows
  stay; a market whose second source passed gains that source's closes after its last stored day,
  only for days whose close moment has passed (never a day still trading), stored with `source`
  `fred:SP500`, `nasdaq:XLE`, `kraken:XBTUSD`. A close more than 25% from the one before it is
  not stored (a split, or a wrong reply), and is named. Each failed market gets one stderr line,
  `load-prices: <market>: Yahoo failed; <source> to <day>` (or `kept to <day>`; *amended
  2026-12-04, at step 2:* Yahoo's reason follows "failed" in brackets, `Yahoo failed (Yahoo
  returned HTTP 503 for ^GSPC); …`, as `load-prices` printed it before, so an outage can still be
  told from a bad ticker). `load-prices`
  (the evening's command that refreshes every market's closes, then measures each release's
  move) then measures and exits 0, and a release or guess whose close is still missing waits, as
  it does today for a close not yet made.

## The rule, fixed before anything is measured

Written 2026-12-04, before any second source's close is compared.

- **A market's second source passes** when both hold: its documented close moment is the
  market's (above), and its way flips are at most 1 in 100 of the market's moves in the window
  (at most 1 if it has fewer than 200 moves). Only this decides the verdict.
  *Amended 2026-12-04, after step 1's run:* where a source's documentation names a daily close
  but no hour (FRED's `VIX`, Nasdaq's eleven), its moment is taken as the market's official
  close when its closes equal Yahoo's on at least 95% of the days both have. This is weaker than
  a documented hour, and it was written after the closes were seen; the twelve met it at 471 to
  481 days of about 480.
- **Printed beside it, no bar:** the days both have, the days their closes are equal to the cent
  (or to 0.0001 for a currency), the median and the largest gap between them, in percent.
- **Expected outcome** (a miss is said in Results, with why, and changes no verdict):
  - FRED's three: pass; equal on at least 99% of days, the same official closes.
  - Nasdaq's eleven: pass; equal on at least 95% of days (Yahoo adjusts past closes for splits,
    Nasdaq does not; Yahoo's closes are not adjusted for dividends), no way flip.
  - Kraken's two: pass; a median gap below 0.3% (one exchange against Yahoo's blend of
    several), within the 1 in 100, release days' crypto moves mostly being larger than the gap.
  - Frankfurter's five: fail on the moment; more than 1 in 100 flips, the gap from 14:10
    Frankfurt to midnight London being a large share of a currency's day.
- **If an outcome falls outside its band,** Results says so and why; only a market that passes
  gets the fallback.

## What this step does not do

- No second source for the 17 markets above; no paid data; no Stooq, Binance or Coinbase.
- No history rebuilt from a second source: a full load still replaces every market's rows with
  Yahoo's, and every measurement reads what Yahoo sent but for the days it failed.
- No change to the retry of [the loop's safety nets](loop-nets.md), which runs before the
  fallback.

## The steps

| # | Step | Done when |
| --- | --- | --- |
| 1 | The check | Tests in `tests/test_second_sources.py` on saved replies: each source's reply read into closes by day (Nasdaq's "63.64" and "12/02/2026", Kraken's UTC timestamps, Frankfurter's rates turned to the pair's way, e.g. `USDJPY` as yen per dollar and `EURUSD` as dollars per euro); a way flip counted as the rule says, a zero included. `fortuneteller second-sources` prints, for each of the 21 markets, the source, the days both have, the equal days, the median and largest gap, the moves and way flips, and the verdict; its output in Results against the expected outcome, and the hand check below done for `SPY / ES`, `XLE` and `BTC`. Each source asked once from the runner too (the GitHub machine in the US that runs the evening's loads; a source may answer it differently from the laptop), the replies' first lines in Results. |
| 2 | The fallback | Tests: Yahoo made to fail for every ticker, `load-prices` keeps the stored rows, adds a passing market's later closes with its source, prints each failed market's stderr line as above, and exits 0; a close of today before its close moment, and one 25% from the day before, are not stored; a failed second source leaves the market as it was; the next load with Yahoo replaces the second source's rows. `docs/schema.md` gains the new `source` values. |
| 3 | Live | The first evening after the merge, the runner's log of its loads (`loads.txt`, kept with each run) shows `load-prices` with Yahoo answering and every stored row's source Yahoo's or FRED's. *Amended 2026-12-15, at the reading:* the first evening, 2026-12-04, loaded nothing, as a calls pull request stayed open, so the first evening that loaded is read; and the log names only a market that fails, not each row's source, so the sources are read from the laptop's store. Later, the first evening on which Yahoo fails for a market is added to Results with the rows it gained; that is a note, not part of this step's done-when. |

## Results

**Step 1, 2026-12-04: FRED's three, Nasdaq's eleven and Kraken's two pass; Frankfurter's five
fail, as expected.** Every count is printed by `fortuneteller second-sources` on the store as of
01:25 EET. In [the evidence](second-sources-step1.txt), with the scripts: its output (1, and
1a before the rounding); the hand check, `ss_hand.py` (2); the days the closes differ and the
flips, `ss_why.py` (3); the runner's replies (4); and `uv run pytest -q
tests/test_second_sources.py`, 5 passed (5).

- **The moments,** from each source's own documentation: FRED's three are "Daily, Close", the
  S&P 500's and the Nasdaq Composite's at the market's close, typically 16:00 New York (the series'
  notes); the VIX's notes name no hour. Nasdaq's column is "Close/Last", with no hour either.
  For these twelve the moment is taken as the market's official close, Yahoo's too, a reading
  backed by their closes being equal on 471 to 481 days of 479 to 482 (*corrected 2026-12-15:* this read 459, `COMP`'s), not by a stated time; Kraken's daily candle starts at 00:00 UTC and its last
  one is still open, never final (its API page, which also caps a reply at 720 candles; the
  fallback must skip that last one); the ECB sets its rates at about 14:10 Frankfurt and
  publishes them at about 16:00 (its page), read through Frankfurter's `v1`.
- **Each release's move:** 5,068 releases of every stored flow fall in the window with both of
  Yahoo's closes; a currency's 4,939 with an ECB rate, and 128 more reacting on days the ECB
  publishes none. That makes 5,067: one release has no pair of Yahoo closes for the currencies,
  stamped at 00:00 London, and was not looked into further. No other market
  lacked a second source's close. Allowed: 50 flips a market, 49 for a currency.
- **FRED's three: pass, no flip.** `SPY / ES` equal on 479 of 479 days. `COMP` on 459 of 479,
  under the 99% expected: its 20 others differ by a cent or more on an index near 20,000, under
  0.001%. `VIX` on 481 of 482; on 2026-02-06 Yahoo has 20.37 and FRED 17.76 (12.8%), the
  one day they differ; no move flips on it, and its cause was not found. Neither source names
  the VIX's 16:15 close as its hour; the moment is the amended rule's.
- **Nasdaq's eleven: pass;** equal on 471 to 479 of 479 days, as expected. Two flips where none
  was expected: `SOYB` 4, four releases reacting on 2026-04-20, when Nasdaq has 24.52 and Yahoo
  24.54 against a close before of 24.52; `UGA` 2, on 2025-08-11, Nasdaq's 61.8564 against
  Yahoo's 61.86, flat. Both well under 50. A third miss: the spec expected Nasdaq's past closes
  not to be adjusted for splits, and they are, as Yahoo's (`XLE`'s reaction close on 2025-01-02
  is 43.33 in both, the hand check).
- **Kraken's two: pass;** median gaps 0.016% (`BTC`) and 0.021% (`ETH`), under the expected
  0.3%; the largest 0.36%; 8 and 3 flips.
- **Frankfurter's five: fail,** on the moment and on flips, as expected: 738 (`GBPUSD`) to
  1,207 (`USDCHF`) flips of 4,939; median gaps 0.11% to 0.22%, the largest 2.26% (`USDJPY`).
  The currencies keep Yahoo alone.
- **By hand:** `SPY / ES`, `XLE` and `BTC` on the window's first release (jobless claims,
  2025-01-02) and last (2026-11-30): six moves, all the same way in both; `BTC`'s two
  reaction closes 0.08% and 0.004% apart. The command found no flip in these three markets' rows
  but `BTC`'s 8, none on these two days.
- **The runner:** Nasdaq, Kraken and Frankfurter answered it with HTTP 200 and the same replies'
  shape as the laptop's. FRED, asked without a key, answered with HTTP 400 naming the key; the
  runner's evening `load-prices` already reads FRED's series with its key
  (`.github/workflows/jobs.yml`, `FT_FRED_API_KEY` from the repository's secrets), so FRED is not
  new there. The workflow that asked the others is in commit `01900ba` of #562 and can be run
  again from it.
- **The hand check is not wholly apart from the code:** it pairs each release with its closes
  by `closing_price_before_after` and `first_reaction_day`, as the check does; the closes and
  moves it prints can be read off the store and the replies.
- **What it means in plain words:** for 16 of our 38 markets, a second free source gives the
  same closing prices as Yahoo on almost every day (for bitcoin and ether, typically 0.02% apart
  and at most 0.36%; for the VIX, one day 12.8% apart); for twelve of them the hour of that
  close is inferred from the prices agreeing, not stated by the source; swapping it in on release days would change whether a move was up or down
  17 times in all, at most 8 times in 5,068 for any one market. The European Central Bank's
  currency rates are taken at another hour and would change it 738 to 1,207 times a currency,
  so the currencies stay with Yahoo alone.

**Step 2, 2026-12-04: the fallback is built; a market Yahoo fails for keeps its closes and, if
its second source passed, gains that source's later closed days.** Every check is a test in
`tests/test_second_sources.py`, run by `uv run pytest -q tests/test_second_sources.py`, 9 passed
(5 of step 1's, 4 new):

- `test_a_yahoo_failure_keeps_each_market_and_adds_its_second_sources_later_days`: Yahoo
  failing for every ticker, with the S&P 500, XLE, the DAX and bitcoin stored to Wednesday
  2026-12-02 and the load at 16:30 New York on Friday: the S&P 500 gains FRED's Thursday and
  Friday, `fred:SP500`; bitcoin Kraken's Thursday alone, Friday's candle still open; XLE nothing,
  Nasdaq's Thursday 40% above the close before; the DAX, with no second source, nothing. Each
  says so in its line, `load-prices: <market>: Yahoo failed (<Yahoo's reason>); <source> to
  <day>` or `kept to <day>`, the refused day added after it. A market with no stored close says
  `none stored`. Two older tests of `load-prices` (`test_study_observations.py`), which expected
  Yahoo's reason on stderr, pass with it; one, which expected nothing stored after a reply that is
  not JSON, now expects only FRED's markets stored, its change dated in a comment.
- `test_a_failed_second_source_leaves_the_market_as_it_was`: a second source that fails too
  leaves the market's rows as they were, its line ending
  `<source> failed too: <why>`.
- `test_the_next_yahoo_load_replaces_the_second_sources_rows`: the next load in which Yahoo
  answers leaves every row of the market Yahoo's.
- `test_load_prices_names_each_failed_market_and_exits_0`: `load-prices` prints each line on
  stderr and exits 0.
- The done-when's refusals (a close of today before its close moment, one 25% from the day
  before) are in the first test: bitcoin's Friday and XLE's Thursday.
- **What changed besides:** a market Yahoo fails for no longer stops the others' refresh (it
  did, all or nothing); a FRED failure still does. The test that pinned the old way
  (`test_study_prices.py`) now pins the new, its change dated in a comment. Every test is kept
  from the real second sources, as from ERS and EIA (`tests/conftest.py`). `docs/schema.md`
  names the new `source` values.
- **What it means in plain words:** on an evening Yahoo fails, the 16 markets with a checked
  second source can still get the day's closing price, unless that source fails too, its day has
  not closed yet (bitcoin's and ether's close at midnight UTC) or its price jumps more than 25%;
  then they wait, as the other 22 do and all of them did before. Nothing has run live yet.

**Step 3, read 2026-12-15: live, and not needed yet; Yahoo answered for every market it is asked
for.** Everything is in [`second-sources-step3.txt`](second-sources-step3.txt), printed by
`ss_live.py` from the runner's logs.

- **The first evening that loaded, 2026-12-07** (run 47944966507): `load-prices` ran to its end and
  named no market of the 38 as failed. By the code, each was then stored from Yahoo, or from FRED
  where FRED is its own source; the log does not print it. The first evening after the merge, 2026-12-04, loaded nothing: the runner's
  45 minutes ran out with `calls-nfp-2026-12-04` still not merged. The load that ran also asked
  FRED from the runner with its key, which step 1 had only tried without one: a FRED failure stops
  the load, and it ran to its end.
- **The evenings since:** 2026-12-08, 12-09 and 12-14 loaded the same way, no market failed;
  2026-12-10 and 12-11 loaded nothing, waiting for `calls-claims-cpi-2026-12-10`. So the runner
  loaded on 4 of 7 evenings.
- **The rows' sources:** in the laptop's store, loaded by the same code, all 290,281 rows of the 38
  markets carry the market's own Yahoo ticker or FRED series, none a second source. The runner's
  own store is kept encrypted and was not opened.
- **Not a market:** each load names 28 of 252 companies Yahoo has no prices for (HTTP 404). They are
  not among the 38 markets and have no second source.
- **What it means in plain words:** the spare price source is in place and changed nothing on normal
  evenings. It has not yet been used on a real failure; the first one is added here when it comes.

## How you know it is right

- **By hand:** `SPY / ES` (FRED), `XLE` (Nasdaq) and `BTC` (Kraken), the first and the last
  release in the window for each: the close before, Yahoo's and the second source's reaction
  close, both moves and their ways, read off the stored rows and the saved replies, set beside
  the command's count.
- **A wrong moment would show:** a source whose close is taken at another time gives gaps far
  above its neighbours' and flips on small moves; Frankfurter's is the check that it does.
- **A wrong way of a pair would show:** a currency read upside down gives a gap near 100% and
  half its ways flipped.

## Technical details

- **Code:** `sources.py`: `fetch_nasdaq_history`, `parse_nasdaq_history`, `fetch_kraken_daily`,
  `parse_kraken_daily`, `fetch_frankfurter`, `parse_frankfurter`; FRED's through the existing
  `fetch_series`. `study.py`: `second_source_check(...)` and, at step 2, the fallback in
  `load_daily_bars`. `__main__.py`: `second-sources`.
- **No new package or table;** the fallback's rows go into `daily_bars` with their own `source`.
