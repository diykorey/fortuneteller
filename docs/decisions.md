# Decisions

The choices that set the project's direction, newest first, each with why and where it is written
out in full. Read this before reopening a question: if it is here, it was settled on purpose, and
changing it takes a new entry, not a quiet edit.

What belongs here: a choice of target, method, scope, order or way of working that later work must
respect. What does not: the bars and rules inside one step, which live in that step's spec and are
amended there with a date.

Each entry: **what** was decided, **why**, what it **retires**, and **where** the detail is. *By the
owner* marks a choice the owner made over another on the table.

## 2026-12-31: The laptop leads the morning through the gate, by the owner

- **What:** the runner's morning of 2026-12-31 counts as a miss, so the laptop stays open for the
  morning call until the gate of 2027-01-31, with the runner beside it.
- **Why:** the outside timer's one request to GitHub timed out and no run started. Started by hand it was on time and right, but the
  bar is for mornings nobody watches.
- **Retires:** nothing; [2026-11-10's "the laptop stays open"](#2026-11-10-the-laptop-stays-open-by-the-owner)
  keeps holding for the morning.
- **Where:** [the mornings](steps/move-to-runner.md#the-morning).

## 2026-12-31: A page for each study, so AI tools can cite us, by the owner

- **What:** each of ten measured studies gets a light page of its own in nine languages, its question as
  the title; the sitemap is kept current and search engines are told of changes; twelve fixed
  questions are put to AI tools before and after, and what is kept is decided on 2027-02-28.
- **Why:** the studies are our only first-hand findings, and all sit on one 980 KB page whose title
  matches nothing people ask.
- **Retires:** step 103's "no new words written for search terms", for these pages, the predictions
  page's title and description, and the GitHub description.
- **Not chosen:** only the quick fixes; a page per guess or per market; more on `llms.txt`; paid tools.
- **Where:** [step 106](steps/visibility.md).

## 2026-12-31: The score at the top and two menus, by the owner

- **What:** the predictions page says on its first screen how many checked news guesses came true,
  beside what a coin would get, and folds the language and region rows into two menus.
- **Why:** a fresh reader met two rows of buttons before the first forecast and no word of how the
  guesses had done.
- **Not chosen:** everyday topics first, and one guess always due within a week.
- **Where:** [step 105](steps/page-top.md).

## 2026-12-26: The laptop is not needed for the weekday evening's grades and page

- **What:** the runner grades the calls, logs the triggers and writes the page on weekday evenings, and the laptop need
  not be open for that. It still must be for the guesses, their languages, the front page's merge,
  the big moves, and Saturday's and Sunday's page. The morning call keeps the rule until its second
  day, 2026-12-31, is read.
- **Why:** the evening's bar is met: 2026-12-21, 12-24 and 12-25 pass. No evening the runner has led
  had a new call with a direction to grade; the laptop goes on comparing the grades of each weekday
  evening it runs on time.
- **Retires:** [2026-11-10's "the laptop stays open"](#2026-11-10-the-laptop-stays-open-by-the-owner),
  for the weekday evening's grades, triggers and page only.
- **Where:** [the evenings](steps/move-to-runner.md#the-evening).

## 2026-12-25: The evening of 2026-12-23 is a miss and the runner's evenings go on, by the owner

- **What:** the evening of 2026-12-23 is a miss, the third of its bar after 2026-12-17 and 12-22, and
  the evenings go on with the bar unchanged. Chosen over not counting it, which would have needed the
  bar amended after the evening was read.
- **Why:** the front page's pull request was merged by hand before the laptop's evening, and the bar
  asks the laptop to publish it. The runner's own part held. The cause is that of 12-22, the email of
  the commits, changed on 2026-12-24, and a pull request opened late; the laptop published
  2026-12-24's by itself.
- **Retires:** nothing.
- **Where:** [the evenings](steps/move-to-runner.md#the-evening).

## 2026-12-24: The project moves to a new repository with one email, by the owner

- **What:** `diykorey/fortuneteller` is a new repository. Its history is the old one's, commit for
  commit, with the same files, dates and titles; every commit made on the laptop carries the owner's
  private email, and the credit lines naming other addresses are gone. Chosen over leaving the
  history alone, and over squashing it into a new branch.
- **Why:** the project is the owner's private one, and most commits carried an address that is not
  used for it. Squashing would have lost the commit times that show a guess was made before its
  event.
- **What it changes:** every commit has a new ID; those cited in the documents were replaced. Pull
  requests and issues up to #777 are in the old repository, `fortuneteller-old`, which is private: a
  `#` number in a text or a commit from before 2026-12-24 means that one, and its links open only for
  the owner. The merge times of the two trigger files filed there are kept in `study.py`.
- **Retires:** adding another address to the GitHub account.
- **Where:** [the evening the job did not know the owner's commits](steps/move-to-runner.md#the-evening).

## 2026-12-23: The runner's evenings go on after a second miss, by the owner

- **What:** the evening of 2026-12-22 is a miss, the second of its bar after 2026-12-17, and the
  third try goes on with the bar unchanged. 2026-12-18 stays *not counted*. Chosen over counting
  2026-12-18 as a miss too, and over pausing until the cause is fixed.
- **Why:** the runner's own part held on 2026-12-18, 12-21 and 12-22. What failed on 12-22 was the
  laptop's: it left the front page's pull request open, because GitHub does not link the email of
  the commits made on the laptop to the owner's account.
- **The fix:** the owner adds that email to the GitHub account; the job's check stays as it is.
  *Amended 2026-12-24:* commits are made with the account's own email instead.
  Chosen over loosening the check, which keeps a stranger's commit from being published.
- **Retires:** nothing.
- **Where:** [the evenings](steps/move-to-runner.md#the-evening).

## 2026-12-23: The new translator is used though one bar was missed, by the owner

- **What:** the translator that is told what each reason does to the market writes the pages from the
  next draft on, and the published translations of 2026-12-19 to 12-22 are replaced by its own.
  Chosen over using it for new days only, and over holding it back.
- **Why:** over the four days the texts with the guess's end changed fell from 35 of 1,591 to 0 of
  1,683, and those with a reason turned round from 31 to 3. The bar missed was 2026-12-21's: 6
  guesses held back in some language, where at most 5 may be.
- **Known when chosen:** the checks had been loosened after seeing what they held on three of the
  four days, and the reader that compared the texts is the same model as the writers.
- **Retires:** nothing; the bars stay as they are for the next trial.
- **Where:** [the results](steps/languages.md#what-each-reason-does-to-the-market-and-the-price-a-guess-names-2026-12-23).

## 2026-12-17: On time at the gate is before New York opens, by the owner

- **What:** the [gate](roadmap.md) of 2027-01-31 counts a release day as on time when its rows are
  logged before New York opens, 09:30. Each day's delay after the release is listed beside it.
  Chosen over keeping 15 minutes and looking for a faster source, and over keeping them as they were.
- **Why:** the limit is there so that a call comes before the outcome, and the open is where the US
  stock market can first answer; no reason for 15 was written down. On 2026-12-17 the source showed
  the claims 16 minutes after the release, with both machines working. Neither limit comes before
  currencies and bonds, which answer within seconds.
- **Known when chosen:** this is easier to pass than the rule it replaces. It was changed before the
  gate's four weeks, which start by 2027-01-03, and after six release days 3 to 7 minutes late and
  one of 16.
- **Retires:** "within 15 minutes of the release" in the gate of 2026-11-14's plan. The bars of
  finished shadow runs keep theirs.
- **Where:** [the roadmap](roadmap.md), amended; [the times](steps/loop-off-the-laptop.md#results).

## 2026-12-17: All kinds counted together by day, with no shared score, by the owner

- **What:** the *Day by day* charts gain a first choice, *All together*: every prediction made on a
  day, of every kind and the oil expert's too, by came true, did not and still waiting. It opens
  first. No share right is given for them together.
- **Why:** the owner asked to see a day's predictions in one picture. Chosen over a shared score as
  well: almost all are quick guesses, which would hide how the tested forecasts do.
- **Retires:** 2026-11-30's "never added to another's", for counts only; each kind is still scored
  apart.
- **Where:** [step 66](steps/day-by-day.md), amended.

## 2026-12-16: Germany's shop price after the move to the runner, by the owner

**What:** [step 81](steps/open-prices.md#results) found Open Prices closable for Germany. Building
its shop prices on the page is step 104, started once the move to the runner is finished. Chosen
over after the 2027-01-31 gate, and over dropping it.

**Why:** not given. **Retires:** 2026-12-05's *its place not yet set*. **Where:** roadmap row 104;
the spec is still to be written.

## 2026-12-15: The morning call and the evening scoring move to the runner, by the owner

**Choice:** after [the shadow passed](steps/loop-off-the-laptop.md#results), the runner logs the
day's calls and, on weekdays, grades them and writes the page; the laptop checks it and fills in a
day it misses. The guesses, their languages, the big moves, the pump prices and the popups stay on
the laptop. Specified in [the jobs moved to the runner](steps/move-to-runner.md).

**Why:** a closed laptop should lose neither a call nor its grade. Offered: the morning call alone,
the smallest change that covers the gate (recommended); both, chosen; or neither.

## 2026-12-15: The runner loads prices while a pull request waits, by the owner

**Choice:** on an evening a calls, score or scoreboard pull request is still open after its
45-minute wait, the runner loads the releases, prices and surprises and uploads its store; only the
grading and the triggers wait for the merge.

**Why:** [step 77's reading](steps/second-sources.md#results) found the runner had loaded on 4 of 7
evenings since 2026-12-04, waiting the other three on a calls pull request that needs a person.
The loads do not read the calls. Offered beside leaving it as it was.

## 2026-12-14: Step 96's row 4c split, the written days redone, by the owner

**What:** row 4c writes every past ledger day in the eight languages and then shows the language
chips; the reviews written at grading move to a new row 4d. The four days written before the
confidence rule changed (2026-12-05, 2026-12-10, 2026-12-12, 2026-12-13) are written again. The
chips stay hidden until 4c is done, though a visitor's browser language already picks the page's.
This was chosen over keeping the four days as written, over one bigger 4c with the reviews, and
over showing the chips now. **Why:** before 4c only 157 of 395 guesses have their texts, so most
History cards would show in English, marked; the four days dropped "our confidence is low" under
the old prompt; the reviews are not guesses and need their own check and a step in the score job.
**Retires:** the reviews in 4c. **Where:** [step 96](steps/languages.md), the amendment of
2026-12-14 before 4c's runs.

## 2026-12-14: Found online, by search and AI answers, after the languages, by the owner

**What:** step 103 audits how people find the predictions page online: through search engines
(SEO), through answer boxes and voice answers (AEO), and through AI tools that write answers
from the web (GEO and AIO). It finds how to improve each and does as much as can be done. It
starts once step 96's translations are all in place (rows 4c and 4d). **Why:** the page is
public but little seen; nine languages widen who can find it, so the audit waits until every
page exists in every language. **Retires:** nothing. **Where:** [the roadmap](roadmap.md), step
103; its spec is written first.

## 2026-12-13: The Stats charts fixed, by the owner

**What:** step 102 fixes what an audit of the Stats tab's *Day by day* charts failed: axis text
too small on a phone, a waiting grey that cannot be seen, an orange under 3:1, one result in two
colours, a chart mostly of open predictions, and a line drawn through two points. This was
chosen over also adding charts to the *Every number* sub-page, and over waiting. **Why:** the
owner asked for better charts; with 5 news guesses graded, charts on the sub-page would be mostly
empty until spring. **Retires:** the green and red of the count tiles' *came true* and *did not*.
**Where:** [step 102](steps/chart-fixes.md).

## 2026-12-13: Free links for the evening's guesses, by the owner

**What:** the news guesser never keeps a guess whose source is a bloomberg.com link. The prompt
asks for a free report of the same news, and the code drops a guess that still links Bloomberg.
Its guesses are kept as `news-3`. This was chosen over leaving the prompt as it was to keep step
71's comparison clean. **Why:** step 71 found that 9 of the first week's 52 guesses linked a
Bloomberg article that readers cannot open, and that for 8 of them a free report of the same news
existed; `news-2` already has 107 guesses for the comparison. **Retires:** the prompt's leave to
link Bloomberg "only where none does". **Where:** [step 101](steps/free-links.md).

## 2026-12-12: Hosting read on the host vote and the opening, by the owner

**What:** step 95 reads a host's index after the host vote (the month, quarter and year) as well
as over the quarter before the opening and the year after, chosen over the opening alone. **Why:**
the vote is the news; the opening is known some seven years ahead. **Retires:** nothing.
**Where:** [step 95](steps/hosting.md).

## 2026-12-12: The day's guesses kept through an outage, by the owner

**What:** the 14:00 draft no longer stops when GitHub cannot be reached: it makes the guesses,
keeps them in a local commit (`kept-<day>`) when it cannot publish them, and is restarted every 15 minutes until
23:00 New York; the next run that reaches GitHub publishes what was kept. **Why:** on 2026-12-11
the network was down at 14:00 and the day has no guesses; the owner: "If we cannot publish
predictions we must store them locally". **Retires:** the draft's stop after three minutes
without GitHub. **Where:** [step 100](steps/outage-guesses.md).

## 2026-12-12: Step 96's part 2 on a guess loosened twice, by the owner

**What:** before row 4b, part 2 of the fact check on a guess changes twice: the language a reader
names passes when it is the text's language or its base ("Chinese" for Simplified Chinese), and a
point's direction fails only when the reader reads the opposite way (up against down) or finds it
missing, not when one of the two is "none". **Why:** on row 4a's second hand-run day these two
held 11 of the 12 guesses held back, none for a wrong text: the reader naming Chinese "Chinese",
and readers reading a direction into a neutral note ("the split in OPEC+") where the extractor gave
none, or the reverse. **Retires:** the exact language name and the exact direction per point.
Both loosen a check after seeing results, so the held-back bar is judged again on 4b's two
evenings. **Where:** [step 96](steps/languages.md), the amendment before row 4b.

## 2026-12-11: A light and dark switch, by the owner

**What:** the predictions page and its stats sub-page get a button that switches between light
and dark and remembers the choice; built as step 99, before step 96's row 4a. **Why:** asked by
the owner ("we need light dark themes switcher on UI"); the page followed the device alone. The
order was the recommended one; the owner did not choose it. **Retires:** nothing. **Where:**
[step 99](steps/theme-switch.md).

## 2026-12-11: Step 96's row 4 split in three

**What:** row 4 of step 96 goes in three pull requests: 4a, the `languages` command and the page
showing a guess's words in the reader's language, tried by hand on past days, the release job
untouched; 4b, the command in the 14:00 job and two evenings run end to end; 4c, the past guesses
written, the reviews, and the language chips shown. **Why:** the row holds a new command, a change
to the job installed on the owner's laptop, about 340 calls of backfill (268 guesses over 19 days)
and the chips; the command is measured by hand (its calls and time against the 36-call and 18:00
bars) before the job depends on it, and the job comes before the backfill, since each day without
it adds about 18 calls. **Retires:** row 4 as one pull request. **Where:** [step 96](steps/languages.md).

## 2026-12-10: Step 96's row 3b split in two

**What:** row 3b of step 96 goes in two pull requests: 3b, the sayings and USDA lines and the way
every Python-written line becomes a name and a list of keyed parts; 3c, the food basket on those
parts. **Why:** the lines need about 250 new strings, five times row 3a's, 206 of them the basket's
food names, examples and index names; the small half proves the way before the large one uses it.
**Retires:** row 3b as one pull request. **Where:** [step 96](steps/languages.md).

## 2026-12-10: Step 96's row 3 split in two

**What:** row 3 of step 96 goes in two pull requests: 3a, the ten study sections' own words, all
static prose, into the catalogs and eight more languages; 3b, the food basket, USDA and sayings
lines, which the Python writes in English today, as facts and keys worded by the page. **Why:**
the two are different work: 3a is about 23 KB of prose with hand-written numbers, 3b reworks
`basket_words` and its country forms as row 2a reworked the cards; the same split was made for
row 2. **Retires:** row 3 as one pull request. **Where:** [step 96](steps/languages.md).

## 2026-12-10: The restyled cards keep a light ground, by the owner

**What:** step 97's cards get back a very light ground (`#fafafa`, dark `#1c1c1c`) under the
thin rule, every text on it held to 7:1; the people bar stays missed and the owner's approval of
the screenshots decides the merge. Chosen over shipping the bare rules or dropping the restyle.
**Why:** two fresh readers picked the old page, the second for its soft tinted cards.
**Retires:** "cards lose their tint" in the spec's way. **Where:** [step 97](steps/page-restyle.md#results).

## 2026-12-09: Step 96's row 2 split in two

**What:** [step 96](steps/languages.md)'s row 2 becomes 2a (the forecast cards, the Stats tab's
kinds, the day-by-day charts) and 2b (the stats sub-page per language, with Babel); the food
basket, USDA and sayings lines go to row 3. **Why:** one change was too big to review and test at
once; the cards are what [step 97](steps/page-restyle.md)'s restyle waits on; and the basket,
USDA and sayings lines are read inside their study sections, which row 3 writes. **Where:**
[step 96](steps/languages.md), *The steps*.

## 2026-12-09: Guesses from our studies, by the owner

**What:** two studies' *up* answers made into guesses on their events' days, by code, labelled
*our guess from our studies* and scored apart: a country's index the next close after its hockey
team loses at the 2027 World Championship, and orange juice over the week after a Florida
hurricane landfall. Built by 2027-04-30, the first events coming in May. Chosen over adding hockey
wins (*about the same*, which the ledger cannot hold), German petrol after OPEC+ (*can't say*, its
closest cell missing the bar) and building now to sit idle. **Why:** the owner asked whether the
studies could give predictions; only these two answered, and neither held walk-forward, so a guess,
never a forecast. **Where:** [step 98](steps/study-guesses.md).

## 2026-12-09: The page restyled for reading, by the owner

**What:** the predictions page and its stats sub-page restyled after a newspaper's principles:
serif headlines, near-black text on white, thin rules instead of tinted cards and shadows, no text
under 15 px, every text colour at 7:1 contrast or better. Two free typefaces (Source Serif 4,
Source Sans 3) kept in the repository and served with the page; one dark-blue accent; built after
step 96's next pull request. The owner chose these three over Google Fonts or system fonts, keeping the
purple and pink, and restyling first. **Why:** the owner's ask: "make it closer to
https://www.nytimes.com/ clean fonts, high contrast perfect readability"; the principles, not
that paper's licensed typefaces or look. **Retires:** the purple accent and the pink guess card.
**Where:** [step 97](steps/page-restyle.md).

## 2026-12-09: The page in nine languages, each written natively, by the owner

**What:** the predictions page, everything on it, in the native languages of the countries its
regions and studies cover: English, French, German, Italian, Spanish, Dutch, simplified Chinese,
Japanese and Ukrainian (Ukraine added by the owner the same day). Every new forecast is published
in all of them at once. Each language's words are written in that language from the same facts,
not translated from the English, and pass a fact check before publishing. Chosen over the page's
frame alone or a few languages first, and over translation. **Why:** the owner's ask, word for
word in [step 96](steps/languages.md); the euro area's languages kept to its five largest
economies', the owner's answer the same day. **Retires:** the page's English-only rule, implicit until
now. **Where:** [step 96](steps/languages.md).

## 2026-12-08: Big sports events, matches then hosting, by the owner

**What:** the sixth domain goes as two steps, the matches first (step 94), then hosting the
Olympics and the World Cup (step 95), chosen over either alone or skipping it. The matches are
national teams' games in soccer (the World Cup and the European Championship), ice hockey,
basketball and baseball, each against its country's main index the day after; American football,
which has no national team, as the S&P 500 on the Monday after the Super Bowl and Canada's TSX
after each game a Canadian team plays a US one in an NHL, NBA or MLB final, chosen over the Super
Bowl alone or leaving it out. **Why:** the owner asked for the five sports. **Retires:** nothing.
**Where:** [step 94](steps/sports-results.md).

## 2026-12-08: Layoff news from companies' own filings, by the owner

**What:** the fifth domain, the unemployment rate after layoff news, reads layoff news as US
companies' 8-K filings under Item 2.05 (committing to cut jobs or close sites) from EDGAR, counted
by month and set against the same month a year earlier, the rate FRED's `UNRATE` over the next
month, quarter and year by `follows`' rules counted in monthly readings. Chosen over Challenger,
Gray & Christmas's monthly job-cut count (its free history unchecked), only the filings naming
1,000 jobs or more (fewer events, each read from its text) and skipping to the sixth domain.
**Why:** free, dated to the day since 2004 and filed by the companies themselves. **Retires:**
nothing. **Where:** [step 93](steps/unemployment-after-layoffs.md).

## 2026-12-05: Sayings graded against their chance rate

**What:** an old market saying is graded each year right or wrong, and *holds* by the glossary's
bars with one change: the binomial test is against the saying's *chance rate*, how often a claim
of its shape comes true in the same years without it, not against 50%. For a rise, the share of
spans of its length that rose; for a match of two ways, *p·q + (1−p)(1−q)*; for two halves of
equal length compared, 50%. **Why:** the S&P 500 rose in most years since 1970, so against 50% a
saying that only says "up" would hold on the market's drift alone. **Retires:** nothing.
**Where:** [step 83](steps/market-sayings.md).

## 2026-12-05: Germany's shop price after China's kinds of food, by the owner

**What:** step 81 found Open Prices closable for Germany (a price every month for 8 of 9 kinds,
the 14 read by hand right); the owner chose to keep the order, China's kinds of food next and
Germany's shop price later, its place not yet set, over building it first or not at all.
**Why:** not given. **Retires:** nothing. **Where:** [step 81](steps/open-prices.md#results),
the checklist's note b.

## 2026-12-04: A new page by country and tab, by the owner

**What:** the predictions page becomes one page with a row of regions (World markets and eight
countries or blocs, chosen over the six countries alone) and three tabs: Today (up to four
approved cards, the rest behind "show all", chosen over always four), History (every earlier day
and each market's thread, facts first; the model's reading of why later, chosen over both at
once) and Stats (four counts per kind beside the usual way's score). It comes before Open Prices
and the six domains, chosen over after them, since it changes how they are shown. The owner
approved a mock-up on 2026-12-04, with earlier days on History only. **Why:** the page is one
long scroll and the record is on a second page; a viewer could not see by country, or see at a
glance how many guesses came true. **Retires:** the separate stats page, which links to the new
tab. **Where:** [step 80](steps/new-page.md).

## 2026-12-07: German pump prices from the EU's Oil Bulletin, by the owner

**What:** German pump prices go as two steps: the history test after OPEC+ decisions from the
European Commission's Weekly Oil Bulletin, Germany's weekly petrol and diesel since 2005 (step
91), then today's prices near a few places from Tankerkönig's live API, a sample named as such
(step 92). Chosen over Tankerkönig's archive alone, which needs a separate verified account, is
licensed non-commercial only and runs to one file a day for every station since 2014. **Why:**
the Bulletin is free, needs no account and is small, and has the US weekly series' shape, so
step 85's rules carry over; Tankerkönig's key gives today's prices only. **Retires:** the
2026-12-06 entry's Tankerkönig as the German history's source. **Where:**
[step 91](steps/germany-pump-after-opec.md).

## 2026-12-07: Softs after events from the front month, by the owner

**What:** step 90, the cocoa, sugar and orange juice futures after crop reports and Florida's
hurricanes and freezes, reads Yahoo's front-month series and leaves out every event whose span
holds a roll day, as coffee's front month is read; its spans are the day and the week only.
Chosen over closing step 90 on step 89's evidence. **Why:** step 89 found no free per-contract
prices; a span of days can drop the few events a roll touches, where a month's season cannot.
**Retires:** for step 90, the 2026-12-07 rule that a futures step stops without per-contract
prices. **Where:** [the spec](steps/softs-after-events.md).

## 2026-12-07: Today as one list, and a Studies tab, by the owner

**What:** Today shows one list of open forecasts, both our guesses and the usual way, each by the
day it was made: four cards of the newest day, "Show more" for the rest of it (every guess the
evening's ledger kept, up to 50), and "Show forecasts from *date*" adding one older day per click,
each with its four and its Show more; a forecast whose time is up shows its grade. Each card names where it came from. The fixed
sections (old sayings, mortgage rates, pump prices, the UK's energy cap, the food baskets) move,
unchanged, to a fourth tab, *Studies*; the heading *This year* goes. Chosen over keeping the two
blocks apart, renaming them, or taking the sections off the page; the tab's name, the usual-way
cards by their day and the dated link were the owner's picks. **Why:** the owner read *This year*
as more of the day's forecasts, and the two blocks differ in origin, not span: our guesses run 12
days to a year, as the usual way's do. **Retires:** step 80's *This year* on Today. **Where:**
[step 87](steps/today-list.md).

## 2026-12-07: Chocolate, sugar and orange juice three ways, by the owner

**What:** the fourth domain of 2026-12-04 goes as three steps: shop prices after world prices
(IMF's monthly cocoa, sugar and orange prices against US shop prices, no contract rolls), then
the futures' own seasons, then the futures after dated events (crop reports, Florida hurricanes
and freezes). Each futures step opens with a probe for free prices of each contract, and stops
as *not buildable from free data* if there are none. They go before German pump prices while
Tankerkönig's key, requested by the owner 2026-12-07, is awaited, and after step 87. Chosen over
one of the three alone. **Why:** the owner asked for all three. **Retires:** 2026-12-04's "from
futures" as the only way for this domain. **Where:** the steps' specs, when written.

## 2026-12-06: The Ofgem cap as a fact and a guess, by the owner

**What:** step 86 shows the UK's Ofgem price cap on the page's UK part (the cap now and the one
announced next, with its change) and, before each announcement, *our guess* of its direction,
read from Dutch wholesale gas (TTF) over a window like Ofgem's, kept before the announcement and
scored apart. Chosen over the cap as a fact alone, and over UK markets (the pound, the FTSE 100)
measured after each announcement. **Why:** the cap is what a British household pays; once
announced it is a fact, and a guess before it is the only call the rules allow ahead of it. The
cap is computed from wholesale prices, so the guess should mostly be right by the formula, and the
page says what it is read from rather than claiming skill. About 26 announcements since 2019 are
too few for a `follows` table, and the markets after them are not what a household feels.
**Retires:** nothing. **Where:** [step 86](steps/ofgem-cap.md).

## 2026-12-06: Fuel and heating in three steps, by the owner

**What:** the third domain of 2026-12-04, what people pay for fuel and heating, goes as three
steps: US pump prices for petrol and diesel after OPEC+ decisions (step 85), then the UK's Ofgem
price cap (step 86), then German pump prices from Tankerkönig in a later step, its free key to be
made by the owner then. Chosen over all three in one step, or the US alone. **Why:** one flow or
one set of markets per pull request, and no account is needed for the first two. **Retires:**
nothing. **Where:** [step 85](steps/pump-after-opec.md).

## 2026-12-04: Six domains viewers feel, after Open Prices and China, by the owner

**What:** after Open Prices and China's kinds of food, six domains, one step each and in this
order: (1) folk market sayings, graded on the S&P 500's own closes ("Sell in May", the Santa
Claus rally, the January barometer, the Super Bowl indicator, the presidential cycle); (2) the
30-year mortgage rate (Freddie Mac's weekly rate, FRED `MORTGAGE30US`) after Fed decisions;
(3) what people pay for fuel and heating: US weekly pump prices for petrol and diesel (EIA),
the UK's Ofgem price cap as a scheduled event, German pump prices (Tankerkönig, free key);
(4) chocolate, sugar and orange juice, from futures, their contract rolls handled; (5) jobs for
the person: the unemployment rate after layoff news; (6) big sports and cultural events (the
World Cup, the Olympics), expected to show little. The owner first chose the first three in this
order, then all six. **Why:** the project forecasts mostly what traders watch (yields, the dollar,
indexes) and reaches what a viewer pays through stand-ins (a gasoline fund, homebuilders); these
are the things a viewer feels or talks about, and the sayings are the fortune teller's own
content, needing no new source. **Retires:** nothing. **Where:** each domain's spec, when written.

## 2026-12-04: Open Prices and China's kinds of food after GDELT, by the owner

**What:** after step 79 (GDELT), two steps, in this order: a probe of Open Prices (Open Food
Facts's shop prices, sent in by shoppers with a receipt or price-tag photo, ODbL) for an example
shop price beside Germany's, Switzerland's and the UK's kinds of food; then China's kinds of food
from the statistics bureau's new data platform, shown with the year's change, no forecast until
30 spans are called. Chosen over doing either before GDELT, or neither. Of the other sources the
owner sent on 2026-12-04, WFP's prices (HDX, and its Kaggle copy) cover none of the six countries
but China, to 2020; the World Bank's diet costs, Our World in Data's charts, FAO's Data Lab and a
DataBazaar upload add nothing the baskets can use. **Why:** both close a ✗ in
[the checklist](extending.md#a-new-countrys-food-basket-the-checklist), and step 78 found the
route for China ([results](steps/dbnomics.md#results)); GDELT was chosen first. **Retires:**
nothing. **Where:** [step 78](steps/dbnomics.md), the checklist's notes b, e and f.

## 2026-12-04: Second price sources before DBnomics and GDELT, by the owner

**What:** the next three steps, in the owner's order of 2026-12-03 ("the best and most logical
order"): step 77, a second free price source for each market that has one; step 78, a probe of
DBnomics for China's, Germany's and Switzerland's food detail (and econ-data-harvester's route to
China's statistics bureau); step 79, a probe of GDELT for events already measured. For step 77,
Stooq, the first choice, answers with a browser check; on 2026-12-04 the owner chose FRED (three
US indices) and Nasdaq's price history (the nine funds, two companies) in its place, over no
second source for those markets. Kraken alone for crypto, Binance refusing US addresses.
*Amends* 2026-11-24's "no new crypto source": Kraken is added as a second source only, never for
history. **Why:** a Yahoo failure on a release evening loses that call and the grades due that
day, and has before; the probes lose nothing while they wait. **Retires:** nothing.
**Where:** [step 77](steps/second-sources.md).

## 2026-12-03: One domain guesser, oil, by the owner

**What:** a third evening guesser, for oil only (Brent, US petrol, US energy companies), handed
an *oil brief* of EIA's weekly stocks, the markets' closes and base rates, our oil tests and the
day's oil headlines; graded apart beside the news and grounded guessers. Its guesses are signed
on the public page "Predicted by our AI oil expert", the owner's words. No persona is built: the
prompt is not told it is an expert; the brief is what is tested. Chosen over a full set of
domain personas at once, waiting until 2027-01-31, or dropping the idea. **Why:** a persona adds
no knowledge, but data an expert would read might; one domain first, where the data is free and
our oil record exists, shows whether it does before more are added. **Retires:** nothing.
**Where:** [step 76](steps/oil-expert.md).

## 2026-12-03: The USDA's food forecasts graded, then shown, by the owner

**What:** ERS's Food Price Outlook, found by step 65, is graded first (how often its forecasts
made a year ahead held the year's change, as first published and by its current method), then
shown on the predictions page with that record. Chosen over grading only, showing only, or
skipping it. **Why:** an official forecaster's own record tells a reader how far to trust its
numbers, and sets ours beside a known yardstick. **Retires:** nothing. **Where:**
[step 75](steps/usda-food-forecasts.md).

## 2026-12-02: Bloomberg's headlines for the evening's guesses, by the owner

**What:** each evening the news guesser is given the day's items of Bloomberg's free RSS feeds
(Markets, Economics, Businessweek) before it searches; its guesses become prompt version
`news-2`. Chosen daily over a weekly Businessweek run. **Why:** Bloomberg is one of the leading
sources of business news; the guesser's own searches leaned on smaller sites. Its articles are
paywalled, so only the feeds are read, and a guess links a free report of the same news where one
exists. **Retires:** nothing; `news-1`'s record stays. **Where:** [step 71](steps/bloomberg-headlines.md).

## 2026-12-02: One feature checklist for every country's food basket, by the owner

**What:** each country's food basket is held to one list of features, in
[extending.md](extending.md#a-new-countrys-food-basket-the-checklist). A new country's spec marks
each feature done, not needed or not possible, with the reason; a step that adds a feature to any
country adds its row and marks every country in the same change. **Why:** four countries were
built one spec at a time, and what one had the next could miss unnoticed: the US whole-food lines
still show an index number where the other three say the year's change. **Retires:** nothing.
**Where:** the table and its reasons, in `docs/extending.md`.

## 2026-12-01: The food basket for each country, products first, by the owner

- **What:** every supported country gets a food basket. Each product is tracked on its own where
  the country publishes its price or its own index. A product is forecast where its history
  passes the US basket's test. Where none can be, the country's food price index as a whole (its
  basket) is forecast instead. One country per spec and pull request, the UK first.
- **Why:** asked for by the owner, who chose this over a single basket line per country, a lower
  bar for short histories, or waiting. Only the US publishes item prices over decades. Elsewhere,
  item histories are short or stopped, so an item without 35 years is shown with no forecast,
  never with a weaker test.
- **Retires:** nothing.
- **Where:** [step 67](steps/uk-food-basket.md), the UK, and one spec per later country.
- *Amended 2026-12-01, by the owner:* "all of them one by one". The order: Canada
  ([step 68](steps/canada-food-basket.md)), then the euro area, Germany, Switzerland and China,
  each as its data allows. Where a country's item prices are too short but its CPI has an index
  per food, as in Canada, each food is tested on its index, with a product's current price shown
  beside it as an example.
- *Amended 2026-12-02, by the owner:* the euro area is skipped. Its food indexes start in 1996,
  about 25 forecasts, under the test's 30, so every line would have none. Germany, its largest
  country, comes next ([step 69](steps/germany-food-basket.md)), then Switzerland and China.

## 2026-11-30: Day by day, charts of the predictions, by the owner

- **What:** step 66 adds two charts per kind of prediction to the stats page: by the day made,
  how many came true, did not and are still waiting; and by the day decided, the share that came
  true that day and so far. Each kind has its own charts, never added to another's.
- **Why:** asked for by the owner. Kinds stay apart because guesses are scored apart from tested
  forecasts (CLAUDE.md, amended 2026-11-22).
- **Retires:** nothing.
- **Where:** [step 66](steps/day-by-day.md).

## 2026-11-30: The food basket, item by item, by the owner

- **What:** step 65 adds US food prices to the predictions, each item separately. These are the
  52 foods and drinks in BLS's monthly average prices and CPI's three food indexes, tested and
  stated as home prices are (step 48). USDA's food plans and Food Price Outlook follow if they
  can be read.
- **Why:** asked for by the owner, after a question about a US food basket index. It reverses
  the same evening's answer "nothing new before the gate", as a phase 5 step, one a pull request
  (2026-11-20, answer 1). The forecasts are a year ahead and graded a year out, after the gate.
- **Retires:** nothing.
- **Where:** [step 65](steps/food-basket.md).

## 2026-11-30: The runner logs a day the laptop misses, by the owner

- **What:** before the shadow passes, the runner's morning opens its own calls pull request for
  the rows the laptop has not logged by 08:45 New York, and merges it when every row is silent;
  the laptop's late job then skips the day. Waiting for the two counting days (step 3) was the
  other choice on the table.
- **Why:** one lost release breaks the gate's loop bar, and the lid has lost one (2026-11-06).
  The runner's mornings were on time with the laptop's rows on both days compared (2026-11-19
  and 2026-11-25); its fails were in the evening.
- **Retires:** step 21's "a shadow run opens no pull request", for this one pull request.
- **Where:** [step 21](steps/loop-off-the-laptop.md), `.github/workflows/jobs.yml`,
  `scripts/release-day.sh`.

## 2026-11-30: The shadow's second fail: the stores made equal, the shadow run again, by the owner

- **What:** after the shadow's second fail (2026-11-25, *the same evening*), the runner's store
  is replaced once with the laptop's (its database and its Nasdaq, TradingView and Fed caches),
  uploaded 2026-11-30 14:13 UTC. The shadow is run again on two new release days, from claims on
  2026-12-03 and the jobs report on 2026-12-04, with the three bars and the 2026-12-18 date
  unchanged. Of the choices on the table, the owner declined loosening the evening bar to the
  logged rows' grades and ending the shadow with the loop kept on the laptop.
- **Why:** the two stores differed, not the jobs. On 2026-11-25 #465 asked Nasdaq again for the
  324 days whose cached reply was a vendor error, on the laptop alone; the runner's store still
  held those 324 errors. So for 7 old claims weeks the runner took TradingView's forecast, while
  the laptop, now holding Nasdaq's, left them out as the two disagree. That gave one line of
  `score.txt` (claims' XLU replay) that differed. The laptop's store is the record, and its
  `load-surprises`, replayed on a copy, reproduces its 700 claims weeks.
- **Retires:** nothing. A third fail comes back here.
- **Where:** [step 21](steps/loop-off-the-laptop.md#results).

## 2026-11-27: New sources: the 2-year yield first, then US releases with forecasts, by the owner

- **What:** the next sources are the US 2-year Treasury yield (FRED's `DGS2`) as a new market
  (step 63), then the US releases TradingView lists with forecasts that we lack: producer prices,
  Michigan sentiment, job openings, housing starts and durable goods.
- **Why:** every link that holds compares a release with its forecast and reads a short-term
  interest rate or a currency. Kinds with no expected figure (steps 26 to 30), and the new
  countries (steps 52 to 54), found nothing that holds. The 2-year is the market most sensitive
  to US releases, and the TradingView flows already read releases of this shape. Chosen over EIA's
  weekly oil and gas stocks, USDA's crop reports, and the Asian indexes, silver and copper the news
  scan found, which stay candidates.
- **Retires:** nothing. GDELT stays out ([Precision](precision.md)); Treasury auctions have no
  free expected yield; Polymarket (step 60) stays after the 2027-01-31 gate.
- **Where:** [The 2-year yield](steps/two-year-yield.md); [Roadmap](roadmap.md), step 63.

## 2026-11-26: Big moves explained, and the news scanned for markets we miss, by the owner

- **What:** each weekday the evening finds the big moves in the markets we track from the stored
  closes, checks each against our open calls and guesses, and asks the Subscription LLM for its
  reason; it also scans the day's news for big moves in markets we do not track. Built as step 62;
  a month of it is read in January 2027.
- **Why:** the owner asked to learn from the moves we did not see coming. Starting from our own
  closes catches every move in what we track, reported or not; the news is read only where the
  closes cannot see. Chosen over reading each country's papers first, which is costlier and
  reports what readers care about, and over the closes alone, which miss the markets we lack.
- **Retires:** nothing; Polymarket (step 60) stays after the 2027-01-31 gate.
- **Where:** [Big moves, explained](steps/big-moves-explained.md); [Roadmap](roadmap.md), step 62.

## 2026-12-02: Five new guesses a day on the page, by the owner

- **What:** each day the public page gets five new guesses from that day's news, in five
  different areas where the day's guesses allow it, the best of the rest otherwise; up to 50 are
  made a day, as before. Earlier guesses still open stay on the page, folded below the day's.
- **Why:** asked for by the owner, who saw only old guesses on the page: none new since
  2026-11-25, as staying cards held their areas for weeks. "We should be attractive for reader but
  also provide meaningful predictions."
- **Retires:** step 61's rule that a card holds its area until its last day.
- **Where:** [step 70](steps/five-a-day.md).

## 2026-11-25: One front-page card per area, after step 57, by the owner

- **What:** the predictions page holds at most one card per area, long-run forecasts and guesses
  alike, with room for every area; built as step 61, right after step 57 and before step 58.
- **Why:** the page looked the same from day to day. Its cap of five was full: three long-run
  cards (the S&P 500 and the Nasdaq, both stocks, and home prices) and three guesses kept until
  graded, so none of the evening's guesses could join before 2026-12-04, though they span 30
  markets. Chosen over measured company-results forecasts and over fixing the guesses' lean to
  *down* (40 of 52), both left open.
- **Retires:** the front page's cap of five.
- **Where:** [Roadmap](roadmap.md), step 61.

## 2026-11-24: The jobs share the store; Polymarket after the gate; the draft printed both ways, by the owner

- **What:** three choices. The release-day and evening jobs keep the one store the sessions use,
  each command waiting up to 30 minutes for a held store, then stopping with one line (step 57's
  R5). Polymarket's busiest markets are read, after the 2027-01-31 gate, to choose which kinds of
  events to add next (step 60). Step 58's draft is printed both by a `fortuneteller approve`
  command after a desktop notification and, when a session is open, in the session.
- **Why:** a store of the job's own would go stale on the S&P 500 companies' prices and on every
  load done by hand; Polymarket's questions say what people care about, but few match a market's
  move over a span and its history is short; the command works with no session open, the session
  is where the owner already approves drafts.
- **Retires:** R5's own store and cache under `~/.local/share/fortuneteller/`; the open question
  on step 58's roadmap row.
- **Where:** [Step 57](steps/technical-fixes.md), R5; [Roadmap](roadmap.md), steps 58 and 60.

## 2026-11-24: Nasdaq's cached refusals asked again, after step 57, by the owner

- **What:** the 324 Nasdaq calendar days cached as "Error while calling vendor" are deleted and
  asked again once (about 22 minutes at Nasdaq's pace), as a small change after step 57; every
  output is compared before and after, and each expected value recovered is listed.
- **Why:** step 57's R1 found them read since as days without releases; R1 keeps no new refusal
  but left these, so that nothing measured changed within step 57.
- **Retires:** [Precision](precision.md)'s *Now* for them, once done.
- **Where:** [Status](status.md); [Precision](precision.md), *Nasdaq's refusals kept before step
  57*, which reaches `main` with R1 (#451).

## 2026-11-24: Bitcoin's and ether's weekend closes, from Yahoo, after step 58, by the owner

- **What:** the price loader keeps Saturday's and Sunday's closes for bitcoin and ether, which
  Yahoo already sends and the loader drops for every market; a small step 59, after the publishing
  schedule. No new crypto source (Binance, Coinbase, CoinDesk).
- **Why:** a crypto guess made at a weekend is graded from Monday's close, and a weekend's news
  reaches crypto's price before any stored close. The prices are already free from Yahoo; Binance
  refuses US addresses, where the runner of step 21 works, and CoinDesk is news, whose reading
  (step 20) is parked until the 2027-01-31 gate.
- **Retires:** nothing.
- **Where:** [Roadmap](roadmap.md), row 59.

## 2026-11-24: Correct what the page claims before widening, by the owner

- **What:** the required fixes of two outside reviews of 2026-11-24 come before any new flow: the
  business review's eight first, as [step 56](steps/honest-page.md); then the technical review's,
  step 57, one pull request each; then the publishing schedule, step 58. Within step 56, by the
  owner: the page shows counts, not tenths; the consensus figures leave the public seeds and the
  history stays; the maker has no money in any market shown; guesses name no single company;
  guesses stay on the front page with a look of their own.
- **Why:** the reviews found that the page claims more than its numbers: guesses graded from a
  price their writer had already seen past, long-run drift labelled a tested forecast, a guess
  card that looks like a tested one, and a rule against tenths broken. Every evening adds up to 50
  more guesses under the old baseline, so that fix comes first.
- **Retires:** a guess's baseline as the close before the first weekday after its evening; the
  *Tested on the past* label on long-run cards; "about N times in 10".
- **Where:** [what the page claims, corrected](steps/honest-page.md), step 56.

## 2026-11-23: Guesses are judged against the base rate, with a control guesser, by the owner

- **What:** a guess counts as skill only by how far guesses beat their markets' base rates (the
  *excess*), not by how many came true. A *grounded guesser*, given the base rates and the
  forecasts that hold, runs each evening beside today's *news guesser*, which stays unchanged as
  the control; the grounded prompt is refined one numbered change at a time, each judged against
  the control.
- **Why:** the owner's aim is guesses that come true more often than the base rate. Of three ways
  (score only; give the guesser the record; the same with a control) the owner chose the control:
  run side by side, the same market moves hit both guessers, so the difference is the prompt's,
  where one after the other a calm month against a falling one would decide it. Steps 41 to 43
  showed the model finds no rule the record lacks, so here it is given the record instead.
- **Retires:** nothing; the guess ledger's count of guesses that came true stays beside the excess.
- **Where:** [guesses against the base rate](steps/guesses-vs-base-rate.md), step 55.

## 2026-11-23: Readers follow on LinkedIn, no sign-up on the site, by the owner

- **What:** a reader who wants the results follows the owner on LinkedIn, where the Monday post
  gives them; the site gets no email list, feed or sign-up. The first post tells a story (the
  laptop that slept through the jobs report, the patterns that failed, the one that held) and
  asks readers to follow.
- **Why:** of three options (follow on LinkedIn, an email list, an RSS feed) the owner chose the
  one with nothing to build; step 23 already makes the profile the channel.
- **Retires:** nothing.
- **Where:** [be seen](steps/be-seen.md), step 23.

## 2026-11-23: The runner may open issues

- **What:** the runner's morning opens an issue when the laptop has not logged the day's calls by
  08:45 New York, or when its own evening was never started; the laptop's evening opens one when
  the runner's morning was never started. A source's 5xx is asked again twice before it fails.
- **Why:** a machine that sleeps or a timer that never asks cannot report itself: the jobs report
  of 2026-11-06 and the evening of 2026-11-17 went unseen, and one HTTP 500 lost 2026-11-19's
  evening. The gate needs four straight weeks of release days, none missed.
- **Retires:** step 21's "a shadow run opens no pull request and no issue", for these two issues.
- **Where:** [the loop's safety nets](steps/loop-nets.md), step 46.

## 2026-11-22: Canada, China and Switzerland, by the owner

- **What:** three countries' news and markets, one step each: Canada (step 52), China (53),
  Switzerland (54), each built as step 25 built the Bank of England and the Bank of Japan. Step 46,
  the loop's safety nets, keeps its date (before 2026-11-25) and goes before step 53.
- **Why:** the owner asked for areas with no tested forecast to be tested on news, and for one more
  country, then chose three after a count of each candidate's releases with forecasts on
  TradingView's calendar (2008 to 2026): Canada its inflation (225 releases), jobs and retail
  sales, and the Bank's 152 decisions; China its inflation, trade and factory reports, its loan
  rate only from 2019; Switzerland its inflation and the SNB's 76 decisions. The ECB, the BoE and
  the BoJ gave *can't say* on their own currencies, so tested forecasts in currencies are not
  expected; the new markets are open to the guesser at once.
- **Where:** [Canada](steps/canada.md); China's and Switzerland's specs follow.

## 2026-11-22: One card per area on the front page, by the owner

- **What:** the front page shows one card per area of markets (eight: stocks, interest rates and
  inflation, currencies, energy, gold, food, crypto, homes), tested forecasts first.
- **Why:** the owner saw three of five cards on the stock market and asked for more areas. The
  guesses already spanned many; the page's choice did not. Of three ways (one per area, at most
  two on stocks, one per area with the guesser asked to cover every area) they chose the first.
- **Where:** [Fortuneteller predicts](steps/predicts.md), amended 2026-11-22.

## 2026-11-22: The site opens on the predictions page, by the owner

- **What:** the site's bare address sends readers to the predictions page, not the scoreboard;
  the scoreboard follows in the bright cards' design.
- **Why:** the owner asked whether the old design was still there. It was the first page readers
  saw, since the bare address went to the scoreboard. Of three ways put to them (open on the
  predictions page and restyle the scoreboard, open on the predictions page only, leave both)
  they chose the first.
- **Where:** [Fortuneteller predicts](steps/predicts.md), amended 2026-11-22.

## 2026-11-22: The front page's guesses approved by the owner, by the owner

- **What:** the guesses the front page shows wait in a pull request of their own each evening,
  where the owner rewords, removes or approves them; merging it publishes them. The ledger of every
  guess is still published the evening it is made, unreviewed. Only the words may change: the
  market, direction, dates and link are locked by a test.
- **Why:** the owner asked to "adjust prediction wording … staging to discuss and approve wording
  before publishing public those 5 only". Of four ways put to them (a pull request each evening,
  a private page with approve buttons, a hidden preview changed through chat, a second model pass
  with no person) they chose the pull request: it works from a phone, keeps every change in
  history and needs nothing new hosted. The ledger stays unreviewed because its timestamp is what
  shows a guess came before its span.
- **Where:** [the front page's guesses, approved](steps/front-staging.md), step 51.

## 2026-11-22: The page as bright cards, by the owner

- **What:** the predictions page is restyled as bright white cards: a market icon and short name,
  a green or orange *Up by* or *Down by* its end date, the days left, and one line of why, with
  the explanation folded away. The stats page matches.
- **Why:** the owner asked for "bright easy to read page adapt for desktop and mobile phones".
  Of five mock-ups shown with that evening's forecasts (bright cards, a scoreboard list, colour
  tiles, a newspaper, a swipe deck) the owner chose the bright cards. They read best for someone
  with no financial education and look the same on a phone and a desktop.
- **Where:** [Fortuneteller predicts](steps/predicts.md), amended 2026-11-22.

## 2026-11-22: Up to 50 guesses an evening, reviewed and learned from, by the owner

- **What:** the guesser makes up to 50 guesses an evening, each with an end date, reasoning, a tag
  and a confidence. Each is graded by the closes, then reviewed by the model against its own
  reasoning, and the reviews become numbered monthly lessons the guesser reads. The front page
  still shows five forecasts at most; a stats page shows every guess.
- **Why:** the owner asked for "as much as possible reasonable predictions with full explanation"
  graded so "we would be able to improve ourselves with the time". Of three options (up to 8 a
  day with a monthly review; no limit; two a day and a stats page) the owner chose a variant of
  the first with up to 50, each checked as reasonable, clear and not repetitive.
- **Kept honest by:** an evening's guesses of a kind count as one try, so many guesses do not
  pass for many proofs; a review never changes a grade; lessons change once a month and are
  versioned, so versions are compared.
- **Where:** [The guess ledger](steps/guess-ledger.md).

## 2026-11-22: No if cards; our guesses beside the record, by the owner

- **What:** the predictions page drops its *if* cards and shows only forecasts: the tested ones
  of step 48, and *our guesses*, the Subscription LLM's guesses from the day's news, each headed
  as a guess, kept before its span starts and scored apart.
- **Why:** the owner found the *if* cards poor ("we need state without any if then") and said a
  fortune teller may guess without a past where it makes sense. Of three options put to them
  (labelled guesses with their own tally; one list; no guesses yet) they chose the first.
- **Retires:** the Legend's *never a model's opinion* and *what has no past is never shown beside
  a record*, and CLAUDE.md's *never before it*, for *our guess* cards only; each is amended with
  this date. Step 47's *if* cards.
- **Where:** [Our guesses](steps/our-guesses.md), [Fortuneteller predicts](steps/predicts.md).

## 2026-11-21: The page states forecasts, by the owner

- **What:** the predictions page says what will happen, not only what follows an *if*: a
  market's own direction over a span where that direction, tested walk-forward over spans that do
  not overlap, holds by rung 2's bar; and, once news has landed, what follows it where its cell
  holds. Every stated forecast is kept in `docs/predicts/forecasts.csv` and graded when its span
  ends; the page shows the tally.
- **Why:** the owner asked for statements like "next year the cost of real estate will grow".
  Of three options put to them (both kinds; the long run only; daily calls with no tested
  record), they chose both; daily calls were not recommended, and step 48 found no market's
  next day holds.
- **Retires:** step 47's rule that every card is an *if*. It keeps: no event called before it
  happens (CLAUDE.md), no percentage, only what holds is shown.
- **Where:** [Stated forecasts](steps/stated-forecasts.md).

## 2026-11-21: The postponed list worked through, the page first, by the owner

- **What:** with nothing to build before Monday, the owner asked what had been postponed. Of the
  items not parked by an earlier decision, the owner chose this order:
  1. step 45, the S&P 500's measured groups on the page and its reports ahead;
  2. step 46, the loop's safety nets;
  3. the `.env` and paths fix from *Known, not yet fixed*, as a small change alongside.

  Everything parked until the gate stays parked.
- **Why:** step 44's reports ahead held two Dow reports before January. The S&P 500 holds the
  strongest link measured (a miss's day, 2,506 of 3,798) and dozens of reports a week. The loop is
  the gate's first bar.
- **Retires:** nothing.
- **Where:** [step 45](steps/sp500-on-the-page.md); [roadmap](roadmap.md) row 45.

## 2026-11-21: Improve for readers before widening, by the owner

- **What:** asked whether to widen or improve, the owner chose to improve, readers first, with the
  Dow's reports called ahead from the links that already hold: step 44, [a page a stranger
  reads](steps/readers.md). New sources and kinds stay after the gate.
- **Why:** the page had one visitor, the owner's, by 2026-11-21; a first-visitor review found its
  first screen jargon and *can't say*, and its week ahead silent. The gate's readers bar is the
  one no step had worked on, and widening adds *can't say* cells, not readers.
- **Retires:** nothing.
- **Where:** [step 44](steps/readers.md); [roadmap](roadmap.md) row 44.
## 2026-11-21: Free sources surveyed, two expected values queued after the gate, by the owner

- **What:** at the owner's ask, a survey of free sources of US economic statistics and of the
  research on how markets meet releases, kept as [free sources](free-sources.md). No free
  consensus with history was found; the Federal Reserve banks' free forecasts are the nearest.
  The owner chose to keep the survey and plan after the gate: the Cleveland Fed's inflation
  nowcast as a second expected value for PCE first (*corrected the same day:* its CPI nowcast has
  been step 4's baseline since 2026-10-05; only its PCE series is unused), then the Philadelphia Fed survey's
  history for GDP, on the roadmap's *Later* list.
- **Why:** the expected value is the part of a surprise the project cannot get free with history;
  the gate (2027-01-31) holds new work until it is passed.
  The same day the owner added Thinking Machines' Inkling 2 Mini (Apache 2.0, 26.4B with
  about 5B active, released 2026-11-20) to the backlog's local models, beside Gemma 3 4B and
  Qwen 2.5 3B; its card reports no classification or news benchmark, and on this machine (no
  GPU, 30 GB) it runs on the CPU, so the labelled set decides.
- **Retires:** nothing.
- **Where:** [free sources](free-sources.md); [roadmap](roadmap.md), *Later* and *Backlog*.

## 2026-11-21: Scores read from filings, tested against moves, by the owner

- **What:** after reading Andrej Karpathy's US job market visualizer (https://karpathy.ai/jobs/:
  BLS pages scored by a model against an anchored rubric, a score and a reason each, drawn as a
  treemap, untested), the owner chose to take its pattern in two steps, exposure first:
  1. **Step 42, exposure scores:** the Subscription LLM scores each S&P 500 member's 10-K business
     description on signed, anchored rubrics (oil, rates, consumer spending); the scores are then
     tested against the members' moves on the OPEC+, CPI, Fed and retail events, by the usual bars,
     and against a sector baseline.
  2. **Step 43, filing severity:** the same pattern on 8-K text ("how bad for shareholders, −5 to
     +5"), to give step 40's filing kinds (restructuring costs, share sales) the direction their
     item codes lack, so they can become flows.
  3. **Later, the treemap** for the page and the weekly post: members sized by value, coloured by
     what followed an event, once a scored cell answers.
- **Why:** step 40 found most big moves come with an industry's or the economy's news, and the
  project cannot say which companies such news hits. Karpathy's version is untested; this one adds
  the safeguards: the model blind to prices and to anything after the text, a second reading with
  a bar, scores as inputs never answers, and the cost (about 1,500 scores) carried by the
  Subscription LLM now, an API paid by tokens later, as his runs through OpenRouter.
- **Retires:** nothing.
- **Where:** [step 42](steps/exposure-scores.md); [step 43](steps/filing-severity.md).
- **Amended 2026-11-21, by the owner:** after step 42's results (the scores sorted nothing the
  industry did not), the owner chose to go ahead with step 43 over pausing the line or dropping
  it: a filing's direction is a different question from a company's exposure.
## 2026-11-21: A model proposes, the records decide, by the owner

- **What:** asked in turn whether the project pays for any service or model, whether a language
  model will forecast, how one would change the whole, and how the forecasting works, the owner
  then chose a flow where a language model plays an economics and statistics expert: it reads the
  records to 2019 and writes rules richer than one kind against one market (a condition before
  the event, a chain to another market); each rule is tested once on 2020 onward by the bars every
  answer meets, and those that pass are graded forward. For now the model runs through the
  owner's subscription, by hand in one session; a model called through an API, paid by tokens, is
  to be considered later. The answers given on the way stand as written:
  1. The code calls no paid service and no model: Yahoo, Nasdaq, the SEC and FRED (a free key)
     for data; GitHub Actions, cron-job.org and Umami's free tier to run and count.
  2. The forecast stays arithmetic on history (2026-11-04): a model may read the news into a kind
     (step 20's part 2, after the gate, on this machine) and may propose rules; it never answers.
  3. A model as the forecaster is declined again: the past cannot test it (it has read the
     outcomes), and its answer has no counts. It could be tried only as a challenger, its calls
     logged before the reaction and graded beside the record's.
- **Why:** the single-kind answers miss what readers ask; a model reads many records quickly, and
  the bars, a test period it did not see and the forward grading keep its rules honest. A rule
  chosen from many fits the past by luck, so the chance line counts every rule written.
- **Retires:** nothing; 2026-11-04 is refined: a model may now propose rules, not only read news.
- **Where:** [step 41](steps/expert-hypotheses.md).

## 2026-11-21: Big moves against the news filed with them, by the owner

- **What:** step 40 starts from the moves, not the news: the S&P 500 members' days of a move
  three deviations or more against the index, from 2011, matched with the 8-Ks filed that day,
  item by item, each against its share on every day; and a hand-read sample of the big moves no
  8-K explains. Asked how to see which news moves prices, the owner chose this over news sites
  read after each move.
- **Why:** the 8-K items are free, dated to the minute and the same on every rerun; news sites
  are paid or refuse scripts. Reading news only after big moves always finds a reason, so every
  item is also counted on the days that did not move.
- **Retires:** nothing. It is a census, not a flow: a kind it finds is measured by a step of its
  own.
- **Where:** [step 40](steps/news-moves.md).

## 2026-11-20: Four more kinds, by the owner

- **What:** asked which kind phase 5 measures next, the owner answered all four offered: S&P 500
  additions (step 35), earnings beyond the Dow, stock splits, and a CEO's conduct with no
  departure; one step each, in that order.
- **Why:** phase 5 goes on (the answers above); the four were the candidates with a free dated
  record or a known gap.
- **Retires:** nothing.
- **Where:** [roadmap](roadmap.md), [step 35](steps/sp500-additions.md).

## 2026-11-20: The owner's answers to the zoom-out

- **What:** four answers, given the same day.
  1. **Phase 5 goes on:** new kinds keep coming, one a pull request, before the gate; the zoom-out's
     freeze is declined.
  2. **The evening's score merges itself:** a score pull request, opened only when every row is
     graded, is merged by `scripts/release-day.sh` once its checks pass; a failed check leaves it
     for a person. The runner's evening (step 21) then finds nothing to wait on.
  3. **A free same-day source for earnings** is looked for, as a step of its own: Nasdaq's
     calendar fills too late for a live call ([step 33](steps/earnings-current.md)).
  4. **The out/hole column stays as it is:** an event outside a market's closes counts in
     neither; the [Glossary](glossary.md) says so.
- **Why:** 1, the owner's choice of 2026-11-17 stands; 2, a person merging before 01:30 Kyiv every
  night is the flaw the shadow found on 2026-11-18; 3 and 4, as asked.
- **Retires:** a person reviewing each score pull request before it merges.
- **Where:** `scripts/release-day.sh`, [step 21](steps/loop-off-the-laptop.md), the Glossary.

## 2026-11-20: The earnings are kept current, by hand, weekly

- **What:** step 33 refreshes step 31's reports each Monday in a pull request, until the gate.
- **Why:** the page's most-held answers (step 32) stop at 2026-11-18 otherwise, and a post quoting
  them grows stale. Nasdaq fills a report's EPS days late, so no evening fetch or live call.
- **Retires:** nothing.
- **Where:** [step 33](steps/earnings-current.md).

## 2026-11-20: The first monthly zoom-out

- **What:** a goldfish, given only the Legend, the roadmap, status and these decisions, zoomed out
  over the plan, as the [Legend](legend.md#how-a-step-is-reviewed-the-elephant-and-the-goldfish)
  asks once a month. Its findings, most serious first:
  1. Phase 5 repeats what phase 4 was opened to stop: nine steps in four days, most *can't say*
     or within chance, while no post has gone out and the readers bar has no count.
  2. The loop bar has no release day yet logged clean on both the laptop and the runner; the
     shadow owes two counting days by 2026-12-18, before the gate's four weeks begin.
  3. 2026-11-19 may be a second shadow failure, which the 2026-11-17 entry sends here before a
     third try; status puts the lost day down to the laptop's FRED failure.
  4. The Bank of England and the Bank of Japan (step 25) went before the euro area, against the
     Legend's "one country at a time once the US answers hold".
  5. Smaller: roadmap rows 21 and 23 and the Later list were behind status; status' *Next*
     repeated step 23's own next part; three items have waited for a release day since before
     2026-11-06 without saying which release ends the wait.
  It would cut: phase 5 until the gate; step 21 to the evening job, or the morning kept on the
  laptop; the popup and *beat the fortune teller* until there are readers.
- **Why:** recorded as found. Finding 5 is fixed in the same change. Findings 1, 2 and 4 would
  reverse the owner's choices of 2026-11-17 (widen the kinds now; the outside timer), so they wait
  for the owner. Finding 3 goes to step 21's spec. What phase 5 did gain: steps 31 and 32 put three
  links that hold on the page, the most of any kind.
- **Retires:** nothing.
- **Where:** [roadmap](roadmap.md), [status](status.md), [step 21](steps/loop-off-the-laptop.md).

## 2026-11-19: Earnings go on the page, and the page shows the placebo's mark

- **What:** step 32 adds step 31's three earnings kinds to the page's *Ask the fortune teller*,
  and gives every cell on the page the placebo's mark, which step 22 left off.
- **Why:** the earnings are the kind the news brings most and three of their links hold
  walk-forward, more than any kind on the page; it was kept off only by its 11-minute run, which
  PR #367 brought to a minute. Step 31 found a beat's day *up* that the placebo reads as the
  period; the page would show it as the beat's answer, and so it may already show other cells.
- **Retires:** the earnings skip in `ask_data`; step 22's page without the placebo.
- **Where:** [the spec](steps/ask-earnings.md).

## 2026-11-19: Earnings, the Dow's members, one event per report, by the owner

- **What:** step 31 measures earnings reports: the Dow's members on each report's day, Nasdaq's
  calendar for the EPS and its consensus, the SEC's 8-K for the minute. An event's id gains the
  report's place in its day, so a flow can hold several events on one day.
- **Why:** the kind the news brings most; a dated membership list picks the companies without
  hindsight, where today's market caps would choose the survivors.
- **Retires:** one event per flow per day.
- **Where:** [the spec](steps/earnings.md).

## 2026-11-19: Floods from NOAA's billion-dollar list; droughts left out

- **What:** step 30 measures the US floods of NOAA's Billion-Dollar Disasters list (1980 to
  2024) that have a day, 39 of its 45, the owner's "floods and droughts", as history only, with
  no crop-region filter.
- **Why:** the list is free and nobody here picks it. Its 32 droughts, and six of its floods, begin on the first of
  a month and last a month or more: a season, not a day the news knew; a call is made from the actual once it lands. A
  region filter would be read from the names by hand. A flood's cost is known weeks later, so no
  trigger.
- **Retires:** droughts as a kind, until a dated source is found; roadmap row 28's "floods and
  droughts in crop-growing regions" as a later step.
- **Where:** [the spec](steps/floods.md).

## 2026-11-19: Phase 5's kinds go on the page, by the owner

- **What:** step 29 adds the six flows of steps 24 to 28 to the page's *Ask the fortune teller*,
  before any new kind or reading the news into them.
- **Why:** they are measured and the page is the gate's second bar; a reader who brings an OPEC+
  or hurricane headline should find its kind. Small, and it shows only numbers already graded.
- **Retires:** the skip in `ask_data` that kept steps 24 to 28 off the page.
- **Where:** [the spec](steps/ask-phase-5.md).

## 2026-11-18: War is measured as ICB's violent acts

- **What:** step 26's *war and military strikes* is every international crisis since 1970 that
  the International Crisis Behavior project codes as set off by a violent act: 136 days, 1970 to
  2021, one kind.
- **Why:** a free list nobody here picks, with a day for each. A crisis's trigger is often words
  weeks before the shooting, and a crisis's violence is known only once it has run its course; the
  violent act is the day a trigger would be filed, known that day.
- **Retires:** nothing. Wars after 2021 wait for ICB's next version.
- **Where:** [war](steps/war.md).
## 2026-11-17: The runner is started by an outside timer (by the owner)

- **What:** the release-day job and the evening score on GitHub's runner are started by two jobs at
  cron-job.org, a free service, asking GitHub's API to run the workflow at 07:30 and 18:30 New
  York on weekdays. The ask carries the owner's fine-grained token for this repository only,
  allowed *Actions: read and write*, kept at that service alone, expiring 2027-03-31 (renewed
  before then, or the loop stops). The workflow's own schedule is removed.
- **Why:** GitHub started the scheduled runs 5 h 41 min to 9 h 56 min late on 2026-11-16 and had
  not started the morning of retail sales, 2026-11-17, by 15:13 UTC, so the shadow failed *on
  time*; runs asked for start within seconds. The owner chose to run the shadow again with the new
  start rather than keep the laptop; a second fail comes back here before a third try. Of the
  three ways weighed, the laptop starting the runner keeps the laptop awake, and fixing the
  laptop's sleep keeps the job on it; an outside timer frees both.
- **Retires:** step 21's 2026-11-14 rule that a run goes on by the time it was scheduled for.
  The token at a third party can start, cancel, re-run and delete this repository's workflow runs;
  it cannot read or change the code or the secrets.
- **Where:** [step 21](steps/loop-off-the-laptop.md), its amendments and results of 2026-11-17.

## 2026-11-17: Widen the kinds now (by the owner)

- **What:** phase 4's pause on new kinds is lifted. Phase 5 adds, one per pull request: OPEC+
  decisions, other central banks (the Bank of England, the Bank of Japan), war and military
  strikes, crypto shocks, and weather and climate events. A hot event of a measured kind is filed
  by hand as a trigger; reading the news into kinds by a small local model goes to the backlog.
- **Why:** the owner wants the fortune teller to answer the news people talk about, and a kind can
  only be answered once its past is measured. Each kind is a dated list on the building block the
  tariff, election, summit and CEO kinds already use, so each costs a list and a spec.
- **Retires:** phase 4's "no new flow or kind starts until steps 21 to 23 are done". The gate on
  2027-01-31 keeps its three bars; steps 21 to 23 finish beside the new kinds.
- **Where:** [roadmap phase 5](roadmap.md#phase-5-the-kinds-the-news-brings).

## 2026-11-17: The visitor count is read through Umami's share link (by the owner)

- **What:** step 23's weekly count stays on Umami Cloud's free plan and is read through the site's
  public share link, not a paid API key. If the link stops answering, the week is read from the
  dashboard by hand.
- **Why:** the free plan has no API key, and the owner pays nothing before there are customers.
  The share link gave the exact Monday-to-Sunday UTC count on 2026-11-17, and its token is listed
  in Umami's own API description. The owner chose it over GoatCounter (a free API, but a switch of
  counter and its own count of a visitor) and over reading the dashboard every week.
- **Retires:** the spec's `FT_UMAMI_API_KEY`.
- **Where:** [be seen](steps/be-seen.md#the-way-to-reach-it).

## 2026-11-15: Step 20 parked until the gate (by the owner)

- **What:** step 20 stops where it stands until the 2027-01-31 gate: part 1 measured, part 2's
  word rules *doesn't read*, `read-article` kept but not trusted. Part 1b, part 2's next try and
  part 3 wait. The work goes to steps 21 to 23. A `ceo` trigger is still filed by hand from part 1.
- **Why:** the rules read 5 of 12 test positives and misread 6 of 99 other departures, and Nvidia's
  article read as *not a measured kind*. The next try, a small model on this machine (Gemma 3 4B or
  Qwen 2.5 3B, on the CPU), with a fresh test set from part 1's conduct departures left out for
  their prices, is a new method that phase 4 says waits for the gate. The owner chose this over
  the model now and over pasting alone.
- **Retires:** phase 4's exception for step 20's part 2; and its spec's line that a *doesn't read*
  is answered before part 3, which this entry answers.
- **Where:** [part 2's results](steps/article-to-trigger.md#results),
  [roadmap step 20](roadmap.md#next-steps-in-order).

## 2026-11-14: The store travels encrypted (by the owner)

- **What:** on GitHub's runners, the store and the source cache travel between runs as one
  gpg-encrypted file, a release asset, under the secret `FT_STORE_KEY`; never as a cache or a
  plain artifact, and never rebuilt from empty. The owner set `FT_FRED_API_KEY` and
  `FT_STORE_KEY` as repository secrets.
- **Why:** step 21's first run showed the store cannot be rebuilt: TradingView rewrote 2025's
  shutdown weeks of claims and rate-limits a runner asking for every quarter. And an artifact of a
  public repository can be downloaded by anyone signed in, which would republish Nasdaq's and
  TradingView's replies.
- **Retires:** step 21's `actions/cache` and 90-day artifact for the store.
- **Where:** [step 21](steps/loop-off-the-laptop.md#results).

## 2026-11-14: Prove the loop, show the page, be seen; then widen

- **What:** roadmap phase 4. Steps 21 to 23 come first: the jobs off the laptop, the page where a
  reader picks a kind of event and sees what followed, and a counted audience. No new flow or kind
  starts before them, except step 20's part 2, already in progress. A gate on 2027-01-31 judges
  them together: four straight weeks of release days logged on time and graded, none missed; the
  page live for every kind step 17 and step 20 answer; at least 100 unique visitors in one week. A
  miss is answered with a new entry here before any new step. The number of live calls is reported,
  not a bar. Prediction markets lead the Later list once the gate passes. Once a month a goldfish
  zooms out over the whole plan.
- **Why:** a review of every document on 2026-11-14 found the measurement sound and the product
  unseen. After a month live, data/calls.csv held 47 rows and one call (retail sales, 2026-10-15,
  wrong); two of the last release days were missed or late; the page the target describes did not
  exist; 20 roadmap steps had widened what is measured while almost every new kind answered
  *can't say*. Being seen was named as progress on 2026-10-23 and never measured. A goldfish read
  of the first draft dropped a bar of 10 live calls, which the work cannot control.
- **Retires:** "chosen one at a time after step 18's results" for the Later list; it now waits on
  the gate. Part 1b of step 20 waits for the gate too.
- **Where:** [roadmap phase 4](roadmap.md#phase-4-prove-the-loop-show-the-page-be-seen),
  [Legend](legend.md#how-a-step-is-reviewed-the-elephant-and-the-goldfish).

## 2026-11-14: A CEO's conduct without a departure is a kind too (by the owner)

- **What:** step 20 keeps two company kinds: a CEO leaving over their own conduct (`ceo`, part 1)
  and a CEO's conduct coming out while they stay (Nvidia, 2026-11-08). Part 2's reader tells them
  apart; the second gets no trigger and no answer until it has its own measured history (part 1b).
- **Why:** the news the owner pastes is mostly the second kind: a board investigates and the CEO
  stays. Part 1's dataset holds departures only, so it cannot answer for it.
- **Retires:** part 2's reading of Nvidia as *not a measured kind*.
- **Where:** [part 2](steps/article-to-trigger.md), [roadmap step 20](roadmap.md#next-steps-in-order).

## 2026-11-14: Every spec is read twice by a fresh reviewer

- **What:** each step's spec gets a goldfish review before anything is measured, and another when
  its results are in. The goldfish sees only the spec, the documents it links, the Legend and the
  Glossary; the author fixes each finding or says why it stands. The template gains two sections
  practice had already added: the rule fixed before measuring, and the results. Specs are named
  for their subject.
- **Why:** the author of a spec carries the conversation that led to it and can no longer see what
  the page leaves out; bars written first protect the result only if a stranger can read them.
- **Retires:** the step-N file naming for steps after the MVP, and step 1 as the worked example.
- **Where:** [Legend](legend.md#how-a-step-is-reviewed-the-elephant-and-the-goldfish).

## 2026-11-14: Docs have one way in, and decisions one home

- **What:** a newcomer, human or agent, starts at [docs/README.md](README.md). Choices that set
  direction are recorded here, newest first; the notes inside specs stay where they are. Each fact
  has one home: the roadmap carries one line per step, its spec the bars and the results,
  [status](status.md) only the task in hand, and the [changelog](changelog.md) every finished task.
- **Why:** the documents had grown by appending. A reader had to work through the history to learn
  what was true today, and 91 notes of what was decided or chosen were spread over 43 files.
- **Retires:** the root README's pre-reset design summary, the frozen "Current state" in
  docs/README.md, the results and amendments inside roadmap rows, and the done table in status.
- **Where:** [docs/README.md](README.md), [CLAUDE.md](../CLAUDE.md).

## 2026-11-13: News into triggers now, company news first (by the owner)

- **What:** roadmap step 20 is taken ahead of step 18's grades and step 17's replay. Its first kind
  is a CEO's conduct in question, the company against the S&P 500, from a published dataset of CEO
  dismissals rather than a hand-picked list.
- **Why:** the Nvidia CEO scandal of 2026-11-08 is the kind of headline the tool exists to answer.
- **Where:** [roadmap step 20](roadmap.md#next-steps-in-order), [the spec](steps/ceo-scandals.md).

## 2026-11-11: Python pinned to 3.12

- **What:** the project runs on Python 3.12 only.
- **Why:** Nasdaq's calendar answered the release-day job's Python 3.14 with HTTP 403, and CPI on
  2026-11-10 was logged 49 minutes late (issues #277 to #279).
- **Where:** PR #282, .python-version.

## 2026-11-10: The laptop stays open (by the owner)

- **What:** the laptop that runs the release-day and evening jobs is kept open on release days.
- **Why:** a closed lid suspends it even on power; the jobs report of 2026-11-06 was missed that way.
- **Where:** this entry is the record; it was first noted in status on 2026-11-10.

## 2026-11-04: A headline, answered with what followed (by the owner)

- **What:** the tool finds the event in the news, names its kind, and answers with what followed
  every past event of that kind, for the markets behind what people pay for, over a day, a week, a
  month, a quarter and a year. Each span answers up, down, about the same or can't say, against the
  base rate. The answer is arithmetic on history, never a model's opinion; a model may only read
  the news into a trigger, and runs on this machine. Predicting is built before collecting. The US
  first, then one country at a time.
- **Why:** the reader of the news wonders what comes next; a graded record of past reactions is
  what can answer honestly. The owner first proposed a model's guess, then chose arithmetic.
- **Retires:** "for news the product is a graded reaction record" from 2026-10-23.
- **Where:** [Legend](legend.md#the-target), [roadmap steps 17 to 20](roadmap.md#next-steps-in-order).

## 2026-11-03: News in general is not measured

- **What:** roadmap step 11 closed with no, by the rule written first: no US market moves on the
  president's trade posts. Live detection (rung 7) waits for another reason.
- **Where:** [part 1](steps/presidential-posts.md), [part 2](steps/presidential-posts-2.md).

## 2026-11-03: A statement's tone from a published word list, not a model (by the owner)

- **What:** the Fed statement's direction is read with published dictionaries (steps 13 and 14),
  not a language model.
- **Why:** free, fixed in advance, and checkable.
- **Where:** [step 13](steps/fed-statement-tone.md), [step 14](steps/fed-statement-sentiment.md).

## 2026-10-28: The release-day job merges an all-silent pull request

- **What:** when every row of the day is silent and the run exited cleanly, the job merges its own
  pull request. A call, or anything unusual, stays open for a person.
- **Why:** a silent row claims nothing, and jobless claims bring one every Thursday.
- **Retires:** the job's "it opens, never merges", for silent days only.
- **Where:** [jobless claims](steps/jobless-claims.md), [the release-day job](steps/release-day-job.md).

## 2026-10-23: An entertainment tool with a realistic approach

- **What:** a fortune teller who shows their record, never advice. The bars stay where they were
  fixed; what counts as progress widens to more kinds of events and markets, a steadier cadence,
  and being seen. So: show what is measured (the scoreboard), raise the call count, then widen.
  A statement nobody scheduled is never called before it happens.
- **Why:** the five monthly flows added since step 4 gave no new call, nothing reached anyone but
  the laptop's popup, and half the taxonomy (statements, shocks, news) was unmeasured.
- **Retires:** paid consensus and intraday prices, deferred: they serve a trading use.
- **Where:** [Legend](legend.md#the-target), [roadmap steps 5 to 16](roadmap.md#next-steps-in-order).

## 2026-10-21: Delivery is a desktop popup on this laptop

- **What:** rung 6 delivers each call as a popup on one laptop.
- **Where:** [rung 6](steps/rung-6-delivery.md). The scoreboard page later became the first
  delivery to anyone else.

## 2026-10-20: The record, not a probability

- **What:** a call prints its direction, its walk-forward record as counts and its band, never a
  percentage, until a probability proves honest by rung 3's rule.
- **Why:** rung 3's probabilities were not honest (stated 68%, right 61 to 65%), and on today's
  history no method can pass the test.
- **Where:** [the spec](steps/record-not-probability.md).

## 2026-10-14: The release-day job runs unattended

- **What:** on a release day the call is made, logged and opened as a pull request with no one at
  the keyboard.
- **Where:** [the release-day job](steps/release-day-job.md), answering [rung 5](steps/rung-5-live-path.md).

## 2026-10-13: TradingView's forecast where Nasdaq has none

- **What:** when Nasdaq's calendar has no row, the free consensus falls back to TradingView's.
- **Why:** the day before the first live CPI release, Nasdaq listed no CPI row.
- **Where:** [the spec](steps/consensus-fallback.md).

## 2026-10-09: Free consensus only (by the owner)

- **What:** the expected value is Nasdaq's free published consensus, checked against TradingView's,
  shown beside the trend. Paid consensus and intraday prices are deferred, not dropped.
- **Where:** [the spec](steps/free-consensus.md), [Data sources](data-sources.md#which-free-consensus-is-best).

## 2026-10-07: Sharpen the measurement, then predict, then widen

- **What:** the order of roadmap steps 1 to 4b, after rung 1.
- **Why:** two jobs-report links were clearly real but sat just under the bar, and a better
  expected value was the known, free shortcut.
- **Where:** [roadmap](roadmap.md#next-steps-in-order).

## 2026-10-05: How a CPI surprise is read

- **What:** core CPI against its 12-month trend decides the verdict; the nowcast and headline CPI
  are context. A link's expected direction is fixed in advance, never learned from the data.
- **Where:** [MVP step 4](steps/step-4-surprise.md), its decisions table.

## 2026-09-11: The documents rewritten

- **What:** the current set (legend, roadmap, status, step specs, glossary) replaced the pre-reset
  corpus, which moved to [legacy/](legacy/README.md) as reference, not instructions.
- **Why:** the old corpus described code that did not exist.

## 2026-08-05: The reset

- **What:** main was reset to the M0 data spine, discarding a built replay harness and prediction
  core. Three rules followed: no new package until a second caller needs it; no indirection for a
  single case; a plan doc shorter than the code it specifies. Measure before predicting.
- **Why:** it was over-engineered for the stage, and emitted confident output from placeholder
  values.
- **Retires:** the M0 to M7 milestone scheme.
- **Where:** [CLAUDE.md](../CLAUDE.md); the discarded work is on the main_05082026 branch.
