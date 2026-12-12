# The day's guesses through a network outage

> Step 100 of the [Roadmap](../roadmap.md). Asked for 2026-12-12 by the owner
> ([why](../decisions.md#2026-12-12-the-days-guesses-kept-through-an-outage-by-the-owner)): "If we
> cannot publish predictions we must store them locally". Terms are in the
> [Glossary](../glossary.md). The *draft* is the 14:00 New York step of the release-day job
> (`scripts/release-day.sh draft`, [step 58](publishing-schedule.md)): it makes the day's guesses
> (`fortuneteller guess`), keeps them in a `guesses-<day>` pull request merged on passing checks,
> and proposes the front page's in `front-<day>`.

## The goal

**In plain words:** a day's guesses are not lost because the laptop is offline at 14:00. The draft
keeps trying through the day, and guesses it can make while GitHub cannot be reached are kept on
the laptop and published by the next run that can.

On 2026-12-11 the network was down at 14:00 New York: the draft tried GitHub for three minutes,
reported a failure it could not deliver (the issue needs GitHub too) and stopped before guessing.
That day has no guesses. Making a guess needs the network as well (the Subscription LLM and its
news search), so in a full outage nothing can be kept; what can be done is to try again later the
same New York day, when a guess is still dated that day and still made before its span starts
(its first close is the next one after it is made, [step 56](our-guesses.md)).

## The way to reach it

- **The draft does not stop on a failed fetch.** It tries GitHub for three minutes as now; then it
  goes on from the job's tree as it stands (the last `main` it fetched) and makes the guesses.
- **Guesses made, GitHub unreachable:** the ledger and the proposal are committed on a local branch
  `guesses-<day>` in the job's tree, not pushed; a notification says they are kept on the laptop;
  the draft exits 75 (a temporary failure).
- **Nothing made** (the guess fails, or writes no row, with the network down): nothing is kept, a
  notification says so, and the draft exits 75.
- **Tried again:** the draft's unit restarts it 15 minutes after an exit 75, as long as it takes,
  with no start limit. A run that finds a local `guesses-<day>` branch the remote lacks does not
  guess again: it pushes that branch, opens and merges its pull request as the draft does now, and
  goes on to the front page's proposal. From 23:00 New York a run that still cannot make or
  publish the day's guesses stops trying: it exits 0, notifies, and leaves an issue for the next
  run that reaches GitHub. A local branch from an earlier day is pushed by the next run of any
  step that reaches GitHub, its `made` times showing the guesses were made in time.
- **The evening and the morning** push a local `guesses-<day>` branch the same way before their
  own work, so a branch kept late at night is published by 08:30 or 18:00 at the latest.

## The rule, fixed before measuring

The step measures nothing from data; it passes on these, each in `tests/test_evening_prs.py`, the
real script run against a local origin with `gh`, `uv`, `git push` and `notify-send` stood in for,
as that file's tests do:

1. GitHub unreachable, the guess working: the ledger is committed on a local `guesses-<day>`
   branch, nothing is pushed, one notification names the kept guesses, the exit is 75.
2. The next run, GitHub back: the branch is pushed and its pull request opened and merged; `guess`
   is not run again; the front page's proposal is opened as on any day.
3. The network down altogether (the guess failing): nothing committed, a notification, exit 75.
4. From 23:00 New York, still failing: exit 0, a notification, no further restart.
5. The evening with a local `guesses-<day>` branch: it is pushed and merged before the scoring.
6. A day with the network up: the draft runs exactly as before (the existing draft tests pass
   unchanged).

And: the unit `scripts/systemd/fortuneteller-draft.service` carries `RestartForceExitStatus=75`,
`RestartSec=15min` and `StartLimitIntervalSec=0`, read with `systemctl --user show` after the
installed units are reloaded.

**Expected outcome:** all six tests pass and the installed unit shows the three settings. The first
real outage after the merge is recorded in Results, with its log, when it happens.

## The steps

| # | Step | Done when |
| --- | --- | --- |
| 1 | The draft through an outage | The six tests pass in CI; the unit's settings shown installed; the owner told what changed. |

## How you know it is right

- **A day's guesses made twice:** test 2 requires `guess` not to run when the day's local branch
  exists.
- **Guesses published late but dated wrong:** the ledger's `stated` and `made` are written by
  `guess` when it runs; a pushed branch carries them unchanged (test 2 compares the rows).
- **The job looping past midnight into the next day's guesses:** test 4.

## What this step does not do

- It does not make guesses without the network; it cannot.
- It does not change how guesses are made, scored or shown.
- The evening's wait for open `calls-` pull requests, which held the page's rebuild on
  2026-12-11 and 12, is not changed here.

## Technical details

`scripts/release-day.sh` (the fetch, the draft, a `push_kept` function the three steps call);
`scripts/systemd/fortuneteller-draft.service`; `tests/test_evening_prs.py`; the glossary
(*kept guesses*).

## Results
