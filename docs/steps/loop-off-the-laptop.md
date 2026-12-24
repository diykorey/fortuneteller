# The loop off the laptop

> Step 21 of the [Roadmap](../roadmap.md#phase-4-prove-the-loop-show-the-page-be-seen), the first
> of phase 4. Terms are in the [Glossary](../glossary.md): *release-day job*, *evening score*,
> *shadow run*, *the gate*.

## The goal

**In plain words:** the morning call and the evening grading run on GitHub's machines, not on a
laptop that sleeps, so no release day is lost to a closed lid.

Today the [release-day job](release-day-job.md) and the [evening score](evening-score.md) are
systemd timers on the owner's laptop (`scripts/release-day.sh`). Two of the last release days were
missed or late ([Decisions](../decisions.md), 2026-11-10 and 2026-11-11). At the end, a scheduled
workflow runs the same commands on a GitHub runner, opens the same pull requests and issues, and
the laptop's timers are off. The gate on 2027-01-31 then needs four straight weeks of release days
logged within 15 minutes, none missed. (*Amended 2026-12-17:* logged before New York
opens, [by the owner](../decisions.md#2026-12-17-on-time-at-the-gate-is-before-new-york-opens-by-the-owner).)

## The way to reach it

- **The same commands, a new caller.** The workflow runs `live` in the morning and the evening
  steps (`load-releases`, `load-prices`, `load-surprises`, `score`, `triggers`, `scoreboard`) as the
  script does. The script's laptop parts (the worktree, the lock, the popup) stay on the laptop.
- **The store on a runner that starts empty.** The store (`data/fortuneteller.duckdb`, 104 MB on
  2026-11-14) and the source cache (`data/cache/`, 118 MB: Fed statements, Nasdaq's and
  TradingView's calendars) travel between runs as one `actions/cache` entry, a new key each run,
  the newest restored. Since a cache can be evicted, each evening also uploads both as an artifact
  kept 90 days, and a run that finds no cache restores the newest artifact. Only a run with
  neither rebuilds from empty (`init`, `seed`, every `load-*`) and says so. Whether a rebuild
  reproduces the laptop is measured in step 1, not assumed: the cache holds calendars that may not
  be fetchable again.
  - *Amended 2026-11-14, after step 1, before step 2, by the owner
    ([why](../decisions.md#2026-11-14-the-store-travels-encrypted-by-the-owner)):* the rebuild does not reproduce (below), and
    an artifact of a public repository can be downloaded by anyone signed in to GitHub, which
    would republish Nasdaq's and TradingView's replies. So the store and the cache travel as one
    encrypted file instead: a `tar` of both, encrypted with `gpg --symmetric` (AES-256) under a
    key held as the repository secret `FT_STORE_KEY` and in the laptop's `.env`, kept as the asset
    `store.tar.gpg` of a prerelease named `store`. A run downloads and decrypts it; an evening that
    loaded anything uploads the new one. The laptop seeds the first from its own store. No
    `actions/cache`, no artifact of the store, and no rebuild: a run that cannot restore the file
    fails and opens an issue.
- **Started early, by New York's clock.** GitHub's schedule is in UTC and often starts late. The
  morning is scheduled at 11:30 and 12:30 UTC on weekdays, 06:30 or 07:30 New York in winter,
  07:30 or 08:30 in summer. A run goes on unless it starts before 07:00 New York or another of
  the day's morning runs already went on (the workflow's run list); it waits for 08:30:05. A run
  that starts after 08:30 still goes on, as the laptop's catch-up does, and its rows count late if
  logged after 08:45. So a schedule up to an hour late still logs on time. The evening is
  scheduled at 22:30 and 23:30 UTC, goes on at or after 18:00 New York once a day by the same
  rule; it has no deadline, and a late start only grades later.
  - *Amended 2026-11-14, before step 2:* a run goes on by the time it was scheduled for, not the
    time it started: the one scheduled for 07:30 New York is the morning, the one for 18:30 the
    evening, the other exits. Exactly one of each a day, however late GitHub starts it, and no run
    list to read.
  - *Amended 2026-11-17, after the first shadow day, by the owner
    ([why](../decisions.md#2026-11-17-the-runner-is-started-by-an-outside-timer-by-the-owner)):*
    GitHub started the schedule 5 h 41 min to 9 h 56 min late and, on retail sales day, not at
    all by 15:13 UTC ([below](#results)). The runs are started by an *outside timer* instead: two jobs at
    cron-job.org, a free service, each asking GitHub's API to run `jobs.yml` on `main`, with
    `step` set to `live` at 07:30 New York and to `score` at 18:30, Monday to Friday, on the
    service's New York clock, so summer and winter need nothing. The ask goes out with a
    fine-grained token of the owner's, for this repository only, allowed only *Actions: read and
    write*, kept at the service alone. The workflow's `schedule` is removed, so a run is only ever
    one asked for. The morning run still waits for 08:30:05; it never goes on before 07:00, now
    because nothing asks it to.
- **The obstacle: a source that refuses a datacenter.** Nasdaq's calendar answered a different
  Python with HTTP 403 on 2026-11-10
  ([Decisions](../decisions.md#2026-11-11-python-pinned-to-312)); its servers may refuse GitHub's
  addresses outright. The sources the jobs read: Yahoo (closes), FRED (series and releases), the
  Fed's site (statements), TradingView's calendar (the actual and a consensus) and Nasdaq's
  calendar (a consensus, which a flow whose rule predicts from Nasdaq needs). A source that
  refuses the runner is the result; it is written here and in [Decisions](../decisions.md).
- **The shadow run.** On two release days the workflow runs beside the laptop. It commits nothing
  and opens nothing (*amended 2026-11-23 and 2026-11-30, below:* but two issues and the fallback's
  pull request): it uploads its `data/calls.csv` rows of the day as the run's artifact. The
  evening shadow scores `main`'s `data/calls.csv`, the laptop's merged rows, from its own store:
  it tests the runner's loading and grading, while the morning's rows are tested by the second
  bar. An evening the laptop's job waits (a pull request still open) is compared on the next
  evening both run.
- **Secrets and rights.** `FT_FRED_API_KEY` as a repository secret. The workflow's token gets
  `contents`, `issues` and `pull-requests: write`. GitHub refuses a workflow's pull request unless
  the repository allows Actions to create them, an owner's setting, off today; it is needed from
  step 3 only. A pull request opened by the workflow's token starts no CI; `main` has no required
  checks, so the job's own merge of an all-silent pull request still works.

## The rule, fixed before the first run

- **The sources (step 1):** a run on demand fetches once from each of the five sources. A source
  *answers* when it returns the data the job parses, not an error page. The rebuild from empty is
  timed, and its `score.txt` compared with the laptop's on the same commit of `main` and the same
  day.
  - Every source answers: step 2 goes on. One refuses: *fails on the sources*, naming it; the
    laptop keeps the job, and only a way around that source (a decision of its own) reopens this.
  - The rebuild's `score.txt` equal and the rebuild under 20 minutes: a lost cache costs nothing.
    Otherwise the artifact is the only copy, and its loss is reported as a failure, never rebuilt.
    (*Amended 2026-11-14:* the encrypted store above, not the artifact, is that copy.)
- **The shadow (step 2), on each of two release days of a flow `live` calls:**
  - *On time:* the runner logs each of the day's rows within 15 minutes of the release, by its
    `logged_at` (UTC).
  - *The same rows:* the runner's rows of the day and the laptop's are the same set, equal in every
    column but `logged_at`.
  - *The same evening:* its `score.txt` and `data/trigger-log.csv` equal the laptop's, byte for
    byte.
  - All three on both days: *passes*. Any missed: *fails the shadow*, with the bar and the day. A
    day the laptop itself misses does not count, and another is taken; if two counting days are
    not done by 2026-12-18, a decisions entry says what happens instead, since the gate's four weeks
    must start by 2027-01-03.
  - *Amended 2026-11-17, by the owner:* the first counting day, 2026-11-17, failed *on time*
    under GitHub's schedule. The shadow is run again with the outside timer on two new release
    days, the three bars and the 2026-12-18 date unchanged. A day the timer's ask fails, or the
    run starts late, fails *on time* as this one did; it is not dropped. Re-running the shadow
    after a fail is the owner's choice, written in [Decisions](../decisions.md), not a rule a
    later fail can lean on: a second fail goes to a decisions entry before a third try.
  - *Amended 2026-11-30, by the owner: the fallback.* Before step 3, the runner logs a day the
    laptop misses. When its 08:45 watch finds rows of the day neither `main` nor a `calls-`
    branch holds, it opens `calls-runner-DAY` with those rows only, each with the runner's own
    `logged_at`. A pull request whose rows are all silent is merged, as the laptop merges its own;
    one with a call waits for a person. The laptop's `live` skips a day whose `calls-runner-DAY` is
    open or merged. A day the fallback logs is still a day the laptop missed: it does not count
    for the shadow, and the issue *The laptop did not log DAY's calls* is still opened. It needs
    the owner's setting *Allow GitHub Actions to create and approve pull requests*.
- **Expected outcome, written first:** *fails on the sources*: Yahoo, FRED, the Fed and TradingView
  answer the runner; Nasdaq's calendar refuses it with 403. The rebuild reproduces the laptop's
  `score.txt` in under 20 minutes. Were Nasdaq to answer, the shadow would pass.

## The steps

| # | Step | Done when |
| --- | --- | --- |
| 1 | ~~`.github/workflows/jobs.yml`, run on demand: the store rebuilt from empty and each source fetched once; the rebuild timed; `score` against the laptop's | The step 1 rule's verdicts written here~~ **done** 2026-11-14, [below](#results) |
| 2 | The schedule and the encrypted store (*amended 2026-11-14*, was the cache) added; the shadow run on two release days. *Amended 2026-11-17:* the schedule removed, the runs asked for by the outside timer; the shadow again on two new release days | The three bars, per day, written here |
| 3 | Only if step 2 passes: the workflow opens the pull requests and issues; the laptop's timers disabled | The first release day on the runner alone logged on time, and a decisions entry retiring 2026-11-10's. *Amended 2026-12-15, by the owner:* the morning call and the evening scoring move, the rest stays; specified in [the jobs moved to the runner](move-to-runner.md) |

## Results

**Step 1, 2026-11-14.** Two runs of `gh workflow run jobs.yml -f step=rebuild`: 43628949150 on
`main` at #312, and 43630076184 at #313, which added the ask of each source. Every line quoted here
is in [the evidence](loop-off-the-laptop-step1.txt), committed because a run's artifacts last 90
days.

- **The sources: each answers the runner**, so step 2 goes on (run 43630076184's `sources.txt`).
  Yahoo gave the S&P 500's close of 2026-11-13; FRED the series `T5YIE`; the Fed its calendar page;
  TradingView this quarter's 1,466 rows; Nasdaq 74 rows for 2026-11-12. One ask each: FRED's
  release dates and a Fed statement were not asked, and the rebuild that would ask them stopped
  first. The expected outcome, Nasdaq refusing with 403, was **wrong**.
- **The rebuild: it does not reproduce the laptop**, so by the rule *the store is the only copy,
  and its loss is reported as a failure, never rebuilt*. The 20-minute bar could not be judged:
  no rebuild finished. The expected outcome, a rebuild reproducing the laptop's `score.txt` in
  under 20 minutes, was **wrong**. Each run's `timings.txt` shows `load-releases` exiting 1, and
  every later load with nothing to build on:
  - Run 43628949150, after 25 seconds: `jobless claims reports at two times or for two months on
    2025-11-18, 2025-11-20`. The same stop happens on the laptop from an empty store and cache.
    TradingView has rewritten those weeks: the laptop's copy of the quarter, written 2026-10-16,
    has seven weeks of initial claims published together at 13:30 UTC on 2025-11-20; fetched now,
    they are spread over 2025-11-18 and 2025-11-20 at half-hourly times. Only that first conflict
    is shown; what else in the history differs is not known.
  - Run 43630076184, after 9 seconds: `TradingView 2017-04-01: HTTP 429`. Asked for every quarter
    at once, TradingView rate-limits the runner. The morning's `live` asks one quarter, as the ask
    above did, and was answered.

The store's carrying is amended above, by the owner.

**Step 2, the first shadow day: retail sales, 2026-11-17. Fails the shadow, *on time*.** Retail
sales is a flow `live` calls: the laptop's `live` logged its rows, `logged_at` 13:30:13 UTC in
`data/calls.csv` (PR #331), for the release at 08:30 New York, 13:30 UTC. `gh run list -w jobs.yml`
at 15:13 UTC (by `date -u`), an hour and 43 minutes after the release, showed no run of the
morning started. The runs of the day before show why: GitHub started each scheduled run hours
after its time. *Scheduled* is the line `scheduled HH:MM UTC is HH:MM New York` in each run's
log (`gh run view RUN --log`); *Started* is the run's `createdAt` in `gh run list`.

| Run | Scheduled (UTC) | Started (UTC) | Late |
| --- | --- | --- | --- |
| 43957326575 | 11-16 11:30 | 11-16 21:10 | 9 h 40 min |
| 43970103818 | 11-16 12:30 | 11-16 22:26 | 9 h 56 min |
| 44018836200 | 11-16 22:30 | 11-17 04:40 | 6 h 10 min |
| 44022336694 | 11-16 23:30 | 11-17 05:11 | 5 h 41 min |

The spec's "a schedule up to an hour late still logs on time" was **wrong** by hours, and so was
the expected outcome's "were Nasdaq to answer, the shadow would pass": Nasdaq answered, and the
shadow failed on its first day. *The same rows* fails with it: the runner logged no row to compare.
*The same evening* is judged from the evening's run when it finishes, since loading and grading do
not depend on what started it; it is written here then.

Runs asked for start at once: the five runs of 2026-11-14 started by `gh workflow run` (43628949150,
43630076184, 43633700634, 43634405406, 43634459297) each began their job 3 to 4 seconds after the
ask (`gh api repos/diykorey/fortuneteller/actions/runs/RUN/jobs`, `started_at`, against the run's
`created_at`). The start is amended above, by the owner.

*The owner's test ask, 2026-11-17:* cron-job.org's test run of the morning job got HTTP 204, and
run 44116494543 (`workflow_dispatch`, created 15:37:39 UTC) began its job at 15:37:45, 6 seconds
later; its log reads `step: live` and `live: retail is already in data/calls.csv`: the laptop's rows, merged
to `main` in PR #331, so it logged nothing new (`gh run view 44116494543 --log`).

*The first evening, 2026-11-17:* the 18:30 New York ask (23:30 UTC) started no run: the owner
had disabled the score job at cron-job.org by mistake, and re-enabled it on 2026-11-18
(`gh run list --workflow jobs.yml --event workflow_dispatch` lists none after 44116494543). The
evening was graded by GitHub's own late schedule, run 44238760250, created 04:38 UTC. Its
`trigger-log.csv` equals the laptop's file byte for byte. Its `score.txt` grades `main`'s 52 call
rows; the laptop's evening of 2026-11-17 failed at wake (no network, issue #339), so no `score.txt`
of the same evening is there to compare, and that bar waits for the next evening both run.

**Jobless claims, 2026-11-19, the first day under the outside timer. Does not count: the laptop
missed its evening.** *On time:* the 07:30 New York ask started run 44524466043
(`workflow_dispatch`, created 12:30:11 UTC); it logged its five claims rows at 13:30:16 UTC, 16
seconds after the release (its artifact's `calls.diff`). *The same rows:* those five rows equal the
laptop's, merged to `main` in PR #364 (`logged_at` 14:07:59 UTC, the laptop job having started at
wake), in every column but `logged_at`. *The same evening:* the laptop's 01:00 EET run failed on
FRED's HTTP 500 (issue #371), so the day does not count, by the rule above. The runner's evening,
run 44638184576 (created 23:30:12 UTC), graded, and showed a fault of its own: its `triggers.txt`
read the claims trigger of 2026-11-19 as "merged 2026-11-19 16:41 New York", *late* on every
market, and its `trigger-log.csv` held no row of it. The trigger's PR #365 merged at 15:44 UTC
(10:44 New York), before every reaction close; 16:41 New York is 21:41 UTC, when #370 merged.
`actions/checkout` cloned one commit, so `git log --diff-filter=A` found every file added by that
commit. PR #372 checks out the whole history (`fetch-depth: 0`). The laptop's evening was then
run again by hand at 02:53 EET (PR #373, the trigger "merged 2026-11-19 10:44 New York"), and the
runner's score asked again after it merged, run 44651957050: its `score.txt` and
`trigger-log.csv` equal `main`'s after #373, byte for byte. Late rows are never logged, so the
first run left nothing to undo. Two counting days are still needed by 2026-12-18.

**Claims and PCE, 2026-11-25. Fails the shadow, *the same evening*: the second fail.**
*On time:* the 07:30 New York ask started run 45614360703 (created 12:30:12 UTC); it logged 14
PCE rows at 13:30:12 UTC and 5 claims rows at 13:37:20 UTC, 12 seconds and 7 minutes 20 seconds
after the release at 13:30 UTC (its log's `calls.diff`, `gh run view 45614360703 --log`). *The
same rows:* those 19 rows equal the laptop's 19, merged to `main` in PR #467 (`logged_at`
13:30:23 and 13:37:34 UTC), in every column but `logged_at` (`diff` of the two sets, each cut of
its first column and sorted). *The same evening:* both evenings of 2026-11-25 waited, the
laptop's and the runner's (run 45721845513, `score: waiting for triggers-2026-11-24 to be
merged`), on the triggers pull request #457, so by the rule above they are compared on the next
evening both ran, 2026-11-26. The runner's run 45911302566 began grading at 23:30:20 UTC, before
the laptop opened `score-2026-11-26` at 23:31:16 UTC. Its `trigger-log.csv` equals the laptop's at
that pull request's merge, b46fb2e, byte for byte; its `score.txt` does not (`cmp`, then `diff`):
one line of 265, the claims replay's XLU row, reads 2 predicted and 1 right on the runner against
5 and 3 on the laptop. The two stores hold different Nasdaq consensus for old claims weeks: the
runner's `loads.txt` counts 706 claims surprises against Nasdaq's consensus. The laptop's
`load-surprises` output of that evening is not kept, and its store, since loaded four evenings
more, holds 700. Which side is right is not known. By the 2026-11-17 amendment, this second fail goes to a
decisions entry before a third try.

*The owner's choice, 2026-11-30* ([Decisions](../decisions.md)): the runner's store was made the
laptop's. The cause was a cache refreshed on one side alone: #465's re-asked Nasdaq days were on
the laptop only, and the runner still held the 324 vendor errors. The shadow is run again from
claims on 2026-12-03 and the jobs report on 2026-12-04, the bars and the date unchanged.

*The first evening after, 2026-11-30, not a counting day:* the runner's run 46537167432
(23:30 to 23:50 UTC) and the laptop's (01:00 to 01:38 EET) wrote `score.txt` and
`trigger-log.csv` equal byte for byte (`cmp` of the run's artifact `score-46537167432` against
the job tree's `data/`).

**Claims 2026-12-03 and the jobs report 2026-12-04: both days pass, so the shadow passes.** Read on
2026-12-15, before the 2026-12-18 date. Everything is in
[the evidence](loop-off-the-laptop-step2.txt), printed by its `shadow.sh`. Both releases came at
08:30 New York, 13:30 UTC; the seconds after it are read off `logged_at`.

| Day | On time | The same rows | The same evening |
| --- | --- | --- | --- |
| 2026-12-03, claims | Yes: run 47106237732, `logged_at` 13:30:17 UTC, 17 seconds after the release | Yes: 6 and 6, equal but for `logged_at` | Yes: run 47227906692 against 3637796, `score.txt` and `trigger-log.csv` byte for byte |
| 2026-12-04, jobs report | Yes: run 47334823395, 13:30:13 UTC, 13 seconds after | Yes: 6 and 6, equal but for `logged_at` | Yes, on the next evening both ran, 2026-12-07: run 47944966507 against 45c6510, both files byte for byte |

- **2026-12-04's evening** was not graded by either: both waited on `calls-nfp-2026-12-04` (the
  runner's run 47447235749 says so in its log; the laptop has no score commit of that day), so by
  the rule the next evening both ran is compared. The laptop alone ran on Saturday 2026-12-05
  (cc3dd91).
- **The files are the runner's own:** neither evening's checkout held the laptop's commit it is
  compared with. On 2026-12-07 the laptop's commit left the trigger log unchanged and the
  runner's equals it, so that day's equality there says little; on 2026-12-03 it changed.
- **Corrected 2026-12-17: the seconds in the table are wrong, the verdict stands.** `logged_at` held
  when the run began, not when the row was written
  ([the log](rung-4-keep-score.md)). The runner's own logs (`gh run view RUN --log`) say when
  TradingView showed each first actual, in New York: 2026-12-03 at 08:33:23 and 2026-12-04 at
  08:34:25, so 3 and 4 minutes after the release, inside the bar's 15. The other days read:
  2026-11-19 08:34:28, 11-25 08:37:17, 12-10 08:33:13, 12-16 08:33:32, and 12-17 08:46:32, which is
  past 15 minutes.
- **Not counted, the same result:** CPI and claims on 2026-12-10, 21 and 21 rows, equal but for
  `logged_at`. Its evening is not compared here.
- **What it means in plain words:** on two release days in a row, GitHub's machine logged the same
  calls as the laptop within five minutes of the news (*corrected 2026-12-17; it said seconds*), and its evening files were the laptop's to the last
  character. The expected outcome's "were Nasdaq to answer, the shadow would pass" stays **wrong**, as
  judged on 2026-11-17: the shadow failed twice, and passes only with the outside timer and the
  runner's store made the laptop's. By the steps' table, step 3 can start.

## How you know it is right

*The store's three checks amended 2026-11-14 with the store's carrying above.*

- ~~In winter the 11:30 UTC morning run exits at once (06:30 New York) and the 12:30 one waits; in
  summer the 11:30 one waits and the 12:30 one exits, since the first went on.~~ *Amended
  2026-11-17:* the workflow has no `schedule`; the owner's test ask of the morning job appears in
  `gh run list -w jobs.yml` as a `workflow_dispatch` run started within a minute of the ask.
- A run on a weekday with no release exits 0 and commits nothing, as the laptop's does.
- Two runs never write the store at once: the workflow has one concurrency group for both steps.
- A shadow run opens no pull request and no issue. *Amended 2026-11-23, by step 46
  ([the safety nets](loop-nets.md)):* its morning opens two issues, *The laptop did not log DAY's
  calls* and *The runner's evening was not started on DAY*, and nothing else.
  *Amended 2026-11-30, by the fallback:* and, on a day the laptop missed, `calls-runner-DAY`.
- The store restored on the next run holds the closes the previous evening uploaded.
- Without `FT_STORE_KEY`, a run fails before any command and opens an issue; it never rebuilds.
- The release asset cannot be read without the key (`tar` refuses the downloaded file).

## What this step does not do

No new flow, no change to what `live` or `score` decide, no server. The popup stays on the laptop as
a second channel, reading nothing from the runner. The page (step 22) and the post (step 23) are
their own steps.

## Technical details

- **Workflow:** `.github/workflows/jobs.yml`, triggers `schedule` and `workflow_dispatch`
  (*amended 2026-11-17:* `workflow_dispatch` only, asked by the outside timer), a
  `step` input (`live`, `score`; *amended 2026-11-14:* `rebuild` was step 1's alone and is gone), actions only from those the repository allows
  (`actions/*`, `astral-sh/setup-uv`).
- **Script:** `scripts/release-day.sh` keeps the laptop's run; the runner's steps live in the
  workflow until a second caller needs them in a script.
  *Amended 2026-11-20, by the owner:* the laptop's evening merges its score pull request once
  the checks pass, so the runner's evening at 18:30 New York no longer waits on it.
  *Amended 2026-11-30:* it still did. The laptop's evening takes 25 to 40 minutes, and its score
  pull request stayed open at 18:30 on 2026-11-27 (run 46082838583 held on `score-2026-11-27`)
  or was not yet opened on 2026-11-26. The runner's evening now waits up to 45 minutes for
  `score-DAY` to merge, or till 18:45 with none open, and holds on the laptop's own branches
  (`calls-`, `score-`, `scoreboard-`); an open triggers pull request no longer holds it, as on the
  laptop since #474.
  *Amended 2026-12-15, by the owner
  ([why](../decisions.md#2026-12-15-the-runner-loads-prices-while-a-pull-request-waits-by-the-owner)):*
  when the wait ends with a pull request still open, the runner loads and uploads its store all the
  same, and only the grading and the triggers wait. On 2026-12-04, 12-10 and 12-11 it had loaded
  nothing. The loads still start after the wait, so an evening both grade is compared as before.
- **The outside timer** (*amended 2026-11-17*): each cron-job.org job sends `POST
  https://api.github.com/repos/diykorey/fortuneteller/actions/workflows/jobs.yml/dispatches` with
  the headers `Authorization: Bearer` and the token, `Accept: application/vnd.github+json` and
  `X-GitHub-Api-Version: 2022-11-28`, and the body `{"ref":"main","inputs":{"step":"live"}}` (or
  `"score"`); GitHub answers 204. The service mails the owner when an ask fails. The token's
  expiry is in [Decisions](../decisions.md).
- **Docs:** this spec, [Decisions](../decisions.md) at step 3, `docs/status.md`, the changelog and
  roadmap row 21.
