# The jobs moved to the runner

> Step 3 of [the loop off the laptop](loop-off-the-laptop.md), step 21 of the
> [Roadmap](../roadmap.md). The owner's choice of 2026-12-15: the morning call and the evening
> scoring move, the rest stays
> ([why](../decisions.md#2026-12-15-the-morning-call-and-the-evening-scoring-move-to-the-runner-by-the-owner)).
> Terms are in the [Glossary](../glossary.md): *release-day job*, *evening score*, *shadow run*,
> *the gate*. *The runner* is GitHub's machine running `.github/workflows/jobs.yml`. A row is *silent*
> when our record claims nothing for that market that day; any other row is a *call*. A name like
> `score-DAY` is the branch of the pull request a job opens on that day.

## The goal

**In plain words:** GitHub's machine logs the day's calls and grades them in the evening, so a
closed laptop loses neither. The laptop checks it, and steps in on a day it misses.

[The shadow](loop-off-the-laptop.md#results) showed the two log and grade the same. At the end the
runner's rows and grades are the ones on `main`.

## Who does what

| Job | Today | After |
| --- | --- | --- |
| The morning call, 08:30 New York | laptop; the runner fills in after 08:45 | **runner**; the laptop fills in after 08:45 |
| Grading, the triggers and the page, weekday evenings | laptop; the runner in shadow | **runner**; the laptop fills in from 20:00 |
| The same on Saturday and Sunday | laptop | laptop: the outside timer asks on weekdays only |
| German pump prices, the popups | laptop | laptop |
| The guesses, their languages, the front page's merge, the big moves | laptop | laptop: their model runs only there |

## The way to reach it

- **The morning.** The runner's `live` at 08:30:05 opens `calls-FLOWS-DAY` itself, as the script
  does: merged when every row is silent, otherwise left for the owner to merge. The laptop still
  runs its own `live` at 08:30:05 and pops up at once, but commits nothing. At 08:45 it
  compares its rows with `main` and the `calls-` branches: rows missing there go in
  `calls-laptop-DAY`, with the laptop's own `logged_at`, and an issue says so; a row that differs in any column but
  `logged_at` opens an issue and changes nothing. A laptop that wakes later compares then, against
  the rows already logged. The runner's own 08:45 fallback goes.
  *Amended 2026-12-17, before the move:* it compares at 08:45 or ten minutes after it made its own
  calls, whichever is later. That day TradingView showed the claims only at 08:46:32. The runner's
  08:45 check, run at once, found no row of the laptop's and merged its own (#717); the laptop's
  same six rows came seconds later in a pull request that could not be merged (#718, closed).
  With the roles turned round the laptop would have done the same.
- **The evening.** The runner, asked at 18:30, no longer waits for the laptop's score. It loads,
  uploads the store, and stops there if a `calls-` pull request is open, as now. Otherwise it runs
  `score`, `triggers` and `scoreboard` and opens the script's pull requests by the script's rules:
  `score-DAY` or `scoreboard-DAY`, merged once the checks pass; `triggers-DAY` for a person.
- **The laptop's evening** still loads its own store, which the guesses are made and graded from,
  publishes the front page's guesses and explains the big moves, whose two files now go in a pull
  request of their own, `moves-DAY`. From 20:00 New York on a weekday, if the runner has merged
  neither `score-DAY` nor `scoreboard-DAY` and no `calls-` pull request is open, it grades and writes
  the page as it does today (*amended 2026-12-16:* nor over the runner's own pull request, still open).
  A laptop asleep at 18:00 asks the same at wake, so it never grades a
  day the runner has.
- **Checks on the runner's pull requests.** GitHub starts no CI for a pull request a workflow's
  token opens, but that token may ask a workflow to run. `ci.yml` gains `workflow_dispatch`, the
  jobs get `actions: write`, and the runner asks for `ci.yml` on its branch and merges only
  when a run of that branch's own last commit succeeds; none after 30 minutes, or a failed one,
  leaves the pull request open and opens an issue. CodeQL does not run on these; they hold data and the built page, no code.
  *Amended 2026-12-15, before the build:* a pull request the workflow's token opened to see (#702,
  closed unmerged) got its CodeQL checks, and a `ci.yml` run that waits for a person's approval and
  runs nothing; so the way above stands. That token read it as mergeable under `main`'s rules. No
  pull request of the runner's has been merged yet: the first silent release day will show it.
  *2026-12-17 showed it:* the runner merged its own #717, all silent, under `main`'s rules.
  *Amended 2026-12-16, at the build:* a failed check is asked once more, and the two share 60 minutes
  in place of 30: CI took 11 to 18 minutes on most runs of 2026-12-15, 26 on one and 61 on another,
  whose only fault was a slow machine. A pull request still open after that is left for a person:
  the laptop does not grade over it at 20:00, as it never graded over its own.
- **Publishing the page** (*added 2026-12-16*)**.** GitHub's documents say a push by a workflow's token
  starts no build of the site, so the runner asks for one after its merge (`pages: write`). Tried
  on a throwaway branch that day: the token's request was accepted and the site built.
- **Which evening** (*added 2026-12-16*)**.** A laptop that wakes before 18:00 New York is catching up
  the evening before: it asks about that day, and names its pull requests by it, so they never
  take the names of the evening to come. The front page's guesses and the big moves go first; only
  the grading waits for 20:00.
- **The grades, compared** (*added 2026-12-16, from the review*)**.** Once the runner's is merged, the
  laptop grades the evening from its own store and compares `data/score.txt` line by line; a line
  that differs opens an issue and changes nothing. A caught-up evening is not compared.
- **A failed run** opens an issue naming the step, as the script's `report` does.
- **The page, first in shadow.** The runner has never run `scoreboard`. Before the evening moves, it
  writes the page beside the laptop's and uploads it with the run, committing nothing. *Built
  2026-12-15:* it finds the laptop's page commit of the evening, goes back to the commit before it,
  takes the score and the moves from the laptop's, writes the page there and compares every file
  under `docs/scoreboard/` and `docs/predicts/`: `page.txt` counts those that differ, `page.diff`
  holds the lines. It runs after the store is uploaded and cannot fail the evening.
- **Going back** is a revert of the pull request that moved the job: no timer or setting changes with
  it, so the laptop's job is again the one of the day before.

## The rule, fixed before anything is moved

Written 2026-12-15.

- **The morning,** on each of the first two release days it leads: the runner's rows are on `main`
  or in an open `calls-` pull request by 08:45 New York, each `logged_at` within 15 minutes of the
  release; they equal the laptop's in every column but `logged_at`; no flow, day and market is
  in `data/calls.csv` twice. One missed: the laptop leads again until it is fixed, and two new days
  are taken.
  *Amended 2026-12-17, before the first such day:* a release's number has come when the runner's log
  says `actual … from TradingView at HH:MM:SS New York`. When that is after 08:35, both limits count
  from it for that release's rows: logged, and in `main` or an open pull request, within five minutes,
  half the laptop's ten. The move is judged by what the runner does with the number, not by when the
  source shows it. No number by 09:00, when `live` stops asking: no row, and another day is taken.
  That the rows equal the laptop's is read in the laptop's log, `data/logs/live-DAY.log`: `every row
  of DAY is logged` and no line of a differing one. A day the laptop did not run is not counted. The gate
  has its own limit, New York's open
  ([the decision](../decisions.md#2026-12-17-on-time-at-the-gate-is-before-new-york-opens-by-the-owner)).
- **The page in shadow,** on two evenings: every file under `docs/scoreboard/` and `docs/predicts/`
  that `scoreboard` writes equals the laptop's of the same evening, byte for byte, both run on the
  same commit's files. Allowed: the consensus figures of `data.json`'s `ahead`, read live, and what is
  drawn from them. Any other difference is traced to its cause and fixed, and two new evenings taken.
  *Amended 2026-12-15, before the first evening:* allowed too are the companies' market values in
  `earnings_ahead` (`cap`), read live, and the order and lines they decide. A rehearsal on the
  laptop found them: 2026-12-14's page written again a day later, on the same files with the clock
  set back, equalled the first in 69 of 71 files, and the other two, `data.json` and the scoreboard
  it is drawn in, differed in those 12 values alone. It took 22 minutes.
- **The evening,** on each of the first three weekdays it leads: the runner's `score-DAY` or
  `scoreboard-DAY` is merged by 20:00 New York, the page's date is that day, the laptop's
  fallback does nothing, and the laptop's evening has published the day's front pull request, as it
  does without the owner. An evening held by an open
  `calls-` pull request does not count.
  *Amended 2026-12-16, before the build was merged:* and GitHub's list of site builds holds one of
  that merge, or of a later commit, with status *built*, by 20:15 New York. An evening whose pull request is
  left open on failed checks is a miss. The laptop's comparison finds no line of the grades that
  differs.
  *Amended 2026-12-18, after the first evening missed:* a missed evening is not one of the three;
  the next weekday evening is taken in its place, as the morning's and the page's misses are.
  *Amended 2026-12-19, after the evening of 2026-12-18 was read:* an evening the laptop sleeps
  through, so that its front pull request and its comparison of grades cannot be read, is not
  counted when the runner's own clauses all hold (its pull request merged by 20:00, the page's date,
  the site built by 20:15); the next weekday evening is taken in its place. If any of the runner's
  own clauses fails, the evening is a miss, whatever the laptop did.
- **The dates** (*the release days added 2026-12-15, from FRED's calendar*)**:** this month's are
  2026-12-16, 12-17, 12-23, 12-24 and 12-31. The morning's pull request is merged after 2026-12-17's
  call, so the first two it leads are 12-23 and 12-24, with 12-31 to spare. The morning leads by 2026-12-31, so the gate's four weeks can start by 2027-01-03.
  If it does not, or its first two days do not pass by then, the laptop leads through the gate with
  the runner's 08:45 fallback as today. The evening has no date: the gate counts the morning's log
  alone.
- **Fails:** a second fail of the same bar goes to a decisions entry before a third try, as the
  shadow's did.
- **Expected outcome, written first:** the morning passes on its first two days. The page
  differs on its first shadow evening, because something `scoreboard` reads on the laptop does not
  travel with the store (which file is not known; `scoreboard` has only ever run there); it passes
  after one fix. The evening passes, its pull request merged
  by 19:30, half an hour inside the bar.

## The steps

| # | Step | Done when |
| --- | --- | --- |
| 1 | The morning moves: built 2026-12-15 | Tests run the workflow's and the script's own steps with stand-ins: a silent day merged; a day with a call left open; the laptop adding nothing when the rows are there, adding the missing ones, and opening an issue on a differing one. Merged by 2026-12-31 |
| 2 | The morning's two days | The morning bar, per day, in Results |
| 3 | The page in shadow: built 2026-12-15, passed 2026-12-16 | The page bar, per evening, in Results |
| 4 | The evening moves: built 2026-12-16, merged after the page's two evenings | Tests as in step 1: graded and merged on passing checks; left open on failing ones; only loaded with a `calls-` pull request open; a check of an older commit not counted; the laptop's fallback running and standing down |
| 5 | The evening's three days: passed 2026-12-25; the morning's half of the decision waits for 2026-12-31 | The evening bar, per day, in Results; a decisions entry retires 2026-11-10's "keep the laptop open" for these two jobs |

## How you know it is right

- **Both log the same day:** the laptop commits only rows `main` and the `calls-` branches lack; the
  morning bar counts duplicates in `data/calls.csv`.
- **A wrong row merged because the runner leads:** the laptop's comparison opens an issue, that day
  or when it wakes. With the laptop off for days nothing compares, as nothing compares the laptop's
  rows today when the runner fails; the grade still shows the row.
- **The runner grades wrongly:** the laptop's own grades of the evening are compared with it. Two that agree
  can still both be wrong, as the same code makes them; that is no different from today.
- **The runner never starts:** the laptop's rows go in after 08:45, logged on time by its own
  clock, and its evening watch opens the issue, as now.
- **Both miss:** no row, and the release day counts as missed at the gate.

## What this step does not do

- No guess, translation or big-moves run on the runner, and no model key there.
- No change to what `live`, `score` or `scoreboard` decide. A real call still waits for the owner.
- The Tankerkönig key stays on the laptop.

## Technical details

- **Modify:** `.github/workflows/jobs.yml`, `.github/workflows/ci.yml` (`workflow_dispatch`),
  `scripts/release-day.sh`, `scripts/systemd/fortuneteller-evening-score.service` (240 minutes, for
  the wait until 20:00), `fortuneteller unlogged` (`--differs` names a row that differs, `--rows`
  prints the missing ones whole), tests in `tests/test_evening_prs.py`.
- **Neither side logs the other's rows:** each reads `main` and every `calls-*-DAY` branch first, and
  adds only what none holds. The laptop makes its calls on a copy of the log without today's rows, so
  it compares also on a day the runner's are already on `main`.
- **The outside timer** is unchanged: 07:30 and 18:30 New York, Monday to Friday.

## Results

*Added 2026-12-25:* pull requests up to #777, issues and runs before the evening of 2026-12-24 are in
the old, private repository, so every `gh` command here on one of them takes `-R
diykorey/fortuneteller-old`. Its site is gone and its list of site builds with it: the builds of
2026-12-18, 12-21 and 12-22 were read before the move and cannot be read again. Commit IDs are the
new repository's.

### The morning

| Release day | Runner's rows by 08:45 New York | `logged_at` after the release | Equal to the laptop's | Logged twice | Verdict |
| --- | --- | --- | --- | --- | --- |
| 2026-12-23, PCE and claims | yes: pull request #769 opened 08:33:34 | 3 min 26 s (PCE, 15 rows), 3 min 29 s (claims, 6 rows) | yes | 0 of 21 | **pass** |
| 2026-12-24 | no release | | | | not a release day |
| 2026-12-31, claims | yes, but only after a start by hand: pull request #52 opened 08:34:15 | 4 min 11 s (6 rows) | yes | 0 of 6 | **miss**, by the owner |

*Added 2026-12-31, the morning of that day:* the outside timer's 07:30 request started no run, and
GitHub showed no incident. The missing run was seen at 08:00 New York and started by hand
(`gh run view 52969114970`), and it then did all the bar asks: the number read at 08:34:11, the six
rows in #52 at 08:34:15, equal to the laptop's (*every row of 2026-12-31 is logged*,
`data/logs/live-2026-12-31.log`). The owner counts it a miss: with nobody watching, the runner would have
logged nothing. So the morning has one pass of two by its last day, and by the rule above **the
laptop leads the morning through the gate of 2027-01-31**, the runner beside it. The timer did ask:
its mail to the owner says the request of 12:30:09 UTC ended in *Timeout*, and no run followed. It
asked once.

*Added 2026-12-31, by the owner:* the timer asks twice. A second request for each step, ten minutes after the
first, carries `"backup": "true"` beside `step` in the body's `inputs`; the workflow's first step
then does nothing if a run of the same step was asked for in the three hours before, whatever became of
it (a failed one has its own issue), and does the work if none was. Two more jobs at cron-job.org,
set up at the owner's request, at 07:40 and 18:40 New York.
*The first morning, 2027-01-01:* the first request ran; the backup did not stand down and repeated the morning
(run 53139773913, *BACKUP: false*), harmlessly, as no release was due. Neither backup job had kept
`backup` in its saved body. Both were saved again and read back, and a run asked by hand with `backup` stood down
(run 53146952646).
*The first evening, 2027-01-01:* the first request ran and failed (run 53216535797, mended by
[#69](https://github.com/diykorey/fortuneteller/pull/69)); the backup stood down ten minutes later (run 53217670626), as designed.

*Added 2026-12-25, the morning of 2026-12-23:* the runner's run 51332593595 was asked at 07:30 New
York (`gh run view 51332593595 -R diykorey/fortuneteller-old`) and opened #769 with the day's rows
(`gh pr view 769 -R diykorey/fortuneteller-old`: created 13:33:34 UTC). The numbers came at 08:33:26 and
08:33:29, before 08:35 (its log's *actual … from TradingView* lines). The times are `logged_at` in
`data/calls.csv` less 08:30:00 (`grep ,2026-12-23, data/calls.csv`), where no flow, day and market is
there twice (`awk -F, '{print $2,$3,$5}' data/calls.csv | sort | uniq -d` prints nothing). Fifteen of
the rows are not silent, so #769 waited for the owner, who merged it at 16:49 New York. The laptop's log says
*every row of 2026-12-23 is logged* and has no line of a differing one
(`data/logs/live-2026-12-23.log`, kept on the laptop).

The rule expected claims on 2026-12-24, from FRED's calendar; they came a day early, with PCE, and the
laptop's log of 2026-12-24 says *no release today*. So the second of the two mornings is 2026-12-31,
the last day the rule allows.

**In plain words:** on the first release day it led, GitHub's machine logged all 21 rows within four
minutes of the release, and the laptop, checking after it, found the same. One morning of two has
passed. If 2026-12-31 fails, the laptop leads through the gate.

### The page in shadow

| Evening | Files compared | Files that differ | Page took | Evening done, New York |
| --- | --- | --- | --- | --- |
| 2026-12-15 | 84, of which the laptop's commit changed 21 | **0** | 21 min | 19:12 |
| 2026-12-16 | 86, of which the laptop's commit changed 21 | **0** | 27 min | 19:20 |

The counts are `page.txt`, printed by each run's step *The page in shadow*: run 49674356058 against
the laptop's commit b09ed7e, run 49932117590 against its 78b65a5; the 21 are the files under the two
folders in `git show --name-only` of those commits. *Page took* is that step's time and *evening
done* the run's end, both in `gh run view`. The shadow takes the laptop's grades and big moves as
given, so this tests the page alone.

**In plain words:** on both evenings GitHub's machine, given the laptop's grades, wrote the page
exactly as the laptop did, so **the page passes**. The expected outcome, that the first evening would
differ and one fix would be needed, was wrong.

The evenings ended 48 and 40 minutes before the 20:00 bar of the evening's move, and the checks on
the pull request must fit in those minutes too. Of 126 `ci.yml` runs of 2026-12-15 and 12-16 (first
tries, `gh run list -w ci.yml`), 124 passed, 122 of them in 10 to 18 minutes and the other two in 22
and 26; two failed. A run that fails and is run again would miss the bar: one of 2026-12-15 was done
73 minutes after it was first asked. The evening that leads no longer waits for the laptop's.

### The evening

| Evening | Runner's `score-` or `scoreboard-` merged by 20:00 | Laptop's fallback | Front pull request | Verdict |
| --- | --- | --- | --- | --- |
| 2026-12-17 | no: the run failed at 18:39 New York | graded, `score-2026-12-17` (#729) opened 20:32, merged 20:50 | #724, merged 18:07 | **miss** |
| 2026-12-18 | yes: `scoreboard-2026-12-18` (#738), nothing to score, merged 19:11; site built by 19:11; page dated 2026-12-18 (commands below) | did nothing (the laptop was asleep) | none that evening: the laptop was asleep | **not counted** |
| 2026-12-21 | yes: `scoreboard-2026-12-21` (#760), no calls to score, merged 19:19; site built by 19:19; page dated 2026-12-21 (commands below) | did nothing; it found no line of the grades that differs | #758, merged 18:07 | **pass** (1 of 3) |
| 2026-12-22 | yes: `scoreboard-2026-12-22` (#767), no calls to score, merged 19:18; site built by 19:18; page dated 2026-12-22 (commands below) | did nothing; it found no line of the grades that differs | #765, **not published by the laptop's evening**; merged by hand 18:22 | **miss** |
| 2026-12-23 | yes: `score-2026-12-23` (#776), 21 rows, none with a direction, merged 19:07; site built by 19:08; page dated 2026-12-23 (commands below) | did nothing; it found no line of the grades that differs | #774, **not published by the laptop's evening**; merged by hand 17:14 | **miss** |
| 2026-12-24 | yes: `scoreboard-2026-12-24` (#6), no calls to score, merged 19:13; site built by 19:14; page dated 2026-12-24 (commands below) | did nothing; it found no line of the grades that differs | #3, merged 18:08 | **pass** (2 of 3) |
| 2026-12-25 | yes: `scoreboard-2026-12-25` (#14), no calls to score, merged 19:11; site built by 19:17; page dated 2026-12-25 (commands below) | did nothing; it found no line of the grades that differs | #11, merged 18:18 | **pass** (3 of 3) |

The run is 50183592883 (`gh run view 50183592883`): started 18:30, it stopped in `load-surprises`
when Nasdaq's calendar did not answer for 2026-12-16 and 2026-12-17 after its 30 s and 90 s retries
(the lines `retrying Nasdaq … in 30 s` and `in 90 s` of `gh run view --log`), and opened issue #726
(`gh issue view 726`). Its second attempt, started by hand at 19:03, failed the same way at 19:12
(`gh run view 50183592883 --attempt 2`). From the laptop, at 19:05, the same request with the
project's headers answered in 0.2 s (`sources.NASDAQ_CALENDAR_URL` asked with `urllib`, timed by
hand). The times of #729 and #724 are from `gh pr view`. The bar's first clause failing, its others
(the page's date, the site build, the comparison of grades) were not judged.

**In plain words:** the runner's first evening in charge failed on one calendar that would not
answer it. The laptop's fallback graded in its place, 50 minutes past the bar, so the day was graded
and the evening is a miss. The expected outcome, the runner's pull request merged by 19:30, was
wrong. A day Nasdaq does not answer now takes TradingView's forecast
([consensus-fallback.md](consensus-fallback.md#amended-2026-12-18-a-day-nasdaq-does-not-answer),
#728), and, by the amendment above, the three evenings are taken from 2026-12-18: 12-18, 12-21 and
12-22. A second miss of this bar goes to a decisions entry before a third try.

*Added 2026-12-18, the cause:* the runner's morning of 2026-12-18 failed the same way (#734; it
does not lead the morning before 12-23, so nothing is counted). A probe run on three of GitHub's
images, each from its own address, asked Nasdaq with the project's headers: the Python that uv
downloads on `ubuntu-latest` (3.12.16, OpenSSL 3.5.10) got no answer, Ubuntu 24.04's own (3.12.3,
OpenSSL 3.0.13, the laptop's) got its calendar in 0.1 s, and 22.04's (3.10, OpenSSL 3.0.2) a 403.
So Nasdaq turns away a TLS client, not GitHub's addresses. The jobs run on Ubuntu 24.04 with its own
Python since #735.

*Added 2026-12-19, the evening of 2026-12-18:* the runner's run 50410727949 started 18:30 New York
and ended 19:11 (`gh run view 50410727949`), with no Nasdaq retry in its log (`gh run view
50410727949 --log | grep -c 'retrying Nasdaq'` prints 0), the first evening on Ubuntu 24.04's
Python (#735). It had no calls to grade and opened `scoreboard-2026-12-18` (#738, `gh pr view
738`: two files under `docs/scoreboard/`, merged 00:11:08 UTC, 19:11 New York). GitHub's site
builds (`gh api repos/diykorey/fortuneteller/pages/builds`) hold two of its merge commit f42be8e:
one created at 00:11:09 UTC that *errored* (*Page build failed.*, no more given), and one created
at 00:11:11 and *built* by 00:11:41 (its `updated_at`), 19:11 New York. The page's `written` is
2026-12-18 (`git show f42be8e:docs/scoreboard/data.json`).

The laptop was asleep: its last file of 12-18 is `data/logs/live-2026-12-18.log`, written at 16:21
Kyiv, and its next, `remind-2026-12-19.log`, at 14:17 on 12-19, the time its timers caught up
(`ls -l data/logs/`; the logs are kept on the laptop, not in the repository). It published no
front pull request for 12-18 (`gh pr list --state all --search "head:front-2026-12-18"`
finds none), and its catch-up says *caught up late; the runner's grades are not compared*
(`data/logs/score-2026-12-19.log`). So two clauses of the bar could not be read while the runner's
own all held, and by the amendment above the evening is not counted: neither a pass nor a miss.
The three are taken from the next weekday evenings: 2026-12-21, 12-22 and 12-23.

**In plain words:** with the Python fix the runner reached Nasdaq and wrote and published the page
in 41 minutes, inside its limits. There was nothing to grade, so its grading was not tested, and
the laptop was asleep, so the half of the bar that checks the laptop could not be read. The
evening does not count either way.

*Added 2026-12-22, the evening of 2026-12-21:* the runner's run 50925637960 started 18:30 New York
and ended 19:19 (`gh run view 50925637960`), with no Nasdaq retry in its log (`gh run view
50925637960 --log | grep -c 'retrying Nasdaq'` prints 0). It had no calls to score (*with nothing to
score*, `gh pr view 760`) and no guess to grade: the five lines it changed in `our-guesses.csv` gain only the day they
reached the front page (`git show 50772a8 -m --first-parent -- docs/predicts/our-guesses.csv`). It
opened `scoreboard-2026-12-21` (`gh pr view
760`: merged 00:19:08 UTC, 19:19 New York). The site builds (`gh api
repos/diykorey/fortuneteller/pages/builds`) hold two of its merge commit 50772a8: one created at
00:19:09 UTC that *errored*, as on 2026-12-18, and one created at 00:19:11 and *built* by 00:19:43.
The page's `written` is 2026-12-21 (`git show 50772a8:docs/scoreboard/data.json`).

The laptop was awake. It published the front pull request (`gh pr view 758`: merged 23:07:50 UTC,
18:07 New York), and its log ends *the runner merged scoreboard-2026-12-21* and *the runner's
grades are the laptop's* (`data/logs/score-2026-12-21.log`, kept on the laptop).

**In plain words:** every part of the bar holds, so the evening passes, the first of three, and the
page was merged 41 minutes before the 20:00 limit. Nothing was waiting for a grade, so the runner's grading
is still not tested by an evening that counts. The count of three rests on the amendment of
2026-12-19, written after 2026-12-18 was read: by the bar as it stood before, 12-18 was a second
miss, for want of the laptop's front pull request, and owed a decisions entry.

*Added 2026-12-23, the evening of 2026-12-22:* the runner's run 51198142841 started 18:30 New York
and ended 19:18 (`gh run view 51198142841`), with no Nasdaq retry in its log (`gh run view
51198142841 --log | grep -c 'retrying Nasdaq'` prints 0). It had no calls to score (*with nothing to
score*, `gh pr view 767`) and opened `scoreboard-2026-12-22` (the same command: merged 00:18:19 UTC, 19:18 New York).
The site builds (`gh api repos/diykorey/fortuneteller/pages/builds`) hold two of its merge commit
d6a04b5: one created at 00:18:20 UTC that *errored*, as on the evenings before, and one created at
00:18:22 and *built* by 00:18:55. The page's `written` is 2026-12-22 (`git show
d6a04b5:docs/scoreboard/data.json`).

The laptop was awake. Its log says *the runner merged scoreboard-2026-12-22* and *the runner's grades
are the laptop's*, but also *front-2026-12-22 holds a commit by another account; left open*
(`data/logs/score-2026-12-22.log`, kept on the laptop). The front pull request, #765, held a commit
made on this laptop for the owner, rewording two cards, under an email that GitHub does not link to
the owner's account, so the job took it for someone else's (`gh api
repos/diykorey/fortuneteller-old/commits/9cae089 --jq .author`, by its old ID, prints nothing). It was merged by hand at 23:22:01 UTC,
18:22 New York (`gh pr view 765`).

**In plain words:** the runner's own part held for the third evening running, though nothing was
waiting for a grade on any of the three, so its grading is still not tested; but the laptop did not
publish the front page's guesses by itself, so by the bar the evening is a miss, the second after
2026-12-17. The cause is not the runner's: the job does not know the owner's commits from this
laptop. The owner first chose to add the email to the GitHub account; *amended 2026-12-24:* commits are
made with the account's own email instead ([why](../decisions.md)). The third try goes on, by
[the owner's decision](../decisions.md#2026-12-23-the-runners-evenings-go-on-after-a-second-miss-by-the-owner);
2026-12-18 stays *not counted*. One evening of three has passed, 2026-12-21; the other two are taken
from the next weekday evenings, 2026-12-23 and 12-24.

*Added 2026-12-25, the evening of 2026-12-23,* in the old repository (`-R diykorey/fortuneteller-old`
on each `gh` command of this paragraph and the next): the runner's run 51463931657 started 18:30 New York and ended 19:07 (`gh run
view 51463931657`), with no Nasdaq retry in its log (`gh run view 51463931657 --log | grep -c
'retrying Nasdaq'` prints 0). The morning had logged 21 rows, all without a direction, the surprises
being small or the kind silent (`grep ,2026-12-23, data/calls.csv`), so `score.txt` changed only in its count
of rows, 121 to 142 (`git diff c804d81^1 c804d81 -- data/score.txt`). It opened `score-2026-12-23`
(`gh pr view 776`: merged 00:07:40 UTC, 19:07 New York). The bar's list
of site builds is gone, so this clause is read from the run that built and published the merge, done by
00:08:22 UTC, 19:08 New York (`gh run view 51469988043`). The page's `written` is 2026-12-23 (`git show
c804d81:docs/scoreboard/data.json`).

The laptop was awake. Its log says *the runner merged score-2026-12-23* and *the runner's grades are
the laptop's* (`data/logs/score-2026-12-23.log`, kept on the laptop). The front pull request, #774, was
opened at 16:52 New York and merged by hand at 17:14 (`gh pr view 774`: 21:52:13 and 22:14:54 UTC), before the
laptop's evening at 18:00. That evening could not have published it: it was not yet three hours old,
and its rewording commit, made before the change of email, is one GitHub links to no account.

**In plain words:** the runner did its part, but the front page's guesses were published by hand, so by
the bar the evening is a miss, the third after 2026-12-17 and 12-22, and the owner
[counts it so and goes on](../decisions.md#2026-12-25-the-evening-of-2026-12-23-is-a-miss-and-the-runners-evenings-go-on-by-the-owner).
None of its rows had a direction, so the runner's grading of one is still not tested.

*Added 2026-12-25, the evening of 2026-12-24,* the first in the new repository: the runner's run
51686603307 started 18:30 New York and ended 19:13 (`gh run view 51686603307`), with no Nasdaq retry
in its log (`gh run view 51686603307 --log | grep -c 'retrying Nasdaq'` prints 0). It had no calls to
score (*with nothing to score*, `gh pr view 6`) and opened `scoreboard-2026-12-24` (the same command:
merged 00:13:44 UTC, 19:13 New York). The site builds (`gh api
repos/diykorey/fortuneteller/pages/builds`) hold two of its merge commit e387ff7: one created at
00:13:46 UTC that *errored*, as on the evenings before, and one created at 00:13:47 and *built* by
00:14:20. The page's `written` is 2026-12-24 (`git show e387ff7:docs/scoreboard/data.json`).

The laptop was awake. It published the front pull request (`gh pr view 3`: merged 23:08:42 UTC, 18:08
New York), and its log says *front-2026-12-24 published*, *the runner merged scoreboard-2026-12-24*
and *the runner's grades are the laptop's* (`data/logs/score-2026-12-24.log`, kept on the laptop). Its
watch opened #4, that the runner's morning of 2026-12-24 was not started, in error: the morning ran in
the old repository (`gh run view 51585323903 -R diykorey/fortuneteller-old`, asked 07:30 New York), where the watch no longer looks.

**In plain words:** every part of the bar holds, so the evening passes, the second of three; the
third is taken from the next weekday evening, 2026-12-25. Nothing was waiting for a grade, so the
runner's grading of a direction is still not tested by any evening it has led.

*Added 2026-12-26, the evening of 2026-12-25,* a Friday with US markets closed for Christmas: the bar
asks for weekdays, so it counts. The runner's run 51864478243 started 18:30 New York and ended 19:11
(`gh run view 51864478243`), with no Nasdaq retry in its log (`gh run view 51864478243 --log | grep -c
'retrying Nasdaq'` prints 0). It had no calls to score (*with nothing to score*, `gh pr view 14`) and
opened `scoreboard-2026-12-25` (`gh pr view 14 --json mergedAt`: 00:11:48 UTC, 19:11 New York). The
site builds (`gh api repos/diykorey/fortuneteller/pages/builds`) hold two of its merge commit 703da89:
one created at 00:11:49 UTC that *errored*, as on the evenings before, and one created at 00:11:50 and
*built* by 00:17:29, 19:17 New York. The page's `written` is 2026-12-25 (`git show
703da89:docs/scoreboard/data.json`).

The laptop was awake. It published the front pull request (`gh pr view 11 --json mergedAt`: 23:18:39
UTC, 18:18 New York), and its log says *front-2026-12-25 published*, *the runner merged
scoreboard-2026-12-25* and *the runner's grades are the laptop's* (`data/logs/score-2026-12-25.log`,
kept on the laptop).

**In plain words:** every part of the bar holds, so the evening passes, the third of three, and **the
evening's bar is met**, after three misses (2026-12-17, 12-22 and 12-23) and one evening not counted
(12-18). The expected outcome held only in part: the runner's pull request was merged by 19:30 on
the three evenings that pass, but the first evening was to pass and did not. What the three do not
show: no evening the runner has led had a new call with a direction to grade. Each evening grades
every earlier call again, and the two machines' grades agree; the last new ones, the five of the jobs
report of 2026-12-04 (`grep '2026-12-04,.*,call,' data/calls.csv`), both graded the same on
2026-12-07, in the shadow ([its results](loop-off-the-laptop.md#results), run 47944966507). The laptop
goes on comparing the grades of each weekday evening it runs on time; one it catches up on later is
not compared. It is no longer needed for the weekday evening's grades, triggers and page
([the decision](../decisions.md#2026-12-26-the-laptop-is-not-needed-for-the-weekday-evenings-grades-and-page));
it still is for the guesses, the front page, the weekends and, until the morning's second day,
2026-12-31, the morning call.
