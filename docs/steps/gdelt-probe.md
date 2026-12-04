# GDELT: are measured events found on their day?

> Step 79 of the [Roadmap](../roadmap.md). The owner's choice of 2026-12-03, after the second
> price sources and DBnomics
> ([why](../decisions.md#2026-12-04-second-price-sources-before-dbnomics-and-gdelt-by-the-owner)).
> Terms are in the [Glossary](../glossary.md): *GDELT*, *trigger*, *OPEC+*, *news spike*.

## The goal

**In plain words:** a *trigger* is filed by hand today, after the owner reads the news. GDELT
counts, day by day, how many of the world's news articles match a search. If the count jumps on
the day OPEC+ decides how much oil to pump, or the day a US president signs a tariff, GDELT
could tell us an event of that kind happened, without anyone filing it. This step finds out, by
a rule written first, whether it does: does the jump land on the right day, and how often does
it jump on a day with no event? It builds nothing.

At the end: for each of the two kinds, a verdict, *found* or *not found*, and its two counts
(events found of all, spikes right of all). A *found* kind is named in the roadmap as one that
step 20 (news into triggers), parked until after the 2027-01-31 gate, could read from GDELT
when it resumes.

## The way to reach it

- **The events are already measured, picked by others:** OPEC+'s announcements from
  [step 24](opec.md) (`data/seed/opec.csv`, Känzig's list), 52 from 2017-01-01 to 2025-12-01;
  the tariff proclamations from [step 10](tariffs.md) (`data/seed/tariffs.csv`, the signing
  days the US government's official journal, the Federal Register, gives), 73 days from
  2018-01-23 to 2026-10-23 (28 of them in 2025, 14 in 2026). GDELT's article search starts
  in 2017, so earlier events are left out.
- **GDELT's article search** (`api.gdeltproject.org/api/v2/doc/doc`, free, no key, one request
  per 5 seconds) answers `mode=timelinevolraw` with each day's count of matching English
  articles (`value`) and of all English articles GDELT saw that day (`norm`; GDELT monitors a
  large share of the world's online news, not all of it). One request covers the whole span.
  Tried once while orienting on 2026-12-04, before this rule was written, for 2017-01-01 to
  2025-12-31 only: the search `OPEC sourcelang:english` returned 3,266 days, the whole span. Its
  counts were not read against any event. Whether the series reaches 2026-11-30 is checked in
  step 1: the last day is printed.
- **Two searches, fixed here:** `OPEC sourcelang:english` for OPEC+, and
  `(tariff OR tariffs) sourcelang:english` for tariffs. Neither is tuned after measuring; a
  better search is a later step's, by a dated amendment.
- **A day's share** is `value / norm`, so a day when GDELT saw fewer articles overall does not
  look quiet.

## The rule, fixed before anything is measured

Written 2026-12-04, before any day's count was set beside an event.

- **A news spike** is a day whose share is at least **twice the median share of the 28
  calendar days before it**, the shares as they are (earlier spike days included). A day missing
  from GDELT's reply is left out of the median; a median over fewer than 21 days, or a median of
  0, makes no spike. Days in a row that are spikes are one spike, dated by its first day. The
  first 28 days of the series (2017-01-01 to 01-28) only start the count; no event falls in
  them.
- **An event is found** when a spike starts on its day or the day after (GDELT dates by UTC; an
  OPEC+ decision late in Vienna, or a proclamation signed in the evening in Washington, is
  written up the next UTC day).
- **A spike is right** when an event of its kind falls on its day or the day before.
- **A kind is *found*** when both hold: at least **70%** of its events are found, and at least
  **50%** of its spikes are right. The first says GDELT sees the events; the second that a spike
  means one. Otherwise *not found*, naming which bar failed.
- **A broken search is not a verdict.** If a search matches on fewer than 90% of the days, or
  its median day has fewer than 20 matching articles, the kind is *not measured*, not *not
  found*, and Results says so.
- **Expected outcome:**
  - *OPEC+: not found,* on the spikes' bar: 55% to 85% of decisions found, under 40% of spikes
    right, since OPEC's name also spikes on price crashes (March and April 2020), on meetings that
    decide nothing, and on news before a meeting.
  - *Tariffs: not found* on both bars: under 40% of signing days found, a signing being often
    announced days before; under 25% of spikes right, since tariff news, a guess not measured,
    follows speeches and posts more than signings.
  - No count of spikes is guessed.

## What this step does not do

- No code, no trigger, no change to the store or the page. A *found* kind is built from in a
  later step, the owner's choice.
- No other kind, search or source, and no event list of GDELT's own (its coded event files were
  found unable to name a speaker in [the president's posts](presidential-posts.md)).

## The steps

| # | Step | Done when |
| --- | --- | --- |
| 1 | The probe | The script, the two replies and its full output in the evidence: each event with its day and whether found; each spike with its day, its share against the median, and whether right; each kind's two counts and verdict in Results, against the expected outcome. |
| 2 | The hand check | For each kind, the found event whose spike has the highest share against its median, and the not-right spike with the highest such ratio (if a kind has none, said so): GDELT's article list for that UTC day (`mode=artlist&sort=hybridrel`, 250 at most), its first ten titles in the evidence, and in Results how many of the ten name the event's subject (OPEC+ and output for OPEC; a tariff on the proclamation's product or country for a signing), and for a not-right spike what most of the ten are about. Ten of ten not about the subject marks that spike as one the search mistook. |
| 3 | The date check | Five found events of each kind, the first five by date: their gap (0 or 1 day) and the share on the day before, the day and the day after, printed. Each event's day is the list's date, read as UTC with no shift. If a found event's spike is a day before its date in more than a quarter of these, the alignment is wrong and step 1 is rerun before any verdict. |

## Results

Step 1, run 2026-12-04 ([evidence](gdelt-probe-step1.txt): the script, its full output, the two
timelines and the four article lists). Every number below is printed by `python -I probe.py
<seed-dir> <raw-dir>` (the script is in the evidence): the `reply:`, `spikes:`, `spikes per
year:` and `count:` lines, and each event's and spike's own line; the rest by `python -I
extra.py`, named where used. The rule was revised at the spec's review, in its pull request
(#566), merged before the probe ran.

| Kind | Events found (bar 70%) | Spikes right (bar 50%) | Expected | Verdict |
| --- | --- | --- | --- | --- |
| OPEC+ | 22 of 52 (42%) | 22 of 261 (8%) | 55% to 85%; under 40% | **Not found**, on both bars; events under the expected range |
| Tariffs | 14 of 73 (19%) | 14 of 116 (12%) | under 40%; under 25% | **Not found**, on both bars, as expected |

- **The searches are measured, not broken.** Both replies cover 2017-01-01 to 2026-11-30, 3,573
  of 3,621 days (48 days missing in both, `extra.py`); OPEC matched on 98.2% of days, a median of 124
  articles a day; tariffs on 98.6%, a median of 600.
- **OPEC+.** OPEC's name spikes 16 to 31 times a year, about twice a month. 32 of the 261
  spikes come after 2025-12-02, past the last decision on the list, and cannot be right; up to
  that day, 22 of 229 are (10%, `extra.py`), still under the bar. No decision of 2017 to 2020 is found (0 of 11), 22 of 41 from 2021
  (`extra.py`'s found by year).
- **Tariffs.** 116 spikes, 7 to 19 a year; of the 14 signings found, 10 spike the day after,
  4 on the day (`extra.py`); of OPEC+'s 22, 20 on the day, 2 the day after. In 2025, 28 signing days, 4 found.
- **The date check (step 3).** The first five found events of each kind, with their shares the
  day before, on the day and after, are in the evidence. *Reading the rule, 2026-12-04:* as
  worded the check cannot fail, since a found event's spike is on its day or the next by
  definition. What does test the alignment, outside the rule: over all events, a spike starts
  the day before 9 of 52 OPEC+ decisions and 5 of 73 signings (`extra.py`), under a quarter.
  Nothing suggests the dates are shifted.

**In plain words:** GDELT does not tell us that an OPEC+ decision or a tariff signing happened.
OPEC is in the news so often that its count jumps about twice a month, and only one jump in ten
falls on a decision; fewer than half the decisions make a jump on their day or the next. Only
one tariff signing in five makes a jump, mostly the day after, and nearly nine jumps in ten fall
on no signing; the one such day read was about sanctions on Russia. Neither kind can be read
from GDELT's counts this way.

Step 2, the hand check: GDELT's article lists, ten first titles each, in the evidence
(section 3); the counts of titles below are by hand from them, the ratios from `probe.py`'s
spike lines.

| Kind | Day | Why picked | Titles naming the subject |
| --- | --- | --- | --- |
| OPEC+ | 2023-06-04 | found decision, highest ratio (7.8×) | 9 of 10: OPEC+'s cuts to 2024 and Saudi Arabia's extra million barrels a day; the tenth on Saudi Arabia and Russia. GDELT refused it for its rate limit several times before answering |
| OPEC+ | 2026-04-28 | not-right spike, highest ratio (18.5×); after the list's last decision, so not right by construction | 10 of 10 name OPEC, so not one the search mistook: real news, the UAE leaving OPEC, but no decision on output |
| Tariffs | 2018-01-23 | found signing, highest ratio (7.7×) | 10 of 10: tariffs on washing machines and solar panels, the day's proclamations |
| Tariffs | 2022-03-11 | not-right spike, highest ratio (7.0×) | 0 of 10 about a tariff signing; 8 on the US and its allies revoking Russia's trade status, 2 off the subject |

**Outside the rule** (`python -I extra.py`, in the evidence; it changes no verdict): 47 of 52
OPEC+ decisions have a spike within three days either side, where 42% of all days do; for
tariffs, 27 of 73 (37%) against 20%. OPEC's news does gather around its decisions, but not on
the day. A wider window or a narrower search would be a later step's, with its own rule,
if the owner wants one.

## How you know it is right

- **By hand:** step 2's four days, read in GDELT's own article lists, and step 3's ten
  events' three days each.
- **The detector would show:** each kind's count of spikes, the days per year that are spikes,
  and the median share are printed; a detector that marks nearly every day, or none, shows there.
- **A day off by one would show:** the found events' gap (0 or 1 day) is printed for each; if
  nearly all are 1, the counts say so, and the window is as the rule set it, not widened.
- **A search that is too wide would show:** the spikes that are not right, with step 2's titles
  saying what they were about.
- **A broken search would show:** the days matched and the median count, against the rule's
  floor; then the kind is *not measured*, so a broken search cannot pass as the expected *not
  found*.

## Technical details

- **Calls:** `GET /api/v2/doc/doc?query=<search>&mode=timelinevolraw&format=json&startdatetime=20170101000000&enddatetime=20261130235959`,
  one for each search, 5 seconds apart, and `mode=artlist&maxrecords=250` with the day's start
  and end for step 2. The replies are saved with the evidence.
- **Evidence:** `docs/steps/gdelt-probe-step1.txt`.
