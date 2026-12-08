# German pump prices after OPEC+ decisions

> Step 91 of the [Roadmap](../roadmap.md), the German part of the third domain viewers feel
> ([why](../decisions.md#2026-12-06-fuel-and-heating-in-three-steps-by-the-owner)), its source
> chosen 2026-12-07 by the owner ([why](../decisions.md#2026-12-07-german-pump-prices-from-the-eus-oil-bulletin-by-the-owner)).
> It repeats [step 85](pump-after-opec.md) on Germany's prices. Terms are in the
> [Glossary](../glossary.md): *span*, *base rate*, *kind*, *placebo*, *holds*, *key reading*,
> *Weekly Oil Bulletin*, the four answers.

## The goal

**In plain words:** when OPEC+ announces its oil output and the oil market reads it as less oil
(*oil up*) or more (*oil down*), what did a litre of petrol and of diesel cost at German pumps
over the next week, month and three months? Step 85 asked this of US prices and found nothing.

At the end: `fortuneteller follows --event opec --pump --country de` prints step 85's table on
Germany's two prices, and the page's Germany part gains one section saying what followed.

## The way to reach it

- **The source.** The European Commission's
  [Weekly Oil Bulletin](https://energy.ec.europa.eu/data-and-analysis/weekly-oil-bulletin_en),
  its history workbook (`Weekly_Oil_Bulletin_Prices_History_maticni_4web.xlsx`, fetched
  2026-12-07, 4,518,734 bytes, SHA-256
  `3317ecfa4eae706f5f5a078ee14edf841db26536df06b21a9edf3d7d49918c93`, not kept in the project):
  Germany's Euro-super 95 (ordinary unleaded petrol, up to 5% ethanol) and diesel in
  euros per 1,000 litres, with taxes and without, one reading a Monday from 2005-01-03. Germany's
  [notes](https://energy.ec.europa.eu/document/download/6b94220a-8483-44cd-bd23-e699050e6047_en?filename=2018_germany_notes.pdf)
  (2018) say each is the plain average of the Monday's prices that the Federal Cartel Office's
  Market Transparency Unit collects from every station; how readings before it began were
  gathered is not stated. A script, `scripts/oil_bulletin.py`, run with `uv run --with openpyxl`,
  copies the four columns into `data/seed/de_pump.csv` (day, petrol, diesel, petrol_net,
  diesel_net); the project gains no dependency.
- **The key reading: step 85's.** A Monday reading is a whole Monday's average, so a reaction close
  on a Monday falls inside that day's reading; the key reading is, as in step 85, the first dated
  after the reaction close's day. Results prints how many announcements fall on each weekday.
- **The price with taxes is judged,** the one people pay. German tax steps inside the history:
  VAT up from 16% to 19% on 2007-01-01; VAT cut to 16% on 2020-07-01 and back to 19%, with the
  CO₂ price's start, on 2021-01-01; the CO₂ price's yearly steps on 2022-01-01, 2024-01-01,
  2025-01-01 and 2026-01-01; the fuel tax cut of 2022-06-01 and its end on 2022-09-01. These are
  `TAX_STEPS`; `--each` marks every kept span holding one. **A cell that answers is checked
  without those spans:** if its answer goes, Results and the page call it a tax step's, not oil's.
  `--net` prints the same table on the prices without taxes, not judged.
- **The kinds, the events, the rules: step 85's, unchanged.** The announcements of
  `data/seed/opec.csv` and their kinds; the bars (an answer: chance under 0.01, at least 10
  events; *holds*: 30 graded walk-forward, 60% right, 10 points above the base, chance under 0.01);
  non-overlap, the base and its cut, the placebo moved by 2 readings or the span's length, a hole
  when two readings are more than 10 days apart, the chance line, moves in percent.
- **Holds is hard to reach.** A cell holds only with 30 graded walk-forward answers, and a cell
  keeps at most its kind's announcements, 52 *oil up* and 36 *oil down* before overlap, the
  quarter fewer: only *oil up* over the week or month could reach 30, and only if nearly every
  earlier answer is graded.
- **The Bulletin pauses** at Christmas and mostly at Easter: 37 gaps of 14 or 21 days. Kept as
  holes by step 85's rule, they leave out 37 of 1,094 week spans (3%), 148 of 1,091 month spans
  (14%) and 464 of 1,082 quarter spans (43%).
- **Seen before this rule was written:** the dates above, the first and last three readings with
  taxes, the 52 *oil up* and 36 *oil down* announcements whose key reading falls inside the
  series (2005-01-03 to 2026-11-30, before overlap), from `arith.py`, a script that reads the
  workbook's dates and the seed's days and no price (in the evidence). No pump move was measured.

## The rule, fixed before anything is measured

Written 2026-12-07.

- **The bars:** step 85's; a cell holds only by them.
- **Expected outcome.** Arithmetic: no year cell, as in step 85; the quarter loses about 43% of its
  spans to holes; no cell holds unless *oil up*'s week or month grades 30. The guess: as in the
  US, no cell answers (0 answers; the table's chance line, printed by `follows`, was 0.4 for the
  US). Wrong if any cell answers; if more answer than the chance line plus 2, Results says the
  table is more than chance gives.
- **Step 2 measures nothing;** the page says what step 1 found.
- **If the outcome differs,** Results says so plainly and the page states what the code gives.
- *Amended 2026-12-07, at the spec's review, before any pump move was measured* (PR #611): the
  expected outcome made gradable (0 answers, the chance line named), the guess on taxes' share
  dropped, `TAX_STEPS` widened from four dates to nine and the answering cell's rerun added.
- *Amended 2026-12-07, after step 1's first run, by stating a rule already in step 85's code:*
  an announcement whose key reading comes after a gap of more than 10 days is a hole in every
  span, its starting price being stale, as is any span holding such a gap. Step 85's code does
  this; the spec said only "a hole when two readings are more than 10 days apart". The recount,
  written without it, found one answer at chance 0.0098 (Results).

## The steps

| # | Step | Done when |
| --- | --- | --- |
| 1 | The table | `de_pump.csv` written by `oil_bulletin.py`, 1,095 rows; tests with made-up readings: a Monday announcement's key reading the next Monday; a seed of three rows read into a petrol and a diesel series of three readings each; a span holding a `TAX_STEPS` day marked; `--country de` refused without `--pump`, and `--pump` alone unchanged. `follows --event opec --pump --country de` prints every kind, week, month and quarter and fuel; `--each` a line per announcement, its spans' ends, moves and tax marks; `--net` the table without taxes. A recount, `de_pump_recount.py` (in the evidence), reads the seed with its own code and prints the same lines and the holes per span (37, 148, 464 expected); `diff` against `--each` prints nothing. Five readings by hand off the workbook's Germany cells: 2005-01-03, 2008-07-07, 2020-07-06, 2022-06-06 and 2026-11-30. Any answering cell rerun without its tax-step spans. `follows --event opec --pump` output unchanged, `diff` empty. Evidence in `docs/steps/germany-pump-after-opec.txt`; Results, status, changelog and roadmap in the same change. |
| 2 | The page | The page's Germany part gains one section on pump prices after OPEC+, from Results. At 390, 720 and 1280 px (the Studies tests' widths), light and dark, no overflow; shown under Germany and All only; a fresh no-finance reader, given the words, says whether OPEC+'s announcements told what German pump prices did next, as the words say; the owner approves the words, printed in full. |

## How you know it is right

- **A tax step read as oil.** An answering cell is rerun without its tax-step spans; an answer
  that goes is called the tax's.
- **A week off.** The hand check sets each workbook date beside the notes' *Monday* and the
  readings either side; a reading dated a week late would show as the price of the next Monday.
- **The wrong column.** The workbook's sheets hold every country side by side; the hand check
  reads Germany's own cells, and the recount reads the seed by name.
- **The US changed.** `follows --event opec --pump` must print what it did.

## What this step does not do

- No call on German pump prices; if a cell holds, a later step decides.
- No Tankerkönig: today's prices near a few places, from its live API, are step 92.
- No store row, no `instruments.csv` row.

## Technical details

- `study.py`: step 85's weekly code reads the seed's two series when the country is `de`.
  `__main__.py`: `follows --pump --country de`. `scripts/oil_bulletin.py`.
- `tests/test_germany_pump_after_opec.py`.

## Results

Step 2, 2026-12-08: the section *German pump prices after OPEC+* on the Studies tab, under Germany
and All; at 390, 720 and 1280 px, light and dark, no overflow; a fresh no-finance reader answered
that the announcements did not tell what German pump prices did next, its five unclear points
fixed; the owner approved the words.

Step 1 measured 2026-12-07 ([evidence](germany-pump-after-opec.txt): the table and each line by
`follows --event opec --pump --country de --each`, section 1; without taxes by `--net`, section 2;
the recount by `de_pump_recount.py` and its diff, section 3; five readings by hand by `hand.py`,
section 4; the US output unchanged, section 5; the seed by `oil_bulletin.py` and the dates by
`arith.py`, section 6).

**In plain words:** after OPEC+ announcements the oil market read as less oil or as more, German
petrol and diesel prices went up, stayed about the same or went down over the next week, month and
three months in shares no further from those of any span of that length than luck gives under the
0.01 bar. No cell answers: all twelve are *can't say*, as expected; that means none met the bar,
not that the prices behaved like any other span. The closest is petrol over the month after *oil
up*, about the same 17 times of 31 (chance 0.0112), then diesel over the week after *oil up* (44
kept: 20 up, 14 about the same, 10 down; chance 0.0502) and over the month (chance 0.0505).

Each cell: its answer, the announcements kept, and the chance of its likeliest answer (section 1).

| Kind | Fuel | Week | Month | Quarter |
| --- | --- | --- | --- | --- |
| Oil up | Petrol | can't say, 44, 0.25 | can't say, 31, 0.011 | can't say, 16, 0.21 |
| Oil down | Petrol | can't say, 35, 0.40 | can't say, 28, 0.32 | can't say, 15, 0.53 |
| Oil up | Diesel | can't say, 44, 0.050 | can't say, 31, 0.051 | can't say, 16, 0.22 |
| Oil down | Diesel | can't say, 35, 0.089 | can't say, 28, 0.20 | can't say, 15, 0.34 |

- **Arithmetic, as written first:** no year cell; the quarter thin (15 and 16 kept, 17 to 27
  holes). Holds. No cell grades 30 walk-forward answers (the most, 1): none holds, as expected.
- **The guess,** no cell answers: right. Answers 0, against the chance line's 0.4.
- **The events in range** (section 7): 92, 54 *oil up* and 38 *oil down*; 6 of them in a hole,
  their key reading after a pause (2008-12-17, 2009-12-22, 2020-04-09, 2020-04-12, 2021-01-05,
  2021-04-01). The spec's 52 and 36, from `arith.py`, counted only key readings within 7 days of
  the reaction day, so left out four of the six. By weekday: Thursday 25, Wednesday 21, Sunday 13,
  Tuesday 10, Friday 9, Saturday 7, Monday 7.
- **Holes:** more than the 3% of weeks the spec reckoned over all spans: 10 of 54 *oil up* weeks
  and 3 of 38 *oil down* (section 1), the six above among them; why announcements fall near the
  pauses more often than weeks do is not measured.
- **Tax steps:** spans holding one are marked `tax` in section 1, per fuel 1 week span, 10 month
  spans and 20 quarter spans, kept or not; no cell answers, so none is rerun without them.
- **Without taxes** (section 2, not judged): petrol's month after *oil up* answers *about the
  same*, 18 of 31, chance 0.0041; 3 walk-forward answers graded, 2 right, too few. The other
  eleven are *can't say*. It is not a finding: only the price with taxes was to be judged, and
  one answer in twelve cells is within what chance gives.
- **The recount** (section 3), from the specs alone, gives the same counts, holes and answers in
  every cell; the chances differ by 0.0045 at most (petrol's month after *oil down*, 0.3171
  against 0.3126), from how each builds the base, none near 0.01. Its lines differ from `--each` only in the reaction day of three
  announcements on US market holidays, where the code reads Brent's next close; every key reading,
  end reading and move is the same. Its first run, without the rule that a key reading after a
  pause is a hole, found one answer at chance 0.0098; that rule is step 85's code, stated in the
  spec only as "a hole when two readings are more than 10 days apart".
- **Hand checks** (section 4): five Mondays read off the workbook's own Germany cells, with taxes
  and without, equal the seed; each the Monday its date says, between the readings a week either
  side.
- **The US** (section 5): `follows --event opec --pump --each` byte for byte as before.
- **Tests:** `uv run pytest tests/test_germany_pump_after_opec.py`, 6 passed (section 7).

