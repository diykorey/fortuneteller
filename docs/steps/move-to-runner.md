# The jobs moved to the runner

> Step 3 of [the loop off the laptop](loop-off-the-laptop.md), step 21 of the
> [Roadmap](../roadmap.md). The owner's choice of 2026-12-15: the morning call and the evening
> scoring move, the rest stays
> ([why](../decisions.md#2026-12-15-the-morning-call-and-the-evening-scoring-move-to-the-runner-by-the-owner)).
> Terms are in the [Glossary](../glossary.md): *release-day job*, *evening score*, *shadow run*,
> *the gate*. *The runner* is GitHub's machine running `.github/workflows/jobs.yml`.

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
  `calls-laptop-DAY`, with the laptop's own `logged_at`; a row that differs in any column but
  `logged_at` opens an issue and changes nothing. The runner's own 08:45 fallback goes.
- **The evening.** The runner, asked at 18:30, no longer waits for the laptop's score. It loads,
  uploads the store, and stops there if a `calls-` pull request is open, as now. Otherwise it runs
  `score`, `triggers` and `scoreboard` and opens the script's pull requests by the script's rules:
  `score-DAY` or `scoreboard-DAY`, merged once the checks pass; `triggers-DAY` for a person.
- **The laptop's evening** still loads its own store, which the guesses are made and graded from,
  publishes the front page's guesses and explains the big moves, whose two files now go in a pull
  request of their own, `moves-DAY`. From 20:00 New York on a weekday, if the runner has merged
  neither `score-DAY` nor `scoreboard-DAY` and no `calls-` pull request is open, it grades and writes
  the page as it does today. A laptop asleep at 18:00 does this at wake.
- **Checks on the runner's pull requests.** GitHub starts no CI for a pull request a workflow's
  token opens, but that token may ask a workflow to run. `ci.yml` gains `workflow_dispatch`, the
  jobs get `actions: write`, and the runner asks for `ci.yml` on its branch and merges only
  when that run succeeds. CodeQL does not run on these; they hold data and the built page, no code.
- **A failed run** opens an issue naming the step, as the script's `report` does.
- **The page, first in shadow.** The runner has never run `scoreboard`. Before the evening moves, it
  writes the page beside the laptop's and uploads it with the run, committing nothing.
- **Going back** is a revert of the pull request that moved the job.

## The rule, fixed before anything is moved

Written 2026-12-15.

- **The morning,** on each of the first two release days it leads: the runner's rows are on `main`
  or in an open `calls-` pull request by 08:45 New York, each `logged_at` within 15 minutes of the
  release; they equal the laptop's in every column but `logged_at`; no flow, day and market is
  in `data/calls.csv` twice. One missed: the laptop leads again until it is fixed, and two new days
  are taken.
- **The page in shadow,** on two evenings: every file under `docs/scoreboard/` and `docs/predicts/`
  that `scoreboard` writes equals the laptop's of the same evening, byte for byte, both run on the
  same commit's files. Allowed: the consensus figures of `data.json`'s `ahead`, read live, and what is
  drawn from them. Any other difference is traced to its cause and fixed, and two new evenings taken.
- **The evening,** on each of the first three weekdays it leads: the runner's `score-DAY` or
  `scoreboard-DAY` is merged by 20:00 New York, the page's date is that day, the laptop's
  fallback does nothing, and the day's front pull request is merged. An evening held by an open
  `calls-` pull request does not count.
- **The dates:** the morning leads by 2026-12-31, so the gate's four weeks can start by 2027-01-03.
  The evening has no such date: the gate counts the morning's log alone.
- **Expected outcome, written first:** the morning passes on its first two days. The page
  differs on its first shadow evening, because something `scoreboard` reads on the laptop does not
  travel with the store; it passes after one fix. The evening passes, its pull request merged
  by 19:30.

## The steps

| # | Step | Done when |
| --- | --- | --- |
| 1 | The morning moves | Tests run the workflow's and the script's own steps with stand-ins: a silent day merged; a day with a call left open; the laptop adding nothing when the rows are there, adding the missing ones, and opening an issue on a differing one. Merged by 2026-12-31 |
| 2 | The morning's two days | The morning bar, per day, in Results |
| 3 | The page in shadow | The page bar, per evening, in Results |
| 4 | The evening moves | Tests as in step 1: graded and merged on passing checks; left open on failing ones; only loaded with a `calls-` pull request open; the laptop's fallback running and standing down |
| 5 | The evening's three days | The evening bar, per day, in Results; a decisions entry retires 2026-11-10's "keep the laptop open" for these two jobs |

## How you know it is right

- **Both log the same day:** the laptop commits only rows `main` and the `calls-` branches lack; the
  morning bar counts duplicates in `data/calls.csv`.
- **A wrong row merged because the runner leads:** the laptop's comparison opens an issue that day.
- **The runner never starts:** the laptop's rows go in after 08:45, logged on time by its own
  clock, and its evening watch opens the issue, as now.
- **Both miss:** no row, and the release day counts as missed at the gate.

## What this step does not do

- No guess, translation or big-moves run on the runner, and no model key there.
- No change to what `live`, `score` or `scoreboard` decide. A real call still waits for the owner.
- The Tankerkönig key stays on the laptop.

## Technical details

- **Modify:** `.github/workflows/jobs.yml`, `.github/workflows/ci.yml` (`workflow_dispatch`),
  `scripts/release-day.sh`, `fortuneteller unlogged` (also names a row that differs), tests in
  `tests/test_evening_prs.py`.
- **The outside timer** is unchanged: 07:30 and 18:30 New York, Monday to Friday.
