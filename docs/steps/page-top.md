# The top of the predictions page

> Step 105 of the [Roadmap](../roadmap.md). Asked for 2026-12-31 by the owner, choosing A
> of three answers to a fresh reader's review of the page: A, the score at the top and smaller
> language and region menus; B, those, everyday topics first and always one guess due within a
> week; C, nothing. Terms are in the
> [Glossary](../glossary.md): *our guess*, *region*, *news guesser*.

## The goal

**In plain words:** a visitor on a phone meets a row of nine language buttons and a row of ten
region buttons before the first forecast, and nothing on that first screen says how our guesses
have done. This step puts our score there and folds the two rows into two small menus.

At the end the first screen has one sentence of record, and the first card starts higher up the
page than it does today, in all nine languages.

## The way to reach it

- **The score line,** under the page's subtitle, linking to the Stats tab: "23 of our 38
  checked news guesses came true. A coin toss would get about 19. It may just be luck." It counts one kind only, the *Quick guesses from the news* of Stats ([kinds are never
  added up](new-page.md)), as that tile counts it: with the one hand-made guess, so 23 of 38 where
  [step 49](our-guesses.md#results) tests 22 of 37. The page computes it from the data it already
  holds, so it moves with every grade. The coin's number is half the checked, rounded, halves up.
  The luck sentence shows while a coin would do as well at least one time in 100 (the binomial
  tail, step 49's bar of 0.01), and goes by itself below that; it is a caution read every day, not
  a new test. The line counts every region, whichever is chosen. With nothing checked it is
  hidden. The page's script writes it, so the plain HTML search engines read lacks it.
- **Two menus in one row:** the page's language by its own name ("English") and the region
  ("Region: All"), each opening its list of the same buttons and links as now. A choice closes
  the menu; so do Escape and a click outside. Both work by keyboard. The language links stay
  in the page as links, so search engines still find each language's page.
- **The new words** are one string, written and checked in all nine languages by the way of
  [step 96](languages.md) (`scripts/write_catalogs.py`, `sheets`, `write`, `filled`, `check`). The
  menus' labels join strings the page already has: *Region*, the language's colon, the region.

## The rule, fixed before anything is built

Written 2026-12-31, after today's page was measured. *Amended the same day,* after the fresh
review and a first draft of the page (whose first card stood 2 px lower than today, then 32 px
higher once the phone's empty margins were trimmed), before the words were written in other
languages: the luck sentence, part 2 in rule 5, the answers in rule 6, the tests named in 1 and 3. The spec
was committed with the results, so git does not show the order. *Amended 2026-12-31, after part 2's
first run:* its form's *span* (days, months, cases) is left open for this line, which has none.
"Phone" is a 390 by 844 px frame, All regions, Today.

1. **The score equals Stats:** in a browser, the line's two counts equal the news kind's *came
   true* and *came true* plus *did not* tiles on the same page under All, and stay the same under
   another region; tested on a fixture, and on the real page. Tests: the coin's half at an odd
   count, no line with nothing checked, the luck sentence at 26 and at 27 right of 37.
2. **The first card starts higher** on the phone than today, in each of the nine languages, the
   score line included, on the same day's data. Today, in px from the top: en 506, de 562, fr 534, it 559, es 587, nl 596,
   uk 559, ja 538, zh-Hans 475 (`uv run python scripts/page_top.py docs`, on the page of
   2026-12-30).
3. **The menus work:** a test in a browser opens each, chooses a region (the address, the cards
   and the menu's label follow and it closes), finds nine language links with the right
   addresses, closes a menu with Escape and with a click outside, and follows the score to Stats.
4. **Nothing is cut off:** no page is wider than its frame at 390, 720 and 1280 px, light and
   dark, menus shut and open: the nine languages at 390, English at 720 and 1280. Each open list lies
   within the phone's frame.
5. **The words hold:** the string passes step 96's check in all eight other languages: part 1 (the same
   numbers and placeholders), part 2 (a fresh reader takes the same numbers from the filled line)
   and part 3 (its meaning read back is the English one's).
6. **A fresh reader,** no finance background, shown only the phone's first screen in English,
   says how many of our checked guesses came true (23 of 38), whether that shows we beat
   chance (no, or not yet: it may be luck), and how to change the language and the region (the two
   menus). All four right.

**Expected outcome:** all six pass, 2 by 10 to 60 px; the line itself takes back most of what the
two rows give up.

## What this step does not do

- No change to a guess, a grade, a card or the order of the cards.
- No everyday topics first and no guess always due within a week: offered, not chosen.

## The steps

| # | Step | Done when |
| --- | --- | --- |
| 1 | Built on a branch | The six rules measured, each called met or missed in Results. |
| 2 | Shown to the owner | Screenshots, menus shut and one open: phone in English, German and Ukrainian, computer in English. Live only on the owner's yes. |

## Results

**Step 1, 2026-12-31: built.** All six rules met; the expected gain was wrong. The commands and
what they printed, the words' checks and the reader's answers are in [`page-top.txt`](page-top.txt).

1. **Met.** On the real page the line says 23 of 38; Stats' news tiles say 23 came true and 15 did
   not, and the line is the same with Japan chosen (`scripts/page_top.py`). The tests pass
   (`uv run pytest tests/test_predicts.py`). The one with 2,000 guesses caught a fault: over a
   large count the chance came out as 0 and the luck sentence went.
2. **Met.** The first card starts higher in every language, in px: en 506 to 440, de 562 to 496,
   fr 534 to 468, it 559 to 493, es 587 to 520, nl 596 to 555, uk 559 to 517, ja 538 to 472,
   zh-Hans 475 to 409. **By 41 to 67, where 10 to 60 was expected:** seven of nine gain more.
3. **Met,** in the browser test of the menus and the score; that the cards follow the region is
   an older test's (`test_a_region_change_starts_again_from_its_newest_day`).
4. **Met:** none of the 22 views is wider than its frame, menus shut or open, and every open list
   lies inside it.
5. **Met, after up to three rounds.** The first failed part 3 in six languages: they added that
   the difference is small, which the instructions had hinted at. The second was shorter; Italian
   dropped *our*, which part 3 caught, and Spanish dropped *news*, which it passed. German,
   Ukrainian, Japanese and Chinese dropped *our* too and part 3 passed them; the results review
   found it. All six were written again and pass.
6. **Met,** four of four. The reader also asked where the underlined line leads, and found
   "a guess with no record yet" on a card at odds with the line above it. Neither is changed here.

**Step 2, 2026-12-31: live** in all nine languages by 16:31 Kyiv time, after the owner's yes at 01:23
the same day ([#48](https://github.com/diykorey/fortuneteller/pull/48)).
