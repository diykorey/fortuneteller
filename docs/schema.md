# Database schema

What every table and column in the DuckDB store means, who fills it, and whether anything fills it
yet. [`schema.sql`](../schema.sql) is the source of truth for names and types; this document is the
source of truth for meaning, including what each allowed value of a column means. **Change both
in the same commit.** Unfamiliar term? See the [Glossary](glossary.md).

The store is one DuckDB file (`data/fortuneteller.duckdb` by default, `FT_DB_PATH` to override).
`uv run fortuneteller init` creates every table; the DDL is idempotent. There is no ORM: each table
that code writes has a Pydantic model of the same shape in `src/fortuneteller/models.py`, written
through `db.insert_models` (`effect_size_matrix`, which nothing writes yet, has none).

## The tables at a glance

| Table | Kind | One row per | Filled by | Rows once loaded |
| --- | --- | --- | --- | --- |
| [`event_types`](#event_types) | Reference | Kind of market-moving event | `seed` | 47 |
| [`instruments`](#instruments) | Reference | Tradable instrument | `seed` | 57 |
| [`effect_size_seed`](#effect_size_seed) | Reference | Event type × instrument guess | `seed` | 15 |
| [`news_sources`](#news_sources) | Reference | News or data feed | `seed` | 25 |
| [`countries`](#countries) | Reference | Country | `seed` | 10 |
| [`event_instances`](#event_instances) | Fact | Real event that happened | `load-releases` (MVP step 1, rung 1) | 649 CPI + 856 NFP releases + 275 Fed decisions |
| [`daily_bars`](#daily_bars) | Fact | Instrument × trading day closing price | `load-prices` (MVP step 2) | about 58,500 |
| [`observations`](#observations) | Fact | Event × instrument reaction | `load-prices` (MVP step 2, rung 1) | 2,698 CPI + 2,785 NFP + 1,316 Fed + 1,515 retail sales + 1,559 PCE + 660 GDP |
| [`surprises`](#surprises) | Fact | CPI or jobs-report release × measure × expected value | `load-surprises` (MVP step 4, rung 1) | 1,287 CPI + 844 NFP |
| [`effect_size_matrix`](#effect_size_matrix) | Derived | Event type × instrument measurement | Nothing planned yet | 0 |

**Reference** tables are configuration: committed CSVs in `data/seed/`, loaded by
`uv run fortuneteller seed`, and re-loadable at any time. Most are partial exports of a Notion
workspace; [`legacy/data/`](legacy/data/README.md) says how complete each one is. One seed file is
no table: `data/seed/fomc_sentiment_dictionary.csv`, a read-only copy of Tables A5–A10 of Gardner,
Scotti and Vega's FOMC dictionary (columns `table,entry,score,topic`, 282 rows), read by
`expectations` alone ([the Fed statement's sentiment](steps/fed-statement-sentiment.md)). **Fact** tables
hold what really happened, fetched from outside sources. The **derived** table would hold numbers
computed from the facts.

**Keys are load-bearing strings.** `event_type`, instrument `symbol` and `country` values are joined
by exact match, so `CPI / inflation surprise` and `SPY / ES` must be spelled exactly as in the seed
CSVs. No foreign key enforces this except `observations.event_id`; tests guard the MVP keys.

**Enum casing is lowercase** (`positive`, `up`, `equity_index`). The legacy DDL in
`legacy/calibration-dataset.md` capitalizes them; that DDL is not in use.

---

## event_types

The taxonomy of market-moving events. Source: `data/seed/event_types.csv`, 31 rows from Notion, complete, and
three added in [step 4](steps/step-4-more-events.md): `Retail sales`, `PCE inflation` and `GDP
growth`, split from `Other macro data`, since an event flow is its (type, country); and
`Manufacturing survey`, the ISM's, in [step 4b](steps/ism-manufacturing.md); `Jobless claims`; and
`Central-bank statement`, the Fed chair's and the ECB president's speeches and testimonies, in
[scheduled statements](steps/scheduled-statements.md); `Investor sentiment survey` (ZEW) and
`Business climate survey` (Ifo), in [Germany's calendar](steps/germany-calendar.md); `National election`, in [elections](steps/elections.md); `Leaders' summit`, in [summits](steps/summits.md); `OPEC+ supply decision`, in [OPEC+ decisions](steps/opec.md); `Presidential post`, in [the president's trade posts](steps/presidential-posts.md); and `Presidential post (second term)`, in [the president's trade posts, part 2](steps/presidential-posts-2.md). `Tariff / trade-war / sanctions`,
from Notion, is used by [tariff actions](steps/tariffs.md), `Fiscal: debt-ceiling / shutdown` by
[the debt limit](steps/debt-limit.md), and `Other macro data` by China's industrial production, and
`Manufacturing survey` by China's NBS survey too; and `Trade data`, China's exports, added in
[China](steps/china.md); and `Producer prices`, the US's, added in [the US
releases](steps/us-releases.md), where `Real-estate / housing data`, from Notion, is used by housing
starts, and `Durable goods orders`, `Job openings` and `Consumer sentiment survey` are added. The
MVP uses exactly one row, `CPI / inflation surprise`.

| Column | Type | Meaning |
| --- | --- | --- |
| `event_type` | TEXT, **PK** | Canonical name, e.g. `CPI / inflation surprise`. Every other table refers to event types by this exact string. |
| `tier` | SMALLINT | Importance band, 1 (systemic / black swan) to 8 (niche). **Inferred**, not authoritative. Values below. |
| `polarity` | TEXT | Whether the event is inherently good or bad for risk assets: `positive`, `negative`, or `both` (depends on the details). |

### Values

**`tier`** — how systemic the event type is. Lower is bigger.

| Value | Name | Meaning |
| --- | --- | --- |
| `1` | Systemic / Black Swan | Can move every market at once: pandemics, banking and sovereign-debt crises, major interstate war. |
| `2` | Policy & Macro | Central-bank decisions; tariffs, trade wars and sanctions. |
| `3` | Scheduled Macro Data | Data releases on a known calendar: CPI, payrolls, other macro data, housing data. CPI is here. |
| `4` | Political & Geopolitical | Elections, coups and capital controls, debt-ceiling and shutdown standoffs, geopolitical escalation and terror. |
| `5` | Commodity / Energy / Climate | OPEC+ supply decisions, natural disasters, extreme weather, carbon policy. |
| `6` | Corporate / Idiosyncratic | Single companies: earnings, M&A, scandals, leadership changes, rating actions, legal events. |
| `7` | Tech / Social / Behavioral | Technology breakthroughs, hacks, viral and meme events, stablecoin depegs, strikes and protests. |
| `8` | Niche / Lower Impact | Narrow effects: freight disruptions, NFT and collectibles events. |

**`polarity`** — the usual effect on risk assets (stocks, credit, crypto).

| Value | Meaning |
| --- | --- |
| `positive` | Good for risk assets: they usually rise. None of the 46 seed rows uses it today. |
| `negative` | Bad for risk assets: they usually fall, and safe havens (Treasuries, gold) rise. |
| `both` | Depends on the details. For CPI, a hotter-than-expected print is usually bad and a cooler one good. |

## instruments

The instruments whose prices can be measured. Source: `data/seed/instruments.csv`, 31 rows: a
representative 15-row subset of 55 from the Notion export, 7 added 2026-10-27 and 9 added 2026-11-04. The MVP uses
five: `SPY / ES`, `UST10Y / ZN`, `DXY`, `GC / XAU`, `VIX`; [cross-country
effects](steps/cross-country.md) adds `DAX` and `SX5E` (2026-10-21); [more
outcomes](steps/more-outcomes.md) adds `BRN`, `EURUSD`, `COMP`, `UST5Y / ZF`, `UKX`, `SXXP`,
`BTC`, `ITA` and `XLE` (2026-10-27); [the markets people feel](steps/markets-people-feel.md) adds
`CORN`, `WEAT`, `SOYB`, `UGA`, `UNG`, `XLU` and `ITB` (2026-11-04), [coffee](steps/coffee.md)
`KC` and [the breakeven](steps/breakeven.md) `T5YIE` (2026-11-04), and [other central
banks](steps/other-central-banks.md) `GBPUSD`, `USDJPY` and `NKY` (2026-11-17), and [crypto](steps/crypto.md) `ETH` and `COIN`
(2026-11-18), [weather](steps/weather.md) `ALL` (2026-11-18), [Canada](steps/canada.md) `USDCAD` and
`TSX` (2026-11-22), [China](steps/china.md) `USDCNY` (FRED's `DEXCHUS`) and `SHCOMP`
(2026-11-23), and [Switzerland](steps/switzerland.md) `USDCHF` and `SMI` (2026-11-23), and [the 2-year yield](steps/two-year-yield.md) `UST2Y / ZT`
(FRED's `DGS2`, 2026-11-27), so 38 are measured.

| Column | Type | Meaning |
| --- | --- | --- |
| `symbol` | TEXT, **PK** | Canonical symbol, e.g. `SPY / ES` (the ETF / the future). A project key, not a data-vendor ticker. |
| `name` | TEXT | Human name, e.g. `S&P 500`. |
| `asset_class` | TEXT | One of `equity_index`, `sector_etf`, `single_stock`, `rates_bond`, `fx`, `commodity`, `crypto`, `volatility`, `credit_cds`, `prediction`, `carbon`, `freight`, `insurance_linked`. |
| `region` | TEXT | Dominant macro regime driving it: `us`, `europe`, `asia`, `em`, `global`. Rationale in [`legacy/data/region-segmentation.md`](legacy/data/region-segmentation.md). |
| `primary_venue` | TEXT | Where it mainly trades, e.g. `NYSE / Cboe / CME`. Informational. |
| `notes` | TEXT | Free text, including how it is measured (`UST10Y / ZN` is measured as yield in bps). |

### Values

**`asset_class`** — what kind of thing the instrument is.

| Value | Meaning |
| --- | --- |
| `equity_index` | A stock-market index or its ETF / future, e.g. `SPY / ES`. |
| `sector_etf` | An ETF holding one sector's stocks. No seed row uses it yet. |
| `single_stock` | One company's shares, e.g. `NVDA`. |
| `rates_bond` | A government bond, measured by its yield, e.g. `UST10Y / ZN`. |
| `fx` | A currency or currency index, e.g. `DXY`. |
| `commodity` | A raw material: gold, oil. |
| `crypto` | A cryptocurrency or stablecoin. |
| `volatility` | An index of expected volatility, e.g. `VIX`. |
| `credit_cds` | Credit default swaps: the price of insuring against a default. |
| `prediction` | A prediction-market contract. No seed row uses it yet. |
| `carbon` | Emission allowances. No seed row uses it yet. |
| `freight` | Shipping rates, e.g. the Baltic Dry Index. |
| `insurance_linked` | Catastrophe bonds and similar. No seed row uses it yet. |

**`region`** — the economic bloc whose news moves the instrument most, **not** where it is listed.
VIX is `us` because it tracks US stocks; DXY is `global`.

| Value | Meaning |
| --- | --- |
| `us` | Driven by US data and the Fed. Includes developed North America (Canada). |
| `europe` | Driven by the ECB or the Bank of England: the eurozone and the UK. |
| `asia` | Developed Asia, e.g. Japan. No seed row uses it yet. |
| `em` | Emerging markets, whatever the continent: China, India, Brazil. Checked before `asia`. |
| `global` | No single bloc dominates: gold, oil, crypto, the dollar index, freight. |

## effect_size_seed

Hand-written **guesses** at how each event type moves each instrument. Source:
`data/seed/effect_size_seed.csv`, 15 rows. **Placeholders, not measurements**: the MVP exists to
replace guesses like these with measured numbers. Nothing in the pipeline reads them for a
decision; `query-demo` prints one as a sample lookup. Key: (`event_type`, `instrument`).

| Column | Type | Meaning |
| --- | --- | --- |
| `event_type` | TEXT, **PK** | An `event_types.event_type`. |
| `instrument` | TEXT, **PK** | An `instruments.symbol`. |
| `direction` | TEXT | Expected move: `up`, `down`, `mixed`, or `conditional` (depends on the surprise sign and regime; unresolved by design). |
| `typical_magnitude` | TEXT | Guessed size as text, e.g. `0.5-1.5%` or `3-10 bps`. |
| `reaction_half_life` | TEXT | How long the move lasts: `seconds_minutes`, `minutes_hours`, `hours_days`, `days_weeks`, `weeks_plus`. |
| `direction_confidence` | TEXT | Confidence in `direction`: `high`, `medium`, `low`. |
| `hit_rate_est` | TEXT | Guessed share of times the direction is right, e.g. `~62%`. |
| `surprise_dependent` | TEXT | `yes` if the move depends on the size of the surprise. |
| `basis` | TEXT | Where the numbers come from. Today always `placeholder seed`. |

### Values

**`direction`** — which way the instrument is guessed to move when the event happens.

| Value | Meaning |
| --- | --- |
| `up` | Rises. |
| `down` | Falls. |
| `mixed` | Moves both ways across past cases with no clear pattern. No seed row uses it yet. |
| `conditional` | Up or down depending on the surprise's sign and the market regime. Turning it into a concrete direction is future work. |

**`reaction_half_life`** — how long until half of the move has faded.

| Value | Meaning |
| --- | --- |
| `seconds_minutes` | A spike, mostly gone within minutes. |
| `minutes_hours` | Fades within the trading day. |
| `hours_days` | Lasts into the next days. |
| `days_weeks` | A repricing that holds for weeks. No seed row uses it yet. |
| `weeks_plus` | Effectively permanent. No seed row uses it yet. |

**`direction_confidence`** — how sure the guess about `direction` is.

| Value | Meaning |
| --- | --- |
| `high` | The direction is well established. |
| `medium` | Usually right, with frequent exceptions. |
| `low` | Weak or disputed. No seed row uses it yet. |

**`surprise_dependent`**: `yes` — the move scales with how far the release differed from what was
expected; `no` — the event moves the instrument regardless (a war has no consensus to miss).

**`basis`**: `placeholder seed` — invented to give the table a shape, not derived from any data.
The only value today.

## news_sources

Ranked news and data feeds, for the future detection stage (roadmap rung 7). Source:
`data/seed/news_sources.csv`, complete (25 rows). Nothing in the MVP reads it.

| Column | Type | Meaning |
| --- | --- | --- |
| `rank` | INTEGER | Position in the ranking, 1 = most useful. |
| `source` | TEXT, **PK** | Name of the feed, e.g. `LSEG / Reuters (Headlines Direct)`. |
| `type` | TEXT | What kind of feed: wire, official, social, … |
| `domains_covered` | TEXT | What it reports on. |
| `speed` | TEXT | Typical latency, e.g. `us-ms / sec`. |
| `reliability` | TEXT | How far it can be trusted, e.g. `Very high`. |
| `api_access` | TEXT | Whether and how it can be read by a program. |
| `cost` | TEXT | Price band, `Free` to `$$$$`. |

### Values

These columns are short free-text labels from the Notion export, not a fixed set, so the scale is
explained rather than every variant.

- **`type`** — free text describing the feed, e.g. `Wire`, `Official`, `Social firehose`.
- **`speed`** — how soon after an event the feed reports it, fastest first: `us-ms` (microseconds
  to milliseconds), `sec`, `min`, `15-min`, `hr`, `days`. A range such as `sec-min` spans both.
  `release` means the moment an official publication appears; `(poll)` that it must be checked
  repeatedly rather than pushed. `(noisy)` marks a fast but unreliable feed.
- **`reliability`** — how often it is right, highest first: `Authoritative` (the primary source
  itself), `Very high`, `High`, `Medium-high`, `Medium`, `Low-medium`. A note in brackets limits
  it, e.g. `High (crypto)` is reliable only for crypto, `Medium (FL bias)` has a known slant.
- **`api_access`** — whether a program can read it: `Yes` (an API), `Yes (free)`,
  `Yes (institutional)` (only under an enterprise contract), `RSS/API`, `Partial`, `Mostly web`
  (a person has to read it).
- **`cost`** — price band from `Free` through `$` to `$$$$` (institutional-terminal prices). A range
  such as `$-$$` means the tiers differ.

## countries

Countries by GDP, with news coverage notes. Source: `data/seed/countries.csv`, a representative
10-row subset of 50, plus `Euro area` (rank `0`: a monetary union, not a country), the origin of ECB
decisions and flash HICP, `European Union` (rank `0`), the European Parliament's electorate, and
`G7 / G20` (rank `0`: two forums, not a country), the origin of summits; `OPEC` (rank `0`: a producers' group), the origin of its announcements; `Switzerland` (rank
`20`, added 2026-11-23 for [Switzerland](steps/switzerland.md)), the origin of the SNB's decisions
and Swiss inflation. `United States` and `Euro area` are the `event_instances.country` keys in use, with the elections' electorates and `G7 / G20`.

| Column | Type | Meaning |
| --- | --- | --- |
| `rank` | INTEGER | Rank by 2026 GDP estimate. |
| `country` | TEXT, **PK** | Country name, e.g. `United States`. Joined by exact string. |
| `gdp_2026e` | TEXT | Estimated 2026 GDP in USD trillions, as text, e.g. `~30.3`. |
| `platforms_in_list` | TEXT | Trading platforms from that country in the platform list. Often empty. |
| `coverage_gap` | TEXT | Where news coverage of that country is thin. Often empty. |
| `primary_news_source` | TEXT | Main sources for that country's news. |

---

## event_instances

One row per event that actually happened: the calendar that price moves are measured against.
Today it holds every US CPI release since 1972, every jobs report (NFP) since 1955 and every Fed
rate decision (FOMC) since February 1994, loaded by
`uv run fortuneteller load-releases` ([step 1](steps/step-1-releases.md),
[rung 1](steps/rung-1-more-events.md)). Re-running overwrites rows by `event_id`, so the count does not
change.

| Column | Type | Meaning | Filled today |
| --- | --- | --- | --- |
| `event_id` | BIGINT, **PK** | Stable id: the event type's code, then the release day as `YYYYMMDD` — CPI on 2022-09-13 is `120220913` (`flows.event_id`; the code is the event flow's `type_code`). Codes: `1` CPI, `2` NFP, `3` US central-bank decision, `4` retail sales, `5` core PCE, `6` GDP, `7` ECB decision, `8` euro-area flash HICP (their day is Frankfurt's), `9` ISM manufacturing, `10` jobless claims, `11` the Fed chair's statements, `12` the ECB president's (their day is Frankfurt's), `13` ZEW, `14` Ifo, `15` the German flash CPI (their day is Frankfurt's), `16`–`20` the US's, the UK's, Germany's, France's and the European Parliament's elections (their day is the vote's, in the electorate's zone), `21` tariff actions (the signing day), `22` debt-limit laws (the day of Congress's final vote), `23` G7 and G20 summits (the last day), `24` the president's trade tweets (the New York day of the first), `25` his second-term trade posts (likewise), `26` CEO scandals, `27` OPEC announcements (the announcement's day), `28` BoE decisions (their day is London's), `29` BoJ decisions (their day is Tokyo's), `30` violent acts that set off an international crisis (the act's UTC day), `31` crypto hacks of $100 million or more (the hack's UTC day), `32` first US hurricane landfalls (the landfall's UTC day), `33` US floods of a billion dollars or more (the flood's begin day, UTC), `34` the Dow's members' earnings reports (the 8-K's UTC day), `35` S&P 500 additions (the UTC day of S&P's announcement, [step 35](steps/sp500-additions.md); several a day, numbered as the earnings'), `36` the S&P 500's members' earnings reports from 2011 (the 8-K's UTC day, [step 36](steps/earnings-sp500.md), numbered as the earnings'), `37` S&P 500 members' forward stock splits from 2011 (the UTC day of the split's first public news, [step 37](steps/stock-splits.md), numbered as the earnings'), `38` Bank of Canada decisions (their day is Toronto's, [Canada](steps/canada.md)), `39` Canada's CPI (likewise Toronto's), `40` China's CPI (Beijing's day, [China](steps/china.md)), `41` China's NBS manufacturing PMI, `42` its industrial production and `43` its trade (likewise Beijing's), `44` SNB decisions (Zurich's day, [Switzerland](steps/switzerland.md)), `45` Switzerland's CPI (likewise Zurich's), `46` US producer prices, `47` US housing starts, `48` US durable goods orders, `49` US job openings and `50` Michigan consumer sentiment (New York's day, [the US releases](steps/us-releases.md)). Earnings have several events a day, so each report's id adds its place among the day's tickers in alphabetical order, n × 10¹⁰ (n from 0; [step 31](steps/earnings.md)): Microsoft's of 2026-10-28, fourth that day, is `33420261028`; `flows.event_date` gives the day back. Unique across event types; a flow's events are read by `event_ts`, then `event_id`, since earnings ids no longer sort by date. | Yes |
| `event_type` | TEXT | An `event_types.event_type`: `CPI / inflation surprise`, `NFP / labor data`, `Central-bank decision`, `Retail sales`, `PCE inflation`, `GDP growth`, `Manufacturing survey`, `Jobless claims`, `Central-bank statement`, `Investor sentiment survey`, `Business climate survey`, `National election`, `Tariff / trade-war / sanctions`, `Fiscal: debt-ceiling / shutdown`, `Leaders' summit`, `Presidential post`, `Presidential post (second term)` `Other macro data (GDP/PMI/PCE/retail/claims)` (China's industrial production) or `Trade data` (China's exports), or `Producer prices` (the US's, `ppi`), or `Real-estate / housing data` (US housing starts, `housing`), or `Durable goods orders` (the US's, `durable`), or `Job openings` (the US's, `jolts`), or `Consumer sentiment survey` (Michigan's, `umich`). | Yes |
| `event_ts` | TIMESTAMP | When the market learned of the event: for CPI, NFP, retail sales, PCE and GDP, the release day at 08:30 New York time; for a flash HICP, the calendar's time (11:00 Frankfurt); for ISM, the calendar's (10:00 New York); for jobless claims, the calendar's (08:30 New York, a Wednesday before a holiday); for the US releases with forecasts, the calendar's (08:30 New York for producer prices, housing starts and durable goods; 10:00 for job openings and Michigan sentiment, 11:00 on eleven of job openings' in 2014 and 2015 and seven of Michigan's, 10:30 on one); for a Fed chair's or an ECB president's statement, the calendar's listed time; for ZEW, Ifo and the German flash CPI, the calendar's (11:00, 10:00 and 14:00 Frankfurt); for a debt-limit law, the final congressional vote: its roll-call time since 2005, else 20:00 New York, from `data/seed/debt_limit.csv`; for a summit, its last day at 08:00 New York if a weekday in Europe or Asia, else 20:00, from `data/seed/summits.csv`; for a tweet day, its first matching tweet's New York time, truncated to the minute, from `data/seed/presidential_posts.csv`, and for a second-term post day likewise from `data/seed/presidential_posts_2.csv`; for a CEO scandal, the latest moment its first public word is known out, from `data/seed/ceo_scandals.csv`: a release's stamp or its 8-K's acceptance, 15:59 New York where the source says only *before close*, 20:00 for *after close* or *unknown* ([CEO scandals](steps/ceo-scandals.md)); for an OPEC announcement, its day at 08:00 New York, from `data/seed/opec.csv`, since the source gives no hour ([OPEC+ decisions](steps/opec.md)); for a violent act or a crypto hack, its day at 04:00 UTC, from `data/seed/war.csv` or `data/seed/crypto.csv`, since neither source gives an hour ([war](steps/war.md), [crypto](steps/crypto.md)); for a hurricane landfall, HURDAT2's UTC minute, from `data/seed/hurricanes.csv` ([weather](steps/weather.md)); for a flood, its begin day at 04:00 UTC, from `data/seed/floods.csv`, since NOAA's list gives no hour ([floods](steps/floods.md)); for a tariff action, its signing day at 20:00 New York, after every market's close, since the Federal Register gives no hour; for an election, the polls' close from `data/seed/elections.csv` (20:00 New York, 22:00 London, 18:00 Frankfurt, 20:00 Paris, 23:00 for the European Parliament); for a Fed decision, the time its statement came out: 14:15 New York until 2013-03-20 and 14:00 since, with the exceptions listed in `study.FOMC_ANNOUNCED_AT` (unscheduled decisions, and 12:30 on the 2011–2012 press-conference days); sources in [rung 1](steps/rung-1-more-events.md). Stored as **naive UTC**, because DuckDB would shift a time-zone-aware value into the session's time zone. | Yes |
| `country` | TEXT | A `countries.country`: the event's origin, its flow's `country`. Events are read back by event type **and** country, so one type in two countries never mixes. `United States`, `Euro area` for ECB decisions, flash HICP and the ECB president, `Germany` for ZEW, Ifo and the German flash CPI, or the electorate for an election: `United States`, `United Kingdom`, `Germany`, `France` or `European Union`; `United States` for a tariff action, a debt-limit law, a tweet day or a post day; `G7 / G20` for a summit; `Canada` for a Bank of Canada decision and Canada's CPI; `China` for China's CPI, factory survey, industrial production and trade; `Switzerland` for an SNB decision and Switzerland's CPI. | Yes |
| `detail` | TEXT | What the event is about. For CPI, NFP, retail sales and PCE, the reference month as `YYYY-MM`, i.e. the month measured: about six weeks before `event_ts` for CPI, about one for NFP; for GDP, the quarter's first month (`2026-04` is the second quarter). When a release day first publishes two months (NFP, October and November 2025; PCE, February and March 2019, and October and November 2025), the row is the newer month. For a Fed decision, `scheduled meeting` or `unscheduled`; for an ECB, BoE, BoJ or BoC decision `scheduled meeting`, except the BoE's two the calendar lacks and the BoC's one (2008-10-08), taken from each Bank's changes, `unscheduled`. For a flash HICP, ISM, ZEW, Ifo or the German flash CPI, the month measured; for jobless claims, the week's end as `YYYY-MM-DD`. For an election, the office voted for, as the seed file writes it (`presidential first round`, `midterm`, `Bundestag`). For a statement, the calendar's title, as `Fed Chair Powell Testimony`: the earliest of the day, by the holder in office that day. For a tariff action, the titles of the documents signed that day, joined by `; `; for a debt-limit law, its public law number (`118-5`), joined the same way; for a summit, its forum and host (`G7 Muskoka`); for a tweet day or a post day, its count of matching tweets or posts (`2`); for a CEO scandal, its company's ticker (`INTC`), the instrument its excess move is read on; for an OPEC announcement, its kind, `oil up` or `oil down`, the sign of its oil supply surprise; for a violent act, ICB's name of the crisis it set off (`GULF WAR`), two on one day joined by `; `; for a crypto hack, DefiLlama's name of its target (`Bybit`); for a hurricane landfall, the storm's name (`Harvey`); for a flood, NOAA's name of it (`Upper Midwest Flooding (June 2024)`). | Yes |
| `scheduled` | BOOLEAN | `true` if the date was known in advance (a data release, a scheduled Fed meeting), `false` if not (an emergency Fed cut, a war, a hack). An election and a summit are `true`; a tariff action, a debt-limit law, a tweet day and a post day `false`. | Yes |
| `consensus` | DOUBLE | What forecasters expected before the release, from a survey. | No: no free survey history exists. Step 4's expected values are a trend and a model, so they go in [`surprises`](#surprises) instead |
| `actual` | DOUBLE | The number released, as first published, before any revision. For CPI, the index level; for NFP, total non-farm payrolls in thousands. NULL for a Fed or ECB decision or a statement, which this measures only as happening, and for a flash HICP, ISM or jobless claims, whose values are in [`surprises`](#surprises). | Yes, except decisions, flash HICP, ISM and claims |
| `surprise` | DOUBLE | `actual − consensus`: the part the market did not expect. | No; see `consensus` |
| `surprise_sd` | DOUBLE | `surprise` divided by the typical size of past surprises, so surprises of different events compare. | No; nothing planned before a second event type |
| `surprise_source` | TEXT | Where `consensus` came from. | No; see `consensus` |
| `priced_in_prior` | DOUBLE | How much the market had priced in beforehand (e.g. from options or prediction markets). | No; nothing planned |
| `vix_t0` | DOUBLE | VIX level at the event, as a measure of market nervousness. | No; nothing planned |
| `rate_regime` | TEXT | Whether the Fed was hiking, cutting, or on hold. | No; nothing planned |
| `quality` | TEXT | How trustworthy the row is. CPI, NFP, retail sales, PCE and GDP rows are `first_release`: values as first printed, not revised. Fed decisions are `fed_calendar`. | Yes |

### Values

**`scheduled`**: `true` — the release date was published in advance, so the market knew when to
watch (every CPI and NFP row, and every scheduled Fed meeting); `false` — the event arrived without
warning: the 14 unscheduled Fed decisions since 1994 (e.g. 2001-09-17, 2020-03-15).

**`quality`** — how far the row can be trusted.

| Value | Meaning |
| --- | --- |
| `first_release` | `actual` is the number as first published on `event_ts`, before any later revision — the number the market actually reacted to. Every CPI, NFP, retail sales, PCE and GDP row. |
| `fed_calendar` | The day comes from the Fed's own meeting calendar, cross-checked: every target-rate change since 1994 falls on a stored decision or up to 3 days after it. Every Fed row. |
| `tradingview_calendar` | The decision and its announcement time come from TradingView's calendar, from 2013-04 on; not cross-checked against another source. Every ECB row; every flash HICP row from 2014-11 on every ISM row from 2013-04 on and every jobless claims row from 2013-03 on, their actuals too (claims checked against FRED's `ICSA` first print on 26 weeks, 2026-10-26: all equal; since 2026-11-05 their actual is that first print where FRED dates the same week that day or, since 2027-01-02, the next); every statement row, from 2013-02 on, its title too. |
| `hand_written` | The day and the polls' close come from `data/seed/elections.csv`, written by hand and checked against the electorate's official record ([elections](steps/elections.md)). Every election row. A tariff action's signing day comes from `data/seed/tariffs.csv`, copied by hand from the Federal Register with each document's number ([tariff actions](steps/tariffs.md)). A debt-limit law's day and time come from `data/seed/debt_limit.csv`, compiled by hand from the Statutes at Large, Congress.gov and the House and Senate roll calls ([the debt limit](steps/debt-limit.md)). A summit's last day comes from `data/seed/summits.csv`, copied by hand from the University of Toronto's G7 and G20 Research Groups with each summit's page ([summits](steps/summits.md)). A tweet day comes from `data/seed/presidential_posts.csv`, built by `scripts/presidential_posts.py` from a pinned dump of the Trump Twitter Archive by a fixed keyword rule ([the president's trade posts](steps/presidential-posts.md)); a second-term post day from `data/seed/presidential_posts_2.csv`, built by the same script, by part 1's topic and rate rule, from an md5-pinned snapshot of CNN's Truth Social archive ([the president's trade posts, part 2](steps/presidential-posts-2.md)). A CEO scandal comes from `data/seed/ceo_scandals.csv`, coded by hand from a published dataset of CEO dismissals with each row's source ([CEO scandals](steps/ceo-scandals.md)). An OPEC announcement comes from `data/seed/opec.csv`, its day and kind copied by a one-off script from Känzig's oil supply news data, vintage 2025M12 ([OPEC+ decisions](steps/opec.md)). |

**`rate_regime`** (not filled yet): intended values `hiking`, `cutting`, `on-hold`, per the legacy
design.

## daily_bars

**In plain words:** each market's closing price for every trading day. One row is one market on
one day — "the S&P 500 closed at 3,932.69 on 2022-09-13". Market jargon calls one period's price
data a *bar*; a daily bar is one day of it, and here only the closing price is kept.

It exists for two reasons. [Step 2](steps/step-2-prices.md) reads it to measure each CPI release:
it looks up the close before the announcement and the close after it, and writes the difference to
`observations`. Step 3 reads the rest of it — the ordinary days — as the baseline that tells whether
release days are unusual. Storing the prices means Yahoo is asked once and later steps read locally.
Nothing is computed here: the rows are the prices exactly as the source reported them.

Filled by `uv run fortuneteller load-prices` (through `study.load_daily_bars`). Key: (`instrument`, `day`).
Each load replaces all of an instrument's rows, so the table holds exactly what the current ticker
returned: closes from an earlier ticker for the same instrument cannot mix in.
`load-prices --companies` (through `study.load_company_bars`) adds the CEO scandals' companies,
each under its Yahoo ticker as its instrument, and loads nothing else.

*Amended 2026-12-04* ([step 77](steps/second-sources.md)): a market Yahoo fails for keeps its
rows; one with a second source (`study.FALLBACKS`) gains that source's closes for the days after
its last, each row's `source` naming it, and the next load in which Yahoo answers replaces them.

*Amended 2026-11-25* ([step 59](steps/crypto-weekends.md)): `BTC` and `ETH` (`study.CRYPTO`) keep
their Saturday and Sunday rows, every other instrument trading days alone. Only a guess's grade
reads them (`study.stored_closes(..., weekends=True)`); every measurement, `shared_in` and the
scoreboard's *data to* date (`study.stored_until`) read weekday rows alone.

Example rows:

| `instrument` | `day` | `close` | `source` |
| --- | --- | --- | --- |
| `SPY / ES` | 2022-09-12 | 4110.41 | `yahoo:^GSPC` |
| `SPY / ES` | 2022-09-13 | 3932.69 | `yahoo:^GSPC` |
| `UST10Y / ZN` | 2022-09-13 | 3.422 | `yahoo:^TNX` |

**How much data.** Counted from the live source on 2026-09-28, after the empty and weekend rows are
dropped. It grows by about 25 rows per trading day, one per instrument; 144,077 rows for the
sixteen on 2026-10-27; 177,692 for the 23 on 2026-11-04; 184,423 for the 24 and 190,387 for the 25
the same day.

| Instrument | Rows | From |
| --- | --- | --- |
| `SPY / ES` | 14,305 | 1970-01-02 |
| `UST10Y / ZN` | 14,203 | 1970-01-02 |
| `DXY` | 14,152 | 1971-01-04 |
| `GC / XAU` | 6,544 | 2000-08-30 |
| `VIX` | 9,254 | 1990-01-02 |
| **Total** | **58,458** | |
| `DAX` | 9,814 | 1987-12-30 (counted 2026-10-21) |
| `SX5E` | 4,903 | 2007-03-30 (counted 2026-10-21) |
| `UST5Y / ZF` | 14,224 | 1970-01-02 (counted 2026-10-27) |
| `COMP` | 14,048 | 1971-02-05 (counted 2026-10-27) |
| `UKX` | 10,816 | 1984-01-03 (counted 2026-10-27) |
| `XLE` | 7,003 | 1998-12-22 (counted 2026-10-27) |
| `EURUSD` | 5,942 | 2003-12-01 (counted 2026-10-27) |
| `SXXP` | 5,659 | 2004-04-26 (counted 2026-10-27) |
| `ITA` | 5,151 | 2006-05-05 (counted 2026-10-27) |
| `BRN` | 4,790 | 2007-07-30 (counted 2026-10-27) |
| `BTC` | 3,159 | 2014-09-17 (counted 2026-10-27) |
| `XLU` | 7,009 | 1998-12-22 (counted 2026-11-04) |
| `ITB` | 5,157 | 2006-05-05 (counted 2026-11-04) |
| `UNG` | 4,919 | 2007-04-18 (counted 2026-11-04) |
| `UGA` | 4,701 | 2008-02-28 (counted 2026-11-04) |
| `CORN` | 4,127 | 2010-06-09 (counted 2026-11-04) |
| `WEAT` | 3,804 | 2011-09-19 (counted 2026-11-04) |
| `SOYB` | 3,804 | 2011-09-19 (counted 2026-11-04) |
| `KC` | 6,729 | 2000-01-03 (counted 2026-11-04) |
| `T5YIE` | 5,964 | 2003-01-02 (counted 2026-11-04) |
| `GBPUSD` | 5,969 | 2003-12-01 (counted 2026-11-17) |
| `USDJPY` | 7,791 | 1996-10-30 (counted 2026-11-17) |
| `NKY` | 13,982 | 1970-01-05 (counted 2026-11-17) |
| `ETH` | 2,354 | 2017-11-09 (counted 2026-11-18) |
| `COIN` | 1,407 | 2021-04-14 (counted 2026-11-18) |
| `USDCAD` | 6,028 | 2003-09-17 (counted 2026-11-22, to 2026-11-19) |
| `TSX` | 11,900 | 1979-06-29 (counted 2026-11-22, to 2026-11-19) |
| `USDCNY` | 4,102 | 2010-06-21, the peg's end (counted 2026-11-23, to 2026-11-13, FRED's last) |
| `SHCOMP` | 7,118 | 1997-07-02 (counted 2026-11-23, to 2026-11-19) |
| `USDCHF` | 6,026 | 2003-09-17 (counted 2026-11-23, to 2026-11-19) |
| `SMI` | 9,048 | 1990-11-09 (counted 2026-11-23, to 2026-11-19) |
| `UST2Y / ZT` | 12,617 | 1976-06-01 (counted 2026-11-27, to 2026-11-24, FRED's last) |

A few megabytes in all. `observations` is these same days thinned down to the release days —
about 2,700 rows for CPI and the five; 45,773 for ten events and sixteen markets on 2026-10-27;
57,050 with the two statement flows on 2026-10-29; 100,993 for every flow and the 23 markets on
2026-11-04; 105,408 with coffee and 109,656 with the
breakeven the same day.

| Column | Type | Meaning |
| --- | --- | --- |
| `instrument` | TEXT, **PK** | An `instruments.symbol`, e.g. `SPY / ES` — the project's key, not the data vendor's ticker. |
| `day` | DATE, **PK** | The trading date, **as a calendar date in the exchange's own time zone**. A DATE rather than a TIMESTAMP, so no session or machine time zone can move a price onto the neighbouring day. |
| `close` | DOUBLE | The closing value that day. A price for four instruments; for `UST10Y / ZN` it is the **yield in percent** (`3.422` means 3.422%), because bonds are measured by yield, and for `T5YIE` the breakeven in percent. Today's bar is never stored: while the market is open its close is not final, so the latest row is the last finished trading day. |
| `source` | TEXT | Where the value came from, as `<provider>:<vendor ticker>`, so any number can be traced back. |

### Values

**`source`** — `yahoo:` followed by the vendor ticker, or for the breakeven, the yuan and the
2-year yield `fred:` followed by FRED's series id ([the breakeven](steps/breakeven.md)). From
2026-12-04 ([step 77](steps/second-sources.md)), a day Yahoo failed to send may carry a second
source's: `fred:SP500`, `fred:NASDAQCOM` or `fred:VIXCLS` for the S&P 500, the Nasdaq Composite
and the VIX; `nasdaq:` and the symbol for the nine funds, `COIN` and `ALL`; `kraken:XBTUSD` or
`kraken:ETHUSD` for bitcoin and ether. For example:

| Value | Instrument | What it is |
| --- | --- | --- |
| `yahoo:^GSPC` | `SPY / ES` | The S&P 500 index itself, which covers every CPI release since 1972; the SPY fund starts only in 1993 |
| `yahoo:^TNX` | `UST10Y / ZN` | The 10-year Treasury yield, in percent |
| `yahoo:DX-Y.NYB` | `DXY` | The US Dollar Index |
| `yahoo:GC=F` | `GC / XAU` | Gold futures, the contract nearest expiry. When one contract expires and the next takes over, the price can jump for reasons unrelated to any event |
| `yahoo:^VIX` | `VIX` | The Cboe Volatility Index |
| `yahoo:^GDAXI` | `DAX` | The DAX index, Frankfurt; its day is Frankfurt's |
| `yahoo:^STOXX50E` | `SX5E` | The Euro Stoxx 50 index; its day is Frankfurt's |
| `fred:T5YIE` | `T5YIE` | The 5-year breakeven inflation, in percent: the 5-year Treasury yield less the 5-year TIPS yield, from the Treasury's daily curve |
| `fred:DGS2` | `UST2Y / ZT` | The 2-year Treasury yield, in percent, from the Treasury's daily curve ([the 2-year yield](steps/two-year-yield.md)) |

## observations

One row per event × instrument: how that instrument moved around that event. Built from
`daily_bars` and `event_instances` by `study.store_observations`
([step 2](steps/step-2-prices.md)): for each stored release of every event type (CPI, NFP, Fed) and each of the five instruments, the last close before the event and the move to the first close after it. Each instrument has its
own close time (`study.MVP_PRICE_SERIES`): an event at or after it, such as a 14:00 Fed decision for
gold, which settles at 13:30, reacts at the next day's close (`study.first_reaction_day`). CPI and
NFP at 08:30 come before every close. No row when either close is more than 4 calendar days from the release, or the release
predates the instrument's history. Every run rebuilds the whole table in one transaction — deletes them and inserts
what it measured — so the table always matches that run, with no rows left from earlier rules or data.
A run stops with an error if an instrument has no `daily_bars` at all, rather than counting every
release as before its history.

About 2,698 rows (checked 2026-09-28): 649 each for `SPY / ES` and `DXY`, 648 for `UST10Y / ZN`
(the May 1978 release has no close within 4 days before it), 312 for `GC / XAU` (from 2000), 440 for
`VIX` (from 1990). On 2026-10-05, NFP adds 2,785 rows and Fed decisions 1,316: 274 for each
instrument but gold (220, from 2000). The one Fed decision without a row is 2001-09-17, the cut
announced as markets reopened after a week closed.

On 2026-10-12, [step 4](steps/step-4-more-events.md) adds retail sales (1,515 rows), core PCE
(1,559) and GDP (660); gold's history starts in 2000, so it has fewer.

On 2026-10-21, [cross-country effects](steps/cross-country.md) adds the DAX and Euro Stoxx 50,
closing 17:30 Frankfurt: 1,954 and 1,176 rows over the six event types, every US row unchanged. A
Fed decision at 14:00 New York reacts in Europe the next day.

The horizon columns come from the pre-reset design, which planned intraday data; the MVP has only
daily prices, so the intraday ones stay empty.

| Column | Type | Meaning | Filled today |
| --- | --- | --- | --- |
| `event_id` | BIGINT, **PK** | The `event_instances.event_id` it reacts to (a foreign key). | Yes |
| `instrument` | TEXT, **PK** | An `instruments.symbol`. One row per event and instrument. | Yes |
| `px_t0` | DOUBLE | Price (or yield) just before the event: the last close before the event, the starting point the returns are measured from. | Yes |
| `ret_unit` | TEXT | Unit of the `ret_*` columns: `pct` (relative change, `0.01` = 1%) for prices, `bps` (basis points, `(yield₁ − yield₀) × 100`) for yields. Values in different units must never be averaged together. | Yes |
| `ret_5m` | DOUBLE | Move over 5 minutes after the event. Needs intraday data. | No; not in the MVP |
| `ret_1h` | DOUBLE | Move over 1 hour after the event. Needs intraday data. | No; not in the MVP |
| `ret_1d` | DOUBLE | Move from the last close before the release date to the first close on or after it, in `ret_unit`. On 2022-09-13: `−0.0432` for `SPY / ES`, `6.0` for `UST10Y / ZN`. | Yes |
| `ret_1w` | DOUBLE | Move over about a week after the event. | No; nothing planned |
| `abn_ret_1d` | DOUBLE | `ret_1d` minus what the instrument would normally have done that day: the part attributable to the event. | No; nothing planned |
| `car` | DOUBLE | Cumulative abnormal return: abnormal moves summed over several days around the event. | No; nothing planned |
| `peak_move` | DOUBLE | Largest move reached after the event. Needs intraday data. | No; not in the MVP |
| `half_life_min` | DOUBLE | Minutes until half of `peak_move` was given back. Needs intraday data. | No; not in the MVP |
| `realized_dir` | TEXT | Direction the instrument actually moved. | No; nothing planned |
| `data_source` | TEXT | Where the prices came from. | Yes |
| `quality` | TEXT | How the move was measured. | Yes |

### Values

**`ret_unit`** — the unit of every `ret_*` column in the row.

| Value | Meaning |
| --- | --- |
| `pct` | Relative change: `price₁ / price₀ − 1`, so `0.01` is a 1% rise. For prices and index levels. |
| `bps` | Basis points of yield: `(yield₁ − yield₀) × 100`, so 4.20% → 4.30% is `10`. For bonds, which are measured by yield, and the breakeven, a spread of two yields. |

**`realized_dir`** (not filled yet): intended values `up`, `down`, `flat`, per the legacy design.

**`data_source`** — where the prices behind the row came from.

| Value | Meaning |
| --- | --- |
| `yahoo` | Daily closes from Yahoo Finance, via `daily_bars` (whose `source` names the exact ticker). |
| `fred` | The breakeven's, the yuan's and the 2-year yield's daily values from FRED, via `daily_bars` (`fred:T5YIE`, `fred:DEXCHUS`, `fred:DGS2`). |

**`quality`** — how the move was measured.

| Value | Meaning |
| --- | --- |
| `daily_close` | From daily closing prices, not intraday data: the move includes everything else that happened that day, not only the release. |

## surprises

**In plain words:** for every CPI release and jobs report, how far the number landed from what was expected. One
row is one release, one CPI measure and one way of saying what was expected — "in August 2022
(released 2022-09-13), core CPI rose 0.57% against a nowcast of 0.48%: a surprise of +0.09 percentage points".

It exists because the market moves on the part of a release it did not expect.
[Step 4](steps/step-4-surprise.md) pairs each surprise with that release's move in `observations`
and asks whether bigger surprises bring bigger moves. There is no free history of what forecasters
expected, so each release gets two expected values, and step 4 compares the answers they give.

Filled by `uv run fortuneteller load-surprises` (step 4, and rung 1 for payrolls). Key:
(`event_id`, `measure`, `baseline`). 1,287 CPI rows on 2026-10-05: against the 12-month trend, core
342 (from 1998) and headline 635 (from 1973); against the nowcast, 155 each (from 2013). 844
payroll rows on 2026-10-06 against the trend (from 1956): every stored jobs report but the first
twelve; and, from 2026-10-09, 148 against the payroll model (from 2014). Against Nasdaq's consensus,
from 2026-10-09: core 220, headline 219 and payrolls 222, all from 2008. From 2026-10-12
([step 4](steps/step-4-more-events.md)): retail sales 291 against the trend (from 2002) and 214
against the consensus, core PCE 300 and 216, GDP 135 (from 1993) and 70. The Fed's sentiment rows
are filled by `uv run fortuneteller load-sentiment` instead, and `load-surprises` keeps them: 376
on 2026-11-03, from 2000 ([the Fed statement's sentiment](steps/fed-statement-sentiment.md)).

Example row:

| `event_id` | `measure` | `baseline` | `actual_mom` | `expected_mom` | `surprise` |
| --- | --- | --- | --- | --- | --- |
| 120220913 | `core` | `nowcast` | 0.567 | 0.480 | 0.087 |

| Column | Type | Meaning |
| --- | --- | --- |
| `event_id` | BIGINT, **PK** | The release, an `event_instances.event_id`. Core and headline come out in the same BLS release, so they share it. |
| `measure` | TEXT, **PK** | Which number; see below. |
| `baseline` | TEXT, **PK** | Where the expected value came from: the `name` of an expectation source in `expectations.EXPECTATION_SOURCES`; see below. |
| `actual_mom` | DOUBLE | The month-over-month change **as first published**: for CPI in percent (`0.567` means +0.567%); for `payrolls` in thousands of jobs (`315` means +315,000); for retail sales and core PCE in percent month on month, for GDP in percent quarter on quarter, annualized; for the euro-area measures the year-on-year rate in percent; for `ism_pmi` the index itself; for `initial_claims` the week's new claims in thousands; for the Fed's sentiment, the statement's index. The number the market saw, not today's revised one. |
| `expected_mom` | DOUBLE | What `baseline` expected that change to be, in the same unit. |
| `surprise` | DOUBLE | `actual_mom − expected_mom`: percentage points for CPI, retail sales, core PCE, GDP and flash HICP, thousands of jobs for payrolls, thousands of claims for `initial_claims`, index points for ISM. Positive means hotter or stronger than expected. |

### Values

**`measure`** — which number the row is about:

| Value | Meaning |
| --- | --- |
| `core` | CPI without food and energy (FRED `CPILFESL`). Step 4's verdicts are about this one: markets have traded core since the 2000s. First-published history starts in 1997. |
| `headline` | All items (FRED `CPIAUCSL`), the series `event_instances.actual` holds. Shown as context, without a verdict. |
| `payrolls` | The jobs report's monthly change in total non-farm payrolls (FRED `PAYEMS`), in thousands: the month's first level minus the previous month's level as revised that same day. With `trend_12m`, `payroll_model` and `nasdaq_consensus`. |
| `retail_sales` | Retail and food services sales (FRED `RSAFS`), advance estimate: the change against the previous month's level as revised that same day. With `trend_12m` and `nasdaq_consensus`. |
| `core_pce` | PCE prices without food and energy (FRED `PCEPILFE`), the same way. With `trend_12m` and `nasdaq_consensus`. |
| `gdp` | Real GDP (FRED `GDPC1`), advance estimate: the change against the previous quarter as revised that same day, annualized. Its `trend_12m` averages the previous four quarters. With `trend_12m` and `nasdaq_consensus`. |
| `euro_core` | The euro area's flash HICP without energy, food, alcohol and tobacco, year on year, in percent, as TradingView's calendar shows it ([euro-area inflation](steps/euro-inflation.md)). With `tradingview_forecast` only. |
| `euro_headline` | The euro area's flash HICP, all items, the same way. With `tradingview_forecast` only. |
| `ism_pmi` | The ISM's US manufacturing index, in points (above 50, growing), as TradingView's calendar shows it ([the ISM survey](steps/ism-manufacturing.md)). With `tradingview_forecast` only. |
| `initial_claims` | The week's initial jobless claims, in thousands, as first printed: FRED's `ICSA` where it has the same week that day, else TradingView's calendar ([jobless claims](steps/jobless-claims.md#the-first-print-from-fred)); a lesser release, whose shared days are left out of its own tables and count for no other flow. With `nasdaq_consensus` and `tradingview_forecast`. |
| `de_zew` | ZEW's Economic Sentiment Index for Germany, in points (the share of optimistic analysts minus pessimistic), as TradingView's calendar shows it ([Germany's calendar](steps/germany-calendar.md)); a lesser release, as `initial_claims`. With `tradingview_forecast` only. |
| `de_ifo` | Ifo's Business Climate index for Germany, in points (2015 = 100), the same way. With `tradingview_forecast` only. |
| `de_cpi` | Germany's flash CPI, year on year, in percent, the same way. With `tradingview_forecast` only. |
| `ca_cpi` | Canada's CPI, all items, year on year, in percent, the same way ([Canada](steps/canada.md)); its kind is read from the actual at its one decimal. With `tradingview_forecast` only. |
| `ch_cpi` | Switzerland's CPI, year on year, in percent, the same way ([Switzerland](steps/switzerland.md)), its kind likewise. With `tradingview_forecast` only. |
| `us_ppi` | US producer prices for final demand (finished goods before 2014), month on month, in percent, as TradingView's calendar shows it ([the US releases](steps/us-releases.md)); a lesser release, as `initial_claims`, its kind read from the actual at its one decimal. With `tradingview_forecast` only. |
| `us_housing` | US housing starts, new homes begun in the month at a yearly rate, in millions (`1.427` means 1,427,000), a shown value above 100 read as thousands, since TradingView shows thousands on some releases to 2017 (its scale label and raw counts each wrong on one); its kind read from the actual at its three decimals, a thousand homes. With `tradingview_forecast` only. |
| `us_durable` | US durable goods orders, the headline, month on month, in percent, as TradingView's calendar shows it ([the US releases](steps/us-releases.md)); a lesser release, its kind read from the actual at its one decimal. With `tradingview_forecast` only. |
| `us_jolts` | US job openings (JOLTS), in millions, as TradingView's calendar shows it ([the US releases](steps/us-releases.md)); a lesser release, its kind read from the actual at its three decimals, a thousand jobs. With `tradingview_forecast` only. |
| `us_umich` | The University of Michigan's consumer sentiment, the preliminary reading, in index points, as TradingView's calendar shows it ([the US releases](steps/us-releases.md)); a lesser release, its kind read from the actual at its one decimal. With `tradingview_forecast` only. |
| `sentiment` | A Fed statement's sentiment index (Gardner, Scotti and Vega's dictionary, about −1 to 1, positive for a stronger economy or higher inflation), every decision since 2000 but the first ([the Fed statement's sentiment](steps/fed-statement-sentiment.md)). With `previous_statement` only. Context, without a verdict. |
| `sentiment_holds` | The same, on holds only: decisions whose target rate is unchanged. The verdict's measure. |

**`baseline`** — what "expected" means:

| Value | Meaning |
| --- | --- |
| `trend_12m` | The average of the previous 12 months' first-published changes, counting only those published before the release day. Available for every release once a year of history exists, but it measures surprise against the trend, not against what the market expected. |
| `nowcast` | The Cleveland Fed's model estimate, the last one published before the release day. Close to what the market saw, but only from 2013. |
| `nasdaq_consensus` | The consensus published on Nasdaq's economic calendar before the release, checked against TradingView's, or TradingView's forecast where Nasdaq has no row or did not answer that run ([consensus fallback](steps/consensus-fallback.md)); counted as known by the end of the day before. Core CPI, headline CPI and payrolls, from 2008 ([free consensus](steps/free-consensus.md)); retail sales, core PCE and GDP from 2008 too ([step 4](steps/step-4-more-events.md)); initial jobless claims from 2013 ([jobless claims](steps/jobless-claims.md)). |
| `tradingview_forecast` | The euro-area and German measures, `ism_pmi` and `initial_claims`: TradingView's forecast on its calendar, counted as known by the end of the day before in the release's zone; unchecked (Nasdaq's calendar lists no euro-area flash, and ISM's is not asked for; for claims it is context beside Nasdaq's). From 2014-11, 2013-04 and 2013-03; ZEW from 2013-10, Ifo from 2018-02, the German flash CPI from 2014-11. |
| `previous_statement` | The Fed's sentiment only: the index of the statement of the decision just before, never reaching further back. |
| `payroll_model` | Payrolls only: a least-squares forecast from ADP's change, the jobless-claims change and the 12-month trend, each as first published, refitted before every report on earlier reports only ([nfp-forecast](steps/nfp-forecast.md)). From 2014; none for June–August 2022, when ADP paused. |

## effect_size_matrix

The measured counterpart of `effect_size_seed`: one row per event type × instrument, computed from
`observations`. Created but empty. The MVP steps print their measurements, and none is planned to
write here yet. Key: (`event_type`, `instrument`).

| Column | Type | Meaning |
| --- | --- | --- |
| `event_type` | TEXT, **PK** | An `event_types.event_type`. |
| `instrument` | TEXT, **PK** | An `instruments.symbol`. |
| `direction` | TEXT | Measured typical direction. |
| `mag_per_sd` | DOUBLE | Typical move per one standard deviation of surprise. |
| `mag_ci_low` | DOUBLE | Lower end of the confidence interval for `mag_per_sd`. |
| `mag_ci_high` | DOUBLE | Upper end of the confidence interval for `mag_per_sd`. |
| `median_half_life` | TEXT | Typical duration of the move, in the `reaction_half_life` buckets. |
| `hit_rate` | DOUBLE | Share of events where the instrument moved in `direction`. |
| `n_obs` | INTEGER | Number of observations behind the row. A number with a small `n` means little. |
| `surprise_dep` | TEXT | Whether the move depends on the size of the surprise. |
| `last_calibrated` | TIMESTAMP | When the row was last computed. |

### Values

Nothing fills this table yet. When something does, `direction` and `median_half_life` take the same
values as `effect_size_seed.direction` and `effect_size_seed.reaction_half_life` above, and
`surprise_dep` the same `yes` / `no` as `effect_size_seed.surprise_dependent`.


## The page's catalogs

*Added 2026-12-09* ([step 96](steps/languages.md)). Not a table: one JSON file per language in
`src/fortuneteller/catalog/<code>.json`, the codes in `LANGUAGES` (`en`, `fr`, `de`, `it`, `es`,
`nl`, `zh-Hans`, `ja`, `uk`), all with the same keys, filled into `predicts.html` at its
`__CATALOGS__` mark.

- `lang.name`: the language in its own name, for its chip.
- `check.number_words`: the language's number words (a list), which a text in it may not use:
  numbers are written in digits.
- Every other key: a reader-visible string, plain or an ICU MessageFormat template (`{name}`,
  `{n, plural, …}`, `{x, select, …}`), named by the part of the page it belongs to (`tab.`,
  `card.`, `history.`, `stats.`, `market.<symbol>`, `hint.<symbol>`, `region.<key>` …).
  *Amended 2026-12-09* (row 2a): `plain.<symbol>`, a market in a sentence, the same in English as
  `PLAIN_MARKETS`; `stated.`, a stated forecast's outcome and note; `kind.<key>` and
  `kind.<key>.words`, the Stats tab's kinds by their keys in `KINDS` (`news`, `grounded`,
  `long_run`, `food`, `report_day`); `chart.`, the day-by-day charts.
  *Amended 2026-12-10* (row 3a): `study.<id>.<part>`, the Studies tab's own words, HTML kept,
  `<id>` a study section's id (`sayings`, `mortgage`, `pump`, `sweets`, `softs`, `layoffs`,
  `depumptoday`, `depump`, `ofgem`, `basket`, with `basket.<country>` and `basket.usda`), `<part>`
  `title`, `hint` (`hint2` the second), `said` (the findings' list items) or `head1`…`head4` (the
  German pump table's column heads).
  *Amended 2026-12-10* (row 3b): `lines.colon`, `lines.gap` and `lines.signed`, how a study line
  joins its name and parts and shows a signed number, set by hand; `saying.<name>` and
  `saying.rule.<name>`, a saying's name and claim, `saying.` its record and verdicts;
  `usda.group.<group>`, an ERS food group, `usda.` its forecast and records.

**The page's data block, row 2a's parts** (*added 2026-12-09*): facts and keys, never a sentence.
A stated forecast carries `shape` (`news`, after news; `run`, a market's next span; `home`, home
prices' next 12 months), `market`, `direction`, `made`, `until`, `base` (the day or month it is
measured from; none for `news`, measured from the close before the news), `right`, `called` and
`unit` (`cases`, or the span: `tomorrow`, `week`, `month`, `year`). A kind carries `kind` (its key)
and `rows`. *Amended 2026-12-09* (row 2b): `sub.`, the stats sub-page's words, written by Python
(`say`, a port of the page's formatter, with Babel's plural rules and number formats) at
`docs/predicts/stats/index.html` in English and `docs/predicts/stats/<code>/index.html` in each
other language; its closed lists (tags, confidence, horizon, grades, verdicts) are selects whose
options are their values with each run of non-word characters as `_` (`doesn_t_hold`). The charts are markup whose words are catalog keys in `data-t`, `data-t-html` and
`data-t-aria` attributes, their arguments in `data-t-args` (and `data-t-html-args`,
`data-t-aria-args`) as JSON; a `kind` argument is a kind's key, named by the page.
*Amended 2026-12-10* (row 3b): a line of `sayings` or `usda` carries its codes (`saying`, the
saying's English name, and `verdict`, `holds`, `does not hold` or `too few`; or `group`, ERS's
group name), `name`, the catalog key of its bold name, and `says`, its parts as `[key, args]`; an
argument is a value, `{"key": k}` (a catalog string) or `{"sign": "plus"|"minus", "n": x}` (a
signed number to one decimal), a year passed as text. The page words them; so does Python's
`line_words`.
