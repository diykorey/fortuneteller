# The release-day job

> Answers [rung 5](rung-5-live-path.md)'s open question, decided 2026-10-14: the release day's
> pull request opens with no one at the keyboard. *Amended 2026-12-15:* the runner opens it, and the
> laptop checks it at 08:45 New York ([the jobs moved to the runner](move-to-runner.md)). Terms are in the [Glossary](../glossary.md).

## The goal

**In plain words:** on a release day, the call is made, logged and put up for review without
anyone running anything.

Rung 5 step 1 showed TradingView's actual within 8 seconds of the release and equal to the typed
one. What is left by hand is running `predict --fetch` at 08:30 New York and opening the pull
request. Every release day no one is there for is lost for good.

At the end: a timer on this machine runs `fortuneteller live` every weekday at 08:30 New York; on a
release day it opens the pull request, and on a failure it opens an issue.

## The rule, fixed before the job runs

- **One command decides the day.** `fortuneteller live` checks each flow with a consensus (CPI,
  jobs report, retail sales, core PCE, GDP) for a release today on the calendars, the same check
  `predict` makes, and runs `predict --fetch`'s path on each that has one. A day with none exits 0
  and does nothing; a failure on a release day exits 1. The job never reads the text it prints.
- **Started in New York's time, not this machine's.** The timer fires at 08:30:05
  `America/New_York`: Europe and the US change their clocks on different Sundays, and a start
  before 08:30 is refused.
- **Its own checkout.** The job works in a worktree of its own, branched from `origin/main`, never
  in the one in use. It reads the database and the calendar cache of the main checkout and writes
  only `data/calls.csv` in its own tree.
- **It opens, never merges.** Logged rows go to a branch `calls-<flows>-<day>` and a pull request
  to `main`, as by hand. Merging stays a person's. *Amended 2026-10-28* ([jobless
  claims](jobless-claims.md#open-to-decide-before-step-1)): a pull request whose rows are all
  silent is merged by the job itself, as a merge commit, since a silent row claims nothing and
  claims bring fifty such days a year; one holding a call, a small surprise or a call with too few
  before it, or a run that failed, still waits for a person. A merge that fails is reported like
  any failure, and the pull request stays open.
- **Every failure on a release day is reported**: no actual within 30 minutes, calendars that
  disagree, a locked database, a push or `gh` error. The job opens an issue with the run's output;
  if it cannot reach GitHub at all, the output stays in the journal. A machine asleep or off at 08:30
  runs the job when the user next logs in that day (`Persistent=true`, *added 2026-10-16*): the
  call is logged late, from the actual already out; a later day's login misses it, and nothing is
  reported: this is a job on one laptop, not a service.
  *Amended 2026-11-11:* the job's venv had been built on Python 3.14, and on 2026-11-10 Nasdaq
  answered its requests with HTTP 403 while answering 3.12's (issues #277–279), so CPI was logged
  49 minutes late. `.python-version` pins 3.12, the version CI runs, so `uv run` builds every venv
  on it.
- **Typing stays possible.** A release the job missed or failed is still logged with
  `predict --actual` on its day, as now.

## The steps

| # | Step | Done when |
| --- | --- | --- |
| 1 | ~~`fortuneteller live`~~ **done** | Tests: a release day with an actual logs its rows and exits 0; a day with none exits 0 and logs nothing; no actual in 30 minutes exits 1 |
| 2 | ~~`scripts/release-day.sh` and a systemd user timer and service, committed~~ **done**; installed 2026-10-15, the check run on a day already logged exited 0 and opened nothing; first start Fri 2026-10-16 08:30:05 New York | A run started with `systemctl --user start` on a day without a release exits 0, opens nothing, and the timer lists its next start in New York's 08:30:05 |
| 3 | Results: the first release logged by the job | Its pull request opened before the close, and its rows graded by `score` |

## Technical details

`__main__._live` asks `expectations.next_consensus` for each flow with a surprise rule, the same
call `predict` makes, and passes each released today to `_predict` with `--fetch`. A calendar error
in that check fails the run: a release today cannot be ruled out. A release already in the log is
left alone, so a second run the same day is not a failure; a run before 08:30 New York (the timer
catching up at a login that morning) exits 0, since the timer's own run follows.

`scripts/release-day.sh live` keeps its worktree at `~/.local/share/fortuneteller/release-day`, pushes
over HTTPS with `gh`'s credentials (no SSH agent under systemd) and writes its whole output to the
journal, and to the issue when it fails. `gh`'s token is in the desktop keyring, so the job runs
only while the user is logged in; no linger. *Amended 2026-11-24, by [step 57](technical-fixes.md)
(R5):* both units start `scripts/job-start.sh`, which, under the job's lock, switches the worktree
to `origin/main` and copies its `release-day.sh` out to run, so a branch or an edit in the
development checkout never runs; without the worktree it runs the checkout's copy, which makes it.
Installing, once its pull request is merged:

```bash
ln -s "$PWD"/scripts/systemd/fortuneteller-release-day.* ~/.config/systemd/user/
systemctl --user daemon-reload
systemctl --user enable --now fortuneteller-release-day.timer
systemctl --user start fortuneteller-release-day.service   # the check: exit 0 without a release
systemctl --user status fortuneteller-release-day.service   # its output; journalctl --user shows none here
```

## What this does not do

Load the day's releases and prices or run `score` after the closes; that is
[the evening score](evening-score.md). No delivery to anyone (rung 6), no change to how calls are
made or graded, no job on any other machine.
