# The evening score

> Follows [the release-day job](release-day-job.md): the calls it logs in the morning are graded in
> the evening, with no one at the keyboard. Chosen 2026-10-19. Terms are in the
> [Glossary](../glossary.md).

## The goal

**In plain words:** after the closes, the day's data is loaded and every logged call graded; the
result arrives as a pull request.

[Rung 4](rung-4-keep-score.md#results) graded the first live calls by hand: four commands, run in
order after 16:15 New York. That is the last step a person still has to remember.

At the end: a second timer loads the day and runs `score`; when the result changes, a pull request
shows it, and on a failure an issue.

## The rule, fixed before the job runs

- **The same commands, in order:** `load-releases`, `load-prices`, `load-surprises`, `score`, on
  the main checkout's database and calendar cache, the FRED key read from its `.env`.
- **The result is a file.** `score`'s output is committed as `data/score.txt`. When it differs
  from `origin/main`'s, it goes to a branch `score-<day>` and a pull request; when it is the same,
  nothing opens. `score` prints the same text twice on the same data (checked 2026-10-19).
  *Amended 2026-10-26:* on the days it differs, [the scoreboard](scoreboard.md) is rewritten after
  it and goes into the same commit. A run repeated on the same day, after a failed push or as a
  catch-up, finds the branch the first run made and resets it rather than refusing it: the
  2026-10-22 evening failed on exactly that (issue #172), after the morning's catch-up run had
  opened that day's pull request.
- **It waits rather than mislabels.** While a `calls-*` pull request is open, its rows are not on
  `main` and would read as missed: the run exits 0 and loads nothing. So it does while a `score-*`
  pull request is open, which a second would repeat (*added 2026-10-20*). While any row is pending
  (its release, surprise or close not loaded yet), nothing is committed. The next run picks either
  up. *Amended 2026-10-28*: a day whose rows are all
  silent is merged by the morning job itself ([jobless claims](jobless-claims.md)), so the evening
  waits only on a day with a call. *Amended 2026-11-09*: a row on a close FRED publishes a day late
  is *waiting*, not pending, and commits go on without it ([the breakeven's sign](breakeven-sign.md)).
- **Weekdays at 18:00 New York**, well after the 16:15 VIX close. A run missed while the laptop was
  off runs at the next login (`Persistent=true`). Both jobs take one lock, so a late evening run
  and the morning's `live` never hold the database at once.
  *Amended 2026-10-30:* a caught-up run can start as the laptop wakes, before the network is back;
  the 2026-10-29 and 2026-10-30 evenings failed so (#190, and one that could not even open its
  issue). The fetch is now tried for three minutes, for both jobs, before the run fails.
  *Amended 2026-11-25* ([step 58](publishing-schedule.md)): every day, weekends too; it no longer makes the guesses or
  opens the front pull request, both moved to the draft at 14:00 New York, and it ends by
  publishing the day's front pull request once it is 3 hours old.
- **Every failure is reported** as the morning's are: an issue with the run's output. FRED's errors
  are printed with the key redacted (`sources._fred_get`, every path).
- **No hardening of the loaders.** `load-surprises` timed out on Nasdaq on 2026-10-16 while the
  calendar cache filled for the first time (about 940 days). Cached, the four commands take about
  90 seconds and fetch only the newest days; a timeout now is an issue, and the next run resumes.

## The steps

| # | Step | Done when |
| --- | --- | --- |
| 1 | ~~`scripts/release-day.sh score`, the evening timer and service, a lock shared with the morning, `data/score.txt` committed~~ **done**; a run by hand against a scratch worktree loaded the day in 73 s, exited 0 and wrote `data/score.txt` byte for byte; installed 2026-10-20, the check run took 78 s, exited 0 and opened nothing; first timed start Tue 2026-10-20 18:00 New York | A run started by hand with nothing new exits 0 and opens nothing; the morning job still passes its check run |
| 2 | Results: the first release graded by the job | Its score's pull request opened with no one there, and its rows graded |

## Technical details

`scripts/release-day.sh` takes the step: `live` in the morning, `score` in the evening. Both share
the worktree, the report and the push, and take `flock` on a lock file beside the job's worktree.
Each run starts by discarding the worktree's changes, since a pending evening leaves
`data/score.txt` changed. The
evening service has `EnvironmentFile=` the main checkout's `.env` (plain `KEY=value`), never the key
in a committed unit, and `TimeoutStartSec=20min` (*40min since 2026-11-04*, when [the markets people feel](markets-people-feel.md)
made the scoreboard rebuild take up to 14 minutes; *60min since 2026-11-27*, when [the 2-year yield](two-year-yield.md) found it taking 18 minutes and an evening taking 39 of its 40). *Amended 2026-11-24, by [step 57](technical-fixes.md) (R6):* the
service loads no `.env`; the script reads `FT_FRED_API_KEY` alone from it, as since
[stated forecasts](stated-forecasts.md). `score` runs with a relative `FT_CALLS_PATH`, so
`data/score.txt` names no home directory. Installing, like the morning's:

```bash
ln -s "$PWD"/scripts/systemd/fortuneteller-evening-score.* ~/.config/systemd/user/
systemctl --user daemon-reload
systemctl --user enable --now fortuneteller-evening-score.timer
systemctl --user start fortuneteller-evening-score.service   # the check
```

*Amended 2026-12-16* ([the jobs moved to the runner](move-to-runner.md)): on weekdays the runner grades and
writes the page; this job does only when the runner has merged neither by 20:00 New York, so its
limit is 240 minutes.

*Amended 2026-11-25* ([step 58](publishing-schedule.md)): the draft and the reminder are installed
the same way:

```bash
ln -s "$PWD"/scripts/systemd/fortuneteller-{draft,remind}.* ~/.config/systemd/user/
systemctl --user daemon-reload
systemctl --user enable --now fortuneteller-draft.timer fortuneteller-remind.timer
```

## What this does not do

No change to how calls are made or graded, no delivery to anyone (rung 6), no retry inside the
loaders.
