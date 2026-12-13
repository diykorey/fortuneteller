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
  without a paywall). If there is none, the guess rests on other news or is left out.
- **The code.** `_why_not` drops a guess whose `source` host is bloomberg.com or a subdomain of
  it, with the reason "a paywalled source". The headlines stay in the prompt; only the link
  changes.
- **The record.** A guess dropped for any reason is printed on stderr today, and the job keeps no
  log. From this step on, the guess command also appends the evening's dropped lines to
  `data/guesses/dropped-YYYY-MM-DD.txt`, using New York's date, on this machine only, as step 71
  keeps the feeds.
- **Kept apart:** `news-3` starts from the first evening after this merges, in the ledger's
  `prompt` column. Step 71's comparison of `news-1` and `news-2` is untouched: `news-2` already
  has 107 guesses waiting for grades.

## The rule, fixed before anything is measured

Written 2026-12-13.

- **Kept, the bar:** in the first five evenings of `news-3`, 0 kept guesses have a bloomberg.com
  `source`. The code makes this so; the check shows that the code ran on real evenings.
- **Dropped, expected outcome:** guesses dropped for "a paywalled source" are fewer than a tenth
  of the guesses the news guesser offered in those five evenings. An offered guess is one that
  was kept, or dropped for any reason. `news-2` linked Bloomberg in 12 of 107, about 11 in 100,
  and the firmer wording is expected to bring that down. If it does not, Results says so with
  the counts. The rule stands either way, because a dropped guess costs less than a link the
  reader cannot open.
- **The links work, by hand:** five kept `news-3` sources picked at random each open without a
  paywall or a sign-in, and each carries the news its guess's reasoning names.

## The steps

| # | Step | Done when |
| --- | --- | --- |
| 1 | The rule built | Tests pass. A guess with a `source` on bloomberg.com, on www.bloomberg.com or on feeds.bloomberg.com is dropped as "a paywalled source". A source on a host that only ends in the same letters (notbloomberg.com) is kept. The prompt holds the new rule and no longer says "only where none does". A kept guess carries `news-3`. The dropped lines of a run are appended to that evening's `dropped-` file. |
| 2 | The first five evenings | `news-3`'s first five evenings counted against the rule: kept Bloomberg sources, dropped for a paywalled source against offered, and five links opened by hand. |

## How you know it is right

- **The host, not the text:** a test where "bloomberg" appears only in the link's path
  (`https://example.com/bloomberg-says`) keeps the guess, so the rule does not drop free
  reports that merely quote Bloomberg.
- **The count from two places:** the five evenings' offered guesses, which are the kept rows in
  the ledger plus the lines in the `dropped-` files, are counted by a script apart from the code.
  For each evening, the kept count must equal the "kept" number the guess command prints into
  that file's last line.

## What this step does not do

- It does not change `news-1` or `news-2` rows already kept, nor the grounded or oil guessers,
  which are not handed Bloomberg's feeds.
- It does not check other paywalled sites; none appear in the 107 `news-2` sources. A later one
  would be added the same way.
- It does not ask the guesser a second time for a free link.

## Technical details

- **Code:** `__main__.py`: `_why_not` gains the host check with `urllib.parse.urlsplit`.
  `NEWS_PROMPT` becomes `news-3`. The guess command appends its dropped lines and the line
  "N kept, M dropped" to `data/guesses/dropped-<day>.txt`. `guess_prompt.txt`: the link rule.
- **Tests:** in the guess tests, with `# given` / `# when` / `# then`.
- **Evidence:** `free-links-step1.txt` and `free-links-step2.txt`, with their scripts.

## Results

Not yet measured.
