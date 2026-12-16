# The publishing schedule

> Step 58 of the [Roadmap](../roadmap.md). The owner's choices of 2026-11-24: guesses drafted at
> 14:00 New York, a reminder at 16:00 if not approved, published at 18:00 as they stand, every
> day; the draft printed both by a `fortuneteller approve` command after a desktop notification
> and in the session when one is open
> ([why](../decisions.md#2026-11-24-the-jobs-share-the-store-polymarket-after-the-gate-the-draft-printed-both-ways-by-the-owner)).
> Terms are in the [Glossary](../glossary.md): *front page*, *front pull request*, *our guess*,
> *made*, *shown*, *staying card*, *evening score*. Amendments below are dated 2026-11-25.

## The goal

**In plain words:** the day's guesses reach the page every day at the same hour, whether or not
the owner had time to look; the owner gets four hours to reword or remove them first, and a
reminder halfway.

At the end: each day at 14:00 New York the job writes the day's guesses and opens the front pull
request, and the laptop shows a notification; `fortuneteller approve` prints every card in full
and merges on a yes; at 16:00, if it is still open, a second notification; at 18:00 the evening
run merges it as it stands. Today the guesses are written at 18:00 and wait for the owner without
end: 2026-11-24's front pull request (#458) was published 7 hours after the job opened it, and
2026-11-23's (#434) never was, replaced by the next evening's.

## The way to reach it

- **One evening run, every day, not a second unit at 18:00.** The evening score already runs at
  18:00 in the job's tree, under the lock it shares with the morning, and switches that tree to
  `main`; a publishing unit beside it would race it. So the evening run publishes, at its end, and
  runs every day, whole: on Saturday and Sunday its loads find no new close and `score` no row to
  grade, and it writes the pages and publishes. Nothing in it depends on the day of the week but
  the morning's check, which already skips weekends.
- **Which command runs when:**

  | Hour, New York | Run | Does |
  | --- | --- | --- |
  | 14:00, daily | `release-day.sh draft` (new) | `guess` (both guessers, moved from the evening), then `fortuneteller draft` (new): marks the guesses found on the published page as *shown*, and proposes the front page's guesses beside the stated forecasts the published page carries (its embedded `stated`, written by last evening's run); the front pull request opened as today; a notification |
  | 16:00, daily | `release-day.sh remind` (new) | a notification if the day's front pull request is open |
  | 18:00, daily | `release-day.sh score` | as today, without `guess` and without opening a front pull request; then the day's front pull request merged under the rule below |

- **The day's guesses kept first.** *Amended 2026-11-25, while building:* the draft commits the
  ledger in a pull request of its own, `guesses-DAY`, merged on passing checks as the evening's
  pages are, so every guess is on `main` before its span starts; the front pull request then
  opens from that `main`.
- **Guesses start one close earlier.** A guess starts from its market's first close after it is
  *made*. Made at 14:00, a guess on a market still open (US stocks, yields, the dollar) starts from
  that day's close, not the next day's as at 18:00; markets already closed (Tokyo, Europe) are
  unchanged. Its span and base rate are computed as before from that start. Both guessers move
  together, so step 55's comparison of the two is untouched; its refining period runs to
  2027-01-31 and the frozen period starts after, so the change falls inside refining.
- **Weekend guesses count apart.** A guess made on Saturday or Sunday at 14:00 starts from
  Monday's close on nearly every market (bitcoin and ether too, until step 59), so both days' are
  one start, not two tries. They are made, shown and graded, and left out of the record by
  evening (`guess_record`, an evening's guesses one try, [step 50](guess-ledger.md)) and of both
  of step 55's counts (`excess_record`, `counted_guesses`), which this amends.
  *Amended 2026-11-25, while building:* from 2026-11-28, the schedule's first weekend; the 12
  guesses of Sunday 2026-11-22, made before the schedule and the only ones that weekend, stay
  counted. `evenings_against`, the comparison by evening, leaves them out too.
  *Amended 2026-11-25* ([step 59](crypto-weekends.md)): bitcoin's and ether's weekend guesses
  from 2026-11-28 start from their weekend close and count in every record.
- **The merge at 18:00.** The evening merges the day's front pull request when: it was opened at
  least 3 hours before (on time, 4); every commit on it is by the repository owner's account,
  under which both the job and the owner commit; and its checks pass, waited for as the score's
  pull request's are. Otherwise it stays open and is named in the evening's output. A draft too
  young waits for the next evening. The next 14:00 draft closes an earlier front pull request that
  holds only the job's commit, as today, and proposes afresh, so a draft never published is
  replaced, not lost: only shown guesses stay. This amends [front staging](front-staging.md)'s
  *the job never merges it*.
  *Amended 2026-11-29, recording #481 (merged 2026-11-26 New York):* a draft whose proposal keeps
  every card of the page as it stands, in the page's order, opens no front pull request and sends
  no notification.
- **A late wake does not publish unseen.** The timers keep `Persistent=true`: a laptop asleep at
  14:00 drafts when it wakes, and the 3-hour rule keeps an evening that wakes with it from
  publishing at once; the lock runs the two one after the other.
- **Printed both ways.** `fortuneteller approve` prints each card in full (market, direction, the
  last day, the statement, the reasoning, the source, and *withdrawn* where set), then asks; *yes*
  merges exactly the commit printed, and only with its checks passed. `approve --print` prints
  without asking, for a session to show the owner and run `approve --yes` on the owner's word.
- **`approve` runs where the owner types it.** On 2026-11-25 a command run in the main checkout
  stopped before starting: the checkout's `.env` holds keys of other tools, and the settings
  refuse unknown keys. The settings are changed to ignore keys they do not know.

## The rule, fixed before anything is shown

This step measures nothing; it changes when the guesses are written and who merges them. Written
2026-11-25, before building.

- **Expected outcome:** on the first weekday and the first Saturday after the units are installed,
  a front pull request opened between 14:00 and 14:30 New York with a notification; a second
  notification at 16:00 only if it was still open; at 18:00 it merged as it stood, or merged
  earlier by `approve`; the page showing it by 18:30. On the weekday the score graded as before;
  on the Saturday no row graded and the pages written.

## The steps

| # | Step | Done when |
| --- | --- | --- |
| 1 | This spec, reviewed by the goldfish | Each finding fixed in the spec or answered in the pull request |
| 2 | `fortuneteller draft` and `release-day.sh draft` | Tests: on the same files, the proposal from the page's `stated` equals the one `scoreboard` made before this step; against a scratch repository the script opens one front pull request and sends one notification, and with an open one the owner added to, opens none |
| 3 | `fortuneteller approve` | Tests: every field above printed for each card; *yes* merges the printed commit; anything else, failing checks, or a commit added after printing leave it open; none open says so. Run from the main checkout with its `.env`: exit 0, the cards printed |
| 4 | The evening publishes, every day | Tests against a scratch repository: a draft 3 hours old merged; one 2 hours old left; one with another account's commit left. Tests: a Saturday's and a Sunday's guesses in no evening's try and in neither of step 55's counts; a Friday's still counted |
| 5 | The units | Draft and remind timers daily at 14:00 and 16:00 New York, the evening daily; installed and reloaded; each notification seen on the screen when its timer ran the unit, the times written in Results |
| 6 | Results here | The expected outcome marked right or wrong, day by day |

## How you know it is right

- **A merge the owner did not get time for would show in a test:** the 2-hour draft is left open.
- **A notification sent only from a shell would show at step 5:** it must come from the timer's
  run, whose environment differs.
- **The proposal moved to 14:00 must not change what it proposes:** step 2 compares it with the
  one made before this step on the same files.
- **Nothing graded changes:** the evening's `score` output on a weekday equals the one made before
  this step for the same calls.

## What this step does not do

It does not change which guesses are shown (step 61), move the jobs off the laptop (step 21), or
keep the crypto weekend closes (step 59).

## Technical details

- **Code:** `__main__.py` (`draft`, `approve`, the proposal taken out of `stated_forecasts`, the
  weekend rows in `guess_record`, `excess_record` and `counted_guesses`); `config.py` (unknown
  keys ignored); `scripts/release-day.sh` (`draft`, `remind`, the evening's merge);
  `scripts/systemd/` (two units and timers, the evening timer daily); the notification sent with
  `notify-send`, the unit given the desktop session's message bus address
  (`DBUS_SESSION_BUS_ADDRESS`), which a timer's run lacks.
- **Docs:** this spec; amendments in [front staging](front-staging.md),
  [evening score](evening-score.md), [step 50](guess-ledger.md) and
  [step 55](guesses-vs-base-rate.md); the glossary; status; the changelog; roadmap row 58.

## Results

*2026-11-29.* The units were installed on 2026-11-25 at 10:29 New York (the unit files' time,
`stat ~/.config/systemd/user/fortuneteller-draft.timer`), before that day's 14:00 draft. The
rule's two days are therefore Wednesday 2026-11-25 and Saturday 2026-11-28. Times are New York's:
a pull request's from `gh pr view N --json createdAt,mergedAt`, a unit's run from
`systemctl --user show -p ExecMainStartTimestamp,ExecMainExitTimestamp fortuneteller-UNIT.service`
(which keeps only the last run), and *graded* from `gh pr view N --json files`, `data/score.txt`
among the evening's files.

**In plain words:** on both days the guesses were written soon after 14:00. On the Wednesday the
proposal was opened on time and merged within the hour, but that evening's run was held up by
another open pull request, so the page did not show it until the next evening. On the Saturday
no proposal was opened, because it matched the page already shown. The evening still ran: it
graded nothing and wrote the pages, merged at 18:38. Neither day tested the 16:00 reminder or
the evening's own merge, so those two are still unproven.

| | Wed 11-25 | Sat 11-28 |
| --- | --- | --- |
| Guesses' pull request merged | 14:16 (#470) | 14:13 (#495) |
| Front pull request opened | 14:16 (#471) | none: the proposal was the page |
| Front pull request merged | 15:11, on the owner's account | |
| Open at 16:00 | no | none to be open |
| Evening's page merged | none: held | 18:38 (#497) |
| Rows graded | none | none, as expected |

**Wednesday 2026-11-25:**
- *A front pull request between 14:00 and 14:30:* **right**, 14:16.
- *A notification with it:* **not confirmed.** `popup` in `scripts/release-day.sh` ignores
  `notify-send`'s exit and leaves no record; step 5's *seen on the screen* is the owner's to say.
- *A second notification at 16:00 only if still open:* **not exercised**, merged at 15:11.
- *Merged at 18:00 as it stood, or earlier by `approve`:* **right, the earlier way.** It was merged
  on the owner's account; which of `approve` or a merge by hand is not recorded.
- *The page showing it by 18:30:* **wrong.** The page is written by the evening, and that evening
  was held before its load, score and page by an open triggers' pull request (#457), fixed by
  #474. The page kept 2026-11-24's cards until the next evening.
- *The score graded as before:* **wrong**, held as above; no row graded.

**Saturday 2026-11-28:**
- *A front pull request between 14:00 and 14:30, with a notification:* **wrong as written.** None
  opened, because the proposal kept every card (#481, amended above). The guesses' pull request
  merged at 14:13.
- *The 16:00 notification only if still open:* **not exercised.** None was open; the remind unit
  ran from 16:00:02 to 16:00:04 and exited 0.
- *The 18:00 merge, or `approve`:* **not exercised**, nothing to merge.
- *The page showing it by 18:30:* **wrong, by 8 minutes.** The page already showed the proposal,
  but the evening's pages merged at 18:38 (`scoreboard-2026-11-28`, #497). The run went from
  18:00:02 to 18:38:33.
- *No row graded and the pages written:* **right.** `data/score.txt` is not among #497's files.

**Recorded, outside the rule's days:**
- *Thursday 11-26:* the guesses' pull request opened at 14:31 (#477, `gh pr view 477`), 31
  minutes after the timer's 14:00. The front pull request opened at 14:41 (#478) and was merged
  at 15:31. The evening's page merged at 18:39, graded (#480).
- *Friday 11-27:* the guesses at 14:14 (#486); no front pull request, the proposal was the page.
  The evening's page merged at 18:34, graded (#488).
- On all three evenings that ran, the page merged after 18:30: 18:34 to 18:39.
- *Nothing graded changes* was not compared against a run made before this step.

**The last two, closed 2026-12-16:**
- *The notifications:* **seen.** The owner's word, 2026-12-16: they work.
- *The evening's merge of a proposal left open:* **right.** Nine front pull requests from
  2026-12-02 to 2026-12-15 merged between 18:01 and 18:59 New York (#542, #556, #574, #585, #596,
  #624, #645, #684, #700; `gh pr list --state merged --json headRefName,createdAt,mergedAt`). The
  evening's output, kept since 2026-12-13, names the last two: `front: front-2026-12-14 published`
  and `front: front-2026-12-15 published`.

The step is done. One part of its expected outcome stays wrong: the page shows a proposal after
18:30, not by it.
