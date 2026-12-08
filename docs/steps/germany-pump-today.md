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
`front.csv`; the weekday release job runs both at about 14:30 German time. No forecast: a fact, named
as a sample.

## The way to reach it

- **The source.** Tankerkönig's live API, its `list.php` (the stations within a radius of a
  point), with the owner's key from the main checkout's `.env` (`FT_TANKERKOENIG_API_KEY`), never
  written to the page, the repository or the evidence. Its prices are what every German station
  reports to the Federal Cartel Office's Market Transparency Unit, under CC BY 4.0 (free to reuse
  with the source credited). A reply lists stations, each with an id, name, address, `lat`, `lng`,
  `dist`, `isOpen`, and `e5`, `e10` and `diesel` in euros a litre to three decimals (1.799), or
  `null`/`false` for a fuel it does not sell; the tests' made-up replies have that shape.
- **The fuels.** Super E5 is petrol with up to 5% ethanol, the Bulletin's Euro-super 95; Super E10
  has up to 10%, usually a few cents cheaper; diesel is diesel.
- **Within Tankerkönig's terms:** at most one request a minute, a radius of at most 25 km, no
  bulk use. Five requests a day, one per place, 61 seconds apart; a radius of 5 km.
- **The places:** the centres of Berlin, Hamburg, Munich, Cologne and Frankfurt am Main, their
  coordinates fixed in `study.py` and each checked by hand against the city's own entry on
  OpenStreetMap. A 5 km circle holds a few dozen stations in each, so the figure is a sample of
  the inner city, named so on the page, not the city's price.
- **A place's price:** for each fuel on its own, the median over the open stations (`isOpen`
  true) reporting a price for it; with an even count, the mean of the two middle prices. It is
  kept to a tenth of a cent and shown to the cent, with the count of stations and the time read.
  A place with fewer than 10 such stations for a fuel shows no price for that fuel; 10 is the
  least that keeps one station from setting the figure.
- **The hour: about 14:30 German time on weekdays,** chosen 2026-12-08 by the owner: a daytime
  price, neither the night's high nor the evening's low. The laptop's release job
  (`scripts/release-day.sh live`, 08:30 New York, so 13:30 German time in the few weeks of March
  and autumn when the two clocks change on different dates) runs `pump-today` after the day's call
  is logged, or after it finds the runner (the GitHub Actions copy of the morning,
  [its spec](loop-off-the-laptop.md)) logged it, so the call is never held up; the five requests
  end some five minutes later, and each place's time read is kept and shown. Then `scoreboard`;
  the job puts the page in a pull request of its own, `pump-<day>`, and merges it itself once its
  checks pass, as the evening does its page. A run that fails shows a desktop popup and leaves the
  page as it was; it never fails the call's run. The key is read from `.env` for that one command.
- **On the page:** under the Germany and All regions of the page, a table, one row a place, the day's time read in German time, and the line
  "Prices: Tankerkönig (CC BY 4.0), from the Market Transparency Unit for Fuels", linked to
  tankerkoenig.de; beside it the latest Monday's national average with taxes from `de_pump.csv`
  (step 91's seed, in euros per 1,000 litres, divided by 1,000), dated and named as that, so a reader sees the sample and the whole country side by side. The page checks the
  time read when it is opened: older than four days, the table is not shown, so Friday's prices
  stay up over the weekend (three days to Monday's read), dated, and prices the laptop stopped
  reading for most of a week are hidden.

## The rule, fixed before anything is measured

Written 2026-12-08. Nothing is graded: this step shows prices, it does not predict them.

- **The bar for correctness:** each place's median per fuel equals, to the tenth of a cent, the
  median recomputed by a separate script from the same saved reply; every price counted is one an
  open station reported.
- **Checks of the reply itself,** which a recount of the same reply cannot make: in every place
  the E10 median is below the E5 median (E10 is the cheaper fuel); one station a place, its name,
  address and three prices, is compared by hand with Tankerkönig's own station page read within
  the hour; each place's stations lie within 5 km of its centre, the nearest in its own city.
- **Expected outcome:** five places, each with at least 10 open stations per fuel at the live run;
  each place's E5 and diesel median within 10 cents a litre of the latest Monday's Bulletin
  average with taxes (the Bulletin averages a whole Monday over all Germany, so the gap is a check
  of sense, not a test).
- **If it differs,** the evidence names each place and fuel outside it and the page still shows
  them; a place short of stations is shown without a price. A failed check of the reply itself
  stops the step until it is understood.

## The steps

| # | Step | Done when |
| --- | --- | --- |
| 1 | The command | `tests/test_germany_pump_today.py` passes, with made-up replies: the median over open stations, closed ones and `null`/`false` prices left out; an even count's mean; 9 stations for a fuel give no price and 10 give one, each fuel apart; the requests 61 s apart under a fake clock (one the test advances itself); the key absent from every written file. `fortuneteller pump-today` run once live: the five saved replies with the key removed, the CSV, the recount script's medians and `diff` against the CSV printing nothing, and the checks of the reply itself, in the evidence, `docs/steps/germany-pump-today.txt`. |
| 2 | The job | `scripts/release-day.sh live` runs `pump-today` after the call, then `scoreboard`, in a `pump-<day>` pull request merged on passing checks. `bash -n` passes; a dry run with a stand-in `fortuneteller` and `gh` prints the order (the call logged before the first request), and with a failing `pump-today` the run still exits 0 and opens no pull request. The installed job reloaded after merging, and `systemctl --user cat` showing the new script's path in the evidence. |
| 3 | The page | The table under Germany and All only, with the credit line and the Bulletin's figure; tests: shown at three days old, hidden at five. At 390, 720 and 1280 px, light and dark, no table wider than the page. A fresh reader with no finance background, given only the section, says in one sentence what the table shows and that it is a sample of five city centres; the owner approves the words, printed in full. |

Each step ends with Results, status, changelog and roadmap in the same change.

## How you know it is right

- **A closed station's old price.** The test with a closed station, and the recount.
- **E5 and E10 swapped, or a place's centre wrong.** E10 below E5 in every place; the station
  checked against Tankerkönig's page; the centres checked against OpenStreetMap.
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

*Amended 2026-12-08, before step 2 was built:* step 2's dry run is the real script run by
`tests/test_evening_prs.py` against a local origin, with `fortuneteller`, `gh`, `git push` and the
popup stood in for, so the order and the exit are asserted, not read off by eye. `job-start.sh`
always runs `release-day.sh` as it is on `origin/main`, so the installed job names no script path
to update: what is reloaded is the service, whose timeout goes from 45 to 90 minutes, and the new
step is seen working in its first run after merging, which step 3's evidence reports. An earlier
day's `pump-<day>` pull request still open is closed, so two never wait at once.

*Amended 2026-12-08, before step 3 was built:* each place's time read is kept in the CSV; the page
shows them as one range, the first to the last, "one city a minute", since the five fall within
five minutes.

## Results

Step 1, 2026-12-08: `fortuneteller pump-today` run live from 09:17 to 09:21 German time, a morning
read, not the job's 14:30 (evidence, `docs/steps/germany-pump-today.txt`, section 1).

- **The tests: pass,** 7 of 7 (section 6): the median over open stations, an even count, 9 against
  10 stations, the requests 61 s apart, the key absent from every written file.
- **The key: in no written file;** `grep -F` for it over the saved replies and the CSV finds none
  (section 1).
- **The bar for correctness: met.** The recount's fifteen medians equal the CSV's, `diff` empty
  (section 3); only open stations with a price are counted.
- **The checks of the reply itself: passed.** E10 below E5 in all five places; every station
  within 5 km and the nearest in its own city; the nearest station of each place, its name,
  address and three prices, the same on its Tankerkönig page (section 4). Berlin's and Hamburg's
  centres were moved to OpenStreetMap's before the run kept, by 0.43 and 0.05 km (section 4).
- **Expected outcome: stations met, the Bulletin's gap not.** Each place had 31 to 50 open
  stations per fuel, at least 10. But 6 of the 10 E5 and diesel medians are more than 10 cents a
  litre below the Bulletin's latest Monday, 2026-11-30, by 10.6 to 21.6 cents; all ten are below
  it (section 5). Why is not measured: the Bulletin is eight days older than the read, a whole
  Monday over all Germany, and this a morning in five city centres. As the rule says, the prices
  are shown all the same; step 3 names the Bulletin's date beside them.

Step 2, 2026-12-08: `scripts/release-day.sh live` reads the prices after the call, or after
finding the runner logged it, then writes the page into a `pump-<day>` pull request it merges once
its checks pass, closing an earlier day's still open. `bash -n` passes, and five tests run the
real script with stand-ins: the call before the first request, the key given to `pump-today`
alone, the page's pull request merged, a failing read leaving the run passing with no pull
request, no key asking nothing, and yesterday's pull request closed (evidence, section 7). The
merge is seen only against the stand-in `gh` so far; the first real run after merging is
reported with step 3. The service's timeout raised from 45 to 90 minutes and the installed
service reloaded (section 8).

Step 3, 2026-12-08: the section *German pump prices today*, first on the Studies tab under Germany
and All: a table of the five places' E5, E10 and diesel to the cent, the times read as a range,
the Commission's latest Monday for all Germany with its date, and Tankerkönig's credit (evidence,
section 9).

- **The tests: pass,** 8 of 8 (`uv run pytest -q tests/test_predicts.py -k "pump or studies"`):
  shown at three days old and hidden at five; under Germany and All only; with five places, the
  table no wider than its section and the page no wider than its frame at 390, 720 and 1280 px,
  light and dark.
- **The reader: met.** A fresh no-finance reader said what the table shows and that it is a
  sample of five city centres; its unclear points were fixed, and a second fresh reader, given
  the fixed words, answered the same four questions right.
- **The owner: approved** the words, printed in full; they are in section 9.
- **The first run by the job,** 2026-12-08 (section 10): it read the five places from 14:30 to
  14:34 German time and opened and merged its own pull request, #619, on passing checks; no
  release was due that day, so no call was logged. Every price was 3 to 25 cents above the
  morning read, and 1 of 10 E5 and diesel medians sat over 10 cents below the Bulletin, against
  6 of 10 in the morning: step 1's gap to the Bulletin changed with the hour of the read.
