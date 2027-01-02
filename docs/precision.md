# Precision

Every measurement in the MVP takes the simplest version that can still answer its question. This
document lists each of those choices: what we do now, the more precise way, what the precise way
would cost, and what would make it worth doing.

The rule for reading it: **a simplification here is not a bug.** It is a known limit, chosen on
purpose. It becomes work only when its trigger fires — usually when a result is close enough to the
line that the simplification could have decided it.

## Step 3 — the baseline for "ordinary days"

Step 3 asks whether the five instruments move more on CPI days than on ordinary days. The answer
depends on what "ordinary" means.

| | Option | Ordinary days are | Cost |
| --- | --- | --- | --- |
| Was | A. All other days | Every trading day that is not a CPI release day | None: the data is already stored |
| **Now** | B. Other releases removed | As A, minus every stored event's reaction day: jobs reports (NFP) and Fed decisions (FOMC) | Built in rung 1, sub-step 6. It moved no CPI verdict; every ratio rose by 0.02–0.08 |
| Better | C. Matched window | The 20 trading days around each release, without the release day | None in data; a different comparison per release |

**Why A was enough for the MVP.** Jobs-report and Fed days are noisy, and A leaves them in the ordinary
pile. That raises the baseline, so the CPI effect A reports is **smaller than the true effect,
never larger**. If CPI days still stand out against it, they stand out. A can produce a false "no
effect", never a false "effect".

**What B fixes.** It compares CPI days with genuinely quiet days. That matters most for UST 10Y and
DXY, which also react strongly to jobs reports and Fed decisions. NFP falls on a Friday about one
week before CPI, so the two rarely share a day; FOMC days can. B is the natural first piece of
ladder rung 1 (more events), which loads those calendars anyway.

**What C fixes.** Markets have loud and quiet years: 2008 and 2022 move more on every day. A pools
all years into one baseline, so a release in a loud year is judged against a mostly quiet baseline.
C judges each release only against its own neighbourhood, which removes that. Step 3 partly covers
this by splitting the results by era.

**Trigger.** Do B or C if an instrument's step 3 result sits near the line between "moves" and
"doesn't" — then the baseline choice could be what decided it.

## Step 3 — the test for "moves"

| Choice | Now | More precise | Trigger |
| --- | --- | --- | --- |
| Decision rule | One ratio of medians and its permutation `p`; a fixed bar (1.10, 0.01) | A confidence interval on the ratio, so the output says how large the effect could plausibly be, not only whether it passed | An instrument comes out *unclear* |
| Coarse old yields | `^TNX` closes before 1990 are rounded to whole basis points, so many daily moves tie and the 1970–1989 UST ratio moves in coarse steps | A finer source for those years; FRED's `DGS10` is identical, so none free is known | The 1970–1989 UST era row matters to a conclusion |
| Years inside the span | Ordinary days from the flow's first reaction day on each market ([own years](steps/own-years-baseline.md), built 2026-10-30), every year inside that span pooled | Ordinary days weighted to match each year's share of the flow's days, or a model of each day's expected volatility (e.g. GARCH) | A flow whose days bunch in its last years, with era ratios that disagree with its verdict. *Fired 2026-11-02* ([own years](steps/own-years-baseline.md#results)) on one cell, the ECB president's Brent: 1.28 overall, 1.09 since 2020, where 219 of its 332 days fall. Left for now: a lesser flow, no call; weighting when a lead flow's cell or a call fires it |

## Step 4 — the expected value and the surprise

| Choice | Now | More precise | Trigger |
| --- | --- | --- | --- |
| Computed baseline | Average of the previous 12 first-published core m/m: a plain trend | **A fitted forecasting model** (e.g. autoregressive, AR), which forecasts each month better and so leaves a truer surprise | Only `trend_12m` *tracks*, or the two baselines disagree |
| Market expectation | Cleveland Fed nowcast: a model, 2013 on. **For core it is almost exactly the 12-month trend** (median gap 0.003 pp, correlation 0.997, measured 2026-10-05): its information is oil and gasoline prices, which move headline, not core. So for core it is not an independent check on the trend; for headline it is (correlation 0.46) | Economists' survey consensus (Bloomberg, Reuters), what the market actually priced; paid | The nowcast result sits near the line, or a free consensus history turns up |
| Core before 1997 | No core verdict before 1997: FRED's first-release core starts then | Earlier first-published core from BLS's printed releases | A conclusion needs the 1970s–90s |
| Hit-rate cut-off | Surprises of at least 0.1 pp count; smaller ones are noise | A cut-off scaled to each era's typical surprise | Hit rate rests on fewer than 50 releases |

## Rung 1 — more events

| Choice | Now | More precise | Trigger |
| --- | --- | --- | --- |
| Fed surprise | None: the Fed gets step 3 only, because no free history of what the market expected exists | The change implied by Fed funds futures the day before each decision (the standard measure); paid | Fed decisions turn out to move markets in step 3 |
| Fed decision time | Each statement's time from a source; 2005 to mid-2006 assumed 14:15 (the minutes give none; 14:15 either side); 2007-08-10 and 2007-08-17 known only as "morning" | The exact minute for those | Only the side of each close matters, and all of them are on a known side |
| Close times | Each instrument's close in New York, measured on 2026-09 data (S&P 500 16:00, yield 15:00, dollar 15:00, gold 13:30, VIX 16:15), Europe's on 2026-10-15 to 20 and the nine more outcomes' on 2026-10-19 to 26, and assumed for all history | Each exchange's close time by era | In 1990–2007 the yield's and the dollar's next-day move beats their Fed-day move (0.97 vs 1.32, 0.84 vs 1.15): either their close came before 14:15 then, or the reaction runs into the next day. Daily data cannot tell which |
| NFP hit-rate cut-off | Surprises of at least 50k count | A cut-off scaled to each era's typical surprise | Hit rate rests on fewer than 50 releases |
| NFP expected value | The 12-month trend of first-published payroll changes, as for CPI | Economists' consensus (paid), or a model that uses the weekly jobless claims and the ADP report published before each release | The yield and the dollar rank-correlate at p 0.0001 but miss the 60% hit-rate bar (58%, 56%): a truer expected value may decide them |

## Step 8 — scheduled statements

| Choice | Now | More precise | Trigger |
| --- | --- | --- | --- |
| Whose statement | The calendar's title naming the holder in office that day (a term table in `flows`); another speaker, a press conference or a title naming nobody is left out | The Fed's and the ECB's own speech and testimony lists, which name the speaker | A statement the calendar titles without a name, or a new holder the table lacks |
| Statement time | The time the calendar lists, not checked; one a day, the earliest | The time the text was released, from the central bank's own page | A statement near a close, where the side of the close decides its day |

## Step 10 — dated shocks: elections

| Choice | Now | More precise | Trigger |
| --- | --- | --- | --- |
| Too few | A cell under ten event days has no verdict ([elections](steps/elections.md)); chosen, not derived | A minimum from the test's power: the fewest days at which a ratio of 1.5 reaches p < 0.01 | A cell at ten to fifteen days whose verdict decides a finding |
| Over a week | Five-day moves from the close before each day; an event's window against every window that starts on an ordinary day. Windows overlap, so neighbouring ordinary windows share four days and `p` is optimistic | Non-overlapping windows, or a block permutation | A week verdict at a `p` near 0.01 |
| Result time | The polls' close, written by hand; a result known later (a close race, a count overnight) still reacts the next day, and one known sooner from exit polls the same | The hour each result was called, from news archives | A vote whose result came more than a trading day after the polls closed |

## Step 10 — dated shocks: tariff actions

| Choice | Now | More precise | Trigger |
| --- | --- | --- | --- |
| Signing time | Every signing at 20:00 New York, after every market's close, reacting on each market's next close ([tariff actions](steps/tariffs.md)): the Federal Register gives the day, not the hour. A signing in the session (the 2025-04-09 pause, announced at 13:18) is measured a day late | The hour of each signing or announcement, from the White House's own record | A day the market moved on a signing it is measured after |
| The signing, not the announcement | The document's signing day; an announcement before it (steel, 2018-03-01, signed 2018-03-08), a post (2019-05-05, 2019-08-01) and USTR's own Section 301 lists are not events | A second, mechanical source for announcements, chosen before measuring | A results finding that hangs on a tariff day the signings miss |
| Clustered signings | 2025's signings sit days apart (2025-03-02, 03-03, 03-06), so their week windows overlap each other as well as the ordinary ones, on top of the overlap elections already note | One event per cluster, or a block permutation | A week verdict at a `p` near 0.01 |

## Step 10 — dated shocks: the debt limit

| Choice | Now | More precise | Trigger |
| --- | --- | --- | --- |
| Vote time | The final congressional vote's day and roll-call time since 2005; before it 20:00 New York on the day the Congressional Record gives ([the debt limit](steps/debt-limit.md)). A deal announced before the vote (2011-07-31, 2023-05-27) is not an event | Roll-call times before 2005, from the Congressional Record | A finding that hangs on a pre-2005 law whose vote came in market hours |
| Riders | A law whose limit change rides in a broader act (`vehicle` `rider`, 25 of 75) is measured with the rest of its act; a check repeats the test on `debt` laws alone | The broader act's own dates as a separate flow | A *moves* that the debt-only check does not keep |
| Clustered votes | Five stopgaps signed in October 1990, and runs in 1980 and 1987, sit days apart, so their week windows overlap each other | One event per cluster | A week verdict at a `p` near 0.01 |

## Step 10 — dated shocks: summits

| Choice | Now | More precise | Trigger |
| --- | --- | --- | --- |
| Summit time | No source gives the hour: 08:00 New York for a weekday last day in Europe or Asia, 20:00 for a weekend or a summit in the Americas ([summits](steps/summits.md)). A text issued before the last day is measured on the last day | Each communiqué's release hour, from the presidency's own record | A *moves* that the other-day check reverses |
| Shared weeks | Muskoka and Toronto (2010) are two events with one reaction day; a G7 and a G20 within a week of each other overlap their week windows | One event per pair | A week verdict at a `p` near 0.01 |

## Step 11 — news as a feed: the president's trade posts

| Choice | Now | More precise | Trigger |
| --- | --- | --- | --- |
| The source | The president's own tweets, first term; GDELT is not used: its article counts follow the market, it names no speaker and has no trade topic ([the president's trade posts](steps/presidential-posts.md)) | GDELT's article search as a cross-check of when coverage started | A finding that hangs on coverage, not on the tweet |
| The keyword rule | `tariff`, `trade war` or `trade deal` in the tweet's own text, retweets and quotes out; catches deals with no tariff | A reading of each tweet's meaning, a language model's job (rung 7) | A *moves* the rate-naming check does not keep |
| First tweet only | A day is timed at its first matching tweet; a later one after the close is dropped (7 S&P 500 reaction days, 5%) | Every tweet's own reaction day | The dropped share above 10% |
| The term's end | Ordinary days end at 2021-01-08 (`ordinary_until`); week windows from 2021-01-05 reach past it | Week windows that end by the bound | A week verdict at a `p` near 0.01 |
| Part 2's source | A snapshot of CNN's Truth Social archive of 2026-11-03, md5-pinned, not committed; a fetch the same day rebuilt the seed with no difference; posts deleted before it are missing, where part 1 kept deleted tweets ([part 2](steps/presidential-posts-2.md)) | A committed or archived copy | A seed that a later fetch does not rebuild |
| Part 2's text-only rule | 4,923 posts in the window have no text once links are removed (images, videos, links) and are out, so an image-only announcement is missed | Reading the image's text | A *moves* that hangs on announcement days |
| Part 2's first post only | Later posts after the close add 8 S&P 500 reaction days (4%) | Every post's own reaction day | The dropped share above 10% |
| Part 2's week | Posts react on about 40% of closes, so 83% of the S&P 500's ordinary week windows hold one; the week is context, not graded; windows from 2026-10-27 reach past 2026-10-30 | A week test on a sparser flow | Never for this flow |

## Step 12 — beat the fortune teller

| Choice | Now | More precise | Trigger |
| --- | --- | --- | --- |
| The witness | GitHub's `merged_at` for the pull request whose merge commit added the guess file, found along `main`'s first parents; a commit's own committer and date are not trusted | A signed, timestamped guess outside GitHub | A dispute over a guess's time |
| The owner's merge | Only the owner can merge, so a guess counts only if merged before 08:30 New York; the page lists guess pull requests not merged in time | Merging guess pull requests automatically before the release | A guess pull request left unmerged in time |
| Merge method | Merge commit or squash; with a rebase merge GitHub's merge commit is the pull request's last commit, so a guess counts only if that commit added the file | Matching any commit the pull request brought in | A rebased guess pull request |
| The handle | Chosen by the player, unchecked: one person can play under two | The pull request author's GitHub login | A handle whose record looks hedged |

## Step 17 — what follows, by kind

| Choice | Now | More precise | Trigger |
| --- | --- | --- | --- |
| Retail sales' kind | Read from the month-on-month change computed from stored levels, unrounded, against the consensus at ±0.3pp ([part 1c](steps/what-follows-retail.md)); CPI's is read from the headline rounded to 0.1 ([part 1d](steps/what-follows-cpi.md)) | Retail sales' kind from its headline rounded to 0.1 too, as a dated rerun beside part 1c's | Retail sales is shown to a reader by kind, or a retail answer sits near a bar |
| CPI's headline | The actual rounded half up from the change computed from stored index levels; 26 of 221 releases lie within 0.005 of a rounding line, where the computed change could round apart from the Bureau's own figure | The published headline itself, from the Bureau's release archive | A CPI answer that turns to *can't say* without those 26 |

## Step 18 — a trigger arrives

| Choice | Now | More precise | Trigger |
| --- | --- | --- | --- |
| What is filed | The owner chooses which events to file, after seeing the reaction day; `triggers` lists the events not filed since a flow's first trigger | Every event of a kind answered, with no choice: news read into triggers | Step 20, where news replaces the owner |
| The deadline | A market's usual close time on its first reaction day; on a half-day the real close is earlier, so a trigger merged between the two sees part of the next span's trading | Each exchange's calendar of early closes | A trigger merged on a half-day |
| An open span before the trigger | Counted as kept when the trigger is answered, so the trigger is left out as the replay will leave it out; if that span later turns out to have a hole, the replay would have kept the trigger | Waiting until every earlier span has ended | A logged *left out* the replay answers |

## Step 19 — the markets people feel

| Choice | Now | More precise | Trigger |
| --- | --- | --- | --- |
| Commodities through funds | Corn, wheat, soybeans, gasoline and natural gas read through the US funds holding their futures, whose price has no roll jump; the fund less the front month over 21 closes, median, measured 2026-11-04: corn −0.7%, wheat −0.8%, soybeans −0.3%, gasoline +0.5%, natural gas −1.6% (mean −2.6%) | The front month with each roll day's move taken out, from each contract's own prices | A month or longer answer for natural gas, or a quarter or a year for any fund |
| Dividends | Yahoo's close is split-adjusted, not dividend-adjusted: `XLU` drops about 0.7% each quarter's ex-dividend day, as `XLE` and `ITA` do | The total-return close, or ex-dividend days left out | An answer for utilities whose events fall on ex-dividend days |

## Step 20 — a CEO's conduct in question

| Choice | Now | More precise | Trigger |
| --- | --- | --- | --- |
| A time given in words | *Before close* stored at 15:59 New York, reacting at that day's close; *after close* and *unknown* at 20:00, reacting at the next ([CEO scandals](steps/ceo-scandals.md)) | The stamp of the first wire report, for the three rows that lack one (Best Buy, Wynn, Texas Instruments; Maximus is *unknown*) | A day answer that turns on those four |
| The company's close | Yahoo's close, split-adjusted, not dividend-adjusted, less the S&P 500 index's, which pays none: an ex-dividend day in an event's span reads the company that much lower | The total-return close | A *down* that an ex-dividend day inside the span could make |
| Survivors | Only companies Yahoo still lists under their own ticker: 19 of the 58 conduct cases have no history there, 4 have a ticker now another company's | Delisted companies' closes, from a paid source (CRSP) | A *down* answer read as the whole kind's |

## Steps 31 and 36 — earnings reports

| Choice | Now | More precise | Trigger |
| --- | --- | --- | --- |
| Membership dates | The S&P 500's members rebuilt from Wikipedia's changes; four dated on S&P's release day were set by hand from S&P's releases, the other 245 with no S&P release in their row unchecked ([step 36](steps/earnings-sp500.md)) | Every change's effective day from S&P's release | A report on a change's day turning a kept count |

## TradingView's calendar since 2026-10

Its fourth quarter of 2026 comes from a new feed ([jobless claims](steps/jobless-claims.md#the-first-print-from-fred)).

| Choice | Now | More precise | Trigger |
| --- | --- | --- | --- |
| Revised figures | A week's claims are revised once the next week is out; the actual is FRED's `ICSA` first print where FRED dates the same week that day or the next, else TradingView's. Other flows' actuals are still TradingView's as shown | Each flow's first print from its own agency, or TradingView's figure kept as first seen | Another flow's stored actual differs from its first print |
| Forecasts after the release | ISM's forecast for 2026-11-02 was 54.6 that evening and 54.5 on 2026-11-05; each rebuild takes the forecast as shown that day | The forecast kept as first seen before the release | A second forecast changes after its release, or one changes a graded call |

## Nasdaq's refusals kept before step 57

Until step 57's R1 (2026-11-24), a Nasdaq calendar day was cached whatever the reply. The main
checkout's cache then held 328 days answered with `data: null`: 4 "No record found" (a day with
no releases, still kept) and 324 "Error while calling vendor", 319 of them Thursdays from 2013 to
2021, read since as days without releases.

*Closed 2026-11-25, as the owner chose on 2026-11-24
([why](decisions.md#2026-11-24-nasdaqs-cached-refusals-asked-again-after-step-57-by-the-owner)):*
the 324 were deleted and asked again. 322 answered at once; 2013-03-28 and 2013-04-04 were
refused again, not kept (R1), and answered when the store itself was loaded an hour later. Only
jobless claims' expected values changed (`load-surprises`, on two copies of the store before and
after, then on the store): of the Thursdays that had taken TradingView's forecast in Nasdaq's
place, 271 kept the same value, 39 changed by 1 to 5 thousand, 7 left the table, Nasdaq and
TradingView differing by more than the gap the check allows, and 2013-03-28, with no value
before, gained Nasdaq's 340 (705 claims surprises to 699). No other table changed. The copies
compared below hold 45 of these 47 changes; the store adds 2013-04-04 (354 to 350, surprise 31 to
35) and 2013-03-28. `scoreboard`, built on both copies:
every answer that holds still holds; claims' links in the two yields stay at p 0.0019 and 0.0016;
5 *Ask* answers changed among 319 cells whose counts moved, none holding before or after
(claims *above*, a month: the pound *can't say* to *up*, the SMI *up* to *can't say*, the
Canadian dollar *can't say* to *down*; *as expected*, a week: utilities *can't say* to *up*;
*below*, a week: the 5-year yield *up, too few* to *up, doesn't hold*); the predictions page is
byte for byte the same.

The 38 changed and the 7 removed on the copies:

| Day | Before (TradingView) | After (Nasdaq) | Surprise before | Surprise after |
| --- | --- | --- | --- | --- |
| 2013-03-21 | 343 | 342 | -7 | -6 |
| 2013-04-18 | 347 | 350 | 5 | 2 |
| 2013-04-25 | 352 | 351 | -13 | -12 |
| 2013-08-01 | 346 | 345 | -20 | -19 |
| 2013-08-29 | 329 | 332 | 2 | -1 |
| 2013-10-17 | 337 | 335 | 21 | 23 |
| 2013-10-31 | 340 | 339 | 0 | 1 |
| 2014-07-31 | 300 | 301 | 2 | 1 |
| 2014-10-02 | 298 | 297 | -11 | -10 |
| 2014-10-23 | 280 | 282 | 3 | 1 |
| 2014-11-13 | 280 | 282 | 10 | 8 |
| 2014-12-04 | 295 | 297 | 2 | 0 |
| 2014-12-24 | 290 | 287 | -10 | -7 |
| 2014-12-31 | 290 | 288 | 8 | 10 |
| 2015-02-19 | 295 | 293 | -12 | -10 |
| 2015-04-09 | 284 | 285 | -3 | -4 |
| 2017-09-28 | 265 | 270 | 7 | 2 |
| 2018-01-04 | 240 | 241 | 10 | 9 |
| 2018-02-08 | 232 | 236 | -11 | -15 |
| 2018-03-15 | 226 | 230 | 0 | -4 |
| 2018-06-07 | 225 | 223 | -3 | -1 |
| 2018-09-27 | 210 | 208 | 4 | 6 |
| 2018-10-04 | 213 | 211 | -6 | -4 |
| 2018-10-18 | 212 | 211 | -2 | -1 |
| 2018-12-06 | 225 | 226 | 6 | 5 |
| 2018-12-13 | 225 | 226 | -19 | -20 |
| 2018-12-20 | 216 | 219 | -2 | -5 |
| 2019-01-17 | 220 | 219 | -7 | -6 |
| 2019-01-24 | 220 | 219 | -21 | -20 |
| 2019-03-21 | 225 | 226 | -4 | -5 |
| 2019-04-25 | 200 | 199 | 30 | 31 |
| 2019-05-02 | 215 | 220 | 15 | 10 |
| 2019-05-09 | 220 | 215 | 8 | 13 |
| 2019-05-30 | 215 | 216 | 0 | -1 |
| 2019-07-03 | 223 | 220 | -2 | 1 |
| 2019-08-01 | 212 | 214 | 3 | 1 |
| 2019-10-17 | 215 | 212 | -1 | 2 |
| 2019-10-24 | 215 | 216 | -3 | -4 |

| Day | Before (TradingView) | After (Nasdaq) | Surprise before | Surprise after |
| --- | --- | --- | --- | --- |
| 2013-08-22 | 322 | none | 14 | none |
| 2013-09-19 | 323 | none | -14 | none |
| 2017-01-05 | 240 | none | -5 | none |
| 2017-01-12 | 245 | none | 2 | none |
| 2018-07-05 | 225 | none | 6 | none |
| 2019-02-21 | 229 | none | -13 | none |
| 2020-03-26 | 1000 | none | 2283 | none |

## Steps 1–2 — choices already built in

| Choice | Now | More precise | Trigger |
| --- | --- | --- | --- |
| Measuring window | Close-to-close: last close before the release to first close on or after it. The move includes everything else that happened that day. | Intraday: the price at 08:25 and 09:00 New York time, so only the release is in the window. Needs paid tick or minute data. | Step 4 finds a relationship but the scatter is too wide to use |
| Release time | 08:30 New York time for every release | The time each release was actually published; older ones may not all have been at 08:30 (not checked) | Intraday data arrives (the daily window doesn't depend on the time) |
| Release dates | From FRED. Checked against BLS from 1990; 1972–1989 unchecked | Every date checked against BLS's printed schedules | Any result that depends on the 1970s–80s |
| Gold | `GC=F`, Yahoo's continuous front-month futures; its price can jump on a roll day | Keep `GC=F` and cross-check it against spot gold (XAU), as `^TNX` is checked against `DGS10`: where the two disagree on a CPI day, that move is a roll. Replacing `GC=F` would lose its history and add nothing the cross-check doesn't | A large gold move on a CPI day looks like a roll |
| Brent | `BZ=F`, Yahoo's continuous front-month futures at the 14:30 New York settlement; it can jump on a roll day as gold's does | Dated Brent, or the cross-check gold has | A large oil move on a release day looks like a roll |
| Coffee | `KC=F`, Yahoo's continuous front-month futures at ICE's 13:30 New York settlement ([coffee](steps/coffee.md)). It stays on the expiring contract until its last trading day (ICE: one business day before the last notice day, seven business days before the month's last), then rolls: about five roll days a year (March, May, July, September, December). Measured 2026-11-04: on the 134 roll days since 2000 found by that rule the median move is 1.92%, against 1.23% on all days and 1.31%–1.42% on the days either side; 1 of the 15 largest day moves is a roll day (2000-07-20). In the weeks before a roll the day moves follow the next contract's within a median 0.22% (2026-08-21 to 09-18), so the thin delivery month adds little | Each roll day's move taken out, for gold, Brent and coffee together, from each contract's own prices | A coffee *moves* verdict or `follows` answer whose reaction days include a roll day, or any coffee answer over a month or longer (a month's span holds a roll about four times in ten) |
| Breakeven | FRED's `T5YIE`, the 5-year Treasury yield less the 5-year TIPS yield from the Treasury's daily curve, read near 15:30 New York ([the breakeven](steps/breakeven.md)). Published the next business day, so the evening job sees it a day behind. On 2008-12-01 it rose 192 bp as the TIPS curve's 5-year point fell 214 bp in a day, a change in the curve's construction, not a market move; no stored event falls on that day, but it enters the ordinary days' median and the month spans of late 2008. Published to two decimals, so its day moves fall on a 1 bp grid and a median of a few bp is coarse | A traded breakeven: the 5-year Treasury future less a TIPS fund, or inflation swaps (paid) | A breakeven answer that hangs on late 2008 or on a ratio near the 1.10 bar; a call on it is graded an evening or more after the other markets, listed as waiting until FRED has the close ([its sign](steps/breakeven-sign.md)) |
| EUR/USD | `EURUSD=X`, whose daily close Yahoo takes at 00:00 London of the bar's own day (checked 2026-10-19 to 26 against 5-minute bars), so the first bar after a US release is the next London day's and the move spans 24 hours | A 17:00 New York close, from euro futures (`6E=F`) or paid FX data | A euro verdict that disagrees with the dollar index's |
| Bitcoin | `BTC-USD`'s UTC day; its weekend bars are dropped as every market's are, so a Monday move spans the weekend. *Amended 2026-11-25* ([step 59](steps/crypto-weekends.md)): bitcoin's and ether's weekend closes are now stored, read only to grade a guess; every measurement still reads weekdays, so a Monday move still spans the weekend | Keep the weekend bars for the one market that trades through it | A Friday release whose bitcoin move matters |
| S&P 500 | `^GSPC`, the index | `SPY` or `ES` itself, the instruments a user would trade | A user needs the traded instrument's number |
| UST 10Y | `^TNX`, the 10-year yield; a median 0.2 bp from FRED's DGS10 | `ZN` futures, the traded instrument | Same as above |
| Gap rule | A release is skipped if no close lies within 4 days on either side | Skip none: find each instrument's real trading calendar | Skips become more than a handful |
| Unemployment rate | FRED's `UNRATE` as it is now ([step 93](steps/unemployment-after-layoffs.md)); BLS revises its seasonal factors for five years each January, so a month's rate can differ by a tenth from what was first published | Each month's first-published rate, from ALFRED, FRED's archive of earlier vintages | A month's move that a tenth would turn |
| A game's day | A national team's game is read on its index's first close on a day after the game's date ([step 94](steps/sports-results.md)); 131 of 964 soccer games with a move were played in Korea, Japan or Qatar while Europe's markets were open, so part of a European reaction falls on the game day and is missed | Kick-off times, each game read on the first close after its end | A sports cell answers and holds |
| Finland's index | `^OMXHPI`, whose Yahoo history ends 2015-12-18 with no closes from 2014-05-19 to 2015-06-05; later Finnish games are holes ([step 94](steps/sports-results.md)) | A Finnish index with history to date from a second source | Finland's games are needed for a cell that answers |

## Adding to this document

When a step chooses the simple way over a more precise one, add a row here in the same change, with
its trigger. When a trigger fires and the precise way is built, delete the row.
