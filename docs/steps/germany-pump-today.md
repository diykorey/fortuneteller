# German pump prices today, from Tankerkönig

> Step 92 of the [Roadmap](../roadmap.md), the second half of German pump prices, chosen
> 2026-12-07 by the owner ([why](../decisions.md#2026-12-07-german-pump-prices-from-the-eus-oil-bulletin-by-the-owner)).
> [Step 91](germany-pump-after-opec.md) tested the history; this step shows today. Terms are in
> the [Glossary](../glossary.md): *Tankerkönig*, *Weekly Oil Bulletin*.

## The goal

**In plain words:** what does a litre of petrol and of diesel cost today in Germany's five largest
cities? The page's Germany part shows it once a day, with where and when it was read, beside the
week's national average from the EU's Bulletin.

At the end: `fortuneteller pump-today` asks Tankerkönig for the stations near each place and writes
`docs/predicts/pump-today.csv`; `fortuneteller scoreboard` puts it on the page, as it puts
`front.csv`; the weekday release job runs both at 14:30 German time. No forecast: a fact, named
as a sample.

## The way to reach it

- **The source.** Tankerkönig's live API (`list.php`), with the owner's key from `.env`
  (`FT_TANKERKOENIG_API_KEY`), never written to the page, the repository or the evidence. Its
  prices are what every German station reports to the Federal Cartel Office's Market
  Transparency Unit, CC BY 4.0.
- **Within Tankerkönig's terms:** at most one request a minute, a radius of at most 25 km, no
  bulk use. Five requests a day, one per place, 61 seconds apart; a radius of 5 km.
- **The places:** the centres of Berlin, Hamburg, Munich, Cologne and Frankfurt, their
  coordinates fixed in `study.py`.
- **A place's price:** the median over its open stations reporting a price, for Super E5, Super
  E10 and diesel; with the count of stations and the time read. A place with fewer than 10 open
  stations reporting a fuel shows no price for it.
- **The hour: 14:30 German time on weekdays,** chosen 2026-12-08 by the owner: a daytime price,
  neither the night's high nor the evening's low. The release job (`scripts/release-day.sh live`,
  08:30 New York) runs `pump-today` after the day's call is logged, or after it finds the runner
  logged it, so the call is never held up; then `scoreboard`, and the page goes in a pull request
  of its own, `pump-<day>`, merged once its checks pass. A run that fails pops up and leaves the
  page as it was; it never fails the call's run. The key is read from `.env` for that one command.
- **On the page:** a table, one row a place, the day's time read in German time, and the line
  "Prices: Tankerkönig (CC BY 4.0), from the Market Transparency Unit for Fuels", linked to
  tankerkoenig.de; beside it the latest Bulletin week's national average from `de_pump.csv`, named
  as that, so a reader sees the sample and the whole country side by side. The page checks the
  time read when it is opened: older than four days, the table is not shown, so Friday's prices
  stay up over the weekend, dated, and a week the laptop missed hides them.

## The rule, fixed before anything is measured

Written 2026-12-08. Nothing is graded: this step shows prices, it does not predict them.

- **The bar for correctness:** each place's median equals, to the cent, the median computed by
  hand from the same saved reply; every price shown is one a station reported.
- **Expected outcome:** five places, each with at least 10 open stations per fuel at 14:30 German
  time; the five medians within 10 cents a litre of the Bulletin's latest
  national average for E5 and diesel (the Bulletin reads a whole Monday, so the gap is a check of
  sense, not a test).
- **If it differs,** the evidence says so, and a place short of stations is shown without a price.

## The steps

| # | Step | Done when |
| --- | --- | --- |
| 1 | The command and the page | Tests with a saved-shaped reply: the median over open stations, closed ones and missing prices left out; fewer than 10 gives no price; the requests 61 s apart (a fake clock); the key absent from every written file; the page's table under Germany and All, hidden when the time read is more than four days old, with the credit line. `fortuneteller pump-today` run once live: its saved replies (key removed), the CSV, and each median recomputed by hand from the replies in the evidence, `docs/steps/germany-pump-today.txt`. `scripts/release-day.sh live` runs it after the call, then `scoreboard`, in a `pump-<day>` pull request; `bash -n` and a dry run with a fake `fortuneteller` show the order and that a failing `pump-today` leaves the call's run passing. At 390, 720 and 1280 px, light and dark, no overflow; a fresh no-finance reader says what the table shows and that it is a sample; the owner approves the words. Status, changelog and roadmap in the same change; the installed job reloaded after merging. |

## How you know it is right

- **A closed station's old price.** The test with a closed station, and the hand median.
- **The key leaked.** The test greps every written file for the key.
- **A stale table.** The test with a time read five days old, and one three days old still shown.
- **The call held up.** The dry run's order: the call logged before the first request.

## What this step does not do

- No history from Tankerkönig (its archive needs a separate account and is non-commercial).
- No forecast, no comparison over time, no other places or fuels.

## Technical details

- `sources.py`: `fetch_tankerkoenig(lat, lng, rad, key)`. `study.py`: `PUMP_PLACES`,
  `place_prices(reply)`. `__main__.py`: `pump-today`, and `scoreboard` reading the CSV.
  `predicts.html`: the table. `scripts/release-day.sh`: the live step's extra commands.
- `tests/test_germany_pump_today.py`.
