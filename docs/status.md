# Status

Where the work is and what comes next: the task last finished, the tasks in progress, and the next one. Kept short; history lives elsewhere.

- **Starting a task:** move it from *Next* to *In progress*, and write the task expected after it
  as the new *Next*, so there is always one step queued ahead.
- **Finishing a task:** move it to *Last completed* and add a row to the
  [changelog](changelog.md), in the same change.
- **Keep each task to a few lines:** what it is, where it stands, a link to its spec. Detail of
  what happened belongs in the spec, the pull request or an issue; a choice that sets direction
  belongs in [Decisions](decisions.md).

## Last completed

**Step 105: the top of the predictions page** ([the spec](steps/page-top.md#results)), done
2026-12-31: our score on the first screen and the language and region rows as two menus, live in nine
languages; the first card starts 41 to 67 px higher on a phone.

**Step 49: our guesses** ([the spec](steps/our-guesses.md#results)), done 2026-12-30: the test at 30
graded guesses, read late: 22 of the news guesser's 37 graded came true, no better than a coin
(p 0.162, bar 0.01), as expected. The guessing goes on under step 50.

**Step 48: stated forecasts** ([the spec](steps/stated-forecasts.md#results)), done 2026-12-30: the first
two graded, the S&P 500 and the Nasdaq over a month to 2026-12-21, both came true; two are open.

**Step 101: free links for the evening's guesses** ([the spec](steps/free-links.md#results)), done
2026-12-30: over five evenings none of 192 kept guesses links Bloomberg or six other paywalled
sites; one of five links opened by hand, a price page that changes daily, does not carry the guess's news (bar missed).

**Step 46: the loop's safety nets** ([the spec](steps/loop-nets.md#results)), done 2026-12-20:
on the two release days, 2026-11-25 and 12-03, both machines ran their mornings and evenings and
no watch opened an issue. On 2026-12-17 the runner's watch opened one in error (#719), the
release late.

**Step 5, step 3: the scoreboard's first release day** ([the spec](steps/scoreboard.md#results)),
done 2026-12-20: the jobs report of 2026-11-06 had no calls (a closed lid) and the page showed it
as missed; the pages of 2026-11-09 (29 call rows) and 2026-12-19 (121) equal `data/calls.csv` and
`score`'s grades.

**Step 45: the S&P 500 on the page** ([the spec](steps/sp500-on-the-page.md)), done 2026-12-18:
nine answers hold, two of them the S&P 500's; the page of 2026-11-30 listed 12 reports that week,
not the 30 to 60 expected.

**Step 51: the front page's guesses, approved** ([the spec](steps/front-staging.md)), done
2026-12-18: the first front pull request was #411 (2026-11-22), the evening's first #434; no
grading pull request touched `front.csv`.

**Step 47: Fortuneteller predicts** ([the spec](steps/predicts.md)), closed 2026-12-18 by the
owner. The page of *if* cards, published 2026-11-21, was replaced the next day by step 49's stated
forecasts, so step 3's bars on the *if* cards are not checked.

**Step 58: the publishing schedule** ([the spec](steps/publishing-schedule.md)), done 2026-12-16.
Guesses drafted at 14:00 New York, a reminder at 16:00, published in the evening as they stand,
every day. The owner says the notifications work, and the evening has merged nine proposals left
open; the page shows them after 18:30, not by it.

**Step 77: second price sources** ([the spec](steps/second-sources.md)), done 2026-12-15. 16 of 21
markets have a checked second source; on the four evenings the runner has loaded since, Yahoo
answered for all 38 markets. The first real failure is recorded when it happens.

**Step 70: five new guesses a day** ([the spec](steps/five-a-day.md)), done 2026-12-15. The first
two drafts, 2026-12-02's and 2026-12-03's, each put five new guesses on the page, in all four areas
their news reached, the earlier ones folded below.

**Step 102: the Stats charts fixed**
([the spec](steps/chart-fixes.md)), done 2026-12-14. All seven bars met: chart text 15.24 px or
more on a phone, waiting drawn as an outline, one blue and orange pair in both themes, and the
second chart a sentence until 30 outcomes are known. The owner approved the screenshots.

**Step 95: a country's stock market when it hosts the Olympics or the World Cup**
([the spec](steps/hosting.md)), done 2026-12-13. 49 host votes and 47 openings since 1970, 23 to
27 measured in each of five spans: no host's market did better or worse than its own usual, and
with so few events nothing could have held. The Studies tab says so in nine languages, under All
and the regions of the hosts measured; a fresh reader got it right.

**Step 94: a country's stock market after its team wins or loses**
([the spec](steps/sports-results.md)), done 2026-12-12. 4,950 results tested in soccer, ice
hockey, basketball, baseball, Canada's finals and the Super Bowl: no market moved differently after its
team's games, but ice hockey's two cells, which do not hold walk-forward. The Studies tab says so
in nine languages, under All and every country region; a fresh reader got it right.

**Step 100: the day's guesses through a network outage** ([the spec](steps/outage-guesses.md)),
done 2026-12-12. The draft keeps guesses it cannot publish on the laptop and tries every 15
minutes until 23:00 New York; seven tests pass, the installed unit shows its settings. The first
real outage is recorded when it happens.

**Step 99: a light and dark switch** ([the spec](steps/theme-switch.md)), done 2026-12-12.
One button on the page and its stats sub-page, the choice remembered; the dark theme soft
charcoal, every text at 7.13:1 or better; the owner approved the six screenshots.

**Step 97: the page restyled for reading** ([the spec](steps/page-restyle.md)), done 2026-12-10.
Two free typefaces served from the site, every text at 7:1 contrast or better, nothing under
15 px, in nine languages, light and dark: 0 findings in 72 renders. The blind readers' bar missed
(two picked the old page); the cards got a very light ground back and the owner approved.

**Step 93: the unemployment rate after layoff filings**
([the spec](steps/unemployment-after-layoffs.md)), done 2026-12-08. 7,755 Item 2.05 8-Ks since
2004-09; over 255 months, months of more, as many or fewer filings than a year before tell nothing
of the US unemployment rate over the next month or quarter, the year too few: *more* months' rate
up 13 of 68 over the month (chance 0.14). Shown on the Studies tab.

**Step 92: German pump prices today, from Tankerkönig**
([the spec](steps/germany-pump-today.md)), done 2026-12-08. The median petrol and diesel price
near the centres of Germany's five largest cities, read each weekday at about 14:30 German time
by the release job, first on the Studies tab under Germany beside the Commission's weekly
average; the first read's medians recounted equal, all below the week-old average.

**Step 91: German pump prices after OPEC+ decisions**
([the spec](steps/germany-pump-after-opec.md)), done 2026-12-08. The EU's Weekly Oil Bulletin,
Germany's petrol and diesel each Monday since 2005, after 92 OPEC+ announcements: no cell
answers, petrol's month after *oil up* closest (about the same 17 of 31, chance 0.011). Shown on
the Studies tab under Germany.

**Step 90: cocoa, sugar and orange juice futures after events**
([the spec](steps/softs-after-events.md)), done 2026-12-07. The front month over the day and the
week after Florida's orange forecasts, hurricanes and freezes and USDA's sugar reports, roll spans
left out: no pattern but orange juice up in the week after a Florida landfall (8 of 11, chance
0.0054), one answer where chance gives 0.4 and too few storms to test going forward; cocoa has no
free reports. Shown on the Studies tab.

**Step 89: cocoa, sugar and orange juice futures, their seasons**
([the spec](steps/soft-seasons.md)), stopped 2026-12-07: not buildable from free data. No free
source gives each contract's own prices back to 1996 for any of the three futures; ICE sells its
history and bars derived works.

**Step 88: chocolate, sugar and orange juice, shop prices after world prices**
([the spec](steps/shop-after-world.md)), done 2026-12-07. A year's move in IMF's cocoa, US sugar
and orange prices against the next year's US shop price: no pair holds, sugar right 17 of 31
against *always up*'s 27, juice 21 of 33 (chance 0.081), chocolate too few (26). Shown on the
Studies tab.

**Step 87: Today as one list, and a Studies tab** ([the spec](steps/today-list.md)), done
2026-12-07. Today shows the newest day's four picks, every guess of that day behind Show more,
and older days one per click by "Show forecasts from *date*", each card naming where it came
from; the fixed sections moved to a fourth tab, Studies. Every rule passes; a fresh reader read
it right on all four questions.

**Step 85: US pump prices after OPEC+ decisions** ([the spec](steps/pump-after-opec.md)),
done 2026-12-06. EIA's weekly petrol and diesel prices after 147 and 134 OPEC+ announcements: no
kind, span or fuel gives an answer, diesel's week after *oil up* closest (34 of 56 moves up,
chance 0.052). Shown on the page's US part.

**Step 84: the 30-year mortgage rate after Fed decisions** ([the spec](steps/mortgage-after-fed.md)),
done 2026-12-06. Freddie Mac's weekly rate after 276 Fed decisions since 1994: no kind and span
gives an answer, holds over a week closest (74 of 115 moves down, chance 0.023). Shown on the
page's US part.

**Step 83: old market sayings, graded** ([the spec](steps/market-sayings.md)), done 2026-12-05.
Five sayings checked on the S&P 500 since 1970 against how often they would come true by chance;
none holds, the Santa Claus rally closest (41 of 56 years, chance about 32). Shown on the page's
US part.

**Step 82: China's kinds of food** ([the spec](steps/china-foods.md)), done 2026-12-05. China's
part shows eleven kinds from NBS, each with the year's change to October 2026 (vegetables −16.9%,
eggs +10.1%); none has a forecast, fresh vegetables the most tested at 26 of 30 years.

**Step 81: Open Prices, a shop price for Germany, Switzerland and the UK**
([the spec](steps/open-prices.md)), done 2026-12-04. Germany is closable: shoppers' receipts give
a price every month for 8 of 9 kinds, the 14 read by hand right. Switzerland 1 of 9; the UK 0 of
37, and 3 of 5 read by hand wrong. Building Germany's is for the owner to choose.

**Step 80: the new page** ([the spec](steps/new-page.md)), done 2026-12-04. A row of regions and
three tabs: Today the guesses we chose, four at a time; History every guess by day or by market,
with what happened; Stats each kind's counts apart, the guesses beside a plain guess's. All six
bars pass; every kind is still too few to judge.

**Step 79: GDELT, are measured events found on their day?** ([the spec](steps/gdelt-probe.md)),
done 2026-12-04. Neither kind is found: GDELT's daily news count jumps on 22 of 52 OPEC+
decisions and 14 of 73 tariff signings, and only 8% and 12% of its jumps fall on one.

**Step 78: DBnomics for the food baskets' missing detail** ([the spec](steps/dbnomics.md)), done
2026-12-04. No gap closed: Germany has 60 food and drink products, but only from 2015; China 11
kinds, 2025-02 to 2026-02; nothing Swiss of its own. China's statistics bureau's new data
platform answers, with eggs monthly from 1995 to 2026-10: a route for a later step.

**Step 75: the USDA's food forecasts** ([the spec](steps/usda-food-forecasts.md)), done 2026-12-03.
Its ranges a year ahead, as first published, held 69 of 440; the current method's 444 of 498,
mostly worked out afterwards. The page's US part now shows each of the 22 groups' forecast for
2027 beside those two counts, all food first.

**Step 65: the food basket** ([the spec](steps/food-basket.md)), done 2026-12-03. Step 3:
USDA's Food Price Outlook found as CSV, ERS's monthly forecasts of food prices since 2003; its
food plans not, their page refusing every way it was tried.

**Step 59: crypto's weekend closes** ([the spec](steps/crypto-weekends.md)), done 2026-12-03.
Bitcoin's and ether's weekend closes are stored, equal to Yahoo's; the weekend's three crypto
guesses start from that weekend's closes; nothing measured changed.

**Step 74: China's food basket** ([the spec](steps/china-food-basket.md)), done 2026-12-03. One
line, food as a whole from the OECD, too few years (26 tested) to forecast before 2030; its
change is China's published one, down 2.9%. Every country in the owner's order is now built.
The intro's sentence on ties reworded by the owner, 2026-12-03.

**Step 73: Switzerland's food basket** ([the spec](steps/swiss-food-basket.md)), done 2026-12-02.
Food and drinks as a whole holds up (right 47 of 65, under the 75% expected), the OECD's joined
to Eurostat's; nine kinds of food without a forecast.

**Step 72: Germany's kinds of food** ([the spec](steps/germany-foods.md)), done 2026-12-02. Nine
kinds of food from Eurostat on Germany's part, each with the year's change and no forecast
before 2031 (25 tested years at most, 30 needed; milk and oils about 2036).

**Step 69: Germany's food basket** ([the spec](steps/germany-food-basket.md)), done 2026-12-02.
German food as a whole, the OECD's index from 1955 joined to the Bundesbank's from 2018, holds
*up*, right 56 of 66; no free source has each kind of food long enough. The page's Germany part
shows it. The euro area was skipped, by the owner, as too short. Next country: Switzerland.

**Step 68: Canada's food basket** ([the spec](steps/canada-food-basket.md)), done 2026-12-02.
Each of 39 kinds of food tested on its own StatCan price index, since item prices start only in
2017. 22 hold *up*, and food bought in shops does too; the page's new Canada part forecasts those
23, each with a shop price as an example or the last year's change. Next country: the euro area.

**Step 67: the UK's food basket** ([the spec](steps/uk-food-basket.md)), done 2026-12-01. ONS's
prices of 37 foods tested over the year, each carried past January 2025 by its own index where
the two agree. 10 of 29 older items hold *up*, but 23 of 37 fail their join, so cheddar, gammon,
rump steak and RPI food are forecast; the page now has a US part and a UK part. Next country: its
own spec, one per PR.

**Step 66: day by day** ([the spec](steps/day-by-day.md)), done 2026-12-01. The stats page
opens with two charts per kind of prediction: bars by the day made (came true, did not, still
waiting) and the share right by the day the outcome was known. A switch moves between the five
kinds, and they are never added together. Every day's counts equal the files; two no-finance
readers read a bar and a dot right; the published page passes at 390 and 1280 px, light and
dark.

Step 64: the US releases with forecasts ([results](steps/us-releases.md#results)). Producer
prices, housing starts, durable goods, job openings and Michigan sentiment, each against
TradingView's forecast on its days alone: none gives a lean that holds walk-forward, and each
gives no more answers than chance plus 2. Against the expected outcome, producer prices and job openings do not move the
short yields more than other days.

Step 63: the 2-year yield ([results](steps/two-year-yield.md#results)). It rises after a jobs
report above its forecast (69 of 105 right walk-forward) and after ISM above it (36 of 49); the
jobs report's is called live from 2026-12-04. Nothing on retail sales or CPI, against the expected
outcome: on its 1 bp grid their days tie the ordinary day.

Step 61: one front-page card per area ([results](steps/front-by-area.md#results)). The page
shows 8 cards, one per area, with no sideways scroll on a phone or a laptop; the first evening's
proposal held the expected areas, its gold card a newer guess than the rule's.

Step 57: the technical review's required fixes ([results](steps/technical-fixes.md#results)).
Eleven fixes, #445 to #461. OPEC's one answer that held, gasoline's day after *oil up*, counted
the close that decides the kind and is gone; a move at the "about the same" cut now counts as
about the same, moving 2,140 cells' counts but no answer that holds; a release is shared by its
close in each market, not its calendar date. The answers that hold: 9 to 8.

Step 56: what the page claims, corrected ([results](steps/honest-page.md#results)). Each guess
is graded from its market's first close after it was made; a card shown stays until graded; the
long-run cards say they are the usual way, with counts; guesses look like hunches; the earnings
seeds hold no consensus figures. Nothing measured changed; ten base rates were corrected by a
weekday, and a card leaves the page at its end date, a day before its grade.

Step 54: Switzerland ([results](steps/switzerland.md#results)). 80 SNB decisions, each kind from
the Bank's own history, and 152 Swiss inflation releases on their days alone, the franc and the SMI
added: nothing holds walk-forward and both flows' answers are below chance; the franc moves 1.9
times its usual size on the SNB's days alone, in no set direction.

Step 53: China ([results](steps/china.md#results)). China's inflation, factory survey, output
and trade, each against its forecast, on their days alone (116, 59, 110 and 127 releases), the
yuan and Shanghai's stocks added: nothing holds walk-forward and every flow's answers are below
chance; the yuan weakens on the day exports miss (25 of 42), too few to replay.

Step 46, steps 1 and 2: the retry and the watches ([results](steps/loop-nets.md#results)). Every
source's 5xx, timeout or broken connection is asked again after 30 and 90 s, 300 s a process at
most; `unlogged` and `unstarted` find the incidents of 2026-11-17 and 2026-11-19 on their real
rows and runs, and nothing on the days that went right.

Step 52: Canada ([results](steps/canada.md#results)). 153 Bank of Canada decisions and 189
Canadian inflation releases on their days alone, the Canadian dollar and Toronto's stocks added:
nothing holds walk-forward; the Bank's 12 answers from the close before exceed chance plus 2, and
the Canadian dollar strengthens on the day of 13 of 19 hikes, too few to replay.

Step 33, step 2: the first earnings refresh ([results](steps/earnings-current.md#results)). One
new report, Walmart's of 2026-11-19 (EPS $0.65 against $0.64, *as expected*). No line removed,
the hand check against Yahoo passed, and no answer or verdict on the page changed.

## In progress

- **Step 106: seen by search and AI tools** ([the spec](steps/visibility.md)): a page for each of ten
  studies, the sitemap kept current, and twelve fixed questions put to AI tools before and after.
  Chosen 2026-12-31 by the owner. The baseline, 2026-12-31: 0 of 48
  answers cite us. The sitemap fix merged and the GitHub words set the same day. All ten study
  pages in nine languages and IndexNow, 2027-01-01. Next: *Current* and *Told* over their first evenings, then the
  readings by 2027-02-05 and on 2027-02-28.
- **Step 98: guesses from our studies** ([the spec](steps/study-guesses.md)): hockey losses and
  Florida landfalls, the studies' *up* answers, guessed on the event's day and scored apart. Asked
  2026-12-09 by the owner. Spec merged (#634); built in April 2027, by 2027-04-30.
- **Step 96: the page in nine languages** ([the spec](steps/languages.md)): everything on the
  predictions page, every new forecast included, written natively in English, French, German,
  Italian, Spanish, Dutch, Chinese, Japanese and Ukrainian, each fact-checked. Asked 2026-12-09
  by the owner. The spec revised after the egm plugin's review: the work batched to about 18
  model calls a day; the language chips hidden until the guesses' row lands. Row 1, the frame,
  done 2026-12-09: every page string outside the studies and guesses in nine catalogs, the eight
  others agreeing with the English on all 160 after two to four rounds of rewrites (one
  expected). Row 2 split in two (2026-12-09): 2a, the cards, kinds and charts, done the same day,
  the English unchanged and 71 strings in eight more languages, part 3 missed (nine flags
  stand with their reason); 2b, the stats sub-page in nine at `stats/<code>/`, done the
  same day, the Python wording it as the page does, part 3 missed (ten flags on three strings
  stand). Row 3 split in two (2026-12-10): 3a, the studies' own words, done the same day, the
  English unchanged and 52 strings in eight more languages, parts 1 and 3 passing, part 2 and
  the nine readers missed (the flags the readers', standing with their reason). Row 3b split
  in two (2026-12-10): 3b, the sayings and USDA lines as a name and keyed parts, done the same
  day, the English unchanged and 39 strings in eight more languages, part 2 and the readers
  passing, part 3 and the one-round bar missed (three names flagged at the last pass; two rounds in four languages). 3c, the food basket on
  the same parts, done 2026-12-11: 165 lines and 244 strings, the English unchanged, the nine
  readers passing, part 2, part 3 and the one-round bar missed (flags standing with their reason).
  Row 4 split in three (2026-12-11). 4a, the `languages` command and the page, done
  2026-12-12: calls and minutes within their bars on two days run by hand, the guesses held back
  far over the expected one (5 of 12, 12 of 18), the nine readers missing by one card. 4b, the
  14:00 job, done 2026-12-14: on its first two evenings the file was in the front pull request
  within 10.3 and 11.5 minutes, before 18:00 New York; 7 guesses held back against one expected, the nine
  readers missed (all eight dropped "our confidence is low" on four cards of 2026-12-13, which
  part 2 passes), the calls and rounds not measured (the output was not kept). The confidence
  rule changed 2026-12-14: the writers had been told to state none; a translation now states the
  confidence its English states, and part 2 holds it to that. Judged on the first full evening
  after it merges. 4c, the past guesses, done 2026-12-14: all 395 guesses of 21 days written, the language chips
  shown; within the calls and minutes, 35 guesses held (at most 30 expected), the readers missed in
  Chinese by one card. 4d, the reviews, done 2026-12-14: all 20 in nine,
  none held, the readers matching on every one; its evening bar from the first new review. Asked
  2026-12-23: a translation keeps the price a guess names and what each reason does to the
  market; over four days changed ends fell from 35 to 0 and turned reasons from 31 to 3, one bar
  missed by one guess and accepted by the owner. The four days'
  files are replaced. 2026-12-26: 68 of the 80 past texts short of a language filled, 12 left. The three reviews short of one filled: all 48 in nine. 4d's evening bar read: 2026-12-19, met but for the unit's status, not recorded. Next: the older days judged.
- **Step 86: the UK's Ofgem price cap** ([the spec](steps/ofgem-cap.md)): the cap on the page's
  UK part, now and next, and *our guess* of the next cap's direction from wholesale gas, kept
  before each announcement. The way chosen 2026-12-06 by the owner. Step 1 done: over 25
  announcements since 2019 the rule is right 22 times (*always up* 15, chance 0.000078). Step 2
  done: the cap on the page's UK part. Next: step 3, the first live guess, due between
  2027-02-16 and 2027-02-22 by `fortuneteller ofgem --next 2027-02-23`.
- **Step 76: the oil expert** ([the spec](steps/oil-expert.md)): a third evening guesser for oil,
  handed an oil brief, graded apart; signed on the page as the AI oil expert. Chosen 2026-12-03
  by the owner. Spec merged (#554). Step 1 done: built, the brief read right on the day's data;
  the first evening 2026-12-04. Step 2 done 2026-12-13: its guesses join the day's five, signed
  on the card and in History in nine languages; a fresh reader read the card right. Step 3 done
  2026-12-15: the first five evenings' briefs match EIA's table and the store on every figure
  and close, 9 guesses, all *down*, 8 naming a brief figure, at most 45 seconds an evening; EIA's
  part missing from 2026-12-09 (its address refuses us), read from EIA's series pages from
  2026-12-15, refused there from 2026-12-19, and from EIA's own service with a key since
  2026-12-28. Next: the
  comparison with the grounded guesser, read with step 55 on 2027-01-31 and 2027-04-30.
- **Step 71: Bloomberg's headlines** ([the spec](steps/bloomberg-headlines.md)): the news
  guesser starts each evening from Bloomberg's free headlines (Markets, Economics,
  Businessweek), its guesses kept as `news-2`. Asked for 2026-12-02 by the owner, daily. Step 1
  done: the day's headlines in the prompt (41 on 2026-12-02). Step 2 done 2026-12-13: 44 of
  the first week's 52 guesses rest on a Bloomberg item (bar 18), but 9 link Bloomberg, 8 where a
  free report existed (bar 0). Next: step 3, when each version has 30 graded guesses.
- **Step 62: big moves, explained** ([the spec](steps/big-moves-explained.md)): each weekday's
  big moves in our markets checked against our calls and guesses and explained from the news; the
  news scanned for big moves in markets we do not track. Asked for by the owner 2026-11-26. Spec merged (#476);
  built, run by the evening from its next full run. Next: December's rows read in the first week
  of January, with the two hand checks.
- **Step 55: guesses against the base rate** ([the spec](steps/guesses-vs-base-rate.md)): each
  guess carries its base rate; a grounded guesser, given the record, runs beside today's news
  guesser as the control. Asked for 2026-11-23 by the owner. Spec merged (#420); step 1, the
  base rate on every row, merged (#421); step 2, the grounded guesser, merged (#423); step 3,
  `fortuneteller excess`, the stats page and the grounded lessons, built; the first three grounded
  guesses' base rates checked by hand, all three equal. Next: the readings on 2027-01-31 and
  2027-04-30.
- **Step 50: the guess ledger** ([the spec](steps/guess-ledger.md)): up to 50 guesses an evening,
  reviewed and learned from monthly. Asked for by the owner 2026-11-22. Published with its first
  10; its first lessons written 2026-12-06. The first week, 2026-11-22 to 11-28, kept 5 to 13 news
  guesses an evening, under the 15 to 50 expected. Next: the test, once 30 evenings have every
  guess graded.
- **Step 44: a page a stranger reads** ([the spec](steps/readers.md)): the first screen on the
  answers that hold, market names outside a closed *workings*, and the Dow's reports of the next
  seven days with what followed each kind, for step 23's readers. Chosen 2026-11-21 by the owner.
  Spec reviewed; steps 1 to 5 built, the page published and written by the evening every
  weekday. Next: the second first-visitor review, against the four bars; the week of 2026-11-30
  passed with none recorded.
- **Step 42, step 5: the forward log** ([the spec](steps/exposure-scores.md)): each OPEC+, CPI,
  Fed and retail event after the scores' commit, its spread per rubric written to
  `steps/exposure-forward.csv` and graded, to the 2027-01-31 gate.
- **Step 43, step 5: the forward log** ([the spec](steps/filing-severity.md)): members' 8-Ks of
  the five items after the scores' commit, scored and committed before their reaction close,
  graded at the span's end, to the 2027-01-31 gate.
- **Step 41, step 5: the forward log** ([the spec](steps/expert-hypotheses.md)): each new event
  meeting rules 11, 23, 25 or 26 written to `steps/expert-forward.csv` before its reaction close
  and graded at its span's end, to the 2027-01-31 gate.
- **Step 34: a same-day source for earnings** ([the spec](steps/earnings-same-day.md)): step 1
  done, Yahoo's kind is Nasdaq's on 102 of 110 reports (92.7%, bar 90%). Next: the speed, asked on
  each member's report from 2026-11-23 to 2027-01-31; the first, Salesforce's of 2026-12-02, took
  3 h 54 min (bar, a median of 2 hours); Nike's of 2026-12-17, 2 h 15 min. January's are next.
- **Step 33: the earnings kept current** ([the spec](steps/earnings-current.md)): steps 1 and 2
  done; the first refresh, 2026-11-23, added Walmart's report of 2026-11-19 and changed no answer; the
  second, 2026-11-30, none, after the SEC's filing pages are all fetched again; the third,
  2026-12-16, for the two Mondays missed, added Salesforce's of 2026-12-02 and changed no answer.
  The fourth, 2026-12-21, added Nike's of 2026-12-17 and changed no answer. The
  fifth, 2026-12-28: no member reported, the seed unchanged. Next: the refresh of Monday
  2027-01-04, LAST 2027-01-01.
- **Step 23: be seen, and count it** ([the spec](steps/be-seen.md)): a cookie-free Umami counter
  on the page and a weekly LinkedIn post drafted by `weekly-post`, both the owner's choice. Step 1
  done: the counter is live and counts a visit once, read through Umami's share link. The first
  week's row: 8 visitors, no post; the second, 45 visitors, the first post (2026-11-23), 3
  reactions; each LinkedIn export kept, its counts in `be-seen-posts.csv`, its viewers in
  `be-seen-viewers.csv`. The two weeks after it, to 2026-12-13: 3 visitors each, no post; the week of
  2026-12-14, 30 visitors, no post; the week of 2026-12-21, 12 visitors, the second post, 2
  reactions. Next: the third post, with the page's address, then the row of the week of
  2026-12-28, on Monday 2027-01-04.
- **Step 21: the loop off the laptop** ([the spec](steps/loop-off-the-laptop.md)): the jobs on
  GitHub Actions. Step 1 done: every source answers the runner; the store cannot be rebuilt from
  empty (TradingView rewrote 2025's claims weeks), so it must travel encrypted. Step 2, the shadow
  run, beside the laptop: its first day, retail sales 2026-11-17, failed *on time*, GitHub's
  schedule starting runs almost 6 to 10 hours late. By the owner, an outside timer (cron-job.org) starts
  the runs instead. Claims 2026-11-19, the first day under the timer, does not count (the laptop's
  evening failed on FRED); its morning was on time with the same rows, and the runner's evening
  matched once a one-commit checkout, which made the trigger read late, was fixed (#372). Claims
  and PCE 2026-11-25 failed *the same evening*: on time with the same rows, but one line of
  `score.txt` differs, the two stores holding different Nasdaq consensus for old claims weeks.
  By the owner, the runner's store was made the laptop's, and the shadow runs again. The runner's evening
  now waits for the laptop's score pull request. Step 2 done 2026-12-15: claims 2026-12-03 and the
  jobs report 2026-12-04 pass all three bars, so the shadow passes. Next: step 3, the morning call and the
  evening scoring moved to the runner, by the owner ([the spec](steps/move-to-runner.md)); the
  gate's four weeks must start by 2027-01-03. The morning's move is built, merged after
  2026-12-17's claims; its first day, 2026-12-23, passes; its second, 2026-12-31, is a miss: the outside
  timer did not start it. The laptop leads the morning through the gate of 2027-01-31, by the owner.
  The runner's page, in shadow, equalled the laptop's on both its evenings, 2026-12-15 (84 files)
  and 12-16 (86), so it passes. The evening's move is merged. Its first evening, 2026-12-17, failed
  twice on Nasdaq's calendar timing out on the runner (#726), and the laptop graded in its place;
  a day Nasdaq does not answer now takes TradingView's forecast
  ([the fix](steps/consensus-fallback.md#amended-2026-12-18-a-day-nasdaq-does-not-answer)), its
  results read on the runner's evenings to 2026-12-31. The runner reaches Nasdaq again on Ubuntu
  24.04's own Python (#735); its evening of 2026-12-18 is not counted (the laptop asleep, nothing
  to grade). 2026-12-21 passes (nothing to grade); 12-22 is a miss, the laptop leaving the front
  page's pull request open for a commit GitHub does not link to the owner, who goes on with the third
  try ([why](decisions.md#2026-12-23-the-runners-evenings-go-on-after-a-second-miss-by-the-owner)).
  12-23 is a miss too, the guesses published by hand
  ([why](decisions.md#2026-12-25-the-evening-of-2026-12-23-is-a-miss-and-the-runners-evenings-go-on-by-the-owner));
  12-24 and 12-25 pass, so the evening's bar is met and the laptop is not needed for the weekday
  evening's grades and page
  ([why](decisions.md#2026-12-26-the-laptop-is-not-needed-for-the-weekday-evenings-grades-and-page)).
  No evening the runner has led has had a new call with a direction to grade. Next: the morning of 12-31.
- **Step 18, part 2, step 3: the first triggers graded** ([the spec](steps/trigger-file.md)). The
  first trigger, CPI of 2026-11-10, is void: merged after every reaction close, and its kind read
  from the headline instead of the core print. The next, claims of 2026-11-19, is logged (114
  rows in `data/trigger-log.csv`). Next: it graded as its spans end, in the spec and
  `mvp-results.md`.
- **Waiting to be written up:** rung 6's popup on one release end to end is not yet checked, and
  [beat the fortune teller](steps/beat-the-fortune-teller.md)'s first live round is still to come.

- **Step 103: found online** ([the spec](steps/found-online.md)): every page saying what it is
  before its script runs, the predictions page at its own address in each language, the
  translations linked, a sitemap and `llms.txt`, all held by a test. Asked 2026-12-14 by the
  owner. Built 2026-12-15: all 198 page checks pass, against 145 failing before; the reader on
  `llms.txt` missed, its plainer words approved by the owner and published. The sitemap submitted
  in Search Console, as the owner said on 2026-12-15. Next: the outcome, read on 2027-01-12.

## Next

**Step 104: Germany's shop price** from Open Prices, after step 21's step 3, the move to the
runner, is finished: its spec first
([why](decisions.md#2026-12-16-germanys-shop-price-after-the-move-to-the-runner-by-the-owner)).
Then the remaining
domains ([order](decisions.md#2026-12-04-six-domains-viewers-feel-after-open-prices-and-china-by-the-owner));
step 60 after the 2027-01-31 gate.

## Known, not yet fixed

Found by the 2026-09-28 codebase review and deliberately left for later. This section stays until
each is fixed or dropped; it is not rewritten when a task finishes.

- Paths and `.env` resolve from the working directory, so running from elsewhere misses them.
- CPI release dates for 1972–1989, and NFP release dates before 1994, have not been checked against
  BLS. Later dates are checked; see step 1's spec and rung 1's.
- In 1990–2007 the 10-year yield and the dollar move more the day after a Fed decision than on the
  day; either their close then came before the statement, or the reaction ran on. See
  [Precision](precision.md), "Close times".
- Since 2008, 19 CPI releases share their day with retail sales, and 7 jobs reports with retail
  sales or core PCE; CPI's and the jobs report's tables keep those days. See
  [step 4](steps/step-4-more-events.md#shared-days).
