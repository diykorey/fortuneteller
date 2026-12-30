# Free links for the evening's guesses

> Step 101 of the [Roadmap](../roadmap.md). The owner's choice of 2026-12-13
> ([why](../decisions.md#2026-12-13-free-links-for-the-evenings-guesses-by-the-owner)).
> Terms are in the [Glossary](../glossary.md): *news guesser*, *our guess*, *paywalled*.

## The goal

**In plain words:** every guess on the page links news that a reader can open without paying.

At the end, the news guesser never keeps a guess whose `source` is a bloomberg.com link. The
prompt asks for a free report of the same news. A guess that still gives a Bloomberg link is
dropped, and the evening's dropped ones are written down on the laptop so they can be counted.
Its guesses are kept as prompt version `news-3`, apart from `news-2`'s.

## The way to reach it

- **Why.** [Step 71](bloomberg-headlines.md#results), step 2, found that 9 of the 52 guesses in
  `news-2`'s first week linked a Bloomberg article, which readers cannot open without paying.
  For 8 of the 9, a search for the headline found a free report of the same news. Over all 107
  `news-2` guesses to 2026-12-13, 12 sources are bloomberg.com links. No other paywalled site
  appears among those 107.
- **What makes it hard.** The prompt already says to give a Bloomberg link "only where none
  does" exist free, and the guesser broke that rule 9 times in 52. Wording alone is not
  enough, so a rule in the code backs it.
- **The prompt.** The Bloomberg lines are replaced by this rule: a guess's `source` must be a page
  a reader can open free. A bloomberg.com link is never kept, so the guesser must find a free
  report of the same news (a wire service, the company's or the agency's own release, a newspaper
  without a paywall). If there is none, the guess rests on other news or is left out. This
  retires the old line, "a Bloomberg link only where none does" exist free.
- **The code.** The guess command (`fortuneteller guess`, run by the evening job at 14:00 New
  York) checks each guess the model offers in `_why_not`, its list of reasons to drop one. A
  guess whose `source` host is bloomberg.com or ends in ".bloomberg.com" is dropped with the
  reason "a paywalled source". Other Bloomberg-named sites on their own domains, such as BNN
  Bloomberg in Canada, are free and are not matched. The headlines stay in the prompt; only the
  link changes.
- **The record.** A guess dropped for any reason is printed on stderr today, and the job keeps no
  log. *Amended 2026-12-13, before the build, by the owner:* the record is the job's whole
  output, not a file of the guess command's own. Each run of the evening job
  (`scripts/release-day.sh`) appends everything it printed to
  `data/logs/<step>-YYYY-MM-DD.log` in the main checkout, named for New York's date, one block a
  run. The block opens with `run draft <time in UTC>`. Among its lines, the guess command's are in
  the form it prints today: `guess: news: dropped <market> to <end>: <reason>` for each dropped
  guess, and `guess: news: N kept, M dropped`. The `languages` command's summary of calls and
  minutes is kept the same way, which step 96's row 4b could not read on 2026-12-13. The file
  stays on this machine, as step 71's feeds do. Step 2's evidence prints the guess lines in full,
  since they are our own guesses' words, so the counts can be checked there.
- **An evening** is one New York date's 14:00 draft, with every run of it on that date. The
  first evening of `news-3` is the first such date after this merges.
- **Kept apart:** `news-3` starts on that evening, in the guess ledger's
  `prompt` column. Step 71's comparison of `news-1` and `news-2` is untouched: `news-2` already
  has 107 guesses waiting for grades.

## The rule, fixed before anything is measured

Written 2026-12-13. Counted over `news-3`'s first five evenings. If an evening's draft does not
run, the next evening that does run takes its place. An **offered** guess is one the model
answered with, whether kept or dropped for any reason. `news-2`'s first five evenings kept 52.

- **Bar 1, no Bloomberg link kept:** 0 kept `news-3` guesses have a bloomberg.com `source`. The
  code makes this so, and the check shows that it ran on real evenings.
- **Bar 2, the prompt did its part:** guesses dropped as "a paywalled source" are fewer than a
  tenth of those offered. `news-2` linked Bloomberg in 12 of its 107 guesses, about 11 in 100.
  Expected: met, with about 0 to 5 dropped of about 50 to 60 offered (*amended 2026-12-13, before
  any evening, with step 1's review:* "about 50" was kept guesses, and offered ones include the
  dropped). If it is missed, Results gives the
  counts, the rule stays, and asking the model a second time for a free link becomes a question
  for the owner.
- **Bar 3, guesses not lost:** the five evenings keep at least 40 guesses, against `news-2`'s
  52. Expected: met.
- **Bar 4, no other paywall:** no kept `news-3` source is on wsj.com, ft.com, nytimes.com,
  economist.com, barrons.com or washingtonpost.com, the paywalled news sites best known for
  markets. Expected: met. Any found is named in Results, and a later step would block it the
  same way.
- **Bar 5, the links work, by hand:** five kept `news-3` sources open with no paywall and no
  sign-in. They are drawn by `random.Random(101).sample` from the sorted list of the five
  evenings' kept sources. A page fails if its article's text is not shown without an account,
  or if it does not carry the event the guess's reasoning names (the same company, country or
  figure, and the same news). One failure misses the bar. Expected: met.

## The steps

| # | Step | Done when |
| --- | --- | --- |
| 1 | The rule built | These tests pass. A guess with a `source` on bloomberg.com, on www.bloomberg.com or on feeds.bloomberg.com is dropped as "a paywalled source". A guess on notbloomberg.com, or on example.com with "bloomberg" only in the path, is kept. The prompt holds the new rule, and the words "only where none does" are not in it. A kept guess carries `news-3`. Two draft runs on one date append two blocks to that date's `draft-` log, each opening with `run draft`, the guess command's dropped and kept lines among them. |
| 2 | The first five evenings | Bars 1 to 5 each printed as met or missed with their counts, by the script in `free-links-step2.txt`. |

## How you know it is right

- **The host, not the text:** the test with "bloomberg" only in the link's path keeps the guess,
  so the rule does not drop free reports that merely quote Bloomberg.
- **Two counts that do not share code:** for each evening, step 2's script counts the kept
  `news-3` rows in the ledger, which is read apart from the guess command, and the "kept"
  numbers summed over that date's `guess: news: N kept` lines in the `draft-` log, which the guess
  command printed.
  The two must agree. A bug in the guess command's own count shows up as a difference.
- **Losing guesses shows:** Bar 3 fails if the guesser, unable to find free links, comes back
  with far fewer guesses than before, even when Bar 2 is met.

## What this step does not do

- It does not change `news-1` or `news-2` rows already kept. Nor does it change the grounded or
  oil guessers (the Glossary's *guesser*), whose prompts do not hold Bloomberg's headlines.
- It does not block other paywalled sites. None appear in the 107 `news-2` sources; Bar 4 looks
  for six of them, and a later one would be blocked the same way.
- It does not ask the guesser a second time for a free link.

## Technical details

- **Code:** `src/fortuneteller/__main__.py`: `_why_not` gains the host check with
  `urllib.parse.urlsplit`. `NEWS_PROMPT`, the version each kept news guess carries, becomes
  `news-3`. `src/fortuneteller/guess_prompt.txt`, the news guesser's prompt: the link rule.
  `scripts/release-day.sh`: its exit trap appends the run's output to the log; `data/logs/` is
  ignored by git.
- **Tests:** in `tests/test_our_guesses.py`, `tests/test_bloomberg_headlines.py` and, for the
  log, `tests/test_evening_prs.py`, with `# given` / `# when` / `# then`.
- **Evidence:** `free-links-step1.txt` and `free-links-step2.txt`, with their scripts.

## Results

**Step 2, 2026-12-30: done; Bars 1 to 4 met, Bar 5 missed.** Read over `news-3`'s first five
evenings, 2026-12-14 to 12-17 and 12-19. No draft ran on 12-18 (no log that day,
and no row in the ledger by any guesser), so 12-19 takes its place, as the rule says. The counts, the five links and the script are in
[`free-links-step2.txt`](free-links-step2.txt).

| Bar | Asked | Found | Verdict |
| --- | --- | --- | --- |
| 1, no Bloomberg link kept | 0 | 0 of 192 | met |
| 2, dropped as paywalled | under a tenth of those offered | 0 of 192 | met |
| 3, guesses not lost | at least 40 kept | 192 | met |
| 4, no other paywall | 0 on six sites | 0 | met |
| 5, five links opened by hand | all five | four | missed |

- **Bar 5's failure is not a paywall.** All five pages show their whole text with no sign-in. The
  fourth, `tradingeconomics.com/commodity/coffee`, is a price page rewritten each day. On
  2026-12-30 its entries for 2026-12-17 put coffee above 2.80 dollars a pound, the highest since
  November. The guess of 2026-12-16 says around 2.70, close to its lowest since June. So the link
  does not carry the guess's news. What the page said on 2026-12-16 was not kept; the guess may
  have rested on an old figure. Three
  guesses in the ledger have this link, two of them the grounded guesser's.
- **A smaller difference, not a failure:** the oil page says "unknown projectiles" hit the
  tankers; the guess says Iran attacked them.
- **The counts agree:** on each evening the ledger's rows equal the log's "kept", 12-19's three
  runs added up.
- **The expected outcome:** right on Bars 1 to 4, though far more were offered than the 50 to 60
  expected (192). Wrong on Bar 5.
- **The limit:** Bars 1 and 4 look for seven sites by name, and five pages were opened. Other sites
  among the 192, such as asia.nikkei.com and seekingalpha.com, may ask some readers to pay;
  they were not checked.
- **Bar 5 is judged by hand,** so the script prints its five links and the evidence file gives the
  verdict on each (*amended 2026-12-30:* the step's row asked the script for all five).
- **What it means in plain words:** the guesser keeps no Bloomberg link, and none to the six other
  paywalled sites we look for. One of five links opened led to a page that changes daily and does
  not back the guess.
  Refusing such pages would be a step of its own, the owner's choice.

**Step 1, 2026-12-13: done; the rule is built.** The tests are in
[`free-links-step1.txt`](free-links-step1.txt): 28 passed. The command at its top runs the three
test files with `-p no:randomly` and a `-k` filter by name. The filter picks this step's new tests,
the table of drop reasons it extends, and the two step 71 tests it changes. Each bullet below names
the test whose assertions show it.

- **Dropped** (`test_each_check_refuses_its_case`, four of its cases): a guess linking
  bloomberg.com, www.bloomberg.com, feeds.bloomberg.com, or the same host in capitals, as "a
  paywalled source".
- **Kept** (`test_a_free_link_that_only_names_bloomberg_is_kept`): a guess linking notbloomberg.com, BNN Bloomberg's bnnbloomberg.ca, or a free page
  with "bloomberg" only in its path or its query.
- **The prompt** (`test_the_news_prompt_holds_the_headlines_and_the_link_rule`): it holds the new
  rule, and "only where none does" is gone. A kept guess carries `news-3`
  (`test_the_news_guessers_rows_carry_news_3`).
- **The log** (`test_each_draft_run_is_kept_in_the_laptop_s_log_one_block_a_run`): in a test
  run of the real job script, with stand-ins for the commands it calls, two draft runs on one
  date leave two `run draft` blocks in that date's log, with the guess command's dropped and kept
  lines.
- **What it means in plain words:** once this is merged, the news guesser can no longer keep a
  new guess that links a Bloomberg article. Guesses kept before stay as they are. The other
  guessers are not given Bloomberg's headlines and are not changed. The evening job will also keep
  what it printed on the laptop, so a run can be read afterwards. Step 2 counts the first five
  evenings.

