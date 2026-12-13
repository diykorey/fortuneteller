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
- **Why.** The news guesser picks its own sources by web search. Of its 110 `news-1` guesses to
  2026-12-02 (1 graded), the links most cited were fxstreet.com (10), cnbc.com (6) and
  investinglive.com (5), with sites such as journalarta.com and unbiasedheadlines.com (3 each).
  These counts and the feeds' are printed in [the spec's evidence](bloomberg-headlines-spec.txt),
  with the script. A fixed list from a
  leading newsroom gives every evening the same well-chosen start.
- **The prompt:** "Bloomberg's headlines of the last 24 hours": each feed item whose time
  (`pubDate`, in GMT) is within the 24 hours before the job asks, as a line of feed, time, title,
  summary and link, the newest first; then the rule that the guesser may search beyond them and that a guess's
  `source` is a free report of the same news where one exists, a Bloomberg link only where none
  does, as Bloomberg's pages are paywalled for readers.
- **The feeds kept:** each evening's three replies are saved as they came, in
  `data/bloomberg/YYYY-MM-DD-<feed>.rss` (New York's date), on this machine only: Bloomberg's
  text is not republished.
- **A feed that fails** is named on stderr and the evening goes on without it; with none, the
  prompt says "(no headlines today)" and the guesser searches as now.
- **Kept apart:** `news-2` from the first evening with the headlines, in the ledger's `prompt`
  column, which keeps each guess's version; this spec's step 3 counts each version's grades from
  it. `news-1` stops that evening, so the two cover different weeks and markets.

## The rule, fixed before anything is measured

Written 2026-12-02. This step measures nothing at first; the comparison waits for grades.
*Amended 2026-12-02, before anything was measured, with the spec's goldfish review:* "1 in 3"
became a third rounded up, with *rests on* defined; the test was named (Fisher's exact) with its
expected outcome; the 24 hours, the kept feeds and the first week's shortfall were written in;
the gap the test needs became about 30 points, computed in the spec's evidence.

- **Expected outcome, first week:** of the guesses kept with prompt `news-2` in its first five
  evenings (hand-made rows left out), at least a third, rounded up, rest on a Bloomberg item of
  that evening's saved feeds. *Rests on* means the guess's event is the item's: its `source`
  links the item, or its reasoning names the item's event (the same company, country or figure,
  and the same news). Each is listed beside its item, so a reader can check it; a guess that names
  an item's event only in passing still counts, a limit of this check. And no `source` is a
  bloomberg.com link where a search for the item's headline finds the same news free elsewhere,
  each Bloomberg link searched by hand.
- **If the first week falls short,** Results says so with the counts; the prompt is not changed
  within this step, and rewording it is a step of its own.
- **The comparison, later:** once `news-1` and `news-2` each have 30 graded guesses (*came true*
  or *did not*), their shares that came true are printed with their counts, and Fisher's exact
  test, two-sided, gives the p. Expected, written first: no difference called (p ≥ 0.05). At 30
  each, only a gap of about 30 points (15 of 30 against 24, p 0.029; against 23, p 0.060) would reach p < 0.05, and the two versions differ in
  weeks and markets as well as headlines, so even a called difference is not put down to
  Bloomberg alone. Grading takes weeks to a year, as the guesses' spans do; until then Results
  says how many are graded.

## What this step does not do

- It does not read article pages, or any feed but these three.
- It does not change the grounded guesser, the grading, or the five a day ([step 70](five-a-day.md)).

## The steps

| # | Step | Done when |
| --- | --- | --- |
| 1 | The headlines in the prompt | Tests: a feed shaped as Bloomberg's (*amended 2026-12-02, with the build:* not a saved real one, which would republish Bloomberg's text) gives one line per item within the 24 hours, each with feed, time, title, summary and link, as many lines as such items, newest first; a failed feed left out and named; none at all gives "(no headlines today)"; a guess made from then on carries `news-2`. The prompt built from the feeds fetched that minute, counted in the evidence against the items in the window counted apart, and five of its lines checked against their items (*amended 2026-12-02, at results:* not printed, as that would republish Bloomberg's text). |
| 2 | The first week | The first five evenings' `news-2` guesses counted against the expected outcome, each Bloomberg-based one listed beside its item, and each Bloomberg link with its search. |
| 3 | The comparison | When both versions have 30 graded guesses: the shares, the counts and Fisher's p, against the expected outcome. |

## Results

**Step 2, 2026-12-13: done; the headlines part met, the link part missed.** Read on 2026-12-13
over the first five evenings, 2026-12-02 to 2026-12-06. The judgements are in
[`bloomberg-headlines-week1.csv`](bloomberg-headlines-week1.csv), one row a guess with the item it
rests on and the words of its reasoning that name it. The check is in
[`bloomberg-headlines-step2.txt`](bloomberg-headlines-step2.txt), with its script.

- **The first part, met: 44 of 52 rest on a Bloomberg item, against a bar of 18.** That is a
  third of 52, rounded up. 9 rest on one by their `source` and 35 by their reasoning; 8 rest on
  none. `bb_week_check.py` (part 1) prints the counts. For every row it checks four things, with
  0 faults:
  - the market is the ledger's;
  - the item is in that evening's saved feeds;
  - a `source` row's source is the item's link;
  - a reasoning row's words are in the guess's reasoning, word for word.
- **The limit the rule names, seen:** 10 of the 35 by reasoning rest on one of three items about
  the US jobs report of 2026-12-04, the week's widest news (part 1 counts the rows per item: 2, 6
  and 2). Without them it is 34 of 52, still over 18. A match is by words: it shows that a guess
  names an item's event, not that the guess started from it.
- **The second part, missed: 9 sources are bloomberg.com links, 7 distinct.** Each item's
  headline was searched on 2026-12-13 (part 2). For 6 of the 7 links, covering 8 sources, the
  search found a free report of the same news, four under the same headline, such as
  swissinfo.ch for Swiss inflation. The seventh, a video interview with one senator about
  Nvidia's chief, matched only in part: free reports cover the hearing, not the interview. The
  search ran days later, so a free report may not have been up on the evening; the dated ones
  in part 2 were.
- **The prompt is not changed here,** as the rule says. Rewording the link rule would be a step
  of its own.
- **Graded so far** (part 3): `news-2` none of 107; `news-1` 5 of 110 (2 came true, 3 did not).
  Step 3 waits for 30 graded in each.
- **What it means in plain words:** in its first week, 44 of the evening guesser's 52 guesses
  named a story from that evening's Bloomberg headlines, 10 of them the same jobs report. But 9
  times it gave a Bloomberg link, which readers cannot open without paying. For 8 of those 9 a
  free report of the same news turned up when searched a week later.

**Step 1, 2026-12-02: done; the headlines are in the prompt, one line per item of the 24 hours.**
Everything below is in [`bloomberg-headlines-step1.txt`](bloomberg-headlines-step1.txt), with
its scripts. Bloomberg's text itself, the saved replies and the prompt lines, stays on this
machine, so the counts below can be rerun only here.

- **The prompt, counted, met:** `cli.bloomberg_headlines` for 2026-12-02 17:17:27 GMT gave 41
  lines (evidence part 1); `python3 -I bb_window.py <saved replies> 2026-12-02T17:17:27+00:00`,
  apart from the code, counts 41 items within the 24 hours (Markets 19 of 20, Economics 19 of
  20, Businessweek 3 of 4). `bb_spot.py` checks five lines at random against their items: time
  and title match in all five; summary and link were not compared.
- **Not printed, amended:** the prompt itself is not in the evidence, as printing it would
  republish Bloomberg's text; the count and the five lines stand in for it.
- **A fault found by the count:** the first build of the same minute gave 47 lines, as summaries
  holding line breaks split over lines (seen in that build's output, not kept). The parser now
  folds each text onto one line, and a test holds such a summary.
- **Tests, met:** a feed shaped as Bloomberg's gives one line per item of the 24 hours, newest
  first, with feed, time, title, summary and link; a failed feed is left out and named; none at
  all gives "(no headlines today)"; a guess kept under the evening's version carries `news-2`.
  In every other test the feeds are refused, as the calendars are. `uv run pytest` on the three
  guess test files after the fix: 88 passed; the whole suite after the fix: in the evidence, part 4.
- **Graded so far:** `news-2` has none; `news-1` has 1 of 110 (the spec's evidence).
- **What it means in plain words:** the code is built and tested, and one prompt was built from
  the real feeds. The evening job runs it from the first evening after this merges; step 2
  reads those first five evenings.

## How you know it is right

- **The prompt, counted:** the items within the 24 hours, counted from the saved feeds by a
  script apart from the code, equal the prompt's headline lines, and five picked at random match
  by eye.
- **The first week, by hand:** each guess counted as Bloomberg-based names a story that is in
  that evening's saved feeds.

## Technical details

- **Code:** `sources.py`: `fetch_bloomberg_feed(name)` and `parse_rss_items(payload)`.
  `__main__.py`: `news_prompt` adds `{headlines}`; the news guesser's version becomes `news-2`.
  `guess_prompt.txt`: the headlines block and the link rule.
