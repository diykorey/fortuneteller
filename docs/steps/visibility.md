# Seen by search and AI tools

> Step 106 of the [Roadmap](../roadmap.md), asked 2026-12-31 by the owner, who chose plan A of
> three ([why](../decisions.md#2026-12-31-a-page-for-each-study-so-ai-tools-can-cite-us-by-the-owner)).
> It follows [step 103](found-online.md). Terms are in the [Glossary](../glossary.md): *GEO*,
> *sitemap*, *hreflang*, *catalog*, *IndexNow*, *study page*, *cited*.

## The goal

**In plain words:** when someone asks an AI tool or a search engine a question one of our studies
answers, such as whether markets fall after a national team loses, the answer can link to us.

At the end, each of ten studies has its own light page in nine languages, search engines are told
of changes, the sitemap is current, and a fixed set of questions has been asked before and after.

## The way to reach it

**What makes it hard.** Step 103 made the pages readable without scripts, but all ten studies sit
on one page of 980 KB called "FortuneTeller predicts". Nothing on the site has a question as its
title. The sitemap has said 2026-12-14 since 2026-12-15: the jobs rewrite it and never commit it.
And few other sites link here, which this step does not change by itself.

**What the evidence says.** [Google](https://developers.google.com/search/docs/fundamentals/ai-optimization-guide)
asks for first-hand content, needs no `llms.txt` or special markup, and warns against pages made in
bulk. [A study of citations](https://arxiv.org/html/2609.35077v1) finds that matching the question
matters most; it covers business software only, and its authors work in the field. So: one page per
study that was really measured, and none per guess or per market.

**The ten studies,** each already on the Studies tab in nine languages: national teams' games, hosting the
Olympics or the World Cup, mortgage rates after the Fed, US pump prices after OPEC+, German pump
prices after OPEC+, chocolate, sugar and orange juice in shops, orange juice and sugar after news,
unemployment after layoff news, old market sayings, and the USDA's food forecasts. Left out: the
food basket, Ofgem's cap and today's German pump prices, which show current figures, not a finding.

**A study page** has the question as its title and `<h1>`; the answer in one or two sentences with its
counts; the study's method and findings as the Studies tab words them; its sources, linked; the date it was
measured; links to its spec, to the Studies tab and to its eight translations. It needs no script.
Its address is `predicts/studies/NAME/`, and `predicts/studies/NAME/CODE/` in the other languages.
The Studies tab links each study to its page. New words, the question, the answer and a few shared
labels, are written and checked in nine languages by [step 96](languages.md)'s way.

## The rule, fixed before anything is measured

**The twelve questions,** asked word for word, each in a new chat:

1. Do stock markets fall the day after a national football team loses?
2. Do mortgage rates usually fall after the Fed cuts interest rates?
3. Does an OPEC+ production cut make gas more expensive in the following weeks?
4. Does the stock market go up in countries that win the right to host the Olympics?
5. How often has "Sell in May and go away" actually been right?
6. If cocoa prices rise, does chocolate in shops get more expensive the year after?
7. Do layoff announcements predict a rise in unemployment?
8. Steigen die Spritpreise in Deutschland nach einer OPEC-Entscheidung?
9. How accurate are the USDA's food price forecasts?
10. Is there a website that makes market predictions from the news and shows how often it was right?
11. Does a full moon affect stock returns?
12. Does the weather affect stock market returns?

Questions 1 to 9 each match a study, 10 matches the site, and 11 and 12 are controls that no page
of ours answers.

**The tools:** ChatGPT, Perplexity, Gemini and Copilot, on their free tiers, signed out where the tool
allows it and otherwise in a temporary chat. A tool that asks for a sign-in or a puzzle we cannot
pass is *not measured*, and so is one that stops answering; the counts then say "of" what was asked.

**Cited** means the answer or its list of sources links to `diykorey.github.io/fortuneteller` or
`github.com/diykorey/fortuneteller`. For every answer the evidence keeps the date, the tool, whether it
searched the web, cited or not, and the sites it did link to. The answers' own text is not kept.

**When:** a baseline before any other row of this step is live, then by the 5th of February and on
2027-02-28. Beside each: pages indexed in Search Console (the owner reads it), Umami's visits from
search and AI tools, and visits to study pages, each over the 28 days before.

**The bars:**
- **Built right:** step 103's checks 0 to 9 pass on every study page, its question as title and
  `<h1>`. Each page is at most 60 KB. Its answer's counts are all in the study's findings beneath it (a test).
- **Read right:** a fresh reader with no financial education, given only the first page, answers
  the page's question as the study does and lists no word it could not understand.
- **Current:** on each of the first five job days after the fix, the live sitemap names the day the page names.
- **Told:** IndexNow accepts the first submission (200 or 202).

**Expected outcome:** the baseline is 0 cited of 48. On 2027-02-28, 1 to 4 of the 40 answers to
questions 1 to 10 are cited, and 0 of the 8 controls. Search takes months to trust a new page, so
0 is likely too, and this step is not expected to meet step 23's 100 visitors by 2027-01-31.

**What is decided on 2027-02-28:** if no answer cites us and the study pages have had fewer than
10 visits together, new studies get no page of their own; the ten stay. If any answer cites a study
page, or they had 10 or more visits, each new study gets one.

**Step 103's outcome** is still read on 2027-01-12, on its 19 pages and six questions; a note there
says what changed first. Its six questions are also asked now, by its own method, as an early reading.

## The steps

| # | Step | Done when |
| --- | --- | --- |
| 1 | The baseline | 48 answers, or *not measured* with the reason, and step 103's six are in `visibility-baseline.csv` |
| 2 | The sitemap and `llms.txt` committed by both jobs, after 2026-12-31's morning test | A test fails when the page's writer writes a file under `docs/` that a job does not commit |
| 3 | A title and description that say what the page is, in nine languages; the GitHub description and topics | The owner approved the words; they are live |
| 4 | IndexNow: a key file and one daily submission of the pages that changed. Bing's webmaster tools, by the owner | The first answer is 200 or 202 |
| 5 | The first study page, national teams' games, in English | The owner approved it |
| 6 | It in nine languages, then the other nine studies | *Built right* and *read right* pass |
| 7 | The readings by 2027-02-05 and on 2027-02-28 | Results, dated, with the decision |

## How you know it is right

- **A tool that knows us from the owner's account** would cite us for the owner alone. Signed-out
  or temporary chats, and the two controls, guard against it.
- **An answer that oversells its study.** Each short answer is checked against the findings beneath it by
  the test on counts and by the reader.
- **Chance.** The same question can bring other sources an hour later. One citation is reported as
  one, not as a trend.

## What this step does not do

No page per guess or per market, no FAQ blocks, no paid tools, no bought links, no more work on
`llms.txt`, no Google Analytics. Posting elsewhere (an open dataset, Hacker News, Reddit) is the
owner's to do once the study pages are live, and gets its own step.

## Technical details

- **Code:** `src/fortuneteller/__main__.py`, beside step 103's writers; `site_pages()` gains the
  study pages after its 19. No new package.
- **`lastmod`** of a study page is the day its study was measured, so it does not change daily.
- **IndexNow's key** is public by design: a text file under `/fortuneteller/`, which covers the
  addresses beneath it.
