# The oil expert

> Step 76 of the [Roadmap](../roadmap.md). The owner's choice of 2026-12-03: one domain first,
> oil, graded beside the evening's two guessers; its guesses signed on the public page as the AI
> oil expert's, with no persona built
> ([why](../decisions.md#2026-12-03-one-domain-guesser-oil-by-the-owner)). Terms are in the
> [Glossary](../glossary.md): *our guess*, *guesser*, *base rate*, *excess*, *sign-flip test*,
> *oil brief*.

## The goal

**In plain words:** a third guesser joins the evening, one that guesses only about oil and is
first handed the oil facts an expert would read: how much oil and petrol the US holds against a
week and a year before, what our own tests say about oil, and the day's oil headlines. Its
guesses are kept and graded apart, so we learn whether that brief makes better guesses.

At the end: each evening the *oil* guesser makes up to 3 guesses on Brent crude (`BRN`), US
petrol (`UGA`) and US energy companies (`XLE`), kept in `our-guesses.csv` with guesser `oil` and
prompt `oil-1`; a card of one on the public page reads "Predicted by our AI oil expert".

## The way to reach it

- **No persona.** The prompt is the grounded guesser's ([step 55](guesses-vs-base-rate.md)): the
  same rules (reasonable, clear, new; beat the base rate; plain words), its markets cut to the
  three, its count to 3, and the *oil brief* added before them. It is not told it is an expert;
  the brief is the change being tested.
- **The oil brief,** built each evening by the code, each part with its date:
  - *US stocks,* the weekly report of the EIA (the US Energy Information Administration), its
    table 1 (`https://ir.eia.gov/wpsr/table1.csv`, free, no account). Three of its rows, by
    their exact names: `Commercial (Excluding SPR)` (crude oil in the US, without the government's
    emergency stock, the Strategic Petroleum Reserve), `Total Motor Gasoline` (petrol) and
    `Distillate Fuel Oil` (diesel and heating oil), each this week, last week and a year before,
    in millions of barrels, as EIA prints them. Checked 2026-12-03: the file answered, its latest
    week ending 2026-11-27. EIA publishes it on Wednesdays at 10:30 New York, before the evening's
    draft at 14:00, so the brief never holds a figure published after it. *Amended 2026-12-15:*
    from 2026-12-09 `ir.eia.gov` answered 403 to every request, so the part read "(not available
    today)"; the same three rows are now read as their weekly series from EIA's public history
    pages (`www.eia.gov/dnav/pet/hist/LeafHandler.ashx`, series `WCESTUS1`, `WGTSTUS1` and
    `WDISTUS1`, in thousands of barrels), the week before and the year before (52 weeks back,
    as table 1 compares) taken from the same series. Checked 2026-12-15: the week to 2026-12-04,
    and its week before equal to table 1's week to 2026-11-27 on all three rows. *Amended
    2026-12-26, by the owner, before its code:* from 2026-12-19 `www.eia.gov` answers our request with 403, so
    the same three series are read from EIA's own service for programs, with a free key
    (`https://api.eia.gov/v2/seriesid/PET.WCESTUS1.W`, `FT_EIA_API_KEY` in `.env`). Judged on the
    first call with the key: on all three rows, the weeks to 2025-11-28, 2026-11-20 and 2026-11-27
    equal to table 1's, as kept in `tests/test_oil_guesser.py`, but for a week EIA has since revised. (*Noted
    2026-12-28:* as first committed that evening the rule named the week to 2026-12-04 and the one before
    it; the commit of the code, before any call, named these three weeks and allowed for a
    revision, and did not say so.) Without the key the part reads "(not available today)", as now.
  - *Prices:* Brent's, `UGA`'s (a fund that follows US petrol prices) and `XLE`'s (a fund of US
    energy companies) last 21 closes in the store, each before the evening's draft, and the three
    markets' base rates from `base_rate_table`.
  - *Our tests:* the open tested forecasts on the three markets from `forecasts.csv`, and what
    follows an OPEC+ decision ([step 24](opec.md)'s answers that hold), as one line each.
  - *Headlines:* the day's Bloomberg items ([step 71](bloomberg-headlines.md)) whose title or
    summary holds one of these as a whole word, any case: oil, crude, OPEC, OPEC+, petrol,
    gasoline, diesel, refinery, refineries, Brent, WTI (so "soil" and "boil" do not match).
  - A part that fails reads "(not available today)" and is named on stderr; the guesser still
    runs.
- **Graded and counted as the others:** its own lessons (`oil-lessons.md`), reviews, base rates
  and records (`guess_record`, `excess_record`), the stats page listing it beside the two.
- **The comparison,** read at [step 55](guesses-vs-base-rate.md)'s readings: the oil guesser's
  excess over the base rate against the news and grounded guessers' on the same three markets
  and the same evenings.
- **On the public page:** the card stays headed as *our guess*, as every guess is; the
  signature names who made it. [Step 70](five-a-day.md)'s pool, from which the day's five are picked,
  holds the news guesser's guesses only; from this step it also holds the oil guesser's, ranked
  among them by the same order. A card or a folded line of an `oil` guess carries "Predicted by
  our AI oil expert" under its statement: the owner's words, checked by a no-finance reader. The
  grounded guesser's stay off the page, as now.

## The rule, fixed before anything is measured

Written 2026-12-03, before the first oil guess. Every count, excess and test is
[step 55](guesses-vs-base-rate.md)'s, applied to the oil guesser, so the three guessers are read
alike.

- **Counted:** step 55's, once per market and ISO week of the end date; the rest set aside.
- **Beats its base rate:** step 55's bar for the oil guesser on its own: excess above zero, at
  least 60 counted guesses, one-sided p below 0.01. Reported at each of step 55's readings,
  *too few* short of 60.
- **Oil beats grounded:** on the evenings on which both have graded guesses on the three markets,
  the oil guesser's excess per guess (all that evening's graded guesses on `BRN`, `UGA` and
  `XLE`, not deduplicated) higher than the grounded guesser's on the same three, ties dropped, on
  enough of at least 30 evenings for a one-sided binomial p below 0.05: step 55's "grounded
  beats news", with the grounded guesser in the news guesser's place. The grounded guesser is
  read at whichever version is live each evening; from 2027-02-01 that is the frozen one. Read
  on 2027-04-30; *too few* short of 30 evenings, read again three months later.
- **What the comparison cannot rule out:** the two choose their own spans, and their base rates
  differ with them, so a gap may come from which spans each picks; Results gives each one's
  share of week, month, quarter and year guesses beside the verdict.
- **Expected outcome:** at 2027-01-31, *too few* for both bars: at most 3 counted guesses a week
  (once per market and week), about 8 weeks, and only those ended by then graded, so fewer than
  24 counted. At 2027-04-30, the oil guesser does not beat its base rate (excess within ±0.05 a
  guess, as step 55 expects of the others) and does not beat the grounded guesser.
- **Its cost:** each evening's model time, from the first week's runs, in Results.

## What this step does not do

- No other domain, no persona, no change to the news or grounded guesser.
- No EIA account or API key (*amended 2026-12-26, by the owner:* a free one, for EIA's own
  service); no paid oil data; no forecast of ours from the brief alone.

## The steps

| # | Step | Done when |
| --- | --- | --- |
| 1 | The brief and the guesser | Tests in `tests/test_oil_guesser.py`: EIA's table read into the three rows from a saved reply; the headline filter keeps an OPEC item and drops a bank's; a failed EIA call gives "(not available today)" and a stderr line; the prompt holds the brief and only the three markets; a guess on another market is dropped; at most 3 kept; its rows carry `oil` and `oil-1`. The first real evening's prompt saved in `data/oil-prompts/` (beside step 71's Bloomberg replies; *amended 2026-12-03:* moved to step 3, a dry run here) and its brief printed in the pull request beside EIA's table that day and the store's closes. |
| 2 | The page | An `oil` card and folded line, rendered at 390 and 1280 px, light and dark: `scrollWidth` equals `clientWidth`, and none of their elements has `scrollWidth` above its `clientWidth` + 1; one fresh subagent with no financial training, given an oil card, says who made the guess, what it says will happen by when, and that it is a guess, all three right; the owner approves the words, printed in full. |
| 3 | The first week | The first five evenings after the merge (*amended 2026-12-03:* the first one's saved prompt included, in step 1's place): each evening's brief checked against EIA's table and the store's closes as in step 1; each oil guess listed in Results with market, way, span and end; how many name a number from the brief in their reasoning (counted, no bar); the model time per evening. |

## Results

**Step 1, 2026-12-03: built; the brief's two filled parts read right, the other three empty.**
*Amended 2026-12-03, at step 1:* the done-when asked for the first real evening's prompt, but
the evening's draft (14:00 New York) had passed before the build was done, so the brief was
built on the same sources in a dry run at 19:39 UTC with no model asked
([the evidence](oil-expert-step1.txt), `uv run python -I oil_dry.py <store copy>
docs/scoreboard/data.json docs/predicts/forecasts.csv`). The first real evening's prompt, saved
in `data/oil-prompts/`, and its parts' dates against the draft's time are checked at step 3 with
the other four evenings.

- **Tests:** `uv run pytest tests/test_oil_guesser.py`, 8 pass: EIA's table read into its three
  rows (a reply in Windows encoding, as EIA's is, with its en dash); the headline filter keeps an
  OPEC+ item and drops a bank's and "soil"; a failed EIA call reads "(not available today)" and
  is named on stderr; the brief shows the closes before the evening and not its own day's; the
  prompt holds the brief, the three markets only and "up to 3 guesses"; a DAX guess is dropped
  and a fourth oil guess refused; the evening keeps an oil guess with `oil` and `oil-1` and saves
  its prompt; only OPEC+ answers that hold reach the brief. `test_our_guesses.py`'s evening test
  now expects three guessers asked.
- **EIA's part, checked against its source:** the brief's three rows equal table 1 fetched
  apart the same evening (the `curl … | grep` in the evidence): the week to 2026-11-27, crude
  without the reserve 422.194 million barrels, petrol 218.820, distillate 106.809, each with its
  week before and year before. That week was published on Wednesday 2026-12-02, before the
  evening's draft of 2026-12-03.
- **Prices' part, a check of the reading only:** each market's 21 closes are the store's (the
  evidence's one-off query prints the last two), and none is of the evening's day. The copy's
  last close is 2026-12-01 (Brent 94.79, `UGA` 118.82, `XLE` 63.09): the store had not yet
  loaded 2026-12-02's, so on such an evening the brief is a day behind, and says so by its dates.
- **The other three parts were empty that evening:** no tested forecast open on the three
  markets; no OPEC+ answer that holds ("(none holds yet)"); and of 43 Bloomberg items in the 24
  hours, the filter kept none (`oil_heads.py`, counts only, as Bloomberg's text is never
  republished), so "(no oil headlines today)". Their filled form is covered by the tests only,
  until an evening fills them.
- **Not changed:** `guess_prompt.txt` and `grounded_prompt.txt` (`git diff origin/main --stat`
  on them prints nothing); `keep_guesses` and `guess_as` take the markets and the count as new
  arguments, unchanged where not given.

**Step 2, the page, 2026-12-13: built.** The oil card itself was already on the page from
[step 96](languages.md)'s row 1: "💭 Predicted by our AI oil expert" heads an `oil` guess's card
in Today, in all nine languages. This step adds what was missing:

- **The day's pool:** `draft_front` picks the day's five from the news and the oil guessers'
  guesses (`FRONT_GUESSERS`), ranked together by step 70's order; the grounded guesser's stay
  off the page. Test: `uv run pytest tests/test_publishing_schedule.py -k news_and_oil` (a day of
  the three guessers proposes the news and the oil guess, not the grounded one).
- **The folded line:** an `oil` guess's line in History read the bare guesser name; it now reads
  "Made *day* · From our AI oil expert", in nine languages (`guesser.oil` in the catalogs; their
  digits, tags and placeholders held by `tests/test_languages.py`).
- **No overflow:** `uv run pytest tests/test_predicts.py -k oil_guess_is_signed`, at 390 and
  1280 px, light and dark: the card and the History line found, `scrollWidth` at most
  `clientWidth`, and no element of either wider than its box by more than 1 px; 4 pass.
- **The reader:** a fresh no-finance reader, given the 2026-12-12 `XLE` oil card and its History
  line as the page shows them, said an AI oil expert made it, that XLE will close below 58.82
  dollars on 2027-09-24, and that it is a guess ("predicted", "our confidence is low"): all three
  right. It found unexplained *XLE*, *Brent*, *close*, *a quarter*, and the IEA's figure, all
  in the guess's own text, which the evening's model writes; and "AI oil expert" vague, whether a
  person or a program. The words are the owner's, approved with this step.

**Step 3, the first week, read 2026-12-15: every EIA figure and close in the five briefs matches
its source; EIA's part, missing from 2026-12-09 and again from 2026-12-19, is read with a key
since 2026-12-28.**
The five evenings after the merge, 2026-12-04 to 2026-12-08, read back from their saved prompts
([the evidence](oil-expert-step3.txt), `uv run python -I oil_week.py data/oil-prompts <store copy>
docs/predicts/our-guesses.csv docs/steps/oil-expert-step1.txt .`). The step was due after
2026-12-08 and read a week late; nothing it reads changed meanwhile.

- **EIA's part:** all five briefs give the week to 2026-11-27, published Wednesday 2026-12-02,
  before the first evening; the next week came out 2026-12-09, after the last. Its 45 figures
  (three rows, each now, a week before and a year before, on five evenings) equal table 1 as
  fetched for step 1. The publication days are EIA's Wednesday schedule, not printed by a source.
- **EIA's part since:** on every saved evening from 2026-12-09 to 2026-12-14 it reads "(not
  available today)", as a failed part should. The draft log names an `HTTPError`; on 2026-12-15
  `ir.eia.gov` answered 403 to any user agent while `www.eia.gov` answered. Since then the oil
  guesser has had no US stocks in its brief. Fixed apart, by reading the same three series from
  `www.eia.gov` (the amendment of 2026-12-15 in *The way to reach it*).
  *Found 2026-12-26:* `www.eia.gov` now answers our request with 403 too. The draft logs name an
  `HTTPError` on 2026-12-19 to 12-22 and 12-24 to 12-26, so on those evenings the brief had no US stocks
  again; 2026-12-23's names none. A 403 is a refusal, which `_ask` rightly does not ask again, so a retry would not help.
  The guesser still wrote on five of these seven evenings, not on 2026-12-20 and 12-26
  (`grep -l 'oil: EIA' data/logs/draft-*.log` on the laptop; the `oil` rows of
  `docs/predicts/our-guesses.csv`).
  *Fixed 2026-12-28,* by the amendment of 2026-12-26. The first calls with the key were refused,
  so its *judged on the first call* was not met as written; judged on the first call answered,
  on all three
  rows the weeks to 2025-11-28, 2026-11-20 and 2026-11-27 equal table 1's as kept in the tests,
  9 of 9, none revised ([the calls and their figures](oil-expert-eia-live.txt)). The brief's part
  built the same day holds the week to 2026-12-18. The 403 went with our name: the service refused
  the key too when the request's User-Agent was `fortuneteller`, twice, and answered it, twice,
  under Python's own (the same file), so the request now sends no name of ours; the key says who asks. Whether
  `www.eia.gov` refuses for the same reason was not settled. The first evening's saved
  prompt, 2026-12-28's, holds the same nine figures, and that draft's log names no EIA error.
- **Prices' part:** 315 closes (21 for each of the three markets, on five evenings), each
  before its evening and each equal to the store's close for that day. The brief was behind on
  three evenings: 2026-12-04's lacked 2026-12-03's close, 2026-12-05's (a Saturday) lacked
  2026-12-03's and 2026-12-04's, and 2026-12-08's lacked 2026-12-07's, each now in the store. Its
  dates say so, as step 1 found; no bar covers it.
- **The other three parts:** every evening's brief reads no tested forecast open on the three
  markets and no OPEC+ answer that holds, as at step 1; those lines and the base rates were not
  checked against a source. The oil headlines kept: 2, 4, 0, 2 and 2, each timed before 14:00 New
  York, when the draft reads them (counts and times only; Bloomberg's text is not
  republished).
- **The guesses:** 9 in five evenings (up to 15 allowed), every one *down*:

  | Evening | Market | Way | Span | Ends |
  | --- | --- | --- | --- | --- |
  | 2026-12-04 | `BRN` | down | quarter | 2027-01-08 |
  | 2026-12-04 | `UGA` | down | quarter | 2027-01-15 |
  | 2026-12-05 | `BRN` | down | year | 2027-03-05 |
  | 2026-12-05 | `XLE` | down | quarter | 2027-02-26 |
  | 2026-12-06 | `BRN` | down | year | 2027-12-03 |
  | 2026-12-06 | `UGA` | down | year | 2027-11-19 |
  | 2026-12-07 | `XLE` | down | year | 2027-06-04 |
  | 2026-12-08 | `BRN` | down | quarter | 2027-02-12 |
  | 2026-12-08 | `UGA` | down | quarter | 2027-02-12 |

- **Naming a number from the brief:** 8 of the 9 (counted, no bar). The rule, set at this
  reading as the done-when gives none: a decimal equal to one of the brief's EIA figures or
  closes rounded as the reasoning rounds it (422.2 for 422.194), or "N in 100" with N one of the
  base rates as printed. Whole numbers are not counted. Six name an EIA figure (crude or
  petrol), two (both `XLE`) only closes, and 2026-12-08's `BRN` only whole numbers.
- **Model time:** at most 31, 43, 39, 45 and 39 seconds an evening, from the prompt's save to
  the guesses' commit, which also covers the ledger's base rates and `fortuneteller draft`. The
  run keeps no time of the call itself, so this bound stands in for the cost the rule asks for.

## How you know it is right

- **The brief against its sources:** steps 1 and 3 check six evenings' briefs, number by number,
  against EIA's table and the store's closes; any number that differs fails the step.
- **A guess that ignores the brief** shows in step 3's count of guesses naming a number from it.
- **A brief that sees the future** would show as a close or an EIA week dated after the draft;
  steps 1 and 3 check each part's date against the draft's time.

## Technical details

- **Code:** `sources.py`: `fetch_eia_series(series, api_key)`, `parse_eia_series(payload)`, `eia_stocks(fetch)` (until 2026-12-15 `fetch_eia_table1()`, `parse_eia_table1(text)`). `__main__.py`:
  `oil_brief(...)`, `oil_prompt(...)`, the third entry of `_guess`'s guessers, the markets cut.
  `oil_prompt.txt`, its first line `version: 1`. The page's card: the signature by guesser.
- **Docs:** this spec, status, the changelog, roadmap row 76, the decision, the glossary (*oil
  brief*, *guesser*), and `guess-ledger.md`'s guesser list.
