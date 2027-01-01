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
same New York day. A guess's `stated` is the New York day `guess` runs on, and its span starts at
the first close after its `made` time ([step 56](honest-page.md)), so a guess made later that day
is still that day's and still made before its span.

## The way to reach it

All days and times are New York's, as the script's `day` is.

- **The draft does not stop on a failed fetch.** It tries GitHub for three minutes as now; then it
  goes on from the job's tree as it stands (the last `main` it fetched) and makes the guesses.
  *GitHub unreachable* means that fetch failing, or a later push or `gh` call in the draft failing
  after guesses are made.
- **Guesses made, GitHub unreachable:** the ledger and the proposal are committed on a local branch
  `kept-<day>` in the job's tree, never pushed under that name; a notification says the guesses are
  kept on the laptop; the draft exits 75 (a temporary failure). A `kept-` branch is a local branch
  only this path makes, so it is never confused with a pushed `guesses-<day>` branch.
- **Nothing made** (the guess fails or writes no row with GitHub unreachable): nothing is kept, a
  notification says so, and the draft exits 75.
- **One notification of each kind a day:** a note `$FT_JOB_TREE.outage` records the day and what
  was notified; a retry that would notify the same again is silent.
- **Tried again:** the draft's unit restarts it 15 minutes after an exit 75 (`RestartForceExitStatus=75`,
  `RestartSec=15min`, `StartLimitIntervalSec=0`). systemd refuses a restart setting on a oneshot
  unit, so the unit becomes `Type=exec`, its 60 minutes a run kept as `RuntimeMaxSec=60min`. A run that finds `kept-<day>` does not guess
  again: it publishes it (below), then goes on to the front page's proposal.
- **Publishing a kept branch:** on a fresh `origin/main`, a new `guesses-<day>` branch takes the
  ledger rows the kept commit added, appended to `main`'s `our-guesses.csv` (the evening rewrites
  older rows' outcomes there, so a patch could conflict), and, for today's, the kept
  `front-next.csv`; an earlier day's proposal is past and `main`'s stands. The pull request is
  opened and merged on passing checks as the draft does now, and `kept-<day>` is deleted once it is
  open. A push or `gh` failure leaves `kept-<day>` for the next run.
- **The cut-off, 23:00:** a run from 23:00 that still cannot make or publish the day's guesses exits
  0 and notifies; the note records the miss, and the next run of any step that reaches GitHub opens
  the issue for it and clears the note. A `kept-` branch from an earlier day is published by the
  next run of any step that reaches GitHub, its `made` times showing the guesses were made in time.
- **The evening (18:00) publishes a kept branch before its scoring; the morning (`live`, 08:30)
  after its call,** so the time-critical call never waits on it. Each push and `gh` call there is
  given 120 seconds (`timeout 120`); a failure leaves the branch for the next run.

## The rule, fixed before measuring

The step measures nothing from data; it passes on these, each in `tests/test_evening_prs.py`, the
real script run against a local origin with `gh`, `uv`, `git push` and `notify-send` stood in for,
as that file's tests do, and the stand-ins able to fail the fetch, the push or `gh` on demand:

1. GitHub unreachable, the guess working: the ledger is committed on a local `kept-<day>` branch,
   nothing is pushed, one notification names the kept guesses, the exit is 75.
2. The next run, GitHub back and `main` moved meanwhile (another file changed and an older row of
   `our-guesses.csv` rewritten, as the evening does): `guess` is not run again; `guesses-<day>` is pushed with
   `main`'s new content and the kept rows, byte for byte as kept (the stand-in's rows carry a
   `made` time), its pull request opened and merged, `kept-<day>` deleted; the front page's
   proposal opened as on any day.
3. A merged day's local `guesses-<day>` branch left in the tree, the next day's draft: it is not
   pushed again.
4. The network down altogether (the guess failing): nothing committed, a notification, exit 75; a
   second such run the same day sends no second notification.
5. From 23:00 (the stand-in clock), still failing: exit 0, a notification, the note holding the
   miss; the next run that reaches GitHub opens one issue and clears it.
6. The evening with a `kept-` branch: it is published before the scoring; the morning: after the
   call.
7. A day with GitHub up: the draft runs exactly as before (the existing draft tests pass
   unchanged); from 2026-12-19 except a second run after the day's guesses are merged (test 8).
8. *Amended 2026-12-19, after the first real outage (Results), before the fix:* a draft run that
   finds the day's `guesses-<day>` pull request already merged does not guess again: it goes on to
   the front page's proposal from `main`. One still open (its checks failed) does not stop it, as
   before, so a day is never left with no guesses on `main`. On 2026-12-19 the laptop woke
   after a missed draft; the catch-up kept its guesses offline, another job's run published them
   (#739) and deleted `kept-<day>`, and the draft's own retry and the day's 14:00 run each found
   neither, so the day was guessed three times (#739, #741, #743; 26, 21 and 11 guesses, none the
   same). Asked with `gh pr list --state merged --head guesses-<day>`; offline, or with that
   asking failing, the run goes on as before. The tests, with the merged pull request stood in:
   the run does not run `guess` and still reads the front page's proposal; with the asking
   failing, it guesses as before.
9. *Amended 2026-12-31, after the second real outage, before the fix:* a run that adds no row to
   the ledger keeps nothing, even when it graded an older one: at 21:00 Kyiv that day the network was down, the model
   failed on an older guess's review, and `guess` exited 0 with one grade written and no
   guess made. That was kept as the day's guesses, and the next run would have published it and made none. Seen by hand at 21:35 and set aside; the day's guesses were
   then made by a run started by hand, since the laptop had restarted and lost the 15-minute try. And a grade a kept run wrote on an
   older row is left to `main`: only rows added at the end are published, so no guess is listed twice.
   Two tests, each failing on the script before.

And the unit: after the change is merged, the installed units are reloaded
(`XDG_RUNTIME_DIR=/run/user/$(id -u) systemctl --user daemon-reload`) and `systemctl --user show
fortuneteller-draft.service -p RestartForceExitStatus,RestartUSec,StartLimitIntervalUSec` shows
75, 15min and 0. That an exec unit restarts on 75 is systemd's behaviour, checked once by a
drill: a transient unit (`systemd-run --user`) of `Type=exec` with the same three settings, `RestartSec=5s`, whose
script exits 75 twice then 0, is seen to run three times.

**Expected outcome:** all seven tests pass (from 2026-12-19, test 8's two as well, its first
failing on the script before its fix), the installed unit shows the three settings, and the
drill runs three times. The first real outage after the merge is recorded in Results with its log,
whenever it happens; until then that part stays open.

## The steps

| # | Step | Done when |
| --- | --- | --- |
| 1 | The draft through an outage | The seven tests pass in CI; after the merge, the unit's three settings shown installed and the drill's three runs, both in Results. |

## How you know it is right

- **A day's guesses made twice:** test 2, `guess` not run when `kept-<day>` exists.
- **Guesses published late but dated wrong, or a stale branch overwriting `main`:** test 2, the
  kept rows byte for byte on a `main` that moved.
- **An ordinary day's branch published again:** test 3.
- **The job looping past midnight into the next day's guesses:** test 5.

## What this step does not do

- It does not make guesses without the network; it cannot.
- It does not change how guesses are made, scored or shown.
- The evening's wait for open `calls-` pull requests, which held the page's rebuild on
  2026-12-11 and 12, is not changed here.

## Technical details

`scripts/release-day.sh` (the fetch, the draft, a `publish_kept` function the draft, `score`
and `live` steps call, the outage note);
`scripts/systemd/fortuneteller-draft.service`; `tests/test_evening_prs.py`; the glossary
(*kept guesses*).

## Results

*Amended 2026-12-12, before Results, with step 96 row 4b merged in:* row 4b raised the draft's
limit from 40 to 60 minutes the same day, so the unit's run limit is `RuntimeMaxSec=60min`, not
40; the restart settings and the bars are unchanged. The drill below ran with 40 minutes, which
no run of a few seconds reaches.

**In plain words:** when GitHub cannot be reached at 14:00 but the guesses can still be made, they
now wait on the laptop and are published by the next run that reaches GitHub, and the draft tries
again every 15 minutes until 23:00 New York. A full outage still loses the day. All this is shown
with stand-ins and the installed unit's settings; there has been no real outage yet.

- **The seven tests: met.** `uv run pytest tests/test_evening_prs.py` printed 27 passed on
  2026-12-12, in CI on [#655](https://github.com/diykorey/fortuneteller-old/pull/655) too: tests 1–6
  are `test_guesses_made_while_github_cannot_be_reached_are_kept_on_the_laptop`,
  `test_the_next_run_publishes_the_kept_guesses_on_a_main_that_moved_without_guessing_again`,
  `test_a_merged_day_s_branch_left_on_the_laptop_is_not_pushed_again`,
  `test_with_the_network_down_altogether_nothing_is_kept_and_it_is_said_once`,
  `test_from_23_00_the_draft_stops_trying_and_the_next_run_online_reports_the_miss` and
  `test_the_evening_publishes_kept_guesses_before_scoring_and_the_morning_after_its_call` (two
  cases), test 7 the file's earlier draft tests, unchanged. Outside the rule, as a check on the
  tests: with the kept branch never published, the same command printed 3 failed; with the kept
  rows overwriting the ledger, test 2 failed.
- **The installed unit: met.** After the merge and `systemctl --user daemon-reload`,
  `systemctl --user show fortuneteller-draft.service -p Type,RestartForceExitStatus,RestartUSec,StartLimitIntervalUSec,RuntimeMaxUSec`
  printed `Type=exec`, `RestartForceExitStatus=75`, `RestartUSec=15min`,
  `StartLimitIntervalUSec=0`, `RuntimeMaxUSec=1h`.
- **The drill: met.** `systemd-run --user --unit=ft-drill100 -p Type=exec -p RestartForceExitStatus=75
  -p RestartSec=5s -p StartLimitIntervalSec=0 -p RuntimeMaxSec=40min` over a script that counts
  its runs in a file and exits 75, 75, then 0: the count file read 3, and the times the script
  wrote (`date +%T`, EET) were 12:12:21, 12:12:26 and 12:12:31.
- **The expected outcome held:** all seven tests pass, the unit shows the three settings, the drill
  ran three times. **The first real outage:** 2026-12-19, below.

**The first real outage, 2026-12-19.** The laptop slept through the draft of 2026-12-18 and woke
at 14:17 Kyiv on 12-19 (12:17 UTC), when the timer caught up. Its log,
`data/logs/draft-2026-12-19.log` (on the laptop), reads *run draft 2026-12-19T12:17:23Z*, then
*draft: GitHub cannot be reached; going on from the last main fetched*: the guess still worked
(17 news, 9 grounded, 0 oil kept: 26), and the guesses were kept on the laptop. The evening
score's own catch-up, *run score 2026-12-19T12:17:43Z* in `data/logs/score-2026-12-19.log`,
published them at 12:35:23 UTC as #739, *Kept on the laptop through an outage* (`gh pr view 739`),
merged on passing checks, and so deleted `kept-2026-12-19`. So the kept path worked as built. But
the draft's next run, *run draft 2026-12-19T13:05:24Z* (by its time, the unit's restart after the
first run's exit 75; the exit code is not logged), and the day's own 14:00 run, *run draft
2026-12-19T19:00:49Z*, each guessed again (13, 6 and 2 kept: 21; 7, 2 and 2: 11; the *kept*
lines of the same log), opening #741 and #743. Three pull requests of guesses that day, none the
same as another, where no earlier day had more than one (`gh pr list --state all --search "The
guesses of in:title"` lists one a day to 12-17, none for 12-11 or 12-18). Test 8 above, added
after this outage, covers it. `uv run pytest tests/test_evening_prs.py`: 58 passed, the first of
test 8's two failing on the script before the fix.

**In plain words:** in the first real outage the guesses waited on the laptop and were published
once it was back online, as built. But two later runs that day made fresh guesses as well, so the
day had three batches. A run now checks GitHub for the day's guesses first, and makes none if
they are there.

