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
  1. **Axis text** is 14 px in a drawing 480 units wide. On a 390 px phone the drawing is about
     358 px wide, so the text shows at about 10 px. Step 97 exempted these labels from its 15 px
     floor ([page restyle](page-restyle.md)); they are still hard to read.
  2. **The grey "still waiting" bars** stand at 1.47:1 against the white page, and at 2.21:1
     against the dark one. A chart mark needs 3:1 to be seen.
  3. **The orange "did not"** is 2.88:1 against white, under 3:1.
  4. **One meaning, two colours.** The count tiles above show *came true* and *did not* in green
     and red; the charts show them in blue and orange.
  5. **The first chart is mostly grey.** 213 of the 218 news guesses are still open, so the
     bars show how many were made each day, and the results are slivers at the bottom.
  6. **The second chart** draws a line through two points. The day's dot sits at 50% while the
     running line ends near 40%, and the first point has no date.
- **What makes it hard.** SVG text scales with the drawing, so a size that reads on a phone is
  too big on a desktop. The drawing is narrowed to fit a phone's width, and capped on a desktop
  so it does not grow past what reads well.
  Waiting predictions are a neutral fact, not a third result. Making their grey strong enough to
  see would make the volume louder still. So they become an outline, which shows the count
  without filling the chart.
  Red and green are the pair a colour-blind reader confuses most, so the tiles take the charts'
  blue and orange as a small key beside each label, and their digits stay in the page's ink.
- **The method.** The colour checks are computed, not judged: the colour checker
  (`validate_palette.js`, from the data-visualisation method used for the audit) prints PASS,
  WARN or FAIL for lightness, colour strength, separation under simulated colour blindness, and
  contrast against the page.

## The rule, fixed before anything is built

Written 2026-12-13. The page measured is the one `fortuneteller scoreboard` writes, with the
ledger as of the build. It is checked in light and dark, at 390 and 1280 px, in all nine
languages.

- **Bar 1, text:** every text in the *Day by day* charts shows at 15 px or more, measured in
  Chrome as the font size times the drawing's scale.
- **Bar 2, the result colours:** the checker prints PASS on every check, with no WARN, for
  *came true* and *did not*: in light against the page's light ground, and in dark against its
  dark ground.
- **Bar 3, waiting:** waiting predictions are drawn as an outline, its line at 3:1 or more
  against the ground in both themes, and the legend's key is drawn the same way.
- **Bar 4, one pair:** the count tiles' *came true* and *did not* carry a key in the charts'
  two colours. Their digits are in the page's ink, at 7:1 or more, step 97's text bar.
- **Bar 5, the second chart:** with fewer than 30 outcomes known for a kind, the chart is not
  drawn. In its place one sentence says so and points to the table. From 30, the chart is drawn
  with its first and last dates labelled.
- **Bar 6, nothing lost:** every number the charts showed is still in their tables, and the
  page's existing tests pass.
- **Bar 7, the owner:** the four screenshots (light and dark, 390 and 1280 px) are approved by
  the owner.
- **Expected outcome:** all seven met. Bar 2 may take one change of the orange in light, to a
  darker step of the same hue.
- **Public words:** the one new sentence (Bar 5) goes to a reader with no finance background,
  its English is printed in full for the owner's approval, and it is then written natively in
  the eight other languages, as every page string is.

## The steps

| # | Step | Done when |
| --- | --- | --- |
| 1 | The fixes built | Bars 1 to 6, each printed as met or missed by the scripts in `chart-fixes-step1.txt`: the checker's output for Bar 2; the contrast numbers for Bars 3 and 4; Chrome's measured smallest text for Bar 1, for each width, theme and language; the test run for Bars 5 and 6. |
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

Not yet measured.
