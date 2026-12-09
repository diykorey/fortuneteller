# The predictions page restyled for reading

> Step 97 of the [Roadmap](../roadmap.md). Asked for 2026-12-09 by the owner
> ([why](../decisions.md#2026-12-09-the-page-restyled-for-reading-by-the-owner)): "restyle page,
> make it closer to https://www.nytimes.com/ clean fonts, high contrast perfect readability". The
> owner chose the three recommended options the same day: fonts kept in the repository, black on
> white with one small accent, and this spec now with the build after
> [step 96](languages.md)'s row 2a. Terms are in the [Glossary](../glossary.md): *our guess*,
> *stated forecast*, *language*. The page's parts (tabs, chips, cards, the Studies, Stats and
> History tabs, the stats sub-page) are as [step 80](new-page.md) built them.

## The goal

**In plain words:** the predictions page reads like a good newspaper: serif headlines, plain
black text on white, thin rules between items instead of tinted boxes and shadows, nothing set
small, and every word dark enough against its background to read easily, in all nine languages,
light and dark.

At the end the page and its stats sub-page use two free typefaces served from the site itself,
and every text colour meets the contrast bar below, checked by a test, not by eye.

## The way to reach it

The hard parts: a newspaper's look rests on its typefaces, and the New York Times' are licensed,
so the look is taken from its principles, not copied; and a restyle can quietly break one of nine
languages or the dark theme, which no one looks at every day.

- **The type.** Adobe's Source Serif 4 for headlines, card names and the forecast's sentence;
  Source Sans 3 for everything else (labels, chips, tabs, meta lines). Both free under the SIL
  Open Font License, both cover Latin and Cyrillic; Chinese and Japanese use the reader's system
  fonts (no free web font covers them at a weight a page can carry). Served as `woff2` files from
  the site, so a visit asks no other host for fonts.
- **The colour.** Text near black on white (`#121212`), grey only where it still passes the bar;
  one accent, a dark blue, for links and the selected tab; *up* and *down* keep green and red,
  darkened to pass. In dark mode, light grey on near black, each colour tested again.
- **The boxes.** Cards lose their tint, rounded corners and shadow and are set apart by a thin rule
  above each; *our guess* is marked by its label (and a dashed rule), not a pink card, so the
  difference between a guess and a tested forecast stays visible without colour.
- **Nothing here copies the New York Times:** no name, logo, typeface or layout of theirs; only the
  principles above.

## The rule, fixed before measuring

Written 2026-12-09, before anything is built. The step measures the page, not the markets. Today's
numbers, for comparison: body 18 px on a 1.5 line height in the system font; seven font sizes
under 16 px, the smallest 13 px; contrast of body text 10.3:1, grey text 7.6:1, the accent 5.7:1,
the pink guess label 4.2:1 (below WCAG's 4.5).

- **Contrast** (a new test in `tests/test_predicts.py`, headless Chrome): every visible text
  element's colour against the background behind it at least **7:1** (WCAG AAA) in light and dark;
  text 24 px or larger, or 19 px bold, at least **4.5:1**. Chart marks are not text and are left
  to the charts' own palette.
- **Size:** no text under **15 px**, but the charts' axis labels (13 px in a 480 px drawing).
- **Line:** body text at least 18 px on a line height of at least **1.5**; a paragraph at most
  **75 characters** a line at 1280 px.
- **Fonts:** two families, at most **400 KB** of font files in all, `font-display: swap`; the page
  loads no font, style or script from another host but the visit counter it already has.
- **Width check** (step 96's): passes in all nine languages, four tabs, three widths, light and
  dark.
- **English unchanged:** the tests that pin the page's words pass as they are.
- **Read by people:** a no-finance reader subagent, given before and after screenshots at 390 and
  1280 px, says which is easier to read and why; the owner approves the after screenshots before
  the pull request merges.
- **Expected outcome:** every bar passes; at most one CI round trip for fonts (CI's fonts differ
  from the laptop's, as step 96 found); the page grows by under 400 KB.

## The steps

| # | Step | Done when |
| --- | --- | --- |
| 1 | The type and colour | The fonts in the repository, the page and the stats sub-page restyled; the contrast, size and line tests pass with the width check; screenshots before and after in the evidence; the reader's verdict and the owner's approval recorded. |

One pull request: a restyle is one change to one page, and splitting it would leave the page half
in one style.

## How you know it is right

- **A colour that fails in one theme only:** the contrast test runs in light and dark.
- **A label that loses its meaning without colour:** *our guess* keeps its words and its rule;
  the test that cards of the two kinds differ in more than colour (their label text) stays.
- **A language the new fonts break:** the width check runs in all nine, on CI's fonts.
- **A font fetched from elsewhere:** a test reads the page and fails on any `@font-face` or link
  to another host.
- **Looks better to its author only:** a fresh reader judges the screenshots, and the owner
  approves them.

## What this step does not do

- No change of words, layout order, tabs or what the page shows; the scoreboard page and
  `lessons.md` keep their look.
- No new typeface for Chinese or Japanese; no paid or licensed fonts.
- No logo or brand of the New York Times or anyone else.

## Technical details

- Create: `src/fortuneteller/fonts/` (the four `woff2` files: serif and sans, roman and italic or
  bold as needed, Latin and Cyrillic subsets, from the `@fontsource-variable/source-serif-4` and
  `@fontsource-variable/source-sans-3` npm packages, version pinned, licence file beside them).
- Modify: `predicts.html` (the colour tokens, `@font-face`, type scale, cards and rules);
  `stats.html` (the same tokens and fonts); `__main__.py` (copies `fonts/` next to the written
  page, as it writes `index.html`); `tests/test_predicts.py` (contrast, size, line and host tests).
- The step 96 width test and its 390 px tab sizes carry over; the tab rule there is revisited if
  the new fonts are wider.
