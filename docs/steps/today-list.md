# Today as one list, and a Studies tab

> Step 87 of the [Roadmap](../roadmap.md), asked for 2026-12-07 by the owner: "we do not need to
> separate them … All of them should be under menu Today. This block should contain only four
> cards … the latest forecasts we did … 'Show 1 more' should be renamed to 'Show more' … Section
> 'Old market sayings' and everything down below should be removed … another clickable url 'Show
> yesterday's forecasts' … we load forecasts cards from the day before"
> ([why](../decisions.md#2026-12-07-today-as-one-list-and-a-studies-tab-by-the-owner)). It
> changes [step 80](new-page.md)'s Today. Terms are in the [Glossary](../glossary.md): *the usual
> way*, *our guess*, *region*, *Studies*.

## The goal

**In plain words:** Today now shows two blocks a reader takes for one: the day's guesses, and,
under a heading *This year*, two *usual way* forecasts and five fixed sections from earlier steps
(old sayings, mortgage rates, pump prices, the UK's energy cap, the food baskets). The heading is
wrong (a usual-way card runs a month) and the fixed sections are not forecasts of the day. After
this step Today is one list of forecasts, a day at a time, newest first: four cards, then every
guess that day's ledger kept, each card saying where it came from; the
fixed sections move, unchanged, to a fourth tab, *Studies*.

At the end: `docs/predicts/index.html` is the new page, and the owner has approved its words.

## The way to reach it

- **The page and its data.** `src/fortuneteller/predicts.html` is the template; `scoreboard`
  (the evening job's page writer) fills it with the page's data and writes
  `docs/predicts/index.html`. The data holds `stated`, the stated forecasts still open (a closed
  one leaves it, as now), and `days`, the index of every ledger day: each day's markets and
  grades, newest first. Each day's ledger rows are in `docs/predicts/days/<date>.json`, loaded
  when needed, as History loads them.
- **A day's forecasts.** A *day* is a date as the files write it: a ledger row's and a
  `front.csv` row's `stated` (the evening it was made, New York's date) and a stated forecast's
  stated date. A day's forecasts are, in the chosen region: its guesses in the ledger (up to 50
  an evening by [step 50](guess-ledger.md), 9 to 26 a day so far, from every guesser), its rows
  of `front.csv` (the approved picks), and its stated forecasts in `stated` (2026-11-21 for both
  today). A pick is the same guess as a ledger row of the same day with the same market,
  direction and last day; it is shown once, as the pick. A day with picks and no ledger file
  shows its picks alone.
- **A pick taken back** (`withdrawn` set) is not a pick: its ledger row shows among the day's
  ledger guesses, with the note the cards carry now ("We took this guess back on *date*. It stays
  here and is still scored."). With no ledger row, the withdrawn pick itself shows there, with
  the note.
- **Four, then Show more.** A day shows four cards: its picks in `front.csv`'s order, then, if
  fewer than four, its stated forecasts and then its ledger guesses in the file's order. The link
  **Show more** (worded "Show *n* more" until now) opens the rest of that day in place, in the same order: picks,
  stated forecasts, ledger guesses. It is left out when there is no rest.
- **The newest day first.** Today opens on the newest day with a forecast in the region, under
  the date line as now ("*weekday, date*: our picks of the day.").
- **Earlier days, one at a time.** Under it, a link **Show forecasts from *date*** (the date as
  the page writes short dates now, "Dec 5", with the year when not this year) names the next
  older day with a forecast in the region, which is not always yesterday. Clicking it adds that
  day below, headed by its long date ("Fri, Dec 5, 2026"), with its own four cards and Show more;
  the link then names the next older day, and is left out when none is left. A region change
  starts again from the newest day.
- **A forecast whose time is up** shows its grade where an open one shows the time left, worded
  as History words it: "✓ Came true", "✗ Did not", or "Not scored" (a grade the ledger gives a
  guess it could not check, such as one whose market had no close); with no grade yet, "checked
  tonight", as now. A pick takes its ledger row's grade. None is hidden for its grade. A stated
  forecast is never shown closed: it leaves `stated` when its span ends.
- **Where a card came from.** Each card's top line names its origin, the reasoning under it as
  now: a guess's by its ledger row's `guesser`: `news` "💭 Our guess from the news", `grounded`
  "💭 Our guess from the news and past events", `oil` "💭 Predicted by our AI oil expert" (the
  owner's label, [step 76](oil-expert.md)), any other or none "💭 Our guess", each followed by
  "· made *date*", over its *Why* (a pick's `why`, a ledger guess's `reasoning`); a stated forecast's "📊 The usual way, from the market's history ·
  made *date*" over its record ("Went this way in 402 of 666 past months"). The "How it works" box
  keeps its two paragraphs.
- **Studies, a fourth tab.** Tabs: Today, History, Stats, Studies; the address `#<region>-studies`.
  The sections *Old market sayings*, *Mortgage rates after the Fed*, *Pump prices after OPEC+*,
  *The UK's energy price cap* and *The food basket* move there, in that order, words and region
  rules unchanged, under one line: "What our studies of the past found. Most give no forecast." Each shows
  under the regions it shows under now: the sayings, mortgage rates and pump prices under All and
  the United States; the energy cap under All and the United Kingdom; each country's food basket
  under All and that country. A region with none of them: "No studies for *region* yet." The heading *This year* goes.
- **The usual-way cards sink.** By the owner's choice they sit on their own day, 2026-11-21, so
  as days pass they are more clicks down; they stay on History and Stats as now.
- **The words** are those quoted above; a fresh reader checks them, and they are printed in full
  for the owner before merging.

## The rule, fixed before anything is built

Written 2026-12-07. The step measures nothing; these are what the page must pass.

- **Four, then the rest:** the fixtures are dated in 2098, after any real day, so every span is
  open unless set otherwise. On one whose newest day has five picks and twelve ledger guesses,
  four of them the same as picks, Today shows 4 cards and "Show more"; clicked, 13 (five
  picks and the eight other ledger guesses), no guess twice.
- **The dated link steps back:** on the fixture, an older day with only ledger guesses, a day
  with forecasts in another region only, and 2098's equivalent of 2026-11-21 with the two stated
  forecasts. The link names the next older day with a forecast in the region, skipping the other
  region's day; each click adds one day with its four and its Show more; after the last day the
  link is gone: on the fixture, three clicks, four days in all. The stated forecasts appear on
  their own day, each with its usual-way line.
- **A pick taken back:** a withdrawn pick on an older day shows once, among its day's ledger
  guesses, with the note.
- **Each guesser's label:** a `grounded` and an `oil` ledger guess show their own lines.
- **A grade shown:** a ledger guess graded *did not* on an older day shows "✗ Did not", and a pick
  matching a graded ledger row shows its grade.
- **A region change resets** to the newest day of that region, the link naming that region's
  next older day.
- **Nothing lost:** each of the five sections shows on Studies under the regions listed above,
  and on no Today; Today has no *This year*.
- **The words pass a reader:** one fresh reader with no finance background, given the page at 390
  px, answers: what the first card says will happen and by when; where it came from; what "Show
  more" and "Show forecasts from …" do; what the Studies tab holds. It passes when all four match
  the page.
- **Nothing is cut off:** at 390, 720 and 1280 px, light and dark, `scrollWidth` is at most
  `clientWidth` on Today (with Show more open and an earlier day loaded) and on Studies.
- **Expected outcome:** every rule passes on the first build, the reader's included. If the
  reader misses one, the words are changed and a new fresh reader asked, three rounds at most;
  Results gives each round's answers.

## The steps

| # | Step | Done when |
| --- | --- | --- |
| 1 | The page | The rules above pass in `tests/test_predicts.py`, whose tests render the page in headless Chrome as step 80's do; the branch's template rendered with the live page's data and measured at 390 and 1280 px, light and dark; the reader's answers in Results; the owner approves the words, printed in full; Results gives each rule's outcome, and status, changelog and roadmap mark the step done, in the same change. |

## How you know it is right

- **A stated forecast lost.** Merged by a wrong day, the two usual-way cards would vanish from
  every day; the fixture puts them on their own older day and the test finds both.
- **The link stuck on yesterday.** A link that only counts calendar days would name a day with
  nothing; the fixture has a gap day and a day with forecasts in another region only.
- **A pick shown twice.** Matched on the market alone, a market guessed twice in a day would
  lose one; matched not at all, each pick would show twice; matched across days, an older day's
  guess on the same market and last day would vanish. The fixture has all three.
- **A day read in UTC.** A late evening's guesses read by a UTC clock would fall on the next day;
  the day is the files' `stated` date, never a time, and the fixture has none other.
- **A section dropped in the move.** The test counts the five headings on Studies under All and
  each under its own region, against the regions they show under before the move.

## What this step does not do

- No change to History, Stats, the grades or the data files the evening job writes, but the
  stated forecasts' `made`.
- No change to the five sections' words; what to do with them later is the owner's.
- No new forecast and no change to which guesses reach `front.csv`.

## Technical details

- `predicts.html`: `pickToday` becomes a function of one day's picks, stated forecasts and ledger
  rows, returning its four and its rest; the days in order come from the page data's `days`
  index, each day's ledger loaded as History loads it; the earlier-day link and its click; `TABS`
  gains `studies`; the five sections move into `<section id="studies">`.
- `__main__.py`: each stated forecast in the page's data gains `made`, its stated date, which the
  card's `when` text now holds only as words.
- Tests in `tests/test_predicts.py`, the current Today tests changed to the new rules.

## Results

Built 2026-12-07. The template rendered with the live page's data of 2026-12-06 (each stated
forecast given its `made` day, as the new code writes it) and measured in headless Chrome.

**In plain words:** Today opens on 6 December's four picks, all from the news, with Show more for
the other five of that day's nine guesses and a link to 5 December's; the old sayings, mortgage
rates, pump prices, the energy cap and the food baskets are on Studies. Every rule passes; a
fresh reader with no finance background read the page right on all four questions.

| Rule | Outcome |
| --- | --- |
| Four, then the rest | passes: 4 cards and Show more; open, 13 on the fixture's newest day, none twice (`test_today_shows_four_then_the_day_and_older_days_one_click_each`; the order and the pick matching in `test_a_day_shows_its_picks_then_stated_then_the_ledger_each_once`) |
| The dated link steps back | passes: "Show forecasts from Dec 3, 2098", Japan's day skipped, three clicks to four days, then the link gone; the two stated forecasts on their own day with the usual-way line (`test_the_days_with_a_forecast_in_the_region_newest_first` and the test above) |
| A pick taken back | passes: shown once, as its ledger row, with the note |
| Each guesser's label | passes: the oil and the grounded guess each with its own line |
| A grade shown | passes: "✓ Came true" on a pick, from its ledger row; "✗ Did not" on a ledger guess |
| A region change resets | passes: `state.shown` returns to 1 on a chip or an address with another region; Japan's and China's Today in `test_a_region_shows_only_its_own_and_an_empty_one_says_so` |
| Nothing lost | passes: the five under All, four under the US, the cap and the basket under the UK, none under Japan, which says so; none on Today (`test_the_studies_tab_holds_the_five_sections_under_their_regions`) |
| The words pass a reader | passes on the first round, below |
| Nothing is cut off | passes: on the live data at 390, 720 and 1280 px, light and dark, `scrollWidth` equals `clientWidth` on Today with 5 December added and every Show more open (27 cards) and on Studies, no element past the right edge; the tests at the same widths on the fixtures |

- **The reader,** given the page's text at 390 px: the first card says the US 2-year interest
  rate will be lower on 31 December than at the 4 December close; it is "our guess from the
  news", made 6 December, from the jobs report; Show more shows more of the day's picks and
  "Show forecasts from Dec 5" the forecasts made on 5 December; Studies holds looks back at
  history, most with no forecast. All four match. The gaps they named are in the guesses' own
  words, which this step does not change ("4.8 in 100", "lower" for the yuan, "ITA" unexplained, a
  *Why* that does not say why), and one in its words: Show more gives no count, as the owner
  asked.
- **Found in the check, fixed:** the line "No studies for *region* yet." showed under All too,
  since the class it wears set `display: block` over `hidden`; it now hides, and the test reads
  its computed style.
- **Words the spec did not give:** a region with no forecast at all says "No forecast for
  *region* yet." (was "No new guess for *region* today."), since Today is no longer one day.
- **Tests:** `tests/test_predicts.py` and `tests/test_stated_forecasts.py`, 55 passed; the full
  suite and `mypy src` pass.
