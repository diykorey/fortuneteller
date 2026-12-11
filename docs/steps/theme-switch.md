# A light and dark switch on the predictions page

> Step 99 of the [Roadmap](../roadmap.md). Asked for 2026-12-11 by the owner
> ([why](../decisions.md#2026-12-11-a-light-and-dark-switch-by-the-owner)): "we need light dark
> themes switcher on UI". Built before [step 96](languages.md)'s row 4a, as recommended; the owner
> did not choose an order. Terms are in the [Glossary](../glossary.md). The page's parts are as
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
  sub-page, showing ☾ in light and ☀ in dark; its accessible name is the theme it switches to,
  from the catalog: `theme.to`, `{to, select, dark {Dark theme} other {Light theme}}`, written
  in all nine languages, `aria-pressed` true while dark.
- **The first view** follows the device, as today. A press sets `data-theme` on `<html>` and keeps
  it in `localStorage` (`theme`); on a later visit the kept choice wins over the device. A small
  script in `<head>` sets it before the page is painted, so the wrong theme never flashes. Storage
  that fails leaves the choice for this visit only, as the language's does.
- **Nothing else changes:** no new colours; the two themes are step 97's.

## The rule, fixed before measuring

Written 2026-12-11, before anything is built. The step measures the page. Every bar is a test in
`tests/test_predicts.py` or `tests/test_languages.py`, by headless Chrome where a page is shown.

- **It switches:** on the page and the sub-page, from the device's light and from its dark, one
  press turns `data-theme` to the other theme, the body's background colour changes to that
  theme's, and the button's name and `aria-pressed` follow; a second press turns it back.
- **It remembers:** after a press, the page reloaded, and the sub-page opened, show the chosen
  theme even when the device's setting is the other, and set it before the first paint (the
  `<head>` script runs before `<body>`).
- **The button fits:** at least 44 by 44 px; inside the masthead at 390, 720 and 1280 px, nothing
  wider than its box (step 96's width check, all nine languages, both themes, passes as it is).
- **Contrast:** step 97's test passes in both themes, the button's symbol among the texts.
- **The words:** `theme.to` in all nine catalogs; the key test passes; part 3 of step 96's fact
  check (a fresh reader says what each language's string means, a second compares it with the
  English) passes in all eight, at most one round of rewrites.
- **English unchanged** but for the button: the tests that pin the page's words pass as they are.
- **The owner** approves screenshots of the page in both themes at 390 and 1280 px before merging.
- **Expected outcome:** every bar passes at the first build, part 3 in one round.

## The steps

| # | Step | Done when |
| --- | --- | --- |
| 1 | The switch | The button and the `<head>` script on the page and the sub-page, `theme.to` in nine catalogs; every bar's test passes; the screenshots in the pull request, approved by the owner. |

One pull request.

## How you know it is right

- **A theme that flashes before the kept one:** the remember test reads the theme the `<head>`
  script sets before `<body>` is parsed.
- **A sub-page left in the other theme:** the remember test opens the sub-page after the press.
- **A button that crowds the masthead in one language:** the width check runs in all nine.

## What this step does not do

- No third, "follow the device" choice after a press: clearing the site's storage restores it.
- No change to the colours of either theme.

## Technical details

- Modify: `src/fortuneteller/predicts.html`, `src/fortuneteller/stats.html` (the button, the
  `<head>` script); `src/fortuneteller/catalog/*.json` (`theme.to`); `__main__.py` if the
  sub-page's writer needs the key; `tests/test_predicts.py`, `tests/test_languages.py`.

## Results

Not yet built.
