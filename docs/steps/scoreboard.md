# The scoreboard

> Step 5 of the [Roadmap](../roadmap.md#next-steps-in-order), chosen 2026-10-23 with the
> [plan update](../legend.md#the-target) that made the project an entertainment tool with a
> realistic approach. Terms are in the [Glossary](../glossary.md).

## The goal

**In plain words:** anyone with the link sees what the fortune teller has said and how it fared.

Everything measured so far reaches one person, through a popup on one laptop. At the end: a page
with every live call and its grade, every link's walk-forward record, every event's verdicts for
every market, and how many *moves* chance alone would give at these counts, rewritten by the
evening job. The first thing delivered beyond this laptop.

## The rule, fixed before anything is shown

- **The same numbers.** The page shows what the commands print, from the same functions: each
  verdict with its ratio and p, each record as counts, each band. A number the commands do not
  print does not exist on the page, with one exception below. The bars stay where they are.
- **The chance count.** Beside each grid: the cells tested, and how many would pass by chance at
  the bar (cells × 0.01 for p < 0.01). A fixed statement about the grid, never a correction of a
  verdict.
- **A call** shows its direction, its record as counts, its band and its grade (right, wrong,
  missed, silent); never a probability ([rung 6's gate](rung-6-delivery.md#the-rule-fixed-before-anything-is-delivered)).
- **Static.** One JSON file written by `fortuneteller scoreboard` and one HTML page that renders it
  in the browser: no server, no build, no framework, no state. Served by GitHub Pages from `docs/`
  on `main`, so the roadmap's script → web-service trigger stays unfired.
- **Written by the evening job**, after `score`, in the same pull request and only when `score` has
  something to commit: the page changes on the days the calls do. Measured 2026-10-23 on one flow:
  `raw-move` 18 s, `surprise` 44 s, `predict` 17 s; about ten minutes for every flow (*amended
  2026-10-23:* the whole command took 193 s for eight events, the ordinary days being counted once
  per flow rather than once per command).
- **A page a stranger reads** (*added 2026-11-21*, [step 44](readers.md)): the page opens on
  what it is and on `holds`, the answers that hold; markets are named by `market_names` outside
  *the workings*, a closed part holding the replay and statistics grids; `earnings_ahead` lists the
  Dow's reports of the next seven weekdays, each kind's line from *Ask*'s day cell. *Amends the
  writing rule above:* on a weekday with nothing to score, the evening job still writes the page
  and, if it differs, opens and merges `scoreboard-DAY` once its checks pass. *Amended the same
  day ([step 45](sp500-on-the-page.md)):* `earnings_ahead` is the S&P 500 earnings group's three
  lines and its members' reports by day; the S&P 500's three groups come frozen from
  `data/seed/ask_sp500.json`, each with its `measured` day.
- **The week ahead** (*added 2026-11-04*, [step 15](week-ahead.md)): `ahead` lists each release
  `live` calls in the next seven days, its consensus, thresholds and each link's rule and record;
  `null` when the calendar cannot be read. The page shows it first. *Added 2026-11-04*
  ([step 16](watch-ahead.md)): `watch` lists the scheduled events `live` does not call in the same
  week, each with its day, New York time, flow, calendar title and whether the flow is lesser;
  `null` on its own when a calendar cannot be read. The page shows each with its raw-move record.
- **Our numbers only.** The JSON holds verdicts, records and the calls already committed in
  `data/calls.csv`; no price or release series, the repository being public. *Amended 2026-11-03*
  ([beat the fortune teller](beat-the-fortune-teller.md)): the players' guesses are shown too, and
  they are their players' numbers.

## The steps

| # | Step | Done when |
| --- | --- | --- |
| 1 | ~~`fortuneteller scoreboard` writes `docs/scoreboard/data.json` (each flow's raw-move and surprise verdicts for every market, each link's walk-forward record, the live calls with their grades, the chance counts, the data's last day); `docs/scoreboard/index.html` renders it; `docs/.nojekyll`~~ **done** 2026-10-23: on a copy of the real store, eight events (ISM not loaded yet) and six call rows in 193 s; the page checked in a browser, every grid and call shown; the first page committed from that run | On a test database the JSON's verdicts and records equal the lines `raw-move`, `surprise` and `predict` print; the page opened from a file shows every grid and call; a call row shows direction, counts, band and grade, and no `%` (*amended 2026-10-23:* no probability; a price market's band keeps its percent unit, as the popup prints it) |
| 2 | ~~The evening job runs it after `score`, in the score pull request~~ **built** 2026-10-26: `scripts/release-day.sh` runs `scoreboard` when `score`'s file differs and commits both; the tail run by hand in a scratch clone; GitHub Pages enabled on `main`, `/docs` (a repository setting, by hand: enabled 2026-10-27; the page answers at <https://diykorey.github.io/fortuneteller/scoreboard/>, and `docs/index.html` sends the bare address there) | The published page shows the latest score pull request's numbers; the [Legend](../legend.md)'s *Release* entry rewritten |
| 3 | ~~Results: the first release day on the page, the jobs report of 2026-11-06~~ **done** 2026-12-20, [below](#results) | Its call rows equal `data/calls.csv` and `score`'s grades |

*Amended 2026-12-20, before step 3 was read:* the jobs report of 2026-11-06 logged no call rows
(the laptop's lid was closed over the release), so its page has nothing to compare. Step 3's
check is made instead on the page that day's score pull request wrote, 2026-11-09, which holds
every row logged until then, and on the last page written before the reading, 2026-12-19. The
check itself is unchanged.

*Amended 2026-11-22, by the owner:* the page takes the bright cards' design of
[Fortuneteller predicts](predicts.md): its colours, 17px text, tables in rounded frames that
scroll sideways on a phone, the answers that hold as cards, dark mode kept, and a link back to the
predictions page, which the site's bare address now opens. Only the styles changed; the numbers,
the sections and the script are as they were.

## Technical details

`scoreboard` in `__main__.py` calls what the reports call (`study.measure_raw_moves`, the surprise
verdicts, the walk-forward replay, `study.read_calls` and `study.score_calls`) and writes plain
dicts with `json.dumps`. The page is one file, plain JavaScript, that builds the tables from the
data: the calls, newest day first, with the missed releases among them; then the walk-forward,
surprise and raw-move grids, one row per event and one column per market, the chance count and
the rule under each. *Amended 2026-10-23:* a browser will not fetch a file beside a page opened
from disk, so the command writes the page too, from the template `scoreboard.html` in the package
with the JSON embedded; `data.json` beside it is the same data for anyone else. Since step 22 it
also holds *ask* and *ask_left_out*, the page's "Ask the fortune teller"
([its spec](ask-the-fortune-teller.md)). A call's record is
the replay's calls before its day, which is what the popup counted. `FT_SCOREBOARD_DIR` moves the
output, for tests. `scripts/release-day.sh` gets one line after `score`. No new unit, no
daemon-reload. *Amended 2026-11-03 ([Beat the fortune teller](beat-the-fortune-teller.md)):* the
data also holds `guesses` (each guess's day, handle, event, market, direction, state, reason and the
machine's grade beside it), `bad_guesses` (one note per unreadable file) and `handles` (right out of
graded per handle); the page shows them after the calls.

## What this does not do

No history of earlier pages, no charts, no text that explains a number, no preview of a scheduled
statement (step 8), no per-visitor state, no probability. *Amended 2026-11-15:* the page keeps no per-visitor state itself;
from [step 23](be-seen.md), Umami's cookie-free counter counts its visits.

## Results

### Step 3: the first release day on the page, read 2026-12-20

**In plain words:** the jobs report of 2026-11-06 was never called, and the page said so. On the
page written after it, and on the last page before this reading, every call row is the logged
row, and every count of graded and right calls is what `score` counted.

Written six weeks late. Every number below is printed by `uv run python
scripts/scoreboard_check.py REV`, which reads `docs/scoreboard/data.json` (written by
`fortuneteller scoreboard`), `data/calls.csv` (by `fortuneteller live`) and `data/score.txt` (by
`fortuneteller score`) as committed at REV; its output is in
[scoreboard-step3.txt](scoreboard-step3.txt). `score.txt`'s *walk-forward (live)* columns
*predicted* and *right* are, for each event and market, the calls graded and the calls right.

- **The jobs report of 2026-11-06: not as expected.** The laptop's lid was closed over the release
  ([loop-nets](loop-nets.md#the-goal)), so `live` logged no row. Its score pull request,
  [#273](https://github.com/diykorey/fortuneteller-old/pull/273), was graded on Monday 2026-11-09 at
  07:17 UTC. The page it wrote (`f5a3e40`) lists `nfp 2026-11-06` under `missed`, as `score.txt`
  does. The expected outcome, that day's calls on the page, did not happen: there were none.
- **The page of 2026-11-09 (`f5a3e40`): passes.** Its 29 call rows equal `data/calls.csv`'s 29 on
  day, event, market, outcome, direction and actual, none on one side only. 26 are *silent* (no
  call, no grade); 3 are graded: CPI of 2026-10-14, the 10-year *wrong* and the dollar *right*,
  and retail sales of 2026-10-15, the 10-year *wrong*. In all 34 event and market rows of
  `score.txt`'s live columns, the graded and right counts equal the page's.
- **The page of 2026-12-19 (`ce36177`, written by the evening job, which runs every day since
  [step 58](publishing-schedule.md)): passes.** Its 121 call rows equal `data/calls.csv`'s 121.
  69 are *silent* and 40 *small* (the surprise under the link's threshold): no call, no grade. Of
  the 12 calls and *too few* rows, 7 are right, 3 wrong and 2 *void*, the two `score.txt` names as
  logged outside their span (CPI 2026-11-10 and the jobs report 2026-12-04, both EURUSD). In all
  54 live rows of `score.txt`, the graded and right counts equal the page's. The published
  `data.json`, read the same day, holds the same 121 rows.

The outcomes are [rung 4's](rung-4-keep-score.md). Step 3 is done as amended above.
