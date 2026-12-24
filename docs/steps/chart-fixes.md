# The Stats tab's charts, fixed

> Step 102 of the [Roadmap](../roadmap.md). The owner's choice of 2026-12-13
> ([why](../decisions.md#2026-12-13-the-stats-charts-fixed-by-the-owner)).
> Terms are in the [Glossary](../glossary.md): *predictions page*, *contrast ratio*, *CVD*.

## The goal

**In plain words:** the *Day by day* charts on the Stats tab can be read on a phone, in light and
dark, by a reader who sees colour poorly, and they show results rather than a pile of grey.

At the end, the charts that `day_charts` draws meet the checks of a data-visualisation audit
(below) that today's fail. Every word stays a catalog key in nine languages.

## The way to reach it

- **Why.** The owner asked for better charts on 2026-12-13. An audit of the 2026-12-12 page
  (Stats tab, light and dark, 390 and 1280 px wide) against a published chart method found
  these, each with its number:
  1. **Axis text** is 14 px in the page's stylesheet (step 97 recorded 13), in a drawing 480
     units wide. On a 390 px phone the drawing is about 358 px wide, so the text shows at about
     10 px. Step 97 exempted these labels from its 15 px floor ([page restyle](page-restyle.md));
     they are still hard to read.
  2. **The grey "still waiting" bars** stand at 1.47:1 against the white page, and at 2.21:1
     against the dark one. A chart mark needs 3:1 to be seen.
  3. **The orange "did not"** is 2.88:1 against white, under 3:1.
  4. **One meaning, two colours.** The count tiles above show *came true* and *did not* in green
     and red; the charts show them in blue and orange.
  5. **The first chart is mostly grey.** 213 of the 218 news guesses are still open, so the
     bars show how many were made each day, and the results are slivers at the bottom.
  6. **The second chart** draws a line through two points, with the first point undated. (Its
     dot for each day and its running line are different shares by design,
     [step 66's day by day](day-by-day.md); that is not a fault.)
- **Words used here.** A *kind* is a kind of prediction, one of the five the Stats tab's
  switch shows (quick guesses from the news, guesses checked against the past, long-run
  forecasts, food prices, report-day calls), not a kind of event. An *outcome known* is a
  prediction of that kind graded *came true* or *did not*; void ones are not counted. The
  *ground* is the page's background colour (`--bg`: #ffffff in light, #191919 in dark), and the
  *ink* its text colour (`--ink`). The *count tiles* are the four numbers above each kind's
  charts (in all, still open, came true, did not).
- **Where the charts come from.** `day_section` and `day_charts` in `__main__.py` draw them as
  SVG; `fortuneteller scoreboard` writes them into the predictions page (since 2026-12-13,
  [#672](https://github.com/diykorey/fortuneteller-old/pull/672)).
- **What makes it hard.** SVG text scales with the drawing, so a size that reads on a phone is
  too big on a desktop. The plan: a drawing 360 units wide, its text 16 units, shown at most
  480 px wide. That gives about 15.9 px on a 390 px phone and about 21 px on a desktop.
  Waiting predictions are a neutral fact, not a third result. Making their grey strong enough to
  see would make the volume louder still. So they become an outline, which shows the count
  without filling the chart, its line 1.5 units wide.
  Red and green are the pair a colour-blind reader confuses most, so the tiles take the charts'
  blue and orange as a small key beside each label, and their digits stay in the page's ink.
- **The method.** The colour checks are computed, not judged. The colour checker
  (`validate_palette.js`, from the data-visualisation method used for the audit; run as
  `node validate_palette.js "<came true>,<did not>" --mode light --surface "#ffffff"`, and with
  `--mode dark --surface "#191919"`) prints PASS, WARN or FAIL for each of five checks:
  - lightness, OKLCH L within 0.43 to 0.78 in light and 0.48 to 0.70 in dark;
  - colour strength, OKLCH C of 0.10 or more, below which a colour reads as grey;
  - separation under simulated red-green colour blindness, OKLab ΔE ×100 of 8 or more;
  - separation in normal vision, 15 or more;
  - contrast against the ground, 3:1 or more (a WARN below).

  Its output is printed in full in the evidence. Today's values: light #257de0 and #f47230;
  dark #338ced and #e76624. The audit's run gave a contrast WARN for the light orange (2.88:1)
  and PASS on everything else for these two.

## The rule, fixed before anything is built

Written 2026-12-13. The page measured is the one `fortuneteller scoreboard` writes, with the
ledger as of the build. *Amended 2026-12-14:* `fortuneteller scoreboard` fetches food prices from
outside sources and did not finish in 15 minutes, so the page measured is the published 2026-12-12
page with its charts drawn again by the code under test from the committed ledgers (`cf-build.py`
in the evidence). The charts are the same either way; only the fetch is skipped. It is checked in light and dark, at 390 and 1280 px, in all nine
languages.

- **Bar 1, text:** every text in the *Day by day* charts shows at 15 px or more, measured in
  Chrome as the font size times the drawing's scale.
- **Bar 2, the result colours:** the checker prints PASS on every check, with no WARN, for
  *came true* and *did not*: in light against the page's light ground, and in dark against its
  dark ground.
- **Bar 3, waiting:** waiting predictions are drawn as an outline, its line at 3:1 or more
  against the ground in both themes, and the legend's key is drawn the same way.
- **Bar 3b, results seen:** in the first chart, every day's *came true* and *did not* parts are
  filled from the baseline, under the waiting outline. Each part that is not zero is drawn at
  least 3 px tall at 390 px, measured in Chrome. A day with 1 result among 30 waiting still shows
  it.
- **Bar 4, one pair:** the count tiles' *came true* and *did not* carry a key in the charts'
  two colours, which Bar 2 holds at 3:1 or more. Their digits are in the page's ink, at 7:1 or
  more, step 97's text bar.
- **Bar 5, the second chart:** with fewer than 30 outcomes known for a kind, the chart is not
  drawn. In its place one sentence says so and points to the table. From 30, the chart is drawn
  with its first and last dates labelled. 30 is the page's own floor: each kind's tiles already
  say "Too early to tell: N checked, 30 needed". On 2026-12-13 every kind is under 30 (the news
  guesses have 5), so every kind shows the sentence until it has 30.
  *Amended 2026-12-14, by the owner:* a kind with no outcome known keeps step 66's line, "none known
  yet"; the sentence is for 1 to 29. "Only 0 of these predictions" told the reader nothing the line
  did not.
- **Bar 6, nothing lost:** for the same ledger, a script reads every table row under the charts
  before and after the change, and the two lists are equal. The page's existing tests pass, and
  any test that named the old green and red is changed and listed in the evidence.
- **Bar 7, the owner:** the four screenshots (light and dark, 390 and 1280 px) are approved by
  the owner, who either approves or names what to change. A change goes back to step 1.
- **Expected outcome:** all met. Bar 2 may take one change of the orange in light, to a darker
  step of the same hue; dark is expected to pass as it stands.
- **Public words:** the one new sentence (Bar 5) goes to a reader with no finance background,
  its English is printed in full for the owner's approval, and it is then written natively in
  the eight other languages, as every page string is.

## The steps

| # | Step | Done when |
| --- | --- | --- |
| 1 | The fixes built | Bars 1 to 6, each printed as met or missed by the scripts in `chart-fixes-step1.txt`: the checker's output for Bar 2; the contrast numbers for Bars 3 and 4; Chrome's measured smallest chart text (SVG text only; the legend is HTML at the page's 15 px) for Bar 1, for each width, theme and language; the smallest result part for Bar 3b; the before-and-after table rows and the test run for Bars 5 and 6. |
| 2 | The owner's look | The four screenshots shown, and the owner's answer recorded for Bar 7. |

## How you know it is right

- **The checker, not the eye:** Bar 2 is the checker's printout. A palette that merely looks
  different does not pass.
- **Measured text, not the stylesheet's number:** Bar 1 reads each text's size as Chrome draws
  it at the width, so a change in the drawing's width that shrinks the text fails.
- **The few case and the many case:** the tests draw a kind with 5 outcomes known (no second
  chart, the sentence) and one with 30 (the chart, both end dates labelled).

## What this step does not do

- It does not add charts to the *Every number* sub-page, or change what the charts count.
- It does not add a keyboard-focusable tooltip. The audit found the tables under every chart
  already give each number, which the method accepts.
- It does not change the colours of *up* and *down* on the guess cards, which mean a market's
  direction, not a result.

## Technical details

- **Code:** `src/fortuneteller/__main__.py`, `day_charts`: a narrower drawing, the waiting
  segment as an outline, the second chart only from 30 known, both end dates labelled.
  `src/fortuneteller/predicts.html`: the colour tokens `--true`, `--false` and `--wait` in both
  themes, the chart text size, the tiles' keys.
- **Words:** one new catalog key, `chart.few_table`, in `src/fortuneteller/catalog/<lang>.json`
  for the nine languages.
- **Tests:** in `tests/test_predicts.py`, with `# given` / `# when` / `# then`.
- **Evidence:** `chart-fixes-step1.txt`, with its scripts and the four screenshots.

## Results

### Step 1, 2026-12-14: the fixes built

**In plain words:** on a phone the charts' smallest text is now about 15 px, up from the audit's
estimate of 10. The results show as small blue and orange marks at the foot of each day's bar,
with a grey outline above them for the waiting. No kind has 30 outcomes known yet, so no second
chart is drawn: three kinds show the new sentence, and the two with none known keep "none known
yet".

The page is the 2026-12-12 build with its charts drawn again by this branch. Every number comes from
`chart-fixes-step1.txt`, which prints each part with its command.

- **Bar 1, met.** The smallest chart text is 15.24 px at 390 px and 21.33 px at 1280 px, alike in
  both themes and all nine languages; the legends' and notes' HTML text is 16 px (Part 2,
  `cf-measure.py`). The drawing shows 343 px wide on the phone, not the 358 px the plan assumed, so
  the text is 15.24 px, not the planned 15.9. No second chart is drawn on this page; it uses the
  same drawing width and text class, so its text is the same size, but that is not measured.
- **Bar 2, met.** The checker passes all five checks, with no WARN, for came true #257de0 and did
  not #e0661f in light, and #338ced and #e76624 in dark. The light orange is one step darker than
  the audit's #f47230, as expected; dark is unchanged (Part 1, `cf-colours.sh`).
- **Bar 3, met.** The waiting outline is #868b94 in light at 3.42:1 and #7d8390 in dark at
  4.62:1 (Part 1). Its line is 1.5 units wide and the legend's key a 1.5 px border in the same
  colour (Part 6, `cf-styles.sh`).
- **Bar 3b, met.** The smallest result part at 390 px is 3.33 px tall (Part 2). The test
  `test_one_result_among_many_waiting_still_shows_and_waiting_is_an_outline` draws 1 result among
  200 waiting and checks that it sits on the baseline, under the waiting outline (Part 5).
- **Bar 4, met.** The tiles' *came true* and *did not* carry a 3 px top line in `--true` and
  `--false`, the charts' blue and orange, in place of the green and red digits; the digits are in
  `--ink` (Part 6), at 18.73:1 in light and 14.35:1 in dark (Part 1). A swatch before the label was tried first, and dropped: it pushed
  *Came true* onto two lines at 390 px.
- **Bar 5, met.** Outcomes known by kind are news 5, grounded 1, long-run 0, food 0, report-day 10
  (Part 4). The three with 1 to 29 show the sentence; the two with 0 keep step 66's "none known
  yet", as amended above. `test_the_second_chart_is_drawn_from_30_known_with_its_first_and_last_day_named` draws 29
  (the sentence) and 30 (the chart, 11-30 and 12-02 named).
- **Bar 6, met.** The 54 table rows under the charts are equal before and after (Part 3). One
  existing test changed: `test_stats_shows_each_kinds_counts_apart_without_a_sideways_scroll` now
  counts 2 charts where it counted 4, the second charts being sentences under 30; no test named the
  old green and red (Part 6). The page's tests: 352 passed (Part 5).
- **The sentence**, approved by the owner on 2026-12-13 and amended by the owner on 2026-12-14
  from "these guesses" to "these predictions", because three of the five kinds are not guesses:
  "**By the day we learned whether it came true:** no chart yet. Only 5 of these predictions have
  a result so far, too few for a fair picture; this chart appears once 30 do. Press “Show the
  numbers in a table” just below to see those 5." It was read by two readers with no finance
  background before approval.
- **Not checked by a bar:** with the drawing at most 480 px wide, the desktop chart is smaller than
  before, 600 px (Part 6).
- **Expected outcome:** held. Bars 1 to 6 met, with the one darker orange in light that it allowed.

The screenshots for Bar 7: `chart-fixes-step1-light-390.png`, `-dark-390.png`, `-light-1280.png`,
`-dark-1280.png`.

### Step 2, 2026-12-14: the owner's look

- **Bar 7, met.** The owner approved the four screenshots on 2026-12-14, with no change.

**Verdict:** all bars met, as expected. The *Day by day* charts read on a phone, in both themes and
by a colour-blind reader, and the second chart waits for 30 outcomes known.
