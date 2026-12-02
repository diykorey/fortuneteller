# Bloomberg's headlines for the news guesser

> Step 71 of the [Roadmap](../roadmap.md). The owner's choice of 2026-12-02
> ([why](../decisions.md#2026-12-02-bloombergs-headlines-for-the-evenings-guesses-by-the-owner)).
> Terms are in the [Glossary](../glossary.md): *news guesser*, *our guess*, *RSS feed*.

## The goal

**In plain words:** each evening the news guesser starts from Bloomberg's headlines of the day,
one of the world's leading sources of business news, before searching the web on its own.

At the end: the news guesser's prompt holds the day's items of three Bloomberg RSS feeds
(Markets, Economics, Businessweek), each its title, summary, link and time. Its guesses are kept
as prompt version `news-2`, so their record stays apart from `news-1`'s.

## The way to reach it

- **What Bloomberg gives free.** On 2026-12-02 `https://feeds.bloomberg.com/{markets,economics,
  businessweek}/news.rss` answered (redirected to `www.bloomberg.com/feeds/…`) with 20, 20 and 3
  items, each a headline and a one- or two-line summary, from that day and the day before.
  Bloomberg's `robots.txt` does not bar them. Its articles are paywalled; the step reads only the
  feeds, never an article page.
- **Why.** The news guesser picks its own sources by web search. Of its 110 guesses to
  2026-12-02, the links most cited were fxstreet.com (10), cnbc.com (7) and investinglive.com
  (5), with sites such as journalarta.com and unbiasedheadlines.com (3 each). A fixed list from a
  leading newsroom gives every evening the same well-chosen start.
- **The prompt:** "Bloomberg's headlines of the last 24 hours" listed under today's date, the
  newest first; then the rule that the guesser may search beyond them and that a guess's
  `source` is a free report of the same news where one exists, a Bloomberg link only where none
  does, as Bloomberg's pages are paywalled for readers.
- **A feed that fails** is named on stderr and the evening goes on without it; with none, the
  prompt says "(no headlines today)" and the guesser searches as now.
- **Kept apart:** `news-2` from the first evening with the headlines, in the ledger's `prompt`
  column, which keeps each guess's version; step 3 counts each version's grades from it.

## The rule, fixed before anything is measured

Written 2026-12-02. This step measures nothing at first; the comparison waits for grades.

- **Expected outcome, first week:** of the news guesses stated in the first five evenings under
  `news-2`, at least 1 in 3 rests on a story among that evening's Bloomberg items (its reasoning
  or link names it), and no `source` is a bloomberg.com link where the same news was free
  elsewhere (checked by hand on each Bloomberg link).
- **The comparison, later:** once `news-1` and `news-2` each have 30 graded guesses, their shares
  that came true are printed side by side with their counts; a difference is called only where a
  two-sided test on the counts gives p < 0.05. Until then Results says how many are graded.

## What this step does not do

- It does not read article pages, or any feed but these three.
- It does not change the grounded guesser, the grading, or the five a day ([step 70](five-a-day.md)).

## The steps

| # | Step | Done when |
| --- | --- | --- |
| 1 | The headlines in the prompt | Tests: three feeds parsed into lines, the last 24 hours only, newest first; a failed feed left out and named; none at all gives "(no headlines today)"; a guess made from then on carries `news-2`. The prompt of 2026-12-03, printed in the evidence. |
| 2 | The first week | The first five evenings' news guesses counted against the expected outcome, each Bloomberg-based one named. |
| 3 | The comparison | When both versions have 30 graded guesses: the rule above, printed. |

## How you know it is right

- **The prompt, by eye:** the printed prompt's headlines match the feeds fetched the same minute,
  saved beside the evidence.
- **The first week, by hand:** each guess counted as Bloomberg-based names a story that is in
  that evening's saved feeds.

## Technical details

- **Code:** `sources.py`: `fetch_bloomberg_feed(name)` and `parse_rss_items(payload)`.
  `__main__.py`: `news_prompt` adds `{headlines}`; the news guesser's version becomes `news-2`.
  `guess_prompt.txt`: the headlines block and the link rule.
