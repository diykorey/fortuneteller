# The UK's Ofgem price cap

> Step 86 of the [Roadmap](../roadmap.md), the third of six domains viewers feel, chosen
> 2026-12-04 by the owner ([why](../decisions.md#2026-12-04-six-domains-viewers-feel-after-open-prices-and-china-by-the-owner)),
> split off 2026-12-06 ([why](../decisions.md#2026-12-06-fuel-and-heating-in-three-steps-by-the-owner));
> the way chosen 2026-12-06 by the owner, option B of three
> ([why](../decisions.md#2026-12-06-the-ofgem-cap-as-a-fact-and-a-guess-by-the-owner)).
> Terms are in the [Glossary](../glossary.md): *price cap*, *Ofgem*, *TTF*, *NBP*, *TDCV*,
> *Energy Price Guarantee*, *cap window*, *our guess*.

## The goal

**In plain words:** most British households pay for gas and electricity at a price no higher
than Ofgem's cap, which Ofgem sets every three months and announces about five weeks ahead. The
UK part of the predictions page shows the cap now and next, with its change, and, before each
announcement, the fortune teller's guess whether the next cap goes up or down, read from what
wholesale gas cost while Ofgem was counting. The guess is headed *Our guess*, kept before the
announcement and scored apart.

At the end: `data/seed/ofgem_cap.csv` holds every cap since the first, 1 January 2019, with its
announcement day, typical yearly bill and change, each from Ofgem's own page;
`fortuneteller ofgem` prints, for every announcement after the first, the two windows' mean gas
price, the guess the rule would have made and whether Ofgem's change went its way;
`fortuneteller ofgem --next` writes the guess for the next announcement into
`docs/predicts/ofgem-guesses.csv` once its window has closed; the page shows the cap and the
guess.

## The way to reach it

- **The obstacle: a call before the actual.** CLAUDE.md forbids calling a release before it
  lands, save an *our guess* ([step 49](our-guesses.md)): headed as a guess, kept before its
  span and scored apart. The guess here is one, with its own file and tally; it never joins the
  tested forecasts' record or the ledger of [step 50](guess-ledger.md), which grades market
  closes, not announcements.
- **The obstacle: the guess restates a formula.** Ofgem computes the cap mostly from wholesale
  gas and electricity prices over an observation window that ends before the announcement, so
  a rule reading gas over a like window should mostly be right. That is not skill and the page
  does not say it is; it says what the guess is read from. What can make it wrong: Ofgem prices
  UK gas (NBP) and electricity forwards for the cap's own months, not the Dutch front month;
  network, policy and operating costs move the cap too; Ofgem's windows differ from this rule's
  (Ofgem names its own in each announcement; they are not used, so the rule stays one line).
- **The source of the cap: Ofgem's pages**, entered by hand into the seed with each row's page
  address: period start and end, announcement day, the typical dual-fuel direct-debit yearly
  bill (gas and electricity both, paid by direct debit), and the change Ofgem states in percent. Ofgem changed its typical use (TDCV) in some
  periods; the change in percent is Ofgem's own, at the same use, so it is never computed across
  a change. The six-monthly caps to September 2022 and the quarterly ones since are all rows.
  From October 2022 to June 2023 the government's Energy Price Guarantee, not the cap, set what
  households paid; the cap was still announced, and the guess is graded on the cap.
- **The source of gas: Yahoo's `TTF=F`**, the Dutch TTF front-month future in euros a megawatt
  hour, from 2017-10-23, fetched from Yahoo's free chart address each run and not kept in the
  database, as [step 84](mortgage-after-fed.md) fetches FRED's.
  A free stand-in for NBP; a euro move against the pound is not taken out.
- **The rule.** An announcement's *cap window* is the days from the day after the previous
  announcement to 8 days before it; the first announcement's is the 91 days ending 8 days before
  it. The guess is *up* when the mean of TTF's closes in the window is above the mean in the
  previous announcement's window, otherwise *down* (an equal mean too). Means, not sums: a
  six-monthly window and a quarterly one compare as averages, whatever their lengths. It is right when Ofgem's stated change has
  its sign; an unchanged cap counts as wrong. A window with no close leaves its announcement out.
  *Always up*, the comparison, says *up* every time, so it is right on every rise.
- **Seen before this rule was written:** that the first cap (1 January 2019) was announced in
  November 2018; TTF's first close (2017-10-23) and its count, 2,297 to
  2026-12-04; that the cap went quarterly from 1 October 2022, that the latest announcement
  (2026-11-25) raises it 26% from January 2027, and that the next is due 2027-02-23, all from
  Ofgem's pages. No window mean and no other cap change was looked at.

## The rule, fixed before anything is measured

Written 2026-12-06.

- **No bar decides what is shown:** the guess is shown because it is made, headed as a guess,
  as step 49 rules. Its history is shown as what the rule would have said, never as a record.
- **The past check:** right out of graded, and beside it how many *always up* would have had
  right on the same rows. Better than a coin if the one-sided binomial chance is below 0.01,
  which at 25 graded is 19 right or more.
- **Expected outcome,** a guess from how the cap is made, no window mean having been looked at:
  26 announcements (8 six-monthly, 18 quarterly), 25 graded; the rule right on at least 20 (80%,
  a chance of about 0.002), so better than a coin, and right on at least 3 more than *always up*.
  Each wrong one where the two windows' means differ by less than 10%.
- **The live guesses:** each graded on Ofgem's announcement; a test against a coin once 30 are
  graded, years away, a later step's.
- **If the past check is not better than a coin,** the guess is still made and shown, as step 49
  allows, with the past check beside it; whether to keep it is put to the owner.
- **If the outcome differs,** Results says so plainly and the page states what the code gives.

## The steps

| # | Step | Done when |
| --- | --- | --- |
| 1 | The history and the rule | `data/seed/ofgem_cap.csv` has every cap from 2019-01-01 to 2027-03-31, 26 rows, each row's page address an `ofgem.gov.uk` one. Every row read off its page on the day the seed is written, and read again by a fresh reader given only the 26 addresses, whose table, `diff`ed against the seed's announcement days, bills and changes, prints nothing; a page changed since is taken as read that day. Tests with made-up closes and caps: a window from the day after the previous announcement to 8 days before; the first window of 91 days; *up* when the mean rises, *down* when it falls or is equal; an unchanged cap wrong for the rule and for *always up*; a window with no close left out; `--next` refused on or after the announcement day. `fortuneteller ofgem` prints one line per announcement (day, both means, guess, Ofgem's change, right or wrong) and the totals: right, graded, *always up*'s right, the binomial chance. A recount, `ofgem_recount.py`, reads Yahoo's reply saved the same day and the seed with its own code and prints the same lines; `diff` prints nothing. The window means of three announcements checked by hand off the saved reply: the first graded (February 2019), the one of August 2022 for 2022-10-01, and the latest (2026-11-25). Evidence in `docs/steps/ofgem-cap.txt`; Results, status, changelog and roadmap in the same change. |
| 2 | The page | The UK part gains one section: the cap now and the one announced next, as Ofgem's typical yearly bill and change; the rule's past check as counts; *Our guess* for the next announcement, or the day it will be made. At 390 and 1280 px, light and dark, no overflow (in an iframe of each width, no element's right edge past the page's), shown under the United Kingdom and All only; a fresh no-finance reader, given the words, says what the guess is read from and that it is a guess; the owner approves the words, printed in full. |
| 3 | The first live guess | `fortuneteller ofgem --next` run between 2027-02-15 and 2027-02-22 writes one row (stated day, announcement day, the two means, guess) to `docs/predicts/ofgem-guesses.csv`, merged before 2027-02-23 (if Ofgem moves its day, between its window's close and the new day); a second run the same day writes nothing new; after Ofgem announces, the row's `grade` is filled and the page shows *1 guessed, 1 or 0 right*. |

## How you know it is right

- **A window that peeks.** A window reaching into the 8 days before the announcement or past it
  would read prices Ofgem had not counted; the window test and the hand check catch it.
- **A change computed across a TDCV change.** The seed carries Ofgem's own change; the hand
  check of 2024-01-01's row, beside a use change, catches a computed one.
- **The guaranteed price graded instead of the cap.** The 2022-10-01 row's hand check catches it.
- **A mis-keyed seed row.** A wrong day or a flipped change would move a window or a grade; the
  second, fresh reading of all 26 pages catches it, and the recount does not, as it reads the
  same seed.
- **A guess written after the announcement.** `--next` refuses once the announcement day has
  come; a test checks it.

## What this step does not do

- No size of the next cap, only its direction; no electricity price; no NBP.
- No call on any market, and no guess in the ledger of step 50.
- No German pump price (a later step); no store row, no `instruments.csv` row.

## Technical details

- `study.py`: `cap_windows(caps)`, `cap_guess(window, previous, ttf)`. `__main__.py`:
  `fortuneteller ofgem`, `--next` (writes the CSV). The cap seed's columns: `start, end,
  announced, typical_bill_gbp, change_pct, source`.
- `docs/predicts/ofgem-guesses.csv`: `stated` (the day it was written), `announced` (Ofgem's
  day), `window_mean`, `previous_mean`, `guess` (*up* or *down*), `change_pct` and `grade`
  (*right* or *wrong*, empty until Ofgem announces).
- `ofgem_recount.py` is kept in the evidence file, as step 85's recount is.
- `tests/test_ofgem_cap.py`. The glossary gains *price cap*, *Ofgem*, *TTF*, *NBP*, *TDCV*,
  *Energy Price Guarantee* and *cap window*; `docs/schema.md` the two CSVs (*amended
  2026-12-06:* not there, see Results).

## Results

Step 1 measured 2026-12-06 ([evidence](ofgem-cap.txt): the table by `fortuneteller ofgem`, run
on Yahoo's reply saved that day, and the caps by length, section 1; the recount by
`ofgem_recount.py`, section 2; window means and two rows' changes by hand, section 3; the seed
read twice, section 4; the tests, section 5). Step 2, the page, done 2026-12-06: the UK part's section *The UK's energy
price cap*, a fixed text in `predicts.html` shown under the United Kingdom and All: the cap now
and next, the day our guess comes and what it is read from, and the past check as counts. At 390
and 1280 px, light and dark, no overflow, hidden under the United States and Germany. Two fresh
no-finance readers each said the guess is read from wholesale gas and is a guess, not a sure
thing, and gave January's bill rightly; the gaps they named (direct debit, the two date ranges,
*a tenth*, *inside knowledge*) were fixed in the words; the owner approved the words. Step 3, the
first live guess, is not done yet.

**In plain words:** the rule says the next cap goes up when Dutch wholesale gas cost more on
average in the weeks before an announcement than in the weeks before the previous one, and down
otherwise. Over the 25 announcements from February 2019 to November 2026 it would have been right
22 times; saying *up* every time would have been right 15 times. Its three misses were rises of
the cap while gas had eased by under 10%: February 2019 (cap +10%, gas −9.2%), August 2025 (+2%,
−8.9%) and November 2025 (+0.2%, −7.6%). Six announcements came after gas moved under 10%; the
rule missed three of them.

| | Measured | Expected | Verdict |
| --- | --- | --- | --- |
| Announcements, graded | 26, 25 | 26, 25 | as expected |
| Caps by length | 7 of six months, 19 of three | 8 and 18 | **wrong**: the first cap, January to March 2019, lasted three months, so the six-monthly ones were 7 |
| Right | 22 of 25, chance 0.000078 | at least 20; below 0.01 (19 or more) is better than a coin | better than a coin; held |
| *Always up* right | 15 | at least 3 fewer than the rule | 7 fewer; held |
| Each wrong one's gas move | −9.2%, −8.9%, −7.6% | under 10% | held |

`fortuneteller ofgem` prints the counts, the chance and each line's gas move (section 1); the caps
by length come from the seed by the `awk` line printed there. The wrong count of six-monthly caps
was arithmetic in the spec, and no verdict rests on it.

- **The seed** holds the 26 caps from 2019-01-01 to 2027-03-31. The announcement day is the date
  on Ofgem's letter or summary, and the decision's publication date for the first. By hand,
  2024-01-01's +5% is Ofgem's own, against the previous cap at the new typical use (from the
  seed's bills it would be +0.3%), and 2022-10-01 is graded on the cap's +80%, not the Energy
  Price Guarantee (section 3).
- **Read twice.** *Amended 2026-12-06:* a fresh reader of the 26 documents differed from the seed
  only on the first row, whose document, a table of charges, gave no date or bill. Its source
  became Ofgem's decision of 6 November 2018, which gives both, and a second fresh reader, given
  that one address, matched the seed. So the second reading of row 1 is not the first reader's,
  as the "done when" had it (section 4).
- **The recount** equals the code's 26 lines, the 25 graded and the totals. By hand, six window
  means equal the code's, 2019-02-07's and its first 91-day window among them (sections 2 and 3).
- **The tests:** `uv run pytest -q tests/test_ofgem_cap.py`, 11 passed (section 5). They also
  refuse `--next` before its window closes, which the spec did not ask for: a guess then would
  read a window still open.
- **The next guess:** Ofgem's next announcement is due 2027-02-23. By the rule, its window runs
  from 2026-11-26 to 2027-02-15 and is compared with the last window's mean, 82.01 (section 1).
  `fortuneteller ofgem --next 2027-02-23` writes the guess on any day from 2027-02-16 to
  2027-02-22.
- *Amended 2026-12-06:* `docs/schema.md` describes the store's tables only, so the two CSVs'
  columns stay in Technical details rather than going there.
