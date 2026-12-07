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
  2026-12-07, 4,518,734 bytes, SHA-256 `3317ecfa…8c93`): Germany's Euro-super 95 and diesel in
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
- **The price with taxes is judged,** the one people pay. Four German tax steps fall inside the
  history: VAT cut to 16% on 2020-07-01 and back to 19% with the CO₂ price on 2021-01-01, the
  fuel tax cut of 2022-06-01 and its end on 2022-09-01. Results lists every kept span holding one,
  and prints the same table without taxes beside it, not judged.
- **The kinds, the events, the rules: step 85's, unchanged.** The announcements of
  `data/seed/opec.csv` and their kinds; the bars (an answer: chance under 0.01, at least 10
  events; *holds*: 30 graded walk-forward, 60% right, 10 points above the base, chance under 0.01);
  non-overlap, the base and its cut, the placebo moved by 2 readings or the span's length, a hole
  when two readings are more than 10 days apart, the chance line, moves in percent.
- **The Bulletin pauses** at Christmas and mostly at Easter: 37 gaps of 14 or 21 days. Kept as
  holes by step 85's rule, they leave out 37 of 1,094 week spans (3%), 148 of 1,091 month spans
  (14%) and 464 of 1,082 quarter spans (43%).
- **Seen before this rule was written:** the dates above, the first and last three readings with
  taxes, the 52 *oil up* and 36 *oil down* announcements whose key reading falls inside the
  series (before overlap), and `arith.py`, which reads dates only. No pump move was measured.

## The rule, fixed before anything is measured

Written 2026-12-07.

- **The bars:** step 85's; a cell holds only by them.
- **Expected outcome.** Arithmetic: no year cell, as in step 85; the quarter loses about 43% of its
  spans to holes. The guesses: as in the US, no cell answers and none holds walk-forward; German
  taxes are about half a litre's price, most fixed per litre, so a percent move after oil is smaller
  than in the US; answers no more than the chance line plus 2.
- **If the outcome differs,** Results says so plainly and the page states what the code gives.

## The steps

| # | Step | Done when |
| --- | --- | --- |
| 1 | The table | `de_pump.csv` written by `oil_bulletin.py`, 1,095 rows; tests with made-up readings: a Monday announcement's key reading the next Monday; the seed read into two series; `--country de` refused without `--pump`, and `--pump` alone unchanged. `follows --event opec --pump --country de` prints every kind, span and fuel; `--each` a line per announcement. A recount, `de_pump_recount.py`, reads the seed with its own code; `diff` against `--each` prints nothing. Five readings by hand off the workbook. The table without taxes printed beside, not judged. `follows --event opec --pump` output unchanged, `diff` empty. Evidence in `docs/steps/germany-pump-after-opec.txt`; Results, status, changelog and roadmap in the same change. |
| 2 | The page | The page's Germany part gains one section on pump prices after OPEC+, from Results. At 390, 720 and 1280 px, light and dark, no overflow; shown under Germany and All only; a fresh no-finance reader reads it right; the owner approves the words, printed in full. |

## How you know it is right

- **A tax step read as oil.** The listed spans and the untaxed table show it.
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
