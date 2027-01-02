# Seen by search and AI tools

> Step 106 of the [Roadmap](../roadmap.md), asked 2026-12-31 by the owner, who chose these
> seven rows over the quick fixes alone ([why](../decisions.md#2026-12-31-a-page-for-each-study-so-ai-tools-can-cite-us-by-the-owner)).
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
title. The sitemap has said 2026-12-14 since 2026-12-15: the two evening
jobs, the laptop's and the runner's, rewrite it and never commit it.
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
measured; links to its spec, to the Studies tab and to its eight translations. It reads without
scripts; the only one it carries is the visit counter the other pages have. Its description and
JSON-LD (`WebPage`) are its question and answer.
Its address is `predicts/studies/NAME/`, and `predicts/studies/NAME/CODE/` in the other languages.
The Studies tab links each study to its page. New words, the question, the answer and a few shared
labels, are written and checked in nine languages by [step 96](languages.md)'s way: a fact sheet,
each language written from it, each checked against it. The questions are worded for a reader, in
our own words; none is one of the twelve below copied.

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

Questions 1 to 9 each match a study (orange juice and sugar after news has none), 10 matches the site, and 11 and 12 are controls that no page
of ours answers.

**The tools:** ChatGPT, Perplexity, Gemini and Copilot, on their free tiers, signed out where the tool
allows it and otherwise in a temporary chat. A tool that asks for a sign-in or a puzzle we cannot
pass is *not measured*, and so is one that stops answering; the counts then say "of" what was asked.
The readings are compared only on the tools measured both times. The maintainer asks, and the
evidence is `docs/steps/visibility-answers.csv`, one row per answer.

*Amended 2026-12-31, during the baseline, after question 1 alone was seen on two tools (Bing and Google, neither citing us):*
Perplexity and Copilot answer nothing without a sign-in, so Bing's AI Mode (Microsoft's, signed out)
and Google's AI Mode take their places. ChatGPT is asked in temporary chats set to
*Unpersonalized* and Gemini in temporary chats, both in the owner's account, ChatGPT's a paid one;
Google's AI Mode knows the owner's account, language and country. The four are the same at every reading.

**Cited** means the answer or its list of sources links to `diykorey.github.io/fortuneteller` or
`github.com/diykorey/fortuneteller`. For every answer the evidence keeps the date, the tool, whether it
searched the web, cited or not, and the sites it did link to. The answers' own text is not kept.

**When:** a baseline before any other row of this step is live, then by the 5th of February and on
2027-02-28. Beside each: pages indexed in Search Console (the owner reads it), Umami's visits from
search and AI tools, each over the 28 days before, and all visits to study pages since the first went live.

**The bars:**
- **Built right:** step 103's checks 0 to 9 pass on every study page, its question as title and
  `<h1>` and its description its answer. Each page is at most 60 KB. Every number in its answer is in the
  findings beneath it (a test).
- **Says what the study says:** for each of the ten, a fresh checker given only the English page says
  whether the answer's direction, and what each count counts, match the findings: ten of ten.
  The other languages are checked against the English by step 96's way.
- **Read right:** for each of the ten English pages, a fresh reader with no financial education
  answers its question as the findings do. The words the reader did not understand are recorded, not a
  bar: step 103 showed the list changes from reader to reader.
- **Current:** after each of the first five weekday evenings that follow the fix, the live
  sitemap's date for `predicts/` is the live page's `data-front-day`.
- **Told:** IndexNow answers 200 or 202 on each of the first five days that something is submitted.

**Expected outcome:** the baseline is 0 cited of 48. On 2027-02-28, 1 to 4 of the 40 answers to
questions 1 to 10 are cited (of fewer, if a tool is not measured), and 0 of the 8 controls. None at
all would be a miss of this expectation, and no surprise: search takes months to trust a new page.
Study pages are expected to have had 20 to 60 visits. This step is not expected to meet
[step 23](be-seen.md)'s bar of 100 visitors in a week by 2027-01-31.

**What is decided on 2027-02-28,** if the ten pages have been live four weeks by then, and
otherwise four weeks after the last went live: new studies get a page of their own if study pages
were cited in at least 2 answers over the two readings, or had at least 20 visits since they went
live. If neither, new studies get none and the ten stay. A link to another page of ours is
recorded and does not count here.

**Step 103's outcome** is still read on 2027-01-12, on its 19 pages and six questions; a note there
says what changed first and when. Its six questions are also asked now, by its own method, as an early reading.

## The steps

| # | Step | Done when |
| --- | --- | --- |
| 1 | The baseline | 48 answers, or *not measured* with the reason, and step 103's six are in `docs/steps/visibility-answers.csv` |
| 2 | The sitemap and `llms.txt` committed by both evening jobs; merged after the runner's morning of 2026-12-31, the last day of [its test](move-to-runner.md) | A test fails when the page's writer writes a site-wide file that a job does not commit; *Current* passes |
| 3 | A title and description that say what the predictions page is, in nine languages; the GitHub description and topics | The words the owner approved are quoted in Results, and live |
| 4 | IndexNow: a key file and one daily submission of the pages that changed. Bing's webmaster tools, by the owner | *Told* passes; the owner says Bing's is set up, or that it is not wanted |
| 5 | The first study page, national teams' games, in English | It passes *says what the study says* and *read right*; the owner's yes is in the pull request |
| 6 | It in nine languages, then the other nine studies | *Built right*, *says what the study says* and *read right* pass; step 103's spec has its note |
| 7 | The readings by 2027-02-05 and on 2027-02-28 | Results, dated, with the decision |

## How you know it is right

- **A tool that knows us from the owner's account** would cite us for the owner alone. Signed-out
  or temporary chats, and the two controls, guard against it.
- **An answer that oversells its study.** Each short answer is checked against the findings beneath it by
  the test on its numbers, the checker and the reader.
- **Chance.** The same question can bring other sources an hour later. One citation is reported as
  one, not as a trend.

## What this step does not do

No page per guess or per market, no FAQ blocks, no paid tools, no bought links, no more work on
`llms.txt`, no Google Analytics. Posting elsewhere (an open dataset, Hacker News, Reddit) is the
owner's to do once the study pages are live, and gets its own step.
*Amended 2027-01-01, by the owner:* the dataset is out (Results, below), without a step of its own.

## Technical details

- **Code:** `src/fortuneteller/__main__.py`, beside step 103's writers; `site_pages()` gains the
  study pages after its 19. No new package.
- **`lastmod`** of a study page is the day its study was measured, or the day its page was last
  reworded, if later, so it does not change daily.
- **IndexNow's key** is public by design: a text file under `/fortuneteller/`, which covers the
  addresses beneath it. A page is submitted when its file changed since the last submission.

## Results

### The baseline (2026-12-31)

**In plain words:** none of the 48 answers links to us, as expected. Google has the predictions page
in all nine languages, so there it is a matter of being found but not chosen.

| Tool | Answers that showed sources | Cited, questions 1 to 10 | Cited, controls |
| --- | --- | --- | --- |
| Google's AI Mode | 12 of 12 | 0 of 10 | 0 of 2 |
| Bing's AI Mode | 12 of 12 | 0 of 10 | 0 of 2 |
| ChatGPT | 11 of 12 | 0 of 10 | 0 of 2 |
| Gemini | 8 of 12 | 0 of 10 | 0 of 2 |

- **The evidence** is [every answer's sources](visibility-answers.csv). ChatGPT and Gemini fold some
  sources behind "and one more"; those were opened only for ChatGPT's question 10, so a link to us
  behind another fold would have been missed.
- **ChatGPT's questions 1 and 2 were asked twice,** the first time before its source labels could be read.
- **Indexed:** a `site:` search on Google lists nine pages, `predicts/` in each language, and neither
  a stats page nor the scoreboard. Bing's showed an empty page, so nothing is known there.
- **Found on the way:** Google calls the site "GitHub Pages documentation" in its results.
- **Step 103's six questions,** through web search by a fresh subagent: 0 of 6, an early reading.
- **Search Console,** read 2027-01-01: nine pages indexed and one not, as of 2026-12-28; over its last 28
  days the site was shown 53 times in Google's results and clicked once.
- **Umami,** the 28 days to 2026-12-30 in UTC, read 2027-01-01 through the share link's API
  (`stats`, `metrics?type=referrer`): 45 visitors, one sent by Google and none by an AI tool.

### The words (2026-12-31)

Approved by the owner 2026-12-31. The GitHub description and topics were set the same day:

> Guesses whether prices will go up or down after the news, checks every guess, and studies what past
> events did to markets. For fun, not financial advice.

Topics: forecasting, stock-market, event-study, economics, news, open-data, python.

The predictions page's title and description, the other eight written and checked by step 96's way (three
strings of 16 rewritten once: French and Spanish had dropped *prices*, Dutch *when its time is up*):

| | Title | Description |
| --- | --- | --- |
| en | Will prices go up or down? Guesses from the news, checked \| FortuneTeller | Free guesses on whether shares, oil, food, currencies and Bitcoin will go up or down after the news, each checked when its time is up. For fun, not financial advice. |
| fr | Prix : hausse ou baisse ? Pronostics sur l'actu, vérifiés \| FortuneTeller | Actions, pétrole, denrées, monnaies, Bitcoin : hausse ou baisse après l'actu ? Prévisions gratuites, vérifiées à échéance. Pour le jeu, pas un conseil financier. |
| de | Preise rauf oder runter? News-Prognosen, nachgeprüft \| FortuneTeller | Gratis-Prognosen nach den News: Steigen oder fallen Aktien, Öl, Lebensmittel, Währungen und Bitcoin? Nach Ablauf geprüft. Nur zur Unterhaltung, keine Anlageberatung. |
| it | Prezzi su o giù? Previsioni dalle notizie, poi verificate \| FortuneTeller | Previsioni gratis dalle notizie: azioni, petrolio, cibo, valute e Bitcoin saliranno o scenderanno? Verificate a scadenza. Per gioco, non è consulenza finanziaria. |
| es | ¿Suben o bajan los precios? Pronósticos de noticias, revisados \| FortuneTeller | Predicciones gratis según las noticias: ¿suben o bajan las acciones, el petróleo, los alimentos, las monedas y Bitcoin? Al acabar el plazo, vemos si acertaron. Solo por diversión, no es consejo financiero. |
| nl | Prijzen omhoog of omlaag? Nieuwsvoorspellingen, nagekeken \| FortuneTeller | Gratis voorspellingen na het nieuws: gaan aandelen, olie, voedsel, valuta en Bitcoin omhoog of omlaag? Gecheckt zodra de tijd om is. Voor de lol, geen financieel advies. |
| zh-Hans | 价格会涨还是会跌？看新闻做预测，事后逐条核对 \| FortuneTeller | 免费预测股票、石油、食品、各国货币和Bitcoin的价格会涨还是会跌。每条预测都根据新闻做出，到期后核对是否猜对。仅供娱乐，不构成投资建议。 |
| ja | 相場は上がる？下がる？ニュースから予想して結果を答え合わせ \| FortuneTeller | 株、原油、食料、外国のお金（通貨）、ビットコインの値段が上がるか下がるかを、ニュースをもとに無料で予想。期間が終わったら、当たったかどうかを毎回答え合わせします。お楽しみ用のサイトで、投資の助言ではありません。 |
| uk | Ціни зростуть чи впадуть? Прогнози з новин і перевірка \| FortuneTeller | Безкоштовні прогнози за новинами: куди підуть ціни на акції, нафту, продукти, валюти й Bitcoin. Кожен перевіряємо, коли мине його строк. Лише для розваги, не фінансова порада. |

### The first study page (2026-12-31)

[Does the stock market fall when the national team loses?](https://diykorey.github.io/fortuneteller/predicts/studies/football-and-stock-markets/),
about [step 94's sports study](sports-results.md), approved by the owner the same day.

| Bar | Verdict | From |
|---|---|---|
| *Built right* | Met: 17 to 23 KB in nine languages; 0 of 288 page checks failing on 28 pages; the answer's numbers all in the study's words | `uv run fortuneteller found-online`; `tests/test_found_online.py` |
| *Says what the study says* | Met for this page: a fresh checker found the direction and all six numbers in the results | the reader's answers, not kept |
| *Read right* | Met for this page: a reader with no finance knowledge said what was found; they found the ice hockey paragraph hard | the same |
| The eight other languages | 10 of 10 texts say the same in each, after one rewrite of one link in French and Chinese | `scripts/write_catalogs.py check` |

### The other nine (2027-01-01)

At `predicts/studies/NAME/`, the names in `STUDY_PAGES`. The five sayings' and the USDA's findings, which the
Studies tab draws by script, are written out on their pages as they stood on the day measured.

| Bar | Verdict | From |
|---|---|---|
| *Built right* | Met on all ten: 0 of 1,098 page checks failing on 109 pages, the largest study page 23 KB; each answer's numbers all in its study | `uv run fortuneteller found-online`; `tests/test_found_online.py` |
| *Says what the study says* | Met, ten of ten, after rewording: on the first text all nine matched, and eight answers were reworded on the checkers' advice; of those, hosting's then failed (it said 49 votes where the study counts 49 host countries) and passed when reworded | one fresh checker a page and round, answers not kept |
| *Read right* | Met, ten of ten: each fresh reader with no finance knowledge answered as the findings do. Not understood, most often: *SSI* in the footer, *lean*, *smallest third of those moves*, what a share is | one fresh reader a page and round |
| The eight other languages | 29 of 29 texts say the same in each after one round of rewrites (six texts), but for one flag in French that stands: the checker reads *essence* as any fuel; it is petrol | `scripts/write_catalogs.py check` |

### The sitemap, evening by evening

*Current*, read on the live site: `curl -s https://diykorey.github.io/fortuneteller/sitemap.xml` for
`predicts/`, and the live page's `data-front-day`.

| Evening | The sitemap's date | The page's | |
|---|---|---|---|
| 2026-12-31 | 2026-12-31 | 2026-12-31 | met |
| 2027-01-01 | 2027-01-01 | 2027-01-01 | met, read 2027-01-02 at 11:00 Kyiv: the evening failed on both machines ([#69](https://github.com/diykorey/fortuneteller/pull/69)) and the laptop's rerun published the page that morning |

### IndexNow (2027-01-01)

The runner's evening tells IndexNow which listed pages changed on `main` since the evening before (on a Monday, in three days), and
prints the answer: *indexnow: N pages, answered CODE*. The laptop's weekend pages wait for Monday.

*Told*, from the runner's log (`gh run view RUN --log`):

| Evening | Pages | Answer | |
|---|---|---|---|
| 2027-01-01 | 109 | 202 (run 53216535797, which failed at another step); 200 on the rerun (run 53275382272) | met, 1 of 5 |

### The webmaster tools and the root page (2027-01-01)

- **Bing:** added by the owner's import from Search Console; the sitemap read the same day, 109 addresses found.
- **Google:** the sitemap, sent 2026-12-15 and again on 2027-01-01, shows *Couldn't fetch*, though the live file answers 200
  and Bing reads it. Indexing was requested by hand for the predictions page and nine of the ten English study
  pages; the day's quota ended before the German petrol page.
- **The root page:** `https://diykorey.github.io/` now holds a small page named FortuneTeller that links the
  nine languages (repository `diykorey/diykorey.github.io`, approved by the owner), since Google called the
  site "GitHub Pages documentation".

### The open dataset (2027-01-01)

Published by the owner on Zenodo, CC BY 4.0: [10.5281/zenodo.25869878](https://doi.org/10.5281/zenodo.25869878). The
counts of the ten studies, from their evidence files, and the 1,095 guesses made by 2026-12-31, 52 of them graded;
no price series. The five files there equal the ones built here (MD5). Each study page and the README link it by
[the address of its newest version](https://doi.org/10.5281/zenodo.25869877).
