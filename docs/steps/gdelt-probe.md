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

At the end: for each of the two kinds, a verdict, *found* or *not found*, and its two counts; a
*found* kind is named in the roadmap as one step 20 (news into triggers) could read from GDELT.

## The way to reach it

- **The events are already measured, picked by others:** OPEC+'s announcements from
  [step 24](opec.md) (`data/seed/opec.csv`, Känzig's list), 52 from 2017-01-01 to 2025-12-01;
  the tariff proclamations from [step 10](tariffs.md) (`data/seed/tariffs.csv`, the Federal
  Register's signing days), 73 days from 2018-01-23 to 2026-11-30. GDELT's article search starts
  in 2017, so earlier events are left out.
- **GDELT's article search** (`api.gdeltproject.org/api/v2/doc/doc`, free, no key, one request
  per 5 seconds) answers `mode=timelinevolraw` with each day's count of matching English
  articles (`value`) and of all English articles it saw (`norm`). One request covers 2017-01-01
  to 2026-11-30. Tried once while orienting on 2026-12-04, before this rule was written: the
  search `OPEC sourcelang:english` returned 3,266 days, 2017-01-01 to 2025-12-31. Its counts
  were not read against any event.
- **Two searches, fixed here:** `OPEC sourcelang:english` for OPEC+, and
  `(tariff OR tariffs) sourcelang:english` for tariffs. Neither is tuned after measuring; a
  better search is a later step's, by a dated amendment.
- **A day's share** is `value / norm`, so a day when GDELT saw fewer articles overall does not
  look quiet.

## The rule, fixed before anything is measured

Written 2026-12-04, before any day's count was set beside an event.

- **A news spike** is a day whose share is at least **twice the median share of the 28 days
  before it**. Days in a row that are spikes are one spike, dated by its first day. The first 28
  days of the series start the count and are never spikes.
- **An event is found** when a spike starts on its day or the day after (GDELT dates by UTC; an
  OPEC+ decision late in Vienna, or a proclamation signed in the evening in Washington, is
  written up the next UTC day).
- **A spike is right** when an event of its kind falls on its day or the day before.
- **A kind is *found*** when both hold: at least **70%** of its events are found, and at least
  **50%** of its spikes are right. The first says GDELT sees the events; the second that a spike
  means one. Otherwise *not found*, naming which bar failed.
- **Expected outcome:**
  - *OPEC+: not found.* Most decisions are found (about 70%, near the bar), but fewer than half
    the spikes are right: OPEC's name also spikes on price crashes (March and April 2020), on
    meetings that decide nothing, and on news before a meeting.
  - *Tariffs: not found* on both bars. A signing is often announced days before it is signed,
    so the spike comes early (fewer than half found), and tariff news is steady in 2018–2019 and
    2025–2026, so its spikes follow speeches and posts, not signings (well under half right).

## What this step does not do

- No code, no trigger, no change to the store or the page. A *found* kind is built from in a
  later step, the owner's choice.
- No other kind, search or source, and no event list of GDELT's own (its coded event files were
  found unable to name a speaker in [the president's posts](presidential-posts.md)).

## The steps

| # | Step | Done when |
| --- | --- | --- |
| 1 | The probe | The script, the two replies and its full output in the evidence: each event with its day and whether found; each spike with its day, its share against the median, and whether right; each kind's two counts and verdict in Results, against the expected outcome. |
| 2 | The hand check | For each kind, the found event with the largest spike, and the largest spike that is not right: GDELT's article list for that day (`mode=artlist`, the day's 250 first), its first ten titles in the evidence, and in Results one line each on whether the titles are about that event, or what they are about. |

## Results

None yet.

## How you know it is right

- **By hand:** step 2's four days, read in GDELT's own article lists.
- **A day off by one would show:** the found events' gap (0 or 1 day) is printed for each; if
  nearly all are 1, the counts say so, and the window is as the rule set it, not widened.
- **A search that is too wide would show:** the spikes that are not right, with step 2's titles
  saying what they were about.

## Technical details

- **Calls:** `GET /api/v2/doc/doc?query=<search>&mode=timelinevolraw&format=json&startdatetime=20170101000000&enddatetime=20261130235959`,
  one for each search, 5 seconds apart, and `mode=artlist&maxrecords=250` with the day's start
  and end for step 2. The replies are saved with the evidence.
- **Evidence:** `docs/steps/gdelt-probe-step1.txt`.
