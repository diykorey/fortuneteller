# The predictions page restyled for reading

> Step 97 of the [Roadmap](../roadmap.md). Asked for 2026-12-09 by the owner
> ([why](../decisions.md#2026-12-09-the-page-restyled-for-reading-by-the-owner)): "restyle page,
> make it closer to https://www.nytimes.com/ clean fonts, high contrast perfect readability". The
> owner chose the three recommended options the same day: fonts kept in the repository, black on
> white with one small accent, and this spec now with the build after
> [step 96](languages.md)'s next pull request (its cards and charts). Terms are in the
> [Glossary](../glossary.md): *our guess*, *stated forecast*, *language*. The page's parts are
> as [step 80](new-page.md) built them: the *chips* are the row of round buttons that pick a
> region; the four *tabs* are Today, History, Stats and Studies; the *stats sub-page* is the
> separate page `predicts/stats/`, every guess with its reasoning, linked from the Stats tab.

## The goal

**In plain words:** the predictions page reads like a good newspaper: serif headlines, plain
black text on white, thin rules between items instead of tinted boxes and shadows, nothing set
small, and every word dark enough against its background to read easily, in all nine languages,
light and dark.

At the end the page and its stats sub-page use two free typefaces served from the site itself,
and every text colour meets the contrast bar below, checked by a test, not by eye.

## The way to reach it

The hard parts: a newspaper's look rests on its typefaces, and the New York Times' are licensed,
so the look is taken from its principles, not copied; a font that fails to load falls back
silently to the system's, and every other check still passes; and a restyle can quietly break one
of nine languages or the dark theme, which no one looks at every day.

- **The type.** Adobe's Source Serif 4 for the page's title, section headings, card names and the
  forecast's sentence; Source Sans 3 for everything else (labels, chips, tabs, meta lines). Both
  free under the SIL Open Font License. Four files: each family's variable font (weights 400 to
  700 in one file), upright only, in two subsets, Latin (which holds French, German, Italian,
  Spanish and Dutch letters, œ and € included) and Cyrillic (Ukrainian's ґ, є, і, ї included).
  No italic file: the page's two italic spots (the taken-back note, two words in the Ofgem study)
  become upright. Chinese and Japanese use the reader's system fonts: no free web font covers
  them at a size a page can carry.
- **Served from the site:** the files sit in `predicts/fonts/` beside the page, so a visit asks no
  other host for fonts.
- **The colour.** Text near black on white (`#121212`), grey only where it passes the bar; one
  accent, a dark blue, for links and the selected tab; *up* and *down* keep green and red,
  darkened to pass. In dark mode, light grey on near black, each colour tested again.
- **The boxes.** Cards lose their tint, rounded corners and shadow and are set apart by a thin rule
  above each; *our guess* is marked by its label (and a dashed rule), not a pink card, so a guess
  and a tested forecast differ in words, not colour alone. *Amended 2026-12-10, by the owner,
  after the second blind reading:* each card keeps a very light ground (`#fafafa`, dark `#1c1c1c`)
  under its rule, square at the top, rounded below, no shadow; and, by the owner the same day, the
  guess's rule is solid like the others: the label alone marks a guess.
- **The tabs on a phone:** at 15 px the four tabs' words do not fit 390 px in every language
  (step 96 set them at 13 px for that). From this step they stay at 15 px or more and the tab row
  scrolls sideways when its words are wider than the screen, as the chips already do.
- **The mark:** the owner's, chosen 2026-12-09 from four drafts: an abstract hint of the Eye of
  Providence, a triangle's right side and base, open at the left, round an eyelid's arc and a
  pupil, in the text colour; beside the page's title and as the browser tab's icon (heavier lines,
  light on a dark browser). An original drawing of a centuries-old public-domain symbol.
- **Nothing here copies the New York Times:** no name, logo, typeface or layout of theirs; only the
  principles above.

## The rule, fixed before measuring

Written 2026-12-09, before anything is built, and revised the same day after the goldfish review.
The step measures the page, not the markets. Today's numbers, for comparison: body 18 px on a 1.5
line height in the system font; seven font sizes under 16 px, the smallest 13 px; contrast of body
text 10.3:1, grey text 7.6:1, the accent 5.7:1, the pink guess label 4.2:1 (below WCAG's 4.5).

Every bar is a test in `tests/test_predicts.py`, run by headless Chrome on the page and on the stats
sub-page, in all nine languages, light and dark, with every `<details>` open and each tab shown in
turn; hover and focus are not tested.

- **The fonts load:** after the page settles, `document.fonts` holds Source Serif 4 and Source
  Sans 3 with status `loaded`, and a card's name and a tab report them as their rendered font
  (`document.fonts.check`), in English and in Ukrainian (the Cyrillic files).
- **No other host:** the page and the stats sub-page load no font, stylesheet or script from
  another host but the visit counter (Umami, `cloud.umami.is`), which they load today; links a
  reader clicks are not loads and are allowed.
- **Contrast:** for every element that holds text directly, its colour against its background: the
  nearest ancestor's background colour, each translucent one laid over those beneath it to the
  page's. At least **7:1** (WCAG AAA); at least **4.5:1** for text 24 px or more, or 19 px bold,
  and for the charts' axis labels. The page uses no background image or gradient behind text (the
  chips' fade is a mask, not a background); a test fails if one appears.
- **Size:** no text under **15 px** but the charts' axis labels (13 px in a 480 px drawing).
- **Line:** body text at least 18 px on a line height of at least **1.5**; at 1280 px, no paragraph
  wider than **75 `ch`** (75 times the width of the digit 0 in its own font), so a Latin or Cyrillic
  line holds about 75 characters; the bar is not read for Chinese or Japanese lines.
- **Font weight:** the four files **400 KB** or less in all, each with `font-display: swap`.
- **Width check** (step 96's): passes in all nine languages, four tabs, three widths, light and
  dark.
- **English unchanged:** the tests that pin the page's words pass as they are.
- **Read by people:** a fresh no-finance reader subagent, given unlabelled screenshots of the page
  before and after at 390 and 1280 px in random order, picks the easier one to read at each width
  and says why. It must pick the after at both; if it picks the before at either, its reasons are
  acted on and it is asked once more, and a second *before* fails the bar. The owner approves the
  after screenshots before the pull request merges.
  *Amended 2026-12-10, by the owner, after the bar was missed (both readers picked the before):*
  the cards get back a very light ground (`#fafafa`, dark `#1c1c1c`), with every text on it held
  to the same contrast bar; the bar stays missed, a third fresh reader is asked for information
  only, and the owner's approval of the screenshots decides the merge.
- **Expected outcome:** the contrast test fails on today's page on at least the guess label, the
  accent and the up and down badges, and passes after; the fonts land at 250 to 400 KB; one CI
  round trip for fonts (CI's fonts are wider than the laptop's: step 96's Ukrainian tabs fitted on
  the laptop and not on CI); the reader picks the after at both widths at the first asking.

## The steps

| # | Step | Done when |
| --- | --- | --- |
| 1 | The fonts | The four files in `src/fortuneteller/fonts/` with their licence; written beside the page; the fonts-load and no-other-host tests pass. |
| 2 | The look | The colour tokens, type, rules and the mark in `predicts.html` and `stats.html`; the contrast, size, line, weight, width and English tests pass, and the contrast test is shown failing on today's page. |
| 3 | The people | Before and after screenshots and the reader's answers in `docs/steps/page-restyle.txt`; the reader's bar met; the owner's approval in the pull request. *Amended 2026-12-10:* the screenshots are listed in the evidence and shown to the owner, not committed (images the repository need not carry); the reader's bar missed, the owner's approval decides (the amendment under the rule). |

One pull request for the three: a restyle is one change to one page, and merging part of it would
leave the page half in one style.

## How you know it is right

- **A font that silently fails to load:** the fonts-load test, in English and Ukrainian.
- **A colour that fails in one theme only, or over a tinted box:** the contrast test runs in both
  themes and lays translucent backgrounds over the page's.
- **A guess that loses its mark without colour:** *our guess* keeps its label words, and the test
  that the two kinds of card carry different label text stays.
- **A language the new type breaks:** the width check, in all nine, on CI's fonts.
- **A font fetched from elsewhere:** the no-other-host test.
- **A mark lost in dark mode:** it takes the text colour, so the contrast test covers it; the tab
  icon is in the before and after screenshots.
- **Looks better to its author only:** the blind reader and the owner.

## What this step does not do

- No change of words, layout order, tabs or what the page shows; the scoreboard page
  (`scoreboard/`) and the guessers' lessons file (`docs/predicts/lessons.md`) keep their look.
- No web font for Chinese or Japanese; no paid or licensed fonts; no italic.
- No logo or brand of the New York Times or anyone else.

## Technical details

- Create: `src/fortuneteller/fonts/` (`source-serif-4-latin.woff2`, `…-cyrillic.woff2`,
  `source-sans-3-latin.woff2`, `…-cyrillic.woff2`, from the `@fontsource-variable/source-serif-4`
  and `@fontsource-variable/source-sans-3` npm packages, version pinned in the evidence, and
  `OFL.txt`); `src/fortuneteller/logo.svg` and `favicon.svg` (the mark, inline SVG, `currentColor`
  in the page); `docs/steps/page-restyle.txt` (the evidence).
- Modify: `predicts.html` (the colour tokens, `@font-face` with each subset's `unicode-range`, type
  scale, cards, rules, the tab row); `stats.html` (the same tokens and fonts, `../fonts/`; *amended 2026-12-09*, after [step 96](languages.md)'s
  row 2b put each other language's sub-page at `stats/<code>/`: there `../../fonts/`);
  `__main__.py` (copies `fonts/` into `docs/predicts/fonts/` when it writes the page);
  `tests/test_predicts.py` (the fonts-load, no-other-host, contrast, size, line and weight tests,
  on the page and the stats sub-page); step 96's 13 px phone-tab rule replaced by the scrolling
  tab row.

## Results

Built 2026-12-10; the evidence, with every command, is in [page-restyle.txt](page-restyle.txt).

**In plain words:** the page now reads in two free typefaces from the site itself. Every text
meets its contrast bar (7:1, or 4.5:1 for large text and chart labels), nothing is under 15 px
but the charts' axis labels, and no Latin or Cyrillic line is too long, in all nine languages,
light and dark. Two fresh readers still preferred the old page: the first found the new cards ran
together and the grey faint, the second liked the old tinted cards. After both rounds were acted
on, the cards got back a very light ground and a third reader preferred the new page at both
widths, but that round counts for information only: the people bar is missed, and the owner's
approval of the screenshots decides the merge. The fonts came in lighter than expected.

| Bar | Result | Verdict |
| --- | --- | --- |
| The fonts load | Source Serif 4 and Source Sans 3 `loaded` and rendered, English and Ukrainian (`test_the_two_typefaces_load_from_the_site`) | Met |
| No other host | none on the page or the stats sub-page but the counter (`test_the_page_names_no_other_host_but_the_counter`; the audit's `hosts`) | Met |
| Contrast | 0 findings in 72 renders (9 languages, page and stats, 390 and 1280 px, light and dark, each tab in turn, every `<details>` open), against 172 in today's page's 16 English and Ukrainian renders (the accent 5.7:1, the guess label 4.21:1) | Met |
| Size | 0 texts under 15 px in the 72 renders, against 4,188 in the 16 | Met |
| Line | body 18 px on a line height of 1.55 in every render; 0 paragraphs over 75 `ch` at 1280 px (Chinese and Japanese not read), against 1,250 in the 16 | Met |
| Font weight | 134,812 bytes in four files, each `font-display: swap` | Met |
| Width check, English unchanged | step 96's width test (nine languages, four tabs, 390, 720 and 1280 px, light and dark) and the tests that pin the English words pass in the full suite: 1,488 passed, 2 skipped (`uv run pytest -q`); no English-pinning test edited (two tests changed only their expected logo placeholder and dark background) | Met |
| Read by people | the before picked at both widths in round 1, and again in round 2 | **Missed** (amended 2026-12-10: the owner's approval decides) |

The audit numbers are printed by `scripts/page_audit.py`, which runs the same probe
(`tests/page_audit.js`) as the tests, so the contrast check is the one the test runs, shown
failing on today's page; the up and down badges were not shown failing there (none is among the
before's failures; the audit did not record whether one was on show), and pass after in
`test_every_kind_of_card_reads_easily`, from the fixture. Against the
expected outcome: the fonts landed at 135 KB, under the expected 250 to 400 KB, as the Latin and
Cyrillic subsets are smaller than guessed; the reader picked the before at the first asking, not
the after; the CI round trip for fonts is told in the pull request.
