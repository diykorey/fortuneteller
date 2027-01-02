# Changelog

Every finished task, newest first, one line each, with the pull request that landed it. Add a row
in the same change that finishes a task ([status](status.md) says how). For why a direction was
taken, see [Decisions](decisions.md); for what a step found, its spec's Results. Pull requests before
2026-12-24 are in the old, private repository ([why](decisions.md)).

| Date | What | Where |
| --- | --- | --- |
| 2027-01-02 | Step 62: December's big moves read: six, all covered, as nearly every market-day is; two of the six reasons pass the hand check; the news scan passes 8 of 10 and names six markets to add | [results](steps/big-moves-explained.md#results) |
| 2027-01-02 | The evening of 2027-01-01 failed on the laptop and the runner: FRED dates the jobless claims of Wednesday 2026-12-23 a day late, so their revised figure was read; a first print dated the next day is now taken, which changes that week alone of 722 | [#69](https://github.com/diykorey/fortuneteller/pull/69) |
| 2026-12-31 | Step 105: our score at the top of the predictions page, and the languages and regions as two menus, live in nine languages | [results](steps/page-top.md#results) |
| 2026-12-31 | Step 21, step 3: the runner's second morning is a miss, its timer did not start it; the laptop leads the morning through the gate | [the morning](steps/move-to-runner.md#the-morning) |
| 2026-12-30 | Step 49: the test at 30 graded guesses, read at the news guesser's 37: 22 came true, no better than a coin | [results](steps/our-guesses.md#results) |
| 2026-12-30 | Step 48: the first two stated forecasts graded, both came true | [results](steps/stated-forecasts.md#results) |
| 2026-12-30 | Step 101: over five evenings no kept guess links Bloomberg or six other paywalled sites; one of five links opened by hand does not carry its guess's news | [results](steps/free-links.md#results) |
| 2026-12-29 | Step 75: the page keeps the USDA's food forecasts when their site refuses a download | [why](steps/usda-food-forecasts.md#the-fold-kept-when-ers-refuses-2026-12-29) |
| 2026-12-28 | Step 33's refresh of 2026-12-28: no Dow member reported in Christmas week, the seed unchanged | [#30](https://github.com/diykorey/fortuneteller/pull/30) |
| 2026-12-28 | Step 76: the oil guesser's US stocks read from EIA's own service with a free key, equal to table 1 on all nine figures checked | [results](steps/oil-expert.md#results) |
| 2026-12-28 | Step 103: a front-page card by the oil or the look-up guesser is in the page's language in its plain HTML too, and the audit sees it when it is not | [results](steps/found-online.md) |
| 2026-12-26 | Step 50: a look back at a guess that runs over 80 words ends with a whole sentence | [the review](steps/guess-ledger.md#the-way-to-reach-it) |
| 2026-12-26 | Step 96: the three reviews short of a language filled by one run by hand; all 48 have nine | [results](steps/languages.md#three-reviews-short-of-a-language-2026-12-26) |
| 2026-12-26 | Step 96: a small number spelled as a word no longer holds a guess; 68 of the 80 past texts short of a language now have all nine | [results](steps/languages.md#a-small-number-spelled-as-a-word-2026-12-26) |
| 2026-12-26 | Step 21, step 3: the runner's weekday evenings pass, three of three (2026-12-21, 12-24, 12-25); the morning's second day is 2026-12-31 | [the evenings](steps/move-to-runner.md#the-evening) |
| 2026-12-24 | The project moved to a new repository, its history kept commit for commit under one email; pull requests up to #777 stay in the old, private one | [#1](https://github.com/diykorey/fortuneteller/pull/1) |
| 2026-12-23 | Step 96: translations keep the price a guess names and what each reason does to the market; the owner accepted one bar's narrow miss | [#768](https://github.com/diykorey/fortuneteller-old/pull/768) |
| 2026-12-21 | Step 23's row of the week of 2026-12-14: 30 unique visitors, no post | [#755](https://github.com/diykorey/fortuneteller-old/pull/755) |
| 2026-12-21 | Step 33's refresh of 2026-12-21: Nike's report of 2026-12-17 added (*above* by Nasdaq, *as expected* by Yahoo's estimate); no line removed, no answer or verdict changed | [#754](https://github.com/diykorey/fortuneteller-old/pull/754) |
| 2026-12-20 | Step 50's first week written up: 5 to 13 news guesses kept an evening from 2026-11-22 to 11-28, under the 15 to 50 expected | [#753](https://github.com/diykorey/fortuneteller-old/pull/753) |
| 2026-12-20 | Step 46 done: on 2026-11-25 and 12-03 both machines ran mornings and evenings and no safety net opened an issue; one false alarm later, 2026-12-17 (#719), on a release that came after the 08:45 check | [#751](https://github.com/diykorey/fortuneteller-old/pull/751) |
| 2026-12-20 | The scoreboard's step 3 written up: the jobs report of 2026-11-06 had no calls (a closed lid), shown as missed; the page's call rows on 2026-11-09 (29) and 2026-12-19 (121) equal `data/calls.csv` and `score`'s grades | [#748](https://github.com/diykorey/fortuneteller-old/pull/748) |
| 2026-12-19 | Step 100's first real outage recorded: the kept guesses were published, but two later runs that day guessed again; a draft run now asks for the day's `guesses-` pull request first and makes none if it is there | [#747](https://github.com/diykorey/fortuneteller-old/pull/747) |
| 2026-12-18 | Step 45 done: its tests recorded, and the page of 2026-11-30 listed 12 S&P 500 reports that week, not the 30 to 60 expected | [#737](https://github.com/diykorey/fortuneteller-old/pull/737) |
| 2026-12-18 | Step 51 done: the first front pull request #411 (2026-11-22, run by hand), the evening's first #434; no grading pull request touched `front.csv` | [#737](https://github.com/diykorey/fortuneteller-old/pull/737) |
| 2026-12-18 | The runner's jobs run on Ubuntu 24.04 with its own Python 3.12 (OpenSSL 3.0): from 2026-12-17 Nasdaq's calendar no longer answered the Python 3.12.16 (OpenSSL 3.5.10) that uv downloaded on `ubuntu-latest`, failing the evening of 12-17 and the morning of 12-18 | [#735](https://github.com/diykorey/fortuneteller-old/pull/735) |
| 2026-12-18 | Step 47, the page of *if* cards, closed by the owner: replaced by step 49's stated forecasts on 2026-11-22, its step 3 not checked | [#733](https://github.com/diykorey/fortuneteller-old/pull/733) |
| 2026-12-18 | Headless Chrome in the tests keeps its profile folders in pytest's temp folders; one left in the home cache by every run had made 12,121, filling the laptop's disk on 2026-12-18 | [#730](https://github.com/diykorey/fortuneteller-old/pull/730) |
| 2026-12-18 | `load-surprises` reads a day Nasdaq's calendar does not answer as a day it lists nothing, taking TradingView's forecast and naming the day; more than three such days refuse. On 2026-12-17 two days timing out on the runner had stopped its whole evening | [#728](https://github.com/diykorey/fortuneteller-old/pull/728) |
| 2026-12-17 | The page tests wait for the page instead of a fixed time; a slow CI machine had failed 6 of them on 2026-12-16 and over 90 on a run of 2026-12-15, each passing when run again | [#715](https://github.com/diykorey/fortuneteller-old/pull/715) |
| 2026-12-17 | A logged call carries the time its row is written; it had carried when the run began waiting for the number, 3 to 16 minutes too early on seven release days | [#721](https://github.com/diykorey/fortuneteller-old/pull/721) |
| 2026-12-17 | Stats: *All together* counts every prediction by the day it was made, of every kind, with no shared score; it opens first | [#716](https://github.com/diykorey/fortuneteller-old/pull/716) |
| 2026-12-17 | The page's logo and title lead to its front page, in the language being read | [#716](https://github.com/diykorey/fortuneteller-old/pull/716) |
| 2026-12-16 | Step 58 done: the notifications work, by the owner, and the evening merged nine proposals left open since 2026-12-02; the page shows them after 18:30, not by it | [#709](https://github.com/diykorey/fortuneteller-old/pull/709) |
| 2026-12-15 | Step 21, step 3: the morning call moves to the runner: it logs the day's calls in its own pull request; the laptop compares at 08:45 New York, adds what is missing and opens an issue on a row that differs | [#703](https://github.com/diykorey/fortuneteller-old/pull/703) |
| 2026-12-15 | Step 21, step 2: the runner's shadow of the laptop passes; on claims 2026-12-03 and the jobs report 2026-12-04 the same calls within seconds of the release and the same evening files byte for byte | [#699](https://github.com/diykorey/fortuneteller-old/pull/699) |
| 2026-12-15 | The runner's evening loads its store even while a calls pull request waits to be merged; only the grading waits, by the owner | [#697](https://github.com/diykorey/fortuneteller-old/pull/697) |
| 2026-12-15 | Step 77 done: the second price sources live; on the four evenings the runner loaded since, Yahoo answered for all 38 markets, so none was needed | [#696](https://github.com/diykorey/fortuneteller-old/pull/696) |
| 2026-12-15 | Step 70 done: the first two drafts of five new guesses a day read: five new each day, in all four areas the day's news reached, the page showing them as cards and the rest folded | [#695](https://github.com/diykorey/fortuneteller-old/pull/695) |
| 2026-12-15 | Step 76: the oil brief's US stocks read from EIA's weekly series pages, as `ir.eia.gov`'s table 1 has answered 403 since 2026-12-09; the same three rows, checked equal to table 1 on the week to 2026-11-27 | [#694](https://github.com/diykorey/fortuneteller-old/pull/694) |
| 2026-12-15 | Step 76, step 3: the oil expert's first five evenings read: every EIA figure and close in the briefs matches its source (EIA's part missing from 2026-12-09), 9 guesses, all *down*, 8 naming a brief figure, at most 45 seconds an evening | [#693](https://github.com/diykorey/fortuneteller-old/pull/693) |
| 2026-12-15 | The evening draft keeps every translation prompt and answer in `data/logs/languages-<day>/`, so an evening's rewrite rounds can be counted (the confidence evening's follow-up) | [#691](https://github.com/diykorey/fortuneteller-old/pull/691) |
| 2026-12-15 | Step 96: the confidence rule's first evening judged: 2026-12-14's 67 guesses read with the English's confidence in all eight languages, 0 differences; 34 calls, 11.5 minutes, 5 held | [#690](https://github.com/diykorey/fortuneteller-old/pull/690) |
| 2026-12-15 | The site's icon on every page: the SVG, a 192-pixel PNG and an iPhone home-screen icon, added to the scoreboard and the root page, which had none; asked by the owner | [#689](https://github.com/diykorey/fortuneteller-old/pull/689) |
| 2026-12-15 | Step 103, the build: the predictions page at its own address in each of nine languages, every page saying what it is before its script runs, the translations linked, a sitemap and `llms.txt`; 198 page checks passing, against 145 failing before | [#687](https://github.com/diykorey/fortuneteller-old/pull/687) |
| 2026-12-14 | Step 96, row 4d: the reviews written at grading in nine languages on the stats sub-page, and the evening draft writing each new one; 20 reviews in 20 calls, none held, the readers matching on all | [#683](https://github.com/diykorey/fortuneteller-old/pull/683) |
| 2026-12-14 | Step 96, row 4c: the 395 guesses of 2026-11-22 to 2026-12-13 in nine languages, and the language chips shown. Each day within its calls and minutes; 35 guesses held back, shown in English, marked (at most 30 expected); a guess's from-day now read from its English, which a holiday had broken | [#681](https://github.com/diykorey/fortuneteller-old/pull/681) |
| 2026-12-14 | Google Search Console's verification file on the site, to see the searches that lead to it; Umami stays the only visitor counter, by the owner | [#678](https://github.com/diykorey/fortuneteller-old/pull/678) |
| 2026-12-14 | Step 96: a guess's confidence follows its English. The writers had been told to state no confidence, so on 2026-12-13 all eight languages dropped "our confidence is low" on four cards; they are now asked for the confidence the English states, and part 2 fails a translation that drops or adds one | [#677](https://github.com/diykorey/fortuneteller-old/pull/677) |
| 2026-12-14 | Step 96, row 4b's results: the evening job wrote the guesses in nine languages on its first two evenings, each file in the front pull request within 10.3 and 11.5 minutes and before 18:00 New York, the job's start and status shown for the second evening only; 7 guesses held back against one expected; the nine readers missed, all eight languages dropping "our confidence is low" on four cards of 2026-12-13, which part 2 passes; the calls and rounds not measured | [#676](https://github.com/diykorey/fortuneteller-old/pull/676) |
| 2026-12-14 | Step 102: the Stats charts fixed, all seven bars met. Chart text 15.24 px or more on a phone, waiting drawn as an outline, results at least 3.33 px tall, one blue and orange pair passing the colour checker in both themes, the second chart a sentence until 30 outcomes are known; the 54 table rows unchanged; the owner approved the screenshots | [#674](https://github.com/diykorey/fortuneteller-old/pull/674) |
| 2026-12-13 | The predictions page's day-by-day charts written into the page when it is built, not turned into HTML by the page: CodeQL's js/xss-through-dom alert had held every evening's pages since 2026-12-10, so the published page lacked steps 97 and 99 | [#672](https://github.com/diykorey/fortuneteller-old/pull/672) |
| 2026-12-13 | Step 101, step 1: the news guesser keeps no guess linking a paywalled bloomberg.com page, its guesses kept as `news-3`; each evening job's output kept on the laptop in `data/logs/` | [#671](https://github.com/diykorey/fortuneteller-old/pull/671) |
| 2026-12-13 | Step 71, step 2: the first week of `news-2`: 44 of 52 guesses rest on an item of that evening's Bloomberg feeds (bar 18, met); 9 sources link Bloomberg, 8 where a search found a free report of the same news (bar 0, missed) | [#667](https://github.com/diykorey/fortuneteller-old/pull/667) |
| 2026-12-13 | Step 76, step 2: the oil expert's guesses join the day's five on the front page, signed on the card and in History in nine languages; a fresh reader read the card right | [#666](https://github.com/diykorey/fortuneteller-old/pull/666) |
| 2026-12-13 | Step 95: a country's stock market when it hosts the Olympics or the World Cup: no host's market did better or worse than its own usual over 23 to 27 votes or openings a span, as guessed; the Studies tab says so in nine languages | [#665](https://github.com/diykorey/fortuneteller-old/pull/665) |
| 2026-12-13 | CI runs the tests on all the runner's cores (pytest-xdist): the suite took about 26 minutes in one process; on 4 workers locally 10:54 against 24:31, all 1,537 passing | [#664](https://github.com/diykorey/fortuneteller-old/pull/664) |
| 2026-12-13 | Step 95, step 2: `follows --event hosting`; no cell answers, as guessed; a holiday is no hole in a long span (gap over 10 days); the price reader drops Yahoo's repeated bar | [#662](https://github.com/diykorey/fortuneteller-old/pull/662) |
| 2026-12-12 | Step 95, step 1: the host votes and openings, 96 rows from Wikipedia, every row checked against Olympedia, RSSSF or a report of the vote; each cell 23 to 27 events | [#661](https://github.com/diykorey/fortuneteller-old/pull/661) |
| 2026-12-12 | Step 94: a country's stock market after its team wins or loses: no cell holds walk-forward over 4,950 results tested, ice hockey's two answers on many games a day; the Studies tab says so in nine languages | [#657](https://github.com/diykorey/fortuneteller-old/pull/657) |
| 2026-12-12 | Step 100: the draft through a network outage: guesses it cannot publish kept on the laptop and published by the next run that reaches GitHub, retried every 15 minutes until 23:00 New York | [#655](https://github.com/diykorey/fortuneteller-old/pull/655) |
| 2026-12-12 | Step 96, row 4a: `fortuneteller languages` writes a day's guesses in eight more languages and checks them; the page and stats sub-page show them, else the English marked; two days run by hand, calls and minutes within their bars, the held-back bar missed | [#653](https://github.com/diykorey/fortuneteller-old/pull/653) |
| 2026-12-11 | Step 99: a light and dark switch on the page and its stats sub-page, the choice kept; the soft charcoal dark theme, the owner's choice; part 3 missed in Chinese | [#652](https://github.com/diykorey/fortuneteller-old/pull/652) |
| 2026-12-11 | Step 96, row 3c's fix: the Ukrainian *Cabbage hearts* is Качан капусти, the owner's word, after its fact sheet was found wrong | [#649](https://github.com/diykorey/fortuneteller-old/pull/649) |
| 2026-12-11 | Step 96, row 3c: the food basket's 165 lines as keyed parts, worded by the page in nine languages, 244 strings; the English unchanged; the nine readers passing, part 2, part 3 and the one-round bar missed | [#648](https://github.com/diykorey/fortuneteller-old/pull/648) |
| 2026-12-10 | Step 96, row 3b: the sayings and USDA lines as keyed parts, worded by the page in nine languages; the English unchanged; part 3 and the one-round bar missed, three names flagged at the last pass | [#646](https://github.com/diykorey/fortuneteller-old/pull/646) |
| 2026-12-10 | Step 96, row 3a: the Studies tab's own words, 52 strings, in nine languages; the English unchanged; part 2 and the nine readers missed, the flags standing with their reason | [#643](https://github.com/diykorey/fortuneteller-old/pull/643) |
| 2026-12-10 | Step 97: the page restyled for reading: two free typefaces from the site, every text at 7:1 in light and dark, nothing under 15 px, a light card ground, in nine languages; the blind readers' bar missed, the owner approved | [#640](https://github.com/diykorey/fortuneteller-old/pull/640) |
| 2026-12-09 | Step 96, row 2b: the stats sub-page in nine languages at `stats/<code>/`, worded by Python as the page words it (Babel); the English unchanged but the move's number format | [#638](https://github.com/diykorey/fortuneteller-old/pull/638) |
| 2026-12-09 | Step 96, row 2a: the stated forecasts' cards, the Stats tab's kinds and the day-by-day charts as facts and keys, worded by the page in nine languages; the English unchanged | [#635](https://github.com/diykorey/fortuneteller-old/pull/635) |
| 2026-12-09 | Step 98's spec: guesses from our studies, hockey losses and Florida landfalls, scored apart; built by 2027-04-30 | [#634](https://github.com/diykorey/fortuneteller-old/pull/634) |
| 2026-12-09 | Step 97's spec: the page restyled for reading, two free typefaces from the site, every text colour at 7:1 | [#633](https://github.com/diykorey/fortuneteller-old/pull/633) |
| 2026-12-09 | Step 96, row 1: the frame, every page string outside the studies and guesses in nine catalogs, written natively and fact-checked; chips hidden | [#632](https://github.com/diykorey/fortuneteller-old/pull/632) |
| 2026-12-09 | Step 94, step 2: the table, 15,213 team-games against their index the day after; no cell holds, ice hockey's two answer | [#629](https://github.com/diykorey/fortuneteller-old/pull/629) |
| 2026-12-09 | Step 96's spec: the page in nine languages, each written natively and fact-checked; revised after the egm review | [#628](https://github.com/diykorey/fortuneteller-old/pull/628), [#630](https://github.com/diykorey/fortuneteller-old/pull/630) |
| 2026-12-09 | Step 94, step 1: the sources, every set's games read in full against its stated count, checked by hand and against the NHL, MLB and FIBA | [#627](https://github.com/diykorey/fortuneteller-old/pull/627) |
| 2026-12-08 | Step 94's spec: a country's stock market after its team wins or loses | [#625](https://github.com/diykorey/fortuneteller-old/pull/625) |
| 2026-12-08 | Step 93, step 2: unemployment after layoff news on the Studies tab, under the US and All | [#622](https://github.com/diykorey/fortuneteller-old/pull/622) |
| 2026-12-08 | Step 93, step 1: `follows --event layoffs`, the unemployment rate after months of more Item 2.05 8-Ks than a year earlier, from a seed of 7,755 filings; no cell answers, recount equal | [#621](https://github.com/diykorey/fortuneteller-old/pull/621) |
| 2026-12-08 | Step 92, step 3: German pump prices today on the Studies tab, under Germany and All | [#618](https://github.com/diykorey/fortuneteller-old/pull/618) |
| 2026-12-08 | Step 92, step 2: the weekday release job reads German pump prices after the call, in a pull request of its own; its timeout 90 minutes | [#617](https://github.com/diykorey/fortuneteller-old/pull/617) |
| 2026-12-08 | Step 92, step 1: `fortuneteller pump-today`, today's median petrol and diesel near five German city centres from Tankerkönig; recount equal, 6 of 10 medians over 10 cents below the week-old Bulletin | [#616](https://github.com/diykorey/fortuneteller-old/pull/616) |
| 2026-12-08 | Step 91, step 2: German pump prices after OPEC+ on the Studies tab, under Germany and All | [#614](https://github.com/diykorey/fortuneteller-old/pull/614) |
| 2026-12-07 | Step 91, step 1: `follows --event opec --pump --country de`, Germany's weekly pump prices from the EU's Oil Bulletin; no cell answers, recount equal | [#612](https://github.com/diykorey/fortuneteller-old/pull/612) |
| 2026-12-07 | Step 90, step 3: orange juice and sugar after the news on the Studies tab, under the US and All | [#608](https://github.com/diykorey/fortuneteller-old/pull/608) |
| 2026-12-07 | Step 90, step 2: `fortuneteller follows --event softs`, 12 cells; orange juice up in the week after a Florida landfall (8 of 11), nothing else answers or holds; recount equal | [#607](https://github.com/diykorey/fortuneteller-old/pull/607) |
| 2026-12-07 | Step 90, step 1: the probe; Florida's orange forecasts, freezes and the sugar report pass, cocoa's forecasts are sold; Yahoo's three series roll on ICE's days | [#606](https://github.com/diykorey/fortuneteller-old/pull/606) |
| 2026-12-07 | Step 90's spec: cocoa, sugar and orange juice futures after Florida's orange forecasts, hurricanes and freezes and the crop reports, from the front month with roll spans left out | [#605](https://github.com/diykorey/fortuneteller-old/pull/605) |
| 2026-12-07 | Step 89, step 1: the probe; no free per-contract prices for cocoa, sugar or orange juice, the step stops as not buildable from free data | [#604](https://github.com/diykorey/fortuneteller-old/pull/604) |
| 2026-12-07 | Step 89's spec: cocoa, sugar and orange juice futures' seasons, opening with a probe for free per-contract prices | [#603](https://github.com/diykorey/fortuneteller-old/pull/603) |
| 2026-12-07 | Step 88, step 2: chocolate, sugar and orange juice on the Studies tab, under the US and All | [#602](https://github.com/diykorey/fortuneteller-old/pull/602) |
| 2026-12-07 | Step 88, step 1: `fortuneteller shop-after-world`, three pairs year by year; no pair holds (sugar 17 of 31 against *always up*'s 27, juice 21 of 33, chocolate too few); recount equal | [#601](https://github.com/diykorey/fortuneteller-old/pull/601) |
| 2026-12-07 | Step 88's spec: chocolate, sugar and orange juice, US shop prices after IMF world prices, each pair year by year against *always up* | [#600](https://github.com/diykorey/fortuneteller-old/pull/600) |
| 2026-12-07 | Step 87: Today a day at a time (four picks, every guess of the day behind Show more, older days by "Show forecasts from *date*"), each card naming its origin; the fixed sections on a new Studies tab | [#599](https://github.com/diykorey/fortuneteller-old/pull/599) |
| 2026-12-07 | Step 87's spec: Today as one list a day at a time (four picks, every ledger guess behind Show more, older days by a dated link), the fixed sections on a Studies tab; steps 88 to 90, chocolate, sugar and orange juice three ways, planned | [#598](https://github.com/diykorey/fortuneteller-old/pull/598) |
| 2026-12-06 | Step 86, step 2: the UK's energy price cap on the page's UK part, now and next, and when our guess of the next comes | [#594](https://github.com/diykorey/fortuneteller-old/pull/594) |
| 2026-12-06 | Step 86, step 1: the Ofgem cap's 26 periods in `data/seed/ofgem_cap.csv` and `fortuneteller ofgem`; the gas rule right on 22 of 25 announcements, *always up* 15; recount equal on 26 lines | [#593](https://github.com/diykorey/fortuneteller-old/pull/593) |
| 2026-12-06 | Step 85's page words made plainer after a fresh reader's gaps: what traders expected, the twelve cases, *changed very little*, why 1 in 100 | [#592](https://github.com/diykorey/fortuneteller-old/pull/592) |
| 2026-12-06 | Step 86's spec: the UK's Ofgem price cap on the page and *our guess* of its next direction from wholesale gas | [#591](https://github.com/diykorey/fortuneteller-old/pull/591) |
| 2026-12-06 | Step 85, step 2 and done: US pump prices after OPEC+ on the page's US part, saying the announcements did not tell where petrol and diesel went next | [#590](https://github.com/diykorey/fortuneteller-old/pull/590) |
| 2026-12-06 | Step 85, step 1: US pump prices after OPEC+ announcements, by `follows --event opec --pump`; no cell answers, diesel's week after *oil up* closest (chance 0.052); recount equal on 338 lines | [#589](https://github.com/diykorey/fortuneteller-old/pull/589) |
| 2026-12-06 | Step 85's spec: US pump prices after OPEC+ decisions, from the first reading after Brent's reaction close; fuel and heating split in three steps | [#588](https://github.com/diykorey/fortuneteller-old/pull/588) |
| 2026-12-06 | Step 84, step 2 and done: the mortgage rate after Fed decisions on the page's US part, saying the decisions did not tell where it went next | [#587](https://github.com/diykorey/fortuneteller-old/pull/587) |
| 2026-12-05 | Step 84, step 1: the 30-year mortgage rate after Fed decisions, by `follows --mortgage`; no kind and span gives an answer, holds over a week closest (chance 0.023); recount equal for all 276 decisions | [#583](https://github.com/diykorey/fortuneteller-old/pull/583) |
| 2026-12-05 | Step 84's spec: the 30-year mortgage rate after Fed decisions, counted in weekly readings from the first after each decision | [#582](https://github.com/diykorey/fortuneteller-old/pull/582) |
| 2026-12-05 | Step 83, step 3 and done: the five sayings on the page's US part, each with how often it came true against chance and its verdict | [#581](https://github.com/diykorey/fortuneteller-old/pull/581) |
| 2026-12-05 | Step 83, step 3 and done: the five sayings on the page's US part, each with how often it came true against chance and its verdict | [#581](https://github.com/diykorey/fortuneteller-old/pull/581) |
| 2026-12-05 | Step 83, steps 1 and 2: the five sayings graded on the S&P 500 since 1970 against their chance rate; none holds, the Santa Claus rally closest at 41 of 56 (p 0.0115); recount equal in every year, all 60 Super Bowl winners checked | [#580](https://github.com/diykorey/fortuneteller-old/pull/580) |
| 2026-12-05 | Step 83's spec: five old market sayings, graded each year against how often they would come true by chance | [#579](https://github.com/diykorey/fortuneteller-old/pull/579) |
| 2026-12-05 | Step 82's build and results: China's eleven kinds of food from NBS, each with the year's change and too few to forecast (most tested: fresh vegetables, 26 of 30); recount and hand check equal | [#578](https://github.com/diykorey/fortuneteller-old/pull/578) |
| 2026-12-05 | Step 82's spec: China's eleven kinds of food from NBS's new data platform, each NBS's change on a year before, no forecast until 30 spans are called | [#577](https://github.com/diykorey/fortuneteller-old/pull/577) |
| 2026-12-04 | Step 81's results: Open Prices gives Germany a shop price every month for 8 of 9 kinds, hand check clean, closable; Switzerland 1 of 9, the UK 0 of 37 with 3 of 5 hand-checked prices wrong | [#576](https://github.com/diykorey/fortuneteller-old/pull/576) |
| 2026-12-04 | Step 81's spec: Open Prices, shoppers' shop prices, probed for Germany's and Switzerland's kinds of food and the UK's products; a line needs a price each month from 2 shops, a country 5 lines and a clean hand check | [#575](https://github.com/diykorey/fortuneteller-old/pull/575) |
| 2026-12-04 | Step 80, step 3 and done: Stats, each kind's four counts by region beside a plain guess's, too few to judge under 30, the day-by-day charts moved in; all six bars pass | [#572](https://github.com/diykorey/fortuneteller-old/pull/572) |
| 2026-12-04 | Step 80, step 2: History from the ledger, by day (a file per day, loaded when opened) and by market (said, held, changed to), with what happened to each checked guess | [#571](https://github.com/diykorey/fortuneteller-old/pull/571) |
| 2026-12-04 | Step 80, step 1: the new page's region chips, three tabs and Today, four approved cards a region, This year below; widths pass at 390, 720 and 1280 px | [#570](https://github.com/diykorey/fortuneteller-old/pull/570) |
| 2026-12-04 | Step 80's spec: the new page, a row of regions and three tabs (Today, History, Stats), from the owner's approved mock-up | [#569](https://github.com/diykorey/fortuneteller-old/pull/569) |
| 2026-12-04 | Step 79's results: GDELT's daily news spikes find neither kind; OPEC+ 22 of 52 decisions found, 22 of 261 spikes right; tariffs 14 of 73, 14 of 116 | [#568](https://github.com/diykorey/fortuneteller-old/pull/568) |
| 2026-12-04 | Step 79's spec: GDELT's daily news spikes for OPEC+ and tariffs against the measured events' days; a kind found at 70% of events and 50% of spikes | [#566](https://github.com/diykorey/fortuneteller-old/pull/566) |
| 2026-12-04 | Step 78's results: DBnomics closes none of the three gaps; Germany has 60 products from 2015, China 11 kinds to 2026-02, nothing Swiss of its own; NBS's new data platform answers, eggs monthly 1995-01 to 2026-10 | [#565](https://github.com/diykorey/fortuneteller-old/pull/565) |
| 2026-12-04 | Step 78's spec: DBnomics probed for China's kinds of food, Germany's products and Switzerland's detail, each series judged by the yearly test's 30 called spans; nothing built | [#564](https://github.com/diykorey/fortuneteller-old/pull/564) |
| 2026-12-04 | Step 77, step 2: the fallback; a market Yahoo fails for keeps its closes and gains its second source's later closed days, the others still refreshed; `load-prices` names each and exits 0 | [#563](https://github.com/diykorey/fortuneteller-old/pull/563) |
| 2026-12-04 | Step 77, step 1: second sources checked against Yahoo's closes, `second-sources`; FRED's three, Nasdaq's eleven and Kraken's two pass, Frankfurter's five fail on the moment and on way flips | [#562](https://github.com/diykorey/fortuneteller-old/pull/562) |
| 2026-12-04 | Step 77's spec: second price sources (FRED, Nasdaq, Kraken, Frankfurter) checked against Yahoo's closes by way flips on release days, filling the days Yahoo fails; Stooq replaced by FRED and Nasdaq, the owner's choice; the order of steps 77 to 79 recorded | [#560](https://github.com/diykorey/fortuneteller-old/pull/560) |
| 2026-12-03 | Step 75, step 2: the USDA's forecasts for 2027 on the page's US part, each of the 22 food groups beside its two records, all food first; step 75 done | [#559](https://github.com/diykorey/fortuneteller-old/pull/559) |
| 2026-12-03 | Step 76, step 1: the oil expert built, a third evening guesser on Brent, US petrol and US energy companies, handed an oil brief (EIA's weekly stocks, closes, base rates, our oil tests, oil headlines) | [#558](https://github.com/diykorey/fortuneteller-old/pull/558) |
| 2026-12-03 | Step 75, step 1: the USDA's food forecasts graded, `usda-record`; old ranges held 69 of 440, the current method's intervals 444 of 498, its way right 22 of 128 where it differed from the plain guess | [#557](https://github.com/diykorey/fortuneteller-old/pull/557) |
| 2026-12-03 | Step 76's spec: the oil expert, a third evening guesser handed an oil brief, graded apart and signed on the page; the owner's choice | [#554](https://github.com/diykorey/fortuneteller-old/pull/554) |
| 2026-12-03 | Step 75's spec: the USDA's food forecasts a year ahead graded against the year's change, then shown on the page with their record; the owner's choice | [#553](https://github.com/diykorey/fortuneteller-old/pull/553) |
| 2026-12-03 | Step 65, step 3: USDA's Food Price Outlook found as CSV (ERS's monthly forecasts since 2003); its food plans not, their page refusing every way it was tried | [#552](https://github.com/diykorey/fortuneteller-old/pull/552) |
| 2026-12-03 | Step 59's results: the store compared (77 outputs the same), the first weekend's closes equal to Yahoo's, and the weekend's three crypto guesses starting from them | [#551](https://github.com/diykorey/fortuneteller-old/pull/551) |
| 2026-12-03 | Step 74, the owner's rewording: China's intro says "a year when the past had as many rises as falls gives no guess", which a fresh reader did not follow before | [#550](https://github.com/diykorey/fortuneteller-old/pull/550) |
| 2026-12-03 | Step 74: China's food basket on the page, one line too few to forecast, its change China's published one; recount, widths, a no-finance reader and the owner's approval | [#548](https://github.com/diykorey/fortuneteller-old/pull/548) |
| 2026-12-03 | Step 74's spec: China's food basket, the OECD's food index from 1993, no forecast before 2028, no kinds (NBS refuses automated requests) | [#547](https://github.com/diykorey/fortuneteller-old/pull/547) |
| 2026-12-02 | Step 73: Switzerland's food basket on the page, food and drinks holding up (47 of 65) and nine kinds without a forecast; recount, seam by hand, widths, a no-finance reader and the owner's approval | [#546](https://github.com/diykorey/fortuneteller-old/pull/546) |
| 2026-12-02 | Step 73's spec: Switzerland's food basket, the OECD's food and drinks from 1955 joined to Eurostat's, nine kinds from 2004, held to the country checklist | [#543](https://github.com/diykorey/fortuneteller-old/pull/543) |
| 2026-12-02 | Step 72: Germany's nine kinds of food from Eurostat on the page, each with the year's change and no forecast yet; recount, widths, a no-finance reader and the owner's approval pass | [#541](https://github.com/diykorey/fortuneteller-old/pull/541) |
| 2026-12-02 | Step 72's spec: Germany's nine kinds of food from Eurostat's HICP, from 1996, shown with the year's change and no forecast yet | [#539](https://github.com/diykorey/fortuneteller-old/pull/539) |
| 2026-12-02 | The food-basket checklist's row 16: a failed source tested for every country; the US (one food left out), the UK (one product) and Germany (left out whole) get their tests; Canada had one | [#538](https://github.com/diykorey/fortuneteller-old/pull/538) |
| 2026-12-02 | Step 71, step 1: Bloomberg's headlines of the last 24 hours in the news guesser's prompt (41 that day, counted apart from the code); its guesses kept as `news-2` | [#537](https://github.com/diykorey/fortuneteller-old/pull/537) |
| 2026-12-02 | Step 71's spec: Bloomberg's free headlines (Markets, Economics, Businessweek) for the evening's news guesser, its guesses kept as `news-2` | [#536](https://github.com/diykorey/fortuneteller-old/pull/536) |
| 2026-12-02 | The US food basket's three CPI lines say the year's change, not an index; each country's change matched by date, so a missing month (October 2025 in the US) is named, not skipped over | [#535](https://github.com/diykorey/fortuneteller-old/pull/535) |
| 2026-12-02 | The food-basket checklist: 15 features marked for the US, the UK, Canada and Germany, each gap with why; new countries fill it, new features add a row for all | [#534](https://github.com/diykorey/fortuneteller-old/pull/534) |
| 2026-12-02 | Step 69, step 2: the predictions page's Germany part, food in German shops as a whole forecast *up*; widths, a no-finance reader and the owner's approval pass | [#533](https://github.com/diykorey/fortuneteller-old/pull/533) |
| 2026-12-02 | Step 70, step 1: each day's proposal takes the day's five highest-ranked guesses, in five areas where it can, and the page folds the earlier open ones below; staying cards and tested forecasts no longer keep new guesses off | [#532](https://github.com/diykorey/fortuneteller-old/pull/532) |
| 2026-12-02 | Step 70's spec: five new guesses a day on the public page, in five areas where the day allows; the area rule no longer keeps new guesses off | [#531](https://github.com/diykorey/fortuneteller-old/pull/531) |
| 2026-12-02 | Step 69, step 1: German food joined from the OECD to the Bundesbank and tested. It holds *up*, right 56 of 66 (expected at least 75%), and the join passes 10 of 10; the OECD series read from the OECD itself, since FRED's older copy failed its check | [#530](https://github.com/diykorey/fortuneteller-old/pull/530) |
| 2026-12-02 | Step 68: Canada's indexes and shop prices asked apart, so a day StatCan holds back the prices' table (as on 2026-12-02) shows each line's 12-month change instead of losing Canada | [#529](https://github.com/diykorey/fortuneteller-old/pull/529) |
| 2026-12-02 | Step 69's spec: Germany's food basket, German food as a whole from 1956, joined from the OECD to the Bundesbank; the euro area skipped as too short, by the owner | [#528](https://github.com/diykorey/fortuneteller-old/pull/528) |
| 2026-12-02 | Step 68: the Canada part's intro explains CPI, which a no-finance reader did not know | [#527](https://github.com/diykorey/fortuneteller-old/pull/527) |
| 2026-12-02 | Step 68, step 2: the predictions page's Canada part. 22 foods and food bought in shops forecast, each with a shop price as an example or the last year's change, and the other 17 with why not; widths, a no-finance reader and the owner's approval pass | [#526](https://github.com/diykorey/fortuneteller-old/pull/526) |
| 2026-12-01 | Step 68, step 1: Canada's food basket tested. 22 of 39 foods hold *up* on their StatCan CPI index (expected 20 to 32), and food bought in shops holds *up*; every verdict and example price recounted from StatCan's full downloads | [#522](https://github.com/diykorey/fortuneteller-old/pull/522) |
| 2026-12-01 | Step 68's spec: Canada's food basket, each food tested on its own CPI index from StatCan, with a shop price beside it; the second of five countries | [#521](https://github.com/diykorey/fortuneteller-old/pull/521) |
| 2026-12-01 | Step 67, step 2: the predictions page's food basket split into a US part and a UK part; the UK part forecasts cheddar, gammon, rump steak and UK food prices overall, and says why the other 34 have no forecast | [#520](https://github.com/diykorey/fortuneteller-old/pull/520) |
| 2026-12-01 | Step 67, step 1: the UK's food basket tested. 10 of 29 older items hold *up* (against 0 to 5 expected), 23 of 37 fail their join to an ONS index (against 3 to 9), so cheddar, gammon and rump steak are forecast, and RPI food holds *up* | [#519](https://github.com/diykorey/fortuneteller-old/pull/519) |
| 2026-12-01 | Step 67's spec, the UK's food basket, by the owner: ONS's average prices of 37 foods, joined forward from January 2025 by their own CPI index where the two agree, and RPI food as the basket; products first for every country, one per pull request | [#518](https://github.com/diykorey/fortuneteller-old/pull/518) |
| 2026-12-01 | Step 65, step 2: the predictions page's *The food basket*, 55 lines with each item's latest price and its forecast a year ahead or why none; 4 forecasts (potato chips and CPI's three food indexes, *up*); read right by a no-finance reader; approved by the owner | [#517](https://github.com/diykorey/fortuneteller-old/pull/517) |
| 2026-12-01 | Step 66 done: the published stats page's *Day by day* passes at 390 and 1280 px, light and dark, for all five kinds; step 21: the first evening after the stores were made equal, the runner's `score.txt` and `trigger-log.csv` equal the laptop's byte for byte | [#516](https://github.com/diykorey/fortuneteller-old/pull/516) |
| 2026-11-30 | Step 66, step 2: the day-by-day words, after two no-finance readers read a bar and a dot right; each kind says what it is, void is "could not be judged fairly", the second chart is by the day the outcome was known; approved by the owner | [#513](https://github.com/diykorey/fortuneteller-old/pull/513) |
| 2026-11-30 | Step 66, step 1: the stats page's *Day by day*, two inline SVG charts per kind (by the day made: came true, did not, still waiting; by the day decided: that day's share and so far), a switch between the five kinds, the numbers in a table; the counts equal the files for every kind | [#512](https://github.com/diykorey/fortuneteller-old/pull/512) |
| 2026-11-30 | Step 66's spec, day by day, by the owner: the stats page's two charts per kind of prediction, by the day made and the day decided, kinds never mixed; goldfish review 9 findings, 8 fixed | [#511](https://github.com/diykorey/fortuneteller-old/pull/511) |
| 2026-11-30 | Step 65, step 1: the food basket tested. 52 BLS items and CPI's three food indexes from FRED, over the year with missing months left out; 1 of the 32 items with enough years holds (potato chips, *up*, 29 of 41), against 15 to 25 expected; the three indexes hold *up*; forecasts kept in `basket.csv` | [#509](https://github.com/diykorey/fortuneteller-old/pull/509) |
| 2026-11-30 | Step 65's spec, the food basket, by the owner: BLS's average prices of 52 foods and drinks and CPI's three food indexes from FRED, each tested over the year and stated where it holds; the item list committed; goldfish review 9 findings, 9 fixed | [#508](https://github.com/diykorey/fortuneteller-old/pull/508) |
| 2026-11-30 | Step 21, by the owner: the fallback. The runner's 08:45 watch opens `calls-runner-DAY` with the rows the laptop has not logged, merged when every row is silent; the laptop's late `live` skips that day | [#507](https://github.com/diykorey/fortuneteller-old/pull/507) |
| 2026-11-30 | Step 21, by the owner after the shadow's second fail: the runner's store replaced with the laptop's, whose Nasdaq cache alone had #465's 324 days asked again; the shadow runs again from claims 2026-12-03 and the jobs report 2026-12-04 | [#506](https://github.com/diykorey/fortuneteller-old/pull/506) |
| 2026-11-30 | Step 21's shadow day of 2026-11-25 written: on time and the same rows, but *the same evening* fails, one line of `score.txt` (claims' XLU replay) differing between the stores; the second fail. The runner's evening waits up to 45 minutes for the laptop's score pull request, and an open triggers pull request no longer holds it | [#505](https://github.com/diykorey/fortuneteller-old/pull/505) |
| 2026-11-30 | Step 23's second week's row: 45 unique visitors in the week of the first LinkedIn post (2026-11-23), which has 3 reactions; each LinkedIn export committed in `linkedin/`, its counts in `be-seen-posts.csv` and its viewers in `be-seen-viewers.csv`, by `scripts/linkedin_stats.py` | [#504](https://github.com/diykorey/fortuneteller-old/pull/504) |
| 2026-11-30 | Step 33's refresh of 2026-11-30: no member reported in Thanksgiving week, the seed unchanged; the SEC's older filing pages fetched again each refresh, as their regrouping had dropped three old reports' 8-Ks | [#501](https://github.com/diykorey/fortuneteller-old/pull/501) |
| 2026-11-29 | Step 58's Results of 11-25 and 11-28: drafts on time; Wednesday's evening held by an open triggers' pull request, Saturday's graded nothing and wrote the pages; the page after 18:30 on every evening (18:34 to 18:39); no proposal opened when it matched the page (#481, amended); the notifications and the 18:00 merge not yet seen | [#499](https://github.com/diykorey/fortuneteller-old/pull/499) |
| 2026-11-28 | Step 64's Results: producer prices, housing starts, durable goods, job openings and Michigan sentiment alone (141, 144, 146, 122 and 108 releases); nothing holds walk-forward, every flow's answers within chance; producer prices' and job openings' days do not move the 2-year and 5-year yields, against the expected outcome | [#496](https://github.com/diykorey/fortuneteller-old/pull/496) |
| 2026-11-28 | Step 64, step 5: Michigan consumer sentiment (`umich`) from TradingView, 142 releases at 10:00 New York, 108 alone in some market (29 above, 44 as expected, 35 below), a new `Consumer sentiment survey` event type; the others' headers 141, 144, 146 and 122; nothing else moved; three releases equal to Michigan's preliminary reading; the rebuild at 1,160 s | [#494](https://github.com/diykorey/fortuneteller-old/pull/494) |
| 2026-11-28 | Step 64, step 4: job openings (`jolts`) from TradingView, 148 releases at 10:00 New York, 123 alone in some market (46 above, 48 as expected, 29 below), a new `Job openings` event type; the other three's headers unchanged; nothing else moved; three releases equal to the BLS's first release; the rebuild at 1,135 s | [#493](https://github.com/diykorey/fortuneteller-old/pull/493) |
| 2026-11-28 | Step 64, step 3: durable goods orders (`durable`) from TradingView, 165 releases, 146 alone in some market (57 above, 52 as expected, 37 below), a new `Durable goods orders` event type; `housing`'s header 149; nothing else moved; three releases equal to the Census Bureau's advance report; the rebuild at 1,112 s | [#492](https://github.com/diykorey/fortuneteller-old/pull/492) |
| 2026-11-28 | Step 64, step 2: housing starts (`housing`) from TradingView, 155 releases, 150 alone in some market (44 above, 51 as expected, 55 below), read in millions though TradingView mixes thousands and millions to 2017, *above* from 0.039 m; `ppi`'s header 146; nothing else moved; three releases equal to the Census Bureau's first release; the rebuild at 1,086 s | [#491](https://github.com/diykorey/fortuneteller-old/pull/491) |
| 2026-11-28 | Step 64, step 1: producer prices (`ppi`) from TradingView, 162 releases, 147 alone in some market (67 above, 20 as expected, 60 below), a new `Producer prices` event type; nothing else moved; three releases equal to the BLS's first release; the rebuild at 1,051 s | [#490](https://github.com/diykorey/fortuneteller-old/pull/490) |
| 2026-11-28 | Step 64's spec: producer prices, housing starts, durable goods, job openings and Michigan sentiment from TradingView, each against its forecast, as lesser flows; nothing expected to hold | [#489](https://github.com/diykorey/fortuneteller-old/pull/489) |
| 2026-11-27 | Step 63's Results: the 2-year yield holds walk-forward after a jobs report above the forecast (69 of 105) and after ISM above it (36 of 49); the jobs report's called live; retail sales and CPI give none, against the expected outcome | [#487](https://github.com/diykorey/fortuneteller-old/pull/487) |
| 2026-11-27 | Step 63, step 1: the 2-year yield stored from FRED's `DGS2` (12,617 closes, equal to FRED's), signed as the 10-year, in every flow; nothing else moved; the evening job's limit from 40 to 60 minutes, the rebuild at 1,069 s | [#485](https://github.com/diykorey/fortuneteller-old/pull/485) |
| 2026-11-27 | Step 63's spec: the US 2-year Treasury yield from FRED's `DGS2`, signed as the 10-year, against every flow; the 5-year's numbers before it are the yardstick | [#484](https://github.com/diykorey/fortuneteller-old/pull/484) |
| 2026-11-27 | Step 61's Results: the published page shows 8 cards, one per area, no sideways scroll at 420 and 1,280 pixels; the expected outcome right | [#482](https://github.com/diykorey/fortuneteller-old/pull/482) |
| 2026-11-27 | Step 62's news scan: each market's own name beside its plain one, and a market named as we name it gets our symbol; the first run left the S&P 500 untracked on three days | [#483](https://github.com/diykorey/fortuneteller-old/pull/483) |
| 2026-11-26 | The front page's cards that stay keep the page's order, so a day that changes no card proposes nothing; #478 had moved one card and changed nothing else | [#481](https://github.com/diykorey/fortuneteller-old/pull/481) |
| 2026-11-26 | Step 62 built: `fortuneteller big-moves`, run by the evening after the prices; each of the last five weekdays' big moves checked against our rows and explained, the news scanned for each day, both files with the pages | [#479](https://github.com/diykorey/fortuneteller-old/pull/479) |
| 2026-11-26 | Step 62's spec: each weekday's big moves in our markets checked against our calls and guesses and explained from the news; the news scanned for big moves in markets we do not track; December read in January | [#476](https://github.com/diykorey/fortuneteller-old/pull/476) |
| 2026-11-26 | Step 55's hand check: the first three grounded guesses' base rates counted from the stored closes with *n* on a calendar (0.5422, 0.6362, 0.4147), each equal to the stored one | [#475](https://github.com/diykorey/fortuneteller-old/pull/475) |
| 2026-11-26 | An open triggers' pull request no longer holds the evening's load, score and page; #457 had held the run of 2026-11-26 | [#474](https://github.com/diykorey/fortuneteller-old/pull/474) |
| 2026-11-26 | Step 59 built: bitcoin's and ether's weekend closes stored (1,272 and 944 bars), read only to grade guesses; a crypto guess made at a weekend from 2026-11-28 starts from that weekend's close and counts; every measured output the same on the compared store | [#473](https://github.com/diykorey/fortuneteller-old/pull/473) |
| 2026-11-25 | Step 59's spec: bitcoin's and ether's weekend closes kept from Yahoo, read only to grade guesses; a crypto guess made at a weekend starts from that weekend's close and counts; nothing measured changes | [#472](https://github.com/diykorey/fortuneteller-old/pull/472) |
| 2026-11-25 | Step 58 built: the guesses drafted at 14:00 New York with a notification, a reminder at 16:00, the evening publishing the day's front pull request once 3 hours old, every day; `fortuneteller approve`; weekend guesses in no record | [#469](https://github.com/diykorey/fortuneteller-old/pull/469) |
| 2026-11-25 | Step 58's spec: guesses drafted at 14:00 New York, a reminder at 16:00, published at 18:00 as they stand, every day; `fortuneteller approve` | [#468](https://github.com/diykorey/fortuneteller-old/pull/468) |
| 2026-11-25 | Step 57's Results: every bullet of the expected outcome marked; R9's *under 10 cells* wrong (2,140), R3 and R4 right; R1, R5, R6, R7 and R11 right by their tests only; the answers that hold 9 to 8 | [#466](https://github.com/diykorey/fortuneteller-old/pull/466) |
| 2026-11-25 | Nasdaq's 324 cached refusals asked again, all answered: 39 jobless-claims expected values changed, 1 added and 7 left the table, as Nasdaq and TradingView disagree; no answer that holds moved | [#465](https://github.com/diykorey/fortuneteller-old/pull/465) |
| 2026-11-25 | Step 61 built: the front page holds one card per area with no cap of five; the proposal adds a guess in each area no card holds, and a staying card past its last day frees its area | [#464](https://github.com/diykorey/fortuneteller-old/pull/464) |
| 2026-11-25 | Step 61 planned: one front-page card per area, as the owner chose, after step 57; the page's five cards were full to 2026-12-04 | [#462](https://github.com/diykorey/fortuneteller-old/pull/462) |
| 2026-11-25 | Step 57, R4: a release is shared in a market when another flow's event reaches that market at the same close, not on the same calendar date; `raw-move`, the links, `follows` and triggers leave out each market's own. US releases in US markets change side 0.7 in 100; China's flows keep far more releases (the survey 59 to 175), alone in Shanghai when a US release came the same date. No answer that holds changes; 29 `raw-move` verdicts in ten lesser flows and 26 *Ask* answers move, none holding | [#461](https://github.com/diykorey/fortuneteller-old/pull/461) |
| 2026-11-25 | Step 57, R9, as the owner chose: a move in basis points is rounded to six decimals, and a move of exactly the "about the same" cut counts as about the same in every market. On a copy of the store, 2,140 of *Ask*'s 5,913 cells change their counts and 10 their answer or verdict, none of them holding; the 9 answers that hold still do; one `raw-move` verdict, T5YIE on US-ISM days, goes from *moves* to *unclear* | [#460](https://github.com/diykorey/fortuneteller-old/pull/460) |
| 2026-11-24 | Step 57, R5's store, as the owner chose: the jobs keep the shared store; each job command waits up to 30 minutes for a store another process holds, then stops with one line naming it, as any command does at once outside the jobs. Polymarket's busiest markets added as step 60, after the gate; step 58's draft printed both by a command and in the session | [#459](https://github.com/diykorey/fortuneteller-old/pull/459) |
| 2026-11-24 | Step 57, R3: OPEC's cells are judged only from each market's first close at or after Brent's reaction close, in `follows`, *Ask*, the walk-forward and a live trigger's answer; the run from the close before prints marked *not judged*, and the kind cell retires. Gasoline's day after *oil up*, OPEC's one answer that held, no longer does; no other flow changes | [#455](https://github.com/diykorey/fortuneteller-old/pull/455) |
| 2026-11-24 | Step 57, R10: TradingView's forecast, where it fills in for Nasdaq's, is refused and named when over 20 times the actual or under a twentieth of it; on a copy of the store none of the 330 it fills in (all jobless claims) is refused | [#454](https://github.com/diykorey/fortuneteller-old/pull/454) |
| 2026-11-24 | Step 57, R8: the call log is appended under a lock on it, after reading it again, and a call whose flow, day and market it holds is left out; `score` keeps one row per day and market, the earliest logged. The log holds no duplicate, so no score changes | [#453](https://github.com/diykorey/fortuneteller-old/pull/453) |
| 2026-11-24 | Step 57, R2: `load-releases` removes an event whose date was corrected (a new one of its flow given within 7 days), with its observations and surprises; one a source stops listing is kept. On a copy of the store none was removed; TradingView's current quarter was found to list no speeches | [#452](https://github.com/diykorey/fortuneteller-old/pull/452) |
| 2026-11-24 | Step 57, R1: a reply is cached only once it is sound (TradingView's `ok`, a Nasdaq day's data or its "No record found", a Fed page not empty), written beside its place and moved in; the 324 Nasdaq vendor errors already cached are left and listed in Precision | [#451](https://github.com/diykorey/fortuneteller-old/pull/451) |
| 2026-11-24 | Step 57, R5, part 1: the jobs start `scripts/job-start.sh`, which runs `release-day.sh` from the job's own worktree at `origin/main`, copied out under the job's lock, never the development checkout's; the store's part waits for the owner | [#450](https://github.com/diykorey/fortuneteller-old/pull/450) |
| 2026-11-24 | Sources by country surveyed: official release calendars, data and news feeds for the US, the euro area, Germany, France, the UK, Switzerland, Japan, China and Canada, each fetched; no republishable free consensus found; GDELT the one multi-country news source whose terms allow reuse | [#447](https://github.com/diykorey/fortuneteller-old/pull/447) |
| 2026-11-24 | Step 57, R11 corrected: on an evening with the log changed, the switch to main for the triggers put back main's `front-next.csv` before tonight's was kept aside, so the front pull request proposed nothing (2026-11-23's fault, brought back by #446); tonight's is now kept before the switch, and the test checks the front pull request | [#449](https://github.com/diykorey/fortuneteller-old/pull/449) |
| 2026-11-24 | Step 57, R6: the evening unit loads no `.env`; the model `guess` starts gets web search alone (none for the review), none of the user's settings, hooks or servers, `PATH` and `HOME` alone, and an empty folder | [#448](https://github.com/diykorey/fortuneteller-old/pull/448) |
| 2026-11-24 | Step 57, R11: on an evening with nothing scored, the pages and the guess ledger go in a pull request merged on passing checks, the triggers' log in one of its own; the script tested end to end against a local origin with `gh`, `uv` and `git push` stood in | [#446](https://github.com/diykorey/fortuneteller-old/pull/446) |
| 2026-11-24 | Step 57, R7: a guess with a field not text (a list, a number) is dropped with its reason, and a `TypeError` keeps the evening's rows, so one bad answer no longer loses the evening's grades and guesses | [#445](https://github.com/diykorey/fortuneteller-old/pull/445) |
| 2026-11-24 | Step 57: the technical review's required fixes, the spec | [#444](https://github.com/diykorey/fortuneteller-old/pull/444) |
| 2026-11-24 | Step 56, step 5: the results; two outcomes wrong as first written: a guess made at a weekend now starts Monday, ten base rates recomputed by a weekday, and a card leaves the page at its end date, not its grade; step 3's page data byte for byte the same; a reader with no financial training explained each card back | [#443](https://github.com/diykorey/fortuneteller-old/pull/443) |
| 2026-11-24 | Step 56, step 4: the earnings seeds without Nasdaq's EPS, forecast and surprise, kept in the local cache; every earnings output and the scoreboard byte for byte the same | [#442](https://github.com/diykorey/fortuneteller-old/pull/442) |
| 2026-11-24 | Step 56, step 3: the page's words, approved by the owner: *the usual way*, counts instead of tenths, the guess card's own look, the day-of-news note, "The maker has no money in any market shown"; the three cards name November 23 | [#441](https://github.com/diykorey/fortuneteller-old/pull/441) |
| 2026-11-24 | Step 56, step 2: a shown card stays until graded or is marked withdrawn; the front page's own tally; #434's lost words traced to a stale copy and fixed | [#440](https://github.com/diykorey/fortuneteller-old/pull/440) |
| 2026-11-24 | Step 56, step 1: each guess graded from its market's first close after it was made; hand-made guesses in no guesser's record; no single companies | [#439](https://github.com/diykorey/fortuneteller-old/pull/439) |
| 2026-11-24 | Step 56: what the page claims, corrected, the spec | [#438](https://github.com/diykorey/fortuneteller-old/pull/438) |
| 2026-11-24 | Step 54, step 4: Switzerland's results; nothing holds walk-forward, the SNB's and inflation's answers below chance in both runs, the franc and the SMI *can't say* on the day after every kind judged; the franc's moves 1.88 times usual on the SNB's days alone | [#436](https://github.com/diykorey/fortuneteller-old/pull/436) |
| 2026-11-24 | Step 54, step 3: Switzerland's CPI as the lesser flow `chcpi`, `follows`, triggers and the page's *Ask*; from 0.1pp against TradingView's forecast; the expected 152 releases alone, every other flow unchanged | [#435](https://github.com/diykorey/fortuneteller-old/pull/435) |
| 2026-11-23 | Step 54, step 2: the SNB's flow, `follows --event snb`, `snb` triggers and the page's *Ask*; kinds from the Bank's history, the six unscheduled cuts added, 2015-01-15 a cut and 2015-03-19 a hold; the expected 80 decisions, every other flow unchanged | [#432](https://github.com/diykorey/fortuneteller-old/pull/432) |
| 2026-11-23 | Step 54, step 1: the franc and the SMI as markets, unsigned, the SMI's close checked against SIX's; `snb-changes.csv`, the SNB's 19 changes since 2008, every month equal to its monthly series, the unscheduled moves' hours from news reports (amended, the releases giving none); Switzerland in `countries.csv`; every existing `raw-move`, `follows`, scoreboard and *Ask* row unchanged | [#431](https://github.com/diykorey/fortuneteller-old/pull/431) |
| 2026-11-23 | Step 53, step 5: China's results; nothing holds walk-forward, each flow's answers below chance in both runs, Shanghai's stocks *can't say* after every report, the yuan weaker on the day exports miss from the close before (25 of 42), too few to replay; step 3's count of output's answers corrected | [#429](https://github.com/diykorey/fortuneteller-old/pull/429) |
| 2026-11-23 | Step 53, step 4: China's exports as `cntrade` (from 2.3pp), a lesser flow with `follows`, triggers and the page's *Ask*, and `Trade data` in `event_types.csv`; its kind the exports', not the imports'; 127 releases alone and inflation's 116, each header the one written before step 1; every other flow unchanged | [#428](https://github.com/diykorey/fortuneteller-old/pull/428) |
| 2026-11-23 | Step 53, step 3: China's NBS factory survey as `cnpmi` (from 0.2 points) and its industrial production as `cnip` (from 0.3pp), lesser flows with `follows`, triggers and the page's *Ask*; each kind its named report's, not its companion's; the survey's expected header amended before its table was read, the hand count having left out the euro area's flash inflation; 59 and 110 releases alone, inflation's 132; every other flow unchanged | [#427](https://github.com/diykorey/fortuneteller-old/pull/427) |
| 2026-11-23 | Step 53, step 2: China's CPI as the lesser flow `cncpi`, `follows --event cncpi`, `cncpi` triggers and the page's *Ask*; its kind the CPI against TradingView's forecast from 0.1, not the PPI of the same minute; its days alone read on the weekday it reacts on; 148 releases alone, every other flow unchanged | [#425](https://github.com/diykorey/fortuneteller-old/pull/425) |
| 2026-11-23 | Step 53, step 1: the yuan and the Shanghai Composite as markets, unsigned; the yuan from FRED's noon New York rate (`DEXCHUS`), kept from the peg's end, 2010-06-21, after Yahoo's `CNY=X` proved to stamp the day before's; Shanghai's close checked against the exchange's; every existing `raw-move`, `follows` and scoreboard row unchanged | [#424](https://github.com/diykorey/fortuneteller-old/pull/424) |
| 2026-11-23 | Step 46, steps 1 and 2: every source asked again after a 5xx, a timeout or a broken connection, at 30 and 90 s, 300 s a process at most, a 4xx never; `unlogged` and `unstarted`, run by the runner's morning and the laptop's evening, each opening an issue for what was missed; the incidents of 2026-11-17 and 2026-11-19 replayed on their real rows and runs | [#418](https://github.com/diykorey/fortuneteller-old/pull/418) |
| 2026-11-23 | Step 52, step 4: Canada's results; nothing holds walk-forward, the BoC's answers from the close before above chance plus 2, the Canadian dollar stronger on the day of a hike, too few to replay; Toronto's long run not measured | [#417](https://github.com/diykorey/fortuneteller-old/pull/417) |
| 2026-11-23 | Step 33, step 2: the first earnings refresh, LAST 2026-11-20; one new report, Walmart's of 2026-11-19, *as expected*; no line removed, the hand check against Yahoo passed, every stored id equals the seed's, no answer or verdict changed | [#416](https://github.com/diykorey/fortuneteller-old/pull/416) |
| 2026-11-23 | Step 23: the first week's row, 2026-11-16 to 2026-11-22: 8 unique visitors, no post | [#415](https://github.com/diykorey/fortuneteller-old/pull/415) |
| 2026-11-22 | Step 52, step 3: Canada's CPI as the lesser flow `cacpi`, `follows --event cacpi`, `cacpi` triggers and the page's *Ask*; its kind the actual less TradingView's forecast, from 0.1; its table on its 189 days alone; every other flow unchanged | [#414](https://github.com/diykorey/fortuneteller-old/pull/414) |
| 2026-11-22 | Step 52, step 2: the Bank of Canada's flow, `follows --event boc`, `boc` triggers and the page's *Ask*; kinds from the Bank's changes, 2008-10-08 added, 2020-03-13 a cut and the rateless days of 2012 and 2013 holds; the expected 153 decisions, every other flow unchanged | [#413](https://github.com/diykorey/fortuneteller-old/pull/413) |
| 2026-11-22 | Step 52, step 1: the Canadian dollar and Toronto's S&P/TSX as markets, unsigned; the Bank of Canada's target rate changes since 2008 as a seed; every existing row unchanged | [#412](https://github.com/diykorey/fortuneteller-old/pull/412) |
| 2026-11-22 | One card per area on the front page (eight areas); the date badge wraps on a narrow phone, checked at 300 pixels | [#410](https://github.com/diykorey/fortuneteller-old/pull/410) |
| 2026-11-22 | The scoreboard in the bright cards' design, with a link back to the predictions page; only the styles changed | [#409](https://github.com/diykorey/fortuneteller-old/pull/409) |
| 2026-11-22 | The site's bare address opens the predictions page instead of the scoreboard | [#408](https://github.com/diykorey/fortuneteller-old/pull/408) |
| 2026-11-22 | Step 51: the front page's guesses wait for the owner; each evening's proposal goes into a pull request of its own, reworded or removed and published when merged; the market, direction, dates and link are locked by a test; the page reads `front.csv` | [#407](https://github.com/diykorey/fortuneteller-old/pull/407) |
| 2026-11-22 | The predictions page as bright cards (option A of five): market icons, a big Up or Down by its date, days left, one line of why; the stats page matches | [#406](https://github.com/diykorey/fortuneteller-old/pull/406) |
| 2026-11-22 | Step 50: the guess ledger; up to 50 guesses an evening with end date, reasoning, tag and confidence, graded by the closes, reviewed by the model, learned from in monthly numbered lessons; a stats page of every guess; the first evening kept 10 | [#405](https://github.com/diykorey/fortuneteller-old/pull/405) |
| 2026-11-22 | Step 49: our guesses; the predictions page drops its *if* cards and shows the three tested forecasts, then the Subscription LLM's guesses from the day's news, headed *Our guess*, linked to their news, kept before their span and scored apart; the first two: tech stocks down over the week, gold down over the month | [#404](https://github.com/diykorey/fortuneteller-old/pull/404) |
| 2026-11-21 | Step 48: stated forecasts on the predictions page; 5 of 29 long-run pairs hold walk-forward, all *up* (the S&P 500 and the Nasdaq at a month and a year, US home prices at a year), none for tomorrow; three stated and kept in `forecasts.csv`, graded when their span ends; no after-news forecast qualifies yet | [#403](https://github.com/diykorey/fortuneteller-old/pull/403) |
| 2026-11-21 | Step 47's cards in plain words for a reader without financial training: no codes, *falls behind the average big US stock*, the record as held and failed counts across many companies, *not forecasts* first | [#402](https://github.com/diykorey/fortuneteller-old/pull/402) |
| 2026-11-21 | Steps 45 and 47 published: the S&P 500's frozen groups on *Ask* (the answers that hold go from 7 to 9) and its reports ahead; the page *Fortuneteller predicts* at `/predicts/` | [#401](https://github.com/diykorey/fortuneteller-old/pull/401) |
| 2026-11-21 | Free sources of US economic statistics surveyed; the Cleveland Fed nowcast and the Philadelphia Fed survey queued after the gate; Inkling 2 Mini added to the backlog's local models | [#399](https://github.com/diykorey/fortuneteller-old/pull/399) |
| 2026-11-21 | Step 43: good or bad, read from the filing; the Subscription LLM scored 400 S&P 500 members' 8-Ks of 2020 to 2025 for shareholders; the score's sign did not say which way the shares moved (bad 27 of 43, p 0.06); nothing answers or holds | [#397](https://github.com/diykorey/fortuneteller-old/pull/397) |
| 2026-11-21 | Step 42: who a macro event hits, exposure scores; the Subscription LLM scored 426 S&P 500 members' 2019 10-Ks on oil, rates and consumer spending; only oil on OPEC+ *oil down* answers, within chance and near the kind, and no score beats its industry | [#396](https://github.com/diykorey/fortuneteller-old/pull/396) |
| 2026-11-21 | Step 41: hypotheses from an expert reader; 40 rules from the record to 2019, tested on 2020 onward: 5 pass, 2 hold, all restatements; no condition added | PR #395 |
| 2026-11-21 | Step 40: big moves and the news filed with them; the 8-K items against S&P 500 members' big moves, and 40 unfiled big moves read by hand | PR #394 |
| 2026-11-20 | Step 39: an exact meet (Nasdaq's `N/A`) read as *as expected*; 119 Dow and 1,685 S&P 500 reports added | PR #392 |
| 2026-11-20 | Step 38 ended at step 1: no CEO who stayed in the members' 8-Ks; the kind stays parked | PR #391 |
| 2026-11-20 | Step 37 results: a split announced alone, *up* on the day and holding (33 of 51); in an earnings release *can't say* | PR #390 |
| 2026-11-20 | Step 37, steps 1 and 2: 105 S&P 500 members' forward splits from 2011, dated by their first public news (24 by hand), and the `splits` flow; the spec goldfish-reviewed; the Results to follow | PR #389 |
| 2026-11-20 | Step 36: earnings beyond the Dow, 24,298 S&P 500 members' reports from 2011; a miss's day *down* and holding (2,506 of 3,798); the spec goldfish-reviewed | PR #388 |
| 2026-11-20 | Step 35: S&P 500 additions, 191 from 2007, 143 kept; the day *up* (85 of 135 that moved) but not holding walk-forward; the spec goldfish-reviewed | PR #387 |
| 2026-11-20 | Step 34, step 2 set up: two members' reports to 2026-12-31, so the speed's window runs to the gate; the asks from the crontab | PR #386 |
| 2026-11-20 | Step 34, step 1: Yahoo's earnings kind is Nasdaq's on 102 of 110 reports (92.7%); its EPS differs on 20 | PR #385 |
| 2026-11-20 | Step 34 spec: a same-day source for earnings, Yahoo measured against Nasdaq before any call | PR #384 |
| 2026-11-20 | The owner's answers to the zoom-out: phase 5 goes on; the evening's score pull request merges itself once its checks pass; a same-day earnings source to be looked for; the out/hole column documented | PR #383 |
| 2026-11-20 | The walk-forward's base grown one move at a time: the scoreboard's CPU time 7m41s → 5m08s, its output byte for byte the same | PR #382 |
| 2026-11-20 | Step 33, step 1: step 31's scripts take the last day and fetch the recent pages again; the spec, goldfish-reviewed | PR #381 |
| 2026-11-20 | Step 23: the page asks first, before the week ahead, and `#ask/FLOW/KIND` links open on a kind | PR #380 |
| 2026-11-20 | The first monthly zoom-out: findings in Decisions; roadmap rows 21 and 23, the Later list and status' *Next* brought up to date | PR #379 |
| 2026-11-20 | Step 32 results: the published page answers the three earnings kinds; all 2,988 cells of 15 flows equal `follows`, three period marks, seven holds; the expected outcome right on every count | PR #376 |
| 2026-11-20 | Step 23: the page carries a link preview (description, Open Graph tags, a 1200 by 627 card quoting a miss's day), so a post's link shows more than an address | PR #377 |
| 2026-11-20 | Step 29 results: the published page answers the 12 kinds of OPEC+, the BoE, the BoJ, violent acts, hacks, landfalls and floods, 1,116 cells each equal to `follows`; the expected outcome right; seven holds on the page with step 32's earnings | PR #375 |
| 2026-11-19 | Step 32, step 1: the page's ask answers the earnings (9 cells, three holds), every cell carries the placebo's mark (3 marked), `load-prices` loads the companies' closes | PR #370 |
| 2026-11-19 | Step 31 results: from the close before, a Dow member's shares fall behind the S&P 500 after a miss or an in-line report and run ahead over the week and month after a beat; a miss's day and week and an in-line report's day hold walk-forward; the expected outcome wrong on six counts, the in-line reports above all | PR #368 |
| 2026-11-19 | `follows`' walk-forward over a company's reports builds each chance one event at a time: `follows --event earnings` 11 min 16 s → 59 s, every output byte-identical (both runs of the earnings and the CEO flow compared) | PR #367 |
| 2026-11-19 | Step 30 results: nothing follows a flood; 39 floods, one answer a run, within chance; the expected outcome right | PR #360 |
| 2026-11-19 | Step 22, step 5: the published page answers every kind, none left out, with exactly the three expected holds; step 22 done | PR #355 |
| 2026-11-18 | Step 28 results: fuel, energy stocks, corn, soybeans and Allstate *can't say* after a hurricane landfall; wheat *about the same* on the day from the reaction close, the one miss of the expected outcome; two answers in all, within chance | PR #354 |
| 2026-11-18 | Step 28, step 2: the `weather` flow (code 32, lesser), `follows --event weather` and `weather` triggers; header as expected | PR #352 |
| 2026-11-18 | Step 28, step 1: Allstate as a market, unsigned; HURDAT2's 79 first US hurricane landfalls since 1970 as the seed | PR #351 |
| 2026-11-18 | Spec: step 28, what follows a hurricane's first US landfall (NOAA's HURDAT2, 79 storms 1970 to 2024), Allstate added as a market; roadmap row 28 amended to landfalls | PR #350 |
| 2026-11-18 | Step 27 results: bitcoin, ether and Coinbase *can't say* after a crypto hack on every span; one answer in all, within chance; the expected outcome held but for the week's counts | PR #349 |
| 2026-11-18 | Step 27, step 2: the `crypto` flow (code 31, lesser), `follows --event crypto` and `crypto` triggers; header as expected | PR #348 |
| 2026-11-18 | Step 27, step 1: ether and Coinbase as markets, unsigned; DefiLlama's 44 hacks of $100 million or more as the seed; a market with no days in a flow's span gets a *too few* row | PR #347 |
| 2026-11-18 | Fix: the World row's note quoted in `countries.csv`; its comma broke the seed load and CI since #343 | PR #346 |
| 2026-11-18 | Spec: step 27, what follows a crypto hack of $100 million or more (DefiLlama's list, 44 hacks 2014 to 2026), ether and Coinbase added as markets; roadmap row 27 amended to hacks | PR #345 |
| 2026-11-18 | Step 26 results: gold up after a violent act on the day, the week and the month, too few walk-forward; oil and defence stocks *can't say*; the expected outcome wrong on gold, on the chance bar from the close before and on other flows' chance lines | PR #344 |
| 2026-11-18 | Step 26, steps 1 and 2: the violent acts' seed from ICB, the `war` flow, `follows --event war` and `war` triggers; the expected 136, every other flow unchanged | PR #343 |
| 2026-11-18 | Step 26 spec: what follows a violent act that sets off a crisis, 136 days from ICB's list, the expected outcome written first | PR #342 |
| 2026-11-18 | Step 25 results: BoE and BoJ decisions answer no more cells than chance, nothing holds walk-forward, the pound *can't say* after a BoE move; the expected outcome right on every count | PR #341 |
| 2026-11-18 | Step 25, step 3: the BoJ's flow, `follows --event boj` and `boj` triggers; kinds from the calendar's rates; the expected 85 decisions, every other flow unchanged | PR #340 |
| 2026-11-17 | Step 25, step 2: the BoE's flow, `follows --event boe` and `boe` triggers; kinds from the Bank's Bank Rate changes, 2020-03-26 a hold; the expected 187 decisions, every other flow unchanged | PR #338 |
| 2026-11-17 | Step 25, step 1: the pound, the yen and the Nikkei 225 as markets, unsigned; the Bank of England's Bank Rate changes since 2008 as a seed; every existing row unchanged | PR #337 |
| 2026-11-17 | Spec: step 25, what follows a Bank of England or a Bank of Japan decision (TradingView's calendar, the Bank's own Bank Rate history; the pound, the yen and the Nikkei added) | PR #336 |
| 2026-11-17 | Step 24, step 3: OPEC's results: energy stocks and gasoline move with the kind; gasoline's day after *oil up* holds; from the reaction close, about chance | PR #335 |
| 2026-11-17 | Step 24, step 2: `follows --event opec` (kinds from the seed, Brent's day marked), the `opec` trigger (a live one's kind from Brent's reaction day), the IMF check's file and script | PR #334 |
| 2026-11-17 | Step 21, step 2: the first shadow day fails *on time* (GitHub's schedule hours late); the runs started by an outside timer, by the owner; the workflow's schedule removed | PR #333 |
| 2026-11-17 | Step 24, step 1: the seed of Känzig's 169 OPEC announcements and the flow; the live kind agrees with the surprise on 72 of 80 days since 2007 | PR #332 |
| 2026-11-17 | Spec: step 24, what follows an OPEC+ decision (Känzig's 169 announcements by the sign of their oil supply surprise) | PR #330 |
| 2026-11-17 | Phase 5 opened by the owner: OPEC+, other central banks, war, crypto shocks, weather, one kind per PR; phase 4's pause lifted; the news model to the backlog | PR #329 |
| 2026-11-17 | Step 23, step 1: the counter live on the page and checked (a private visit counted once; the owner's flagged browser, a copy on disk and cookies: none); the share link kept whole, by the owner | PR #328 |
| 2026-11-17 | Step 23, step 1: Umami's tag on the page; the week's visitors read through the site's share link, the free plan having no API key (by the owner) | PR #326 |
| 2026-11-15 | Step 23, step 2: `weekly-post` drafts the week's post from the live calls, and reads the week's visitors from Umami's API | PR #325 |
| 2026-11-15 | Spec: step 23, be seen and count it (Umami Cloud and LinkedIn, by the owner) | PR #324 |
| 2026-11-15 | Step 20 parked until the 2027-01-31 gate, by the owner; the work goes to steps 21 to 23 | PR #323 |
| 2026-11-15 | Step 20, part 2, step 3: the test texts read once, *doesn't read* (5 of 12 positives, 6 of 99 negatives misread); `read-article`; Nvidia read as not a measured kind | PR #322 |
| 2026-11-15 | Step 20, part 2, step 2: the rules for reading an article, written on the dev texts and frozen; dev 9 of 12 positives read, 0 of 103 negatives | PR #321 |
| 2026-11-15 | Step 20, part 2, step 1: the dev and test sets listed; the dev texts fetched, from the page or the Wayback Machine, 12 of 13 positives with a text | PR #320 |
| 2026-11-14 | Step 22, steps 1 to 4: the page asks about each kind of event, from the same cells follows prints | PR #317 |
| 2026-11-14 | Step 21, step 2 begun: the shadow workflow on GitHub's schedule, the store seeded encrypted from the laptop | PR #316 |
| 2026-11-14 | Spec: step 22, ask the fortune teller | PR #315 |
| 2026-11-14 | Step 21, step 1: every source answers the runner, Nasdaq too; the rebuild from empty fails on TradingView's rewritten 2025 claims, so the store travels encrypted | PR #314 |
| 2026-11-14 | Step 21 spec: the jobs on GitHub Actions, a run from empty against every source, then a shadow run beside the laptop | PR #311 |
| 2026-11-14 | Roadmap phase 4: the loop off the laptop, the ask page, a counted audience; a gate on 2027-01-31; monthly zoom-out | PR #310 |
| 2026-11-14 | News into triggers, part 2: spec, a pasted article read into a trigger by rules, tested on part 1's dataset | PR #307 |
| 2026-11-14 | A `ceo` trigger no longer waits on closes: no closes for its company is no answer; a scandal without closes is left out and named | PR #309 |
| 2026-11-14 | News into triggers, part 1, step 2b: a `ceo` trigger names its company, answered from the scandals before it and graded on that company | PR #306 |
| 2026-11-14 | News into triggers, part 1, step 3: results — the company falls against the S&P 500 on the day, 17 of 26; no direction from the reaction close; Nvidia's day beside them | PR #305 |
| 2026-11-14 | Docs: fixes from two goldfish reads, onboarding and results review; verdict words in the glossary | PR #304 |
| 2026-11-14 | Docs: the goldfish review before measuring and after results; the step template matches practice | PR #303 |
| 2026-11-14 | Docs: the roadmap one line per step, status back to its three sections, this changelog split out | PR #302 |
| 2026-11-14 | Docs: decisions.md, the choices that set direction, newest first, with why and where | PR #301 |
| 2026-11-14 | Docs: the entry points made true; docs/README.md the onboarding path; glossary adds link, step, part, rung | PR #300 |
| 2026-11-14 | News into triggers, part 1, step 2: `follows --event ceo`, each company against the S&P 500 on its own base; the companies' closes by `load-prices --companies` | PR #299 |
| 2026-11-13 | News into triggers, part 1, step 1: 26 CEO scandals coded from the dismissal dataset, each with its source | PR #298 |
| 2026-11-13 | News into triggers, part 1: spec, a CEO's conduct in question; step 20 taken now by the owner | PR #297 |
| 2026-11-12 | What follows, part 2, step 2: results — nothing holds over a quarter or a year; no answer stands by cycle | PR #295 |
| 2026-11-12 | What follows, part 2, step 1: `follows --long`, the quarter and the year with each cycle once | PR #294 |
| 2026-11-12 | What follows, part 2: spec, the Fed's decisions over a quarter and a year, each cycle once | PR #293 |
| 2026-11-12 | A trigger's row printed at the release, its kind read as the store reads it | PR #292 |
| 2026-11-12 | The breakeven's sign: on CPI it holds, 35 of 42, a new live call; a close published a day late waits and stops nothing | PR #275 |
| 2026-11-11 | What follows, part 1f, step 2: results — the ECB's decisions by kind answer nothing | PR #288 |
| 2026-11-11 | What follows, part 1f, step 1: `follows --event ecb`; ECB triggers | PR #287 |
| 2026-11-11 | What follows, part 1f: spec, the ECB's decisions by kind | PR #286 |
| 2026-11-11 | What follows, part 1e, step 2: results — claims by kind holds nothing; the yields' day answers lean on shared days | PR #285 |
| 2026-11-11 | What follows, part 1e, step 1: `follows --event claims`; claims triggers | PR #284 |
| 2026-11-11 | What follows, part 1e: spec, jobless claims by kind | PR #283 |
| 2026-11-11 | Python pinned to 3.12: Nasdaq refuses 3.14's requests | PR #282 |
| 2026-11-09 | The signs, step 2: results — no link holds, no new call | PR #271 |
| 2026-11-09 | The signs, step 1: `XLU` on every rule the yield has, `ITB` on CPI and core PCE; no new call | PR #270 |
| 2026-11-05 | The signs: spec, utilities and homebuilders; the breakeven's waits for the evening grade | PR #269 |
| 2026-11-05 | The scoreboard, faster, step 1: every output identical, the rebuild 270 s | PR #268 |
| 2026-11-05 | The scoreboard, faster: spec | PR #267 |
| 2026-11-05 | The claims' actual is FRED's first print; the evening job runs again | PR #266 |
| 2026-11-04 | The breakeven, step 2: results | PR #264 |
| 2026-11-04 | The breakeven, step 1: FRED's `T5YIE`, unsigned | PR #263 |
| 2026-11-04 | Coffee, step 2: results | PR #261 |
| 2026-11-04 | Coffee, step 1: `KC=F`, unsigned | PR #260 |
| 2026-11-04 | The markets people feel, part 1, step 2: results | PR #258 |
| 2026-11-04 | The markets people feel, part 1, step 1: seven markets, unsigned | PR #257 |
| 2026-11-04 | The markets people feel, part 1: spec | PR #256 |
| 2026-11-04 | A trigger arrives, part 2, step 2: the evening score answers and logs the triggers | PR #255 |
| 2026-11-04 | A trigger arrives, part 2, step 1: `triggers`, answered from the reaction close, logged and graded | PR #254 |
| 2026-11-04 | A trigger arrives, part 2: spec, the trigger file and its log | PR #253 |
| 2026-11-04 | A trigger arrives, part 1, step 2: results — nothing holds from the next close; what follows the reaction is mostly no direction | PR #252 |
| 2026-11-04 | A trigger arrives, part 1, step 1: `follows --after-the-day` | PR #251 |
| 2026-11-04 | A trigger arrives, part 1: spec, what follows from the next close | PR #250 |
| 2026-11-04 | What follows, part 1d, step 2: results — CPI by kind holds nothing; a cooler print's answers lean on shared days | PR #249 |
| 2026-11-04 | What follows, part 1d, step 1: `follows --event cpi`, kinds from the headline | PR #248 |
| 2026-11-04 | What follows, part 1d: spec, CPI by kind from its headline | PR #247 |
| 2026-11-04 | What follows, part 1c, step 2: results — retail sales by kind holds nothing; the yields fall after a release below | PR #246 |
| 2026-11-04 | What follows, part 1c, step 1: `follows --event retail` | PR #245 |
| 2026-11-04 | What follows, part 1c: spec, retail sales by kind | PR #244 |
| 2026-11-04 | What follows, part 1b, step 2: results — after a report above the consensus, both yields rise on the day and hold | PR #243 |
| 2026-11-04 | What follows, part 1b, step 1: `follows --event nfp` | PR #242 |
| 2026-11-04 | What follows, part 1b: spec, the jobs report by kind | PR #241 |
| 2026-11-04 | What follows, part 1, step 2: results — nothing holds; four answers near chance; VIX on hold days the nearest | PR #240 |
| 2026-11-04 | What follows, part 1, step 1: `follows` | PR #239 |
| 2026-11-04 | What follows, part 1: spec | PR #238 |
| 2026-11-04 | The target: many countries, the US first | PR #237 |
| 2026-11-04 | The target amended: news triggers, the markets people feel, spans from a day to a year; roadmap steps 17–20 | PR #236 |
| 2026-11-04 | The week ahead, without a call, step 1: the events not called, with their records | PR #235 |
| 2026-11-04 | The week ahead, without a call: spec | PR #234 |
| 2026-11-04 | The week ahead, step 1: the scoreboard previews the coming week's releases | PR #233 |
| 2026-11-04 | The week ahead: spec | PR #232 |
| 2026-11-03 | The Fed statement's sentiment, step 2: results — all four signed links *doesn't*, no call | PR #230 |
| 2026-11-03 | The Fed statement's sentiment, step 1: the paper's dictionary, five checks passed, the Fed's surprise rule | PR #229 |
| 2026-11-03 | The Fed statement's sentiment: spec | PR #228 |
| 2026-11-03 | The Fed statement's tone, step 1: the list reads 19 of 226 statements; stopped by its rule | PR #227 |
| 2026-11-03 | The Fed statement's tone: spec | PR #226 |
| 2026-11-03 | Beat the fortune teller, step 2: the scoreboard shows the guesses | PR #225 |
| 2026-11-03 | Beat the fortune teller, step 1: `score` grades guesses beside the machine's calls | PR #224 |
| 2026-11-03 | Beat the fortune teller: spec | PR #223 |
| 2026-11-03 | The president's trade posts, part 2, step 2: results — no US market moves on a post day; step 11 closes with no | PR #221 |
| 2026-11-03 | The president's trade posts, part 2, step 1: 220 second-term post days as one lesser flow, every existing entry identical | PR #220 |
| 2026-11-03 | The president's trade posts, part 2: spec | PR #219 |
| 2026-11-03 | The president's trade posts, step 2: results — nothing moves on a tweet day | PR #218 |
| 2026-11-03 | The president's trade posts, step 1: 179 tweet days stored as one lesser flow, every existing entry identical | PR #217 |
| 2026-11-03 | News as a feed, part 1, spec: the president's trade posts; GDELT cannot date them | PR #216 |
| 2026-11-03 | Summits, step 2: results — only the dollar moves on the day, unconfirmed; nothing over a week | PR #215 |
| 2026-11-03 | Summits, step 1: 70 summits stored as one lesser flow, every existing entry identical | PR #214 |
| 2026-11-03 | Dated shocks, part 4, spec: summits, the G7 and the G20 as one lesser flow | PR #213 |
| 2026-11-03 | The debt limit, step 2: results — both Treasury yields move on the day and over a week, no stock market does | PR #212 |
| 2026-11-03 | The debt limit, step 1: 73 days stored as one lesser flow, every existing entry identical | PR #211 |
| 2026-11-03 | Dated shocks, part 3, spec: the debt limit, dated by Congress's final vote | PR #210 |
| 2026-11-03 | Tariff actions, step 2: results — Europe's stocks move on a signing, New York's do not | PR #209 |
| 2026-11-03 | Tariff actions, step 1: 73 signing days stored as one lesser flow, every existing entry identical | PR #208 |
| 2026-11-02 | Dated shocks, part 2, spec: tariff actions from the Federal Register, signings since 2018 | PR #207 |
| 2026-11-02 | Elections, step 2: results — the US moves its stocks for a day, France VIX; nothing over a week | PR #206 |
| 2026-11-02 | Elections, step 1: five lesser flows from a hand-written seed file, *too few* under ten days, `raw-move --week`; every existing entry identical | PR #205 |
| 2026-11-02 | Dated shocks, part 1, spec: elections as five lesser flows, *too few* under ten days | PR #204 |
| 2026-11-02 | Germany's calendar, step 2: results — the surveys move nothing; the euro tracks the German flash CPI | PR #203 |
| 2026-11-02 | Germany's calendar, step 1: three lesser flows stored, every existing entry identical; *missed* only for flows called live | PR #202 |
| 2026-11-02 | Germany's calendar, spec: three lesser flows, the surveys' and the flash's signs fixed first | PR #201 |
| 2026-11-02 | Scheduled statements, step 3: the preview, popped up on a statement's morning | PR #200 |
| 2026-11-02 | Own years, step 2: results — 60 cells changed, the Nasdaq moves on two flows, lone claims days on six markets; no call changed | PR #199 |
| 2026-10-30 | Own years, step 1: ordinary days from each flow's first day; 59 cells changed, *moves* 52 → 54 | PR #198 |
| 2026-10-30 | The jobs wait three minutes for the network when caught up at a wake; two evenings lost to it | PR #196 |
| 2026-10-29 | Ordinary days from each flow's own years, spec: chosen before the statements' preview | PR #195 |
| 2026-10-29 | Scheduled statements, step 2: results — the Fed chair moves nothing; the president's three *moves* fail the era split | PR #194 |
| 2026-10-29 | Scheduled statements, step 1: the two lesser flows stored, every existing entry identical | PR #193 |
| 2026-10-29 | Scheduled statements, spec: two lesser flows, the chair's and the president's; the preview fixed first | PR #191 |
| 2026-10-28 | More outcomes, step 2: results — the 5-year yield the most responsive market, four new links hold, three live | PR #189 |
| 2026-10-28 | The scoreboard: GitHub Pages on, its address in the docs, the bare address redirected | PR #188 |
| 2026-10-28 | Jobless claims, step 3: the job merges a pull request whose rows are all silent | PR #187 |
| 2026-10-27 | More outcomes, step 1: the nine markets loaded, closes checked, signs by analogy; four new links hold, three of them live | PR #185 |
| 2026-10-27 | More outcomes, spec: nine markets, signs by analogy, the chance line counted | PR #184 |
| 2026-10-27 | Jobless claims, step 2: results — nothing moves on lone claims days; the yield follows the surprise, short of *tracks*; no call | PR #183 |
| 2026-10-26 | Jobless claims, step 1: the weekly flow, a lesser release, called live on Thursdays | PR #181 |
| 2026-10-26 | Jobless claims, spec | PR #180 |
| 2026-10-26 | The scoreboard, step 2: the evening job rewrites the page into the score pull request; a same-day run resets its branch | PR #179 |
| 2026-10-23 | The scoreboard, step 1: `fortuneteller scoreboard` writes the page's data and the page; the first page committed | PR #178 |
| 2026-10-23 | The scoreboard, spec | PR #177 |
| 2026-10-23 | The plan update: the target amended, roadmap steps 5–11, README status | PR #176 |
| 2026-10-23 | The US manufacturing survey (ISM), step 2: results — the yield and the dollar track it; no call | PR #175 |
| 2026-10-23 | The US manufacturing survey (ISM), step 1: the flow, shared with the flash | PR #174 |
| 2026-10-23 | The US manufacturing survey (ISM), spec | PR #173 |
| 2026-10-22 | Cross-country effects, part 3, step 2: results — the flash moves New York, not Europe; nothing follows its surprise | PR #171 |
| 2026-10-22 | Cross-country effects, part 3, step 1: the flash HICP flow; two GDP verdicts changed by shared days | PR #170 |
| 2026-10-22 | Cross-country effects, part 3, spec: euro-area inflation, the flash HICP and its surprise | PR #169 |
| 2026-10-22 | Cross-country effects, part 2, step 2: results — the ECB moves the dollar, not Europe's stocks | PR #168 |
| 2026-10-22 | Cross-country effects, part 2, step 1: the ECB flow | PR #167 |
| 2026-10-22 | Cross-country effects, part 2, spec: ECB decisions | PR #166 |
| 2026-10-21 | Cross-country effects, part 1, step 2: results — Europe follows CPI's surprise more than New York | PR #165 |
| 2026-10-21 | Cross-country effects, part 1, step 1: the DAX and Euro Stoxx 50 loaded | PR #163 |
| 2026-10-21 | Cross-country effects, part 1, spec: US releases against Europe's stocks | PR #162 |
| 2026-10-21 | Rung 6 step 1: the desktop popup; failure reports fixed (broken since #151) | PR #161 |
| 2026-10-21 | Rung 6 spec: delivery as a desktop popup | PR #160 |
| 2026-10-20 | The record, not a probability, step 2: the call line without a percentage | PR #159 |
| 2026-10-20 | The record, not a probability: spec; an honest probability passes rung 3 one time in five at 80 calls | PR #158 |
| 2026-10-20 | The evening score installed: the timer on, one check run clean | PR #157 |
| 2026-10-20 | The evening score step 1: `release-day.sh score`, its timer, one lock for both jobs | PR #156 |
| 2026-10-19 | The evening score spec: the day loaded and scored unattended | PR #155 |
| 2026-10-19 | Rungs 4 and 5 results: the first live calls graded, verdicts "too few"; both rungs done | PR #154 |
| 2026-10-16 | The release-day job catches up a start missed while the laptop was off | PR #153 |
| 2026-10-15 | The release-day job installed: the timer on, one check run clean | PR #152 |
| 2026-10-15 | Release-day job step 2: the script and its systemd timer | PR #151 |
| 2026-10-15 | The first release logged with `--fetch`: retail sales, 0.8 against 0.3 | PR #150 |
| 2026-10-15 | Release-day job step 1: `fortuneteller live` | PR #149 |
| 2026-10-14 | Release-day job spec: the call logged and its pull request opened unattended | PR #148 |
| 2026-10-14 | Rung 5 step 1: TradingView's CPI actual at most 8 s after 08:30, equal to the typed one | PR #147 |
| 2026-10-14 | The first live call: CPI 2026-10-14, core 0.3 against 0.2 | PR #146 |
| 2026-10-13 | Rung 5 step 2: `predict --fetch` reads the actual from TradingView | PR #145 |
| 2026-10-13 | Rung 5 spec: the live path, `predict --fetch` from TradingView | PR #144 |
| 2026-10-13 | Consensus fallback step 2: results — every verdict stands; retail's yield confidence too close to tell | PR #143 |
| 2026-10-13 | Consensus fallback step 1: TradingView's forecast where Nasdaq has no row | PR #142 |
| 2026-10-13 | Consensus fallback spec: TradingView's forecast where Nasdaq has none | PR #141 |
| 2026-10-13 | Rung 4 spec: the calls' pull request opens right after logging, before gold's close | PR #140 |
| 2026-10-13 | Rung 4 step 2: `score` grades the logged calls beside the replay | PR #139 |
| 2026-10-13 | Rung 4 step 1: `predict --actual` logs every link's line to `data/calls.csv` | PR #138 |
| 2026-10-13 | Rung 4 spec: keep score | PR #137 |
| 2026-10-12 | Step 4 step 3: results — retail sales' yield holds; core PCE and GDP no calls; step 4 complete | PR #136 |
| 2026-10-12 | Step 4 step 2: consensus surprises for the three; retail sales' yield tracks | PR #135 |
| 2026-10-12 | Step 4 step 1: retail sales, core PCE and GDP flows; GDP and retail sales move the yield and the dollar | PR #134 |
| 2026-10-12 | Step 4 spec: more events — retail sales, core PCE, GDP | PR #133 |
| 2026-10-12 | Rung 3 step 4: results — the bands are honest, the probabilities not; rung 3 complete | PR #132 |
| 2026-10-12 | Rung 3 step 3: `predict --actual` gives each call's probability and band | PR #131 |
| 2026-10-12 | Rung 3 step 2: `predict` grades each link's stated confidence | PR #130 |
| 2026-10-12 | Rung 3 step 1: `confident_calls`, a probability and a band per call | PR #129 |
| 2026-10-12 | Rung 3 spec: honest confidence — a probability and a band per call, graded | PR #128 |
| 2026-10-12 | Rung 2 step 4: results — jobs-report links hold, the dollar clearly; CPI too few; rung 2 complete | PR #127 |
| 2026-10-12 | Rung 2 step 3: `predict --actual`, the next release's call | PR #126 |
| 2026-10-12 | Rung 2 step 2: `predict`, each link's walk-forward record and verdict | PR #125 |
| 2026-10-12 | Rung 2 step 1: the walk-forward replay | PR #124 |
| 2026-10-12 | Rung 2 spec: predict the next release, tested walk-forward | PR #123 |
| 2026-10-09 | Free consensus step 3: results — jobs-report links pass, stronger; CPI's dollar passes against the consensus | PR #122 |
| 2026-10-09 | Free consensus step 2: Nasdaq's consensus as a source, judged beside the trend | PR #121 |
| 2026-10-09 | Free consensus: spec revised to Nasdaq; step 1, the calendars fetched and matched | PR #120 |
| 2026-10-09 | Data sources survey: ~250 free sources from FinceptTerminal graded; Nasdaq, TradingView and Forex Factory consensus compared | PR #119 |
| 2026-10-09 | Jobs-report forecast step 4: results — both links pass since 2014, against the trend too | PR #117 |
| 2026-10-09 | Jobs-report forecast step 3: the model beside the trend on the same reports | PR #116 |
| 2026-10-08 | Jobs-report forecast step 2: least squares and the payroll model | PR #115 |
| 2026-10-07 | Country-aware events step 2: trends and reports per flow, each market's zone — part 1 complete | PR #114 |
| 2026-10-07 | Country-aware events spec and step 1: flow identity by type and country | PR #113 |
| 2026-10-07 | Jobs-report forecast spec and step 1: ADP and claims inputs | PR #112 |
| 2026-10-06 | Event flows step 4: the recipe; a made-up flow and source plug in — refactor complete | PR #111 |
| 2026-10-06 | Event flows step 3: the CLI and measurement driven by the flows | PR #110 |
| 2026-10-06 | Event flows step 2: CPI, NFP and Fed as flows behind `EVENT_FLOWS` | PR #109 |
| 2026-10-06 | Event flows spec and step 1: expectation sources, validated surprises | PR #108 |
| 2026-10-06 | Rung 1.8: Results; rung 1 section in `mvp-results.md` — rung 1 complete | PR #107 |
| 2026-10-06 | Rung 1.7: NFP surprise; yield and dollar follow it but miss the hit-rate bar | PR #106 |
| 2026-10-06 | Rung 1.6: clean baseline; CPI and NFP verdicts hold, Fed's dollar just moves | PR #105 |
| 2026-10-06 | Rung 1.5: reaction close by event time; gold moves on Fed days (1.79) | PR #104 |
| 2026-10-05 | Rung 1.4: Fed decisions since 1994; S&P 500 and VIX move; gold's close precedes them | PR #103 |
| 2026-10-05 | Rung 1.3: every event's moves; `raw-move --event` — NFP moves all five | PR #102 |
| 2026-10-05 | Rung 1.2: NFP releases; dates checked against BLS since 1994 | PR #101 |
| 2026-10-05 | Rung 1.1: generic event keys; `surprises` | PR #100 |
| 2026-10-05 | Rung 1 spec: more events — NFP and Fed decisions | PR #99 |
| 2026-10-05 | Step 4.7: Results and `mvp-results.md` — step 4 and the MVP complete | PR #98 |
| 2026-10-05 | Step 4.6: `surprise` CLI — verdict and context tables | PR #97 |
| 2026-10-05 | Step 4.5: `track_surprises`; shared statistics in `stats.py` | PR #96 |
| 2026-10-05 | Step 4.4: `load-surprises` — 1,287 surprises stored | PR #95 |
| 2026-10-05 | Step 4.3: Cleveland Fed nowcast; expected value before each release | PR #94 |
| 2026-10-05 | Step 4.2: first-published m/m, core and headline, with the January fix | PR #92 |
| 2026-10-05 | `sources.py`: FRED and Yahoo requests and parsing moved out of `study.py` | PR #91 |
| 2026-10-05 | Step 4.1: `cpi_surprises` table and its schema doc | PR #90 |
| 2026-10-05 | `study.py` regrouped by step; no behaviour change | PR #89 |
| 2026-10-05 | `daily_bars` rebuilt per instrument; gold cross-checked, not replaced | PR #88 |
| 2026-10-05 | Step 4 spec: does the move follow the CPI surprise? | PR #87 |
| 2026-10-05 | Step 3.4: Results — step 3 complete; CPI moves UST 10Y, DXY, VIX | PR #86 |
| 2026-10-02 | Step 3.3: `raw-move` CLI — verdicts, eras, rule | PR #85 |
| 2026-10-02 | Step 3.2: `compare_moves` — ratio, permutation `p`, verdict | PR #84 |
| 2026-10-02 | Step 3.1: `daily_moves` and `cpi_days`; CPI-day moves match step 2 | PR #83 |
| 2026-10-02 | Step 3 spec: raw move on CPI days; precision doc | PR #82 |
| 2026-10-02 | Release dates checked against BLS; Nov 1992 corrected; weekend guard | PR #81 |
| 2026-09-29 | Step 2.5: `load-prices` CLI — step 2 complete | PR #80 |
| 2026-09-29 | Review hygiene: test isolation, empty key, naive `event_ts`, CI lockfile | PR #79 |
| 2026-09-29 | Review fixes: rebuild observations, loud failures, no provisional bars | PR #78 |
| 2026-09-28 | Step 2.4: build `observations` — 2,698 release-day moves | PR #77 |
| 2026-09-28 | Step 2.3: store the five instruments' closes; bulk `insert_models` | PR #76 |
| 2026-09-28 | Step 2.2: fetch and parse Yahoo daily closes | PR #75 |
| 2026-09-28 | Step 2.1: `daily_bars` table and its schema doc | PR #74 |
| 2026-09-25 | Scenarios doc: ten shock → aftershock episodes, numbers verified | PR #72 |
| 2026-09-25 | Step 2 spec: prices from Yahoo, `daily_bars`, observations | PR #73 |
| 2026-09-25 | Schema doc: every table, column and enum value explained | PR #71 |
| 2026-09-25 | Step 1.5: `load-releases` CLI — step 1 complete | PR #70 |
| 2026-09-25 | Step 1.4: store the CPI events idempotently | PR #69 |
| 2026-09-25 | Step 1.3: map each CPI release to an `EventInstance` | PR #68 |
| 2026-09-25 | Step 1.2: fetch and parse the CPI initial-release history from FRED | PR #67 |
| 2026-09-11 | Step 1 prep: FRED key in settings, accounts doc, API verified, UST 10Y added | PR #66 |
| 2026-09-11 | Docs entry point, legend, step 1 spec | PR #65 |
| 2026-09-11 | Docs rebuilt around the lean MVP; pre-reset corpus archived to `legacy/` | PR #64 |
| 2026-08-05 | `main` reset to M0; pre-reset work parked in `origin/main_05082026` | — |
| before 2026-08 | M0 data spine: models, DuckDB schema, seed CSVs, `init \| seed \| query-demo` CLI | M0-01…09 |
