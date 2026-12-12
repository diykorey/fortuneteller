# A light and dark switch on the predictions page

> Step 99 of the [Roadmap](../roadmap.md). Asked for 2026-12-11 by the owner
> ([why](../decisions.md#2026-12-11-a-light-and-dark-switch-by-the-owner)): "we need light dark
> themes switcher on UI". Built before the next part of [step 96](languages.md) (the guesses,
> its row 4, whose split into 4a to 4c is planned in a pull request of 2026-12-11 not yet
> merged); the order was this work's recommendation, and the owner did not choose one. Terms are in the [Glossary](../glossary.md). The page's parts are as
> [step 80](new-page.md) built them and [step 97](page-restyle.md) restyled them: the *masthead*
> is the logo and the title at the top; the *stats sub-page* is `predicts/stats/`, linked from the
> Stats tab.

## The goal

**In plain words:** a reader can switch the page between light and dark with one button, whatever
their device is set to, and the page remembers the choice the next time, on the stats sub-page too.

Today the page follows the device's setting alone (`prefers-color-scheme`); its colours for a
forced theme (`data-theme="light"` or `"dark"` on `<html>`) exist since step 97 and are already
held to its contrast bar in both themes. This step adds the button and the remembering.

## The way to reach it

- **The button:** one, in the masthead's right end on the page and at the top of the stats
  sub-page, showing ☾ in light and ☀ in dark. A toggle with a fixed name, as the accessibility
  guidance for toggle buttons asks: its name is `theme.dark` from the catalog ("Dark theme" in
  English, a plain string, written in all nine languages) and `aria-pressed` says whether dark is
  on. The stats sub-page, written once per language (`stats/<code>/`) by Python, takes the
  string from the same catalog, as it takes its other words.
- **The first view** follows the device, as today. A press sets `data-theme` on `<html>` and keeps
  it in `localStorage` (`theme`); on a later visit the kept choice wins over the device. A small
  script in `<head>` sets it before the page is painted, so the wrong theme never flashes; no CSS
  transition on the page's colours, so nothing fades from one theme to the other on load. Storage
  that fails (a private window, blocked site data) leaves the choice for this visit only, as the
  page already does for the chosen language; a kept value other than `light` or `dark` is ignored.
- **Nothing else changes** in the light theme, step 97's.

*Amended 2026-12-11, by the owner, before anything was built:* "We need better dark theme, check
https://medium.com/ as reference". Medium's website has no dark theme of its own (its one
dark-mode rule blends images); of three palettes offered, the owner chose **soft charcoal**:
page `#191919`, cards `#222222`, text `#e8e8e8`, grey text `#a8a8a8`, links and the accent
`#9ab4d8`. The grey is raised to `#b3b3b3`, since `#a8a8a8` on the cards measures about 6.7:1,
under the 7:1 bar; the up and down colours, the rules and the soft grounds are set by the same
bar on the cards, the nearest passing step from today's. The dark theme of the page and of the
stats sub-page change alike, in the device's dark and the switch's.

## The rule, fixed before measuring

Written 2026-12-11, before anything is built. The step measures the page. Every bar is a test in
`tests/test_predicts.py` or `tests/test_languages.py`, by headless Chrome where a page is shown.

- **It starts right:** with nothing kept, on a light device and on a dark one, the body's painted
  background colour is that theme's and `aria-pressed` is false in light, true in dark.
- **It switches:** on the page and the English and Ukrainian sub-pages, from the device's light
  and from its dark, one press turns `data-theme` to the other theme, the body's background
  colour changes to that theme's, and `aria-pressed` follows; a second press turns it back.
- **It remembers, with no flash:** after a press, the page reloaded and the English and Ukrainian
  sub-pages opened show the chosen theme on a device set to the other; at `DOMContentLoaded`,
  before any script in `<body>` runs, the body's computed background colour is already the
  chosen theme's, and no element of the page has a `transition` on `color` or `background-color`.
- **Odd states:** a kept value of `blue` is ignored (the device's theme shows); a kept choice wins
  after the device's setting changes; storage that throws leaves a press working for the visit.
- **The button fits:** at least 44 by 44 px; inside the masthead at 390, 720 and 1280 px, nothing
  wider than its box (step 96's width check, all nine languages, both themes, passes as it is).
- **The dark palette:** in dark, the body's background is `#191919`, a card's `#222222`, the
  body text `#e8e8e8`, the accent `#9ab4d8`.
- **Contrast:** step 97's test passes in both themes, the button's symbol counted as text: at
  least 7:1, or 4.5:1 for text 24 px or more or 19 px bold.
- **The words:** `theme.dark` in all nine catalogs; step 96's key test (every key in every
  catalog) passes; part 3 of step 96's fact check (a fresh reader says what each language's
  string means, a second compares it with the English) passes in the eight other than English,
  after at most one round of rewrites, a failing language rewritten once.
- **English unchanged** but for the button: the tests that pin the page's words pass as they are.
- **The owner** approves six screenshots before merging, English: light and dark at 390 and 1280 px
  on the Today tab, the button visible in each, and the dark Stats tab and stats sub-page at 1280.
*Amended 2026-12-11, dated after the build, recording what changed earlier the same day:* the
bars above were revised at 22:03, after the goldfish review and before anything was built (the
start-right and odd-states bars, the contrast numbers, part 3's counts); and two tests changed in
the build, each disclosed in Results: the stats sub-page's width test pinned the old dark
background, `rgb(18,18,18)`, and now pins the new, by the palette amendment; and the "no words
outside the catalogs" test reads the `<head>` script as script, not as page text (its HTML parser sets script text aside, after CodeQL flagged a first version that did it by
regular expression).
- **Expected outcome:** every test above passes on the first CI run of the built branch; part 3
  passes in at least 6 of the 8 at its first reading (a two-word label, simpler than step 96's
  sentences) and in all 8 after the one round.

## The steps

| # | Step | Done when |
| --- | --- | --- |
| 1 | The switch | The button and the `<head>` script on the page and all nine sub-pages, `theme.dark` in nine catalogs; the tests of the bars pass in CI; part 3's results in the evidence (`docs/steps/theme-switch.txt`); the six screenshots shown to the owner, the approval in the pull request. |

One pull request.

## How you know it is right

- **A theme that flashes before the kept one:** the painted colour is read at `DOMContentLoaded`,
  and a transition that would fade it fails the test.
- **A button that says the wrong state on a dark device:** the start test reads `aria-pressed`
  with nothing kept.
- **A sub-page left in the other theme:** the remember test opens two of the nine after the press.
- **A stale or foreign stored value:** the odd-states test plants one.
- **A button that crowds the masthead in one language:** the width check runs in all nine.

## What this step does not do

- No third, "follow the device" choice after a press: clearing the site's storage restores it.
- No change to the light theme's colours.

## Technical details

- Modify: `src/fortuneteller/predicts.html`, `src/fortuneteller/stats.html` (the button, the
  `<head>` script); `src/fortuneteller/catalog/*.json` (`theme.dark`); the sub-page's writer
  in `__main__.py`, if its template takes strings by a list of keys; `tests/test_predicts.py`, `tests/test_languages.py`.

## Results

Built 2026-12-11. The evidence is `docs/steps/theme-switch.txt`.

**In plain words:** a button at the top right of the page and of the stats sub-page turns the
page dark or light, and the page keeps the choice; the dark theme is the owner's soft charcoal,
its lowest text contrast 7.1:1 against the 7:1 bar. Every test passes. The label "Dark theme"
read the same as the English in four of the eight other languages at the first reading, against
the six expected, and in seven after one round; but the round's rewrite returned the same
string in Italian, Japanese and Chinese, so their passing at the second reading is the reader's
variance, not a fix, and Chinese, flagged again, misses the bar. Only Spanish changed, to "Modo
oscuro". No native speaker reviewed the eight.

| Bar | Result | Command |
| --- | --- | --- |
| It starts right, switches, remembers with no flash, odd states | Passes, device light and dark, the page and the English and Ukrainian sub-pages; storage blocked and a kept `blue` handled; 0 elements with a colour transition (the test asserts the count is 0) | `uv run pytest tests/test_predicts.py -k switch_turns` (2 passed), evidence section 1 |
| The dark palette | Passes: in dark the test reads the body `rgb(25, 25, 25)`, a card `rgb(34, 34, 34)`, the text `rgb(232, 232, 232)` and a link `rgb(154, 180, 216)` | the same |
| The button fits; the width check | Passes: 44 by 44 px; the width checks in all nine languages, both themes | evidence section 2 |
| Contrast | Passes: step 97's audit finds no text under its bar in either theme, the button's symbol among the texts; the palette's lowest ratio 7.13:1 (the accent on a soft ground), the grey 7.6:1 on a card, after the grey was raised to `#b3b3b3` and the soft grounds set to `#262626` | `uv run pytest tests/test_predicts.py -k read_easily`; `uv run python scripts/theme_contrast.py`, evidence section 2 |
| The words: key test; part 3 | Key test passes. **Part 3 missed:** 7 of 8 after the one round (de, fr, nl, uk at the first reading; it, es, ja after it); zh-Hans 深色模式, the usual name of the setting in Chinese, flagged at both readings for the reader's own wording | evidence section 4 |
| English unchanged but for the button | Passes: the tests pinning English words pass; one test pinning the old dark background moved to the new | evidence sections 2, 3 |
| Expected: first CI run green; part 3 6 of 8 at first, 8 after | **Missed:** part 3 4 of 8 at the first reading, 7 after. The full suite passed on its rerun (evidence section 3) and the first CI run of the built branch passed (in the pull request) | evidence sections 3, 4 |
| The owner's approval of the screenshots | Approved by the owner 2026-12-12, in the console; recorded in the pull request | evidence section 5 |

- The "no words outside the catalogs" test now reads the `<head>` script as script, not as
  page text; the script has no words.
