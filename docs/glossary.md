# Glossary

Every acronym, ticker, and piece of jargon this project uses. If a term appears in a FortuneTeller
document and is not obvious from plain English, it belongs here.

Terms are grouped by what they are about, alphabetical within each group.

**Sections:** [The product](#the-product) · [Economic releases](#economic-releases-the-events) ·
[Instruments & markets](#instruments--markets) · [Measuring the effect](#measuring-the-effect) ·
[Confidence & calibration](#confidence--calibration) · [Data sources](#data-sources) ·
[Codebase & toolchain](#codebase--toolchain) · [Project shorthand](#project-shorthand)

---

## The product

- **Corroboration** — confirming a fast-but-unreliable report against slower, more reliable sources
  before acting on it. Prevents trading a rumour.
- **Detection** — the noisy front half of the pipeline: noticing that an event happened at all, from
  news, wires, or feeds. Hardest part of the system; deliberately last on the roadmap.
- **Entity linking** — deciding *which* instruments and countries a piece of text is actually about
  ("Apple supplier fire" → `AAPL`). Turns prose into rows the predictor can use.
- **Event** — something that happens in the world which may move markets: a data release, a
  decision, a disaster, a headline.
- **Event type** — the category an event belongs to (`CPI / inflation surprise`, `war / conflict
  escalation`, …). The reference taxonomy holds 31 of them; the MVP uses exactly one.
- **HFT** (High-Frequency Trading) — trading strategies competing on microseconds. **This project is
  explicitly not that**: the latency budget is seconds to minutes, because the product is a warning,
  not an execution engine.
- **Instrument** — a tradable thing whose price we measure: an index, a currency, a bond yield, a
  commodity, a coin.
- **Latency budget** — how long the system may take between event and warning. Seconds to minutes
  here, which is why a single process is enough and streaming infrastructure is not needed.
- **Polarity** — whether an event type is inherently good, bad, or context-dependent for risk
  assets (`positive`, `negative`, `both`).
- **Prediction** — the system's statement about what a market will do. Today it is a direction
  only, for a link that holds walk-forward, printed with its record as counts and its band; never
  a probability until one proves honest ([the record, not a probability](steps/record-not-probability.md)).
- **Scheduled vs unscheduled** — a scheduled event has a known date and a published expectation
  (CPI, a Fed meeting); an unscheduled one does not (an invasion, a hack). Scheduled events are
  measurable first, which is why the MVP uses one.
- **Tier** — a rough importance ranking of an event type, used to prioritise attention.
- **Warning** — the user-facing output: today a call on release day (a market's direction, its
  walk-forward record as counts and its band), delivered as a popup and on the scoreboard, or a
  span's answer after a kind of event (*up*, *down*, *about the same*, *can't say*, with the
  counts).

## Economic releases (the events)

- **Actual** — the number a release actually printed.
- **ADP** (ADP National Employment Report) — a private payroll processor's monthly count of
  private-sector jobs, published two days before the jobs report and watched as a preview of it.
  Changed method in 2022 after a three-month pause; FRED has each method as its own series.
- **Consensus** — what forecasters collectively expected the release to be, published in advance by
  economic calendars. The reference point that makes "surprise" meaningful, and the **scarcest free
  data in this project** — actuals are easy, history of expectations is not. The free stand-in used
  is Nasdaq's calendar consensus ([free consensus](steps/free-consensus.md)).
- **Core vs headline** — *headline* includes food and energy prices; *core* strips them out because
  they are volatile. Markets usually react more to core.
- **BoE** (Bank of England) — the UK's central bank; its Monetary Policy Committee sets **Bank
  Rate**, the rate the Bank pays on reserves, eight times a year (monthly until 2016). The Bank
  publishes every change of Bank Rate since 1694 ([step 25](steps/other-central-banks.md)).
- **BoJ** (Bank of Japan) — Japan's central bank; its Policy Board sets the short-term policy
  rate eight times a year, announced when the meeting ends, around midday Tokyo
  ([step 25](steps/other-central-banks.md)).
- **BoC** (Bank of Canada) — *added 2026-11-22* ([Canada](steps/canada.md)): Canada's central
  bank; its Governing Council sets the target for the overnight rate eight times a year, announced
  at 09:00 Toronto to 2012, 10:00 to 2023 and 09:45 from 2024. Its daily series of the target is
  Valet `V39079`; every change from 2008 is in `data/seed/boc-changes.csv`.
- **SNB** (Swiss National Bank) — *added 2026-11-23* ([Switzerland](steps/switzerland.md)):
  Switzerland's central bank; it sets its rate at a quarterly assessment, announced at 09:30
  Zurich, and has also moved between them. Until 2019-06 it set a target range for three-month
  franc LIBOR, read here by its midpoint; since, its policy rate.
- **Minimum exchange rate** — *added 2026-11-23* ([Switzerland](steps/switzerland.md)): the SNB's
  floor of 1.20 francs to the euro, set 2011-09-06 and ended 2015-01-15; not a rate decision.
- **CPI** (Consumer Price Index) — the main US inflation measure, published monthly by the
  **BLS**, usually 8:30 a.m. New York time. The MVP's single event type: frequent, scheduled,
  heavily forecast, and reliably market-moving.
- **ECB** (European Central Bank) — sets the euro area's interest rates; its Governing Council
  decides eight times a year (monthly until 2015). Its decisions are the first non-US event
  ([ECB decisions](steps/ecb-decisions.md)). **Euro area** — the countries that use the euro.
  **Deposit facility rate** — what the ECB pays banks on overnight deposits, the rate it has steered
  by since its rates went negative; **main refinancing rate** — what it charges on its weekly loans.
  A decision's kind is read from the first where the calendar lists it, from 2015-12-03
  ([what follows an ECB decision](steps/what-follows-ecb.md)).
- **Fed / FOMC** (Federal Open Market Committee) — the committee that sets the US policy interest
  rate, meeting eight times a year with a decision at 2:00 p.m. New York time.
- **Flash estimate** — Eurostat's first print of the month's euro-area inflation, around the first
  working day of the next month at 11:00 Frankfurt; the final follows two weeks later
  ([euro-area inflation](steps/euro-inflation.md)).
- **Hole** — a span whose start or end close falls after a gap of missing closes in a market's
  data, such as US markets shut from 2001-09-11 to 2001-09-14; `follows` leaves such an event out
  on that market and counts it in its `out/hole` column ([what follows](steps/what-follows.md)).
  An event before a market's first close, or after its last, is in neither column: none of
  Alcoa's 16 reports before Howmet's closes start (2016-11-01) is counted (the owner, 2026-11-20).
  *Amended 2026-12-08* ([step 93](steps/unemployment-after-layoffs.md)): on a monthly series, a
  span over a month with no reading.
- **Yearly test** — *added 2026-12-03* ([step 74](steps/china-food-basket.md)): step 65's test
  over the year ([the food basket](steps/food-basket.md)). Each span of the *yearly grid* is
  *called* up or down by the way more earlier spans went; a *tie* calls nothing, an *unchanged*
  span is left out, the first 5 only start the count. *Holds* needs at least 30 called, 60%
  right and p < 0.01; under 30 called is *too few*.
- **Yearly grid** — *added 2026-12-02* ([step 72](steps/germany-foods.md)): the 12-month spans of
  the yearly test, one from each month a year apart from a series' first month (January to
  January for a series starting in January); see [step 65](steps/food-basket.md).
- **COICOP** — *added 2026-12-02* ([step 72](steps/germany-foods.md)): the UN's classification of
  what households buy, used by every European price index; Eurostat moved to its 2018 version in
  2026 (codes such as `CP0111`, cereals).
- **HICP** (Harmonised Index of Consumer Prices) — the euro area's inflation measure, the
  counterpart of US CPI, published by **Eurostat**.
- **Index effect** — a company's shares rising against the index when it is announced to join
  it, as index funds will have to buy them ([S&P 500 additions](steps/sp500-additions.md)).
- **Inter-meeting (unscheduled) decision** — a Fed rate change made outside the published meeting
  calendar, usually in a crisis (2001, 2008, March 2020). Stored with `scheduled = false`.
- **Jobless claims (initial claims)** — the weekly count of new unemployment-insurance filings,
  published each Thursday; its 4-week average smooths the weekly noise. Rises when layoffs rise.
- **JOLTS** (Job Openings and Labor Turnover Survey) — *added 2026-11-28*: the government's monthly
  count of unfilled jobs, out at 10:00 New York about five weeks after the month; `jolts` in
  [the US releases](steps/us-releases.md).
- **Michigan sentiment** — *added 2026-11-28*: the University of Michigan's survey of how
  confident US households feel, a preliminary reading mid-month and a final one at its end, both at
  10:00 New York; `umich` reads the preliminary ([the US releases](steps/us-releases.md)).
- **Housing starts** — *added 2026-11-28*: new homes begun in the month, at a yearly rate in
  millions, out at 08:30 New York with building permits; `housing` ([the US
  releases](steps/us-releases.md)).
- **Durable goods orders** — *added 2026-11-28*: new orders for goods meant to last three years or
  more, such as machines and aircraft, as a change on the month; `durable` ([the US
  releases](steps/us-releases.md)).
- **Survey week** — the week that includes the 12th of the month: the week the jobs report's
  payroll survey counts. The jobs-report forecast compares claims between survey weeks.
- **GDP** (Gross Domestic Product) — total economic output; a quarterly growth release.
- **Initial release / first print** — the value a statistical agency publishes the first time,
  before later revisions. The only version the market could have reacted to on the day, so it is the
  version this project measures against.
- **MoM / YoY** (month-over-month / year-over-year) — whether a change is measured against last
  month or the same month a year ago. Mixing the two silently corrupts a surprise calculation.
- **NFP** (Non-Farm Payrolls) — the monthly US jobs report, usually the first Friday, 8:30 a.m. New
  York time. Traditionally the biggest scheduled mover after CPI and the Fed.
- **PCE / core PCE** (Personal Consumption Expenditures price index) — the Fed's preferred US
  inflation measure, published monthly by the Bureau of Economic Analysis at 8:30 a.m. New
  York time; *core* leaves out food and energy ([more events](steps/step-4-more-events.md)).
- **ICB** (International Crisis Behavior project) — *added 2026-11-18* ([war](steps/war.md)): a
  dataset of international crises since 1918, each with the date its trigger came and a code for
  what set it off (`triggr`, from a verbal act to a violent act) and how violent it became (`viol`).
  Step 26 takes every crisis since 1970 whose trigger is a *violent act*.
- **Billion-dollar list** — *added 2026-11-19* ([floods](steps/floods.md)): NOAA's Billion-Dollar
  Weather and Climate Disasters list, every US weather event of a billion dollars or more in
  today's dollars, 1980 to 2024, with its type and begin and end day; no longer updated, archived.
- **Flood** — *added 2026-11-19* ([floods](steps/floods.md)): a row of the billion-dollar list
  typed `Flooding` that has a day: not one beginning on a month's first and lasting 30 days or more.
- **EPS** (earnings per share) — *added 2026-11-19* ([earnings](steps/earnings.md)): a company's
  quarterly profit divided by its shares, as Nasdaq's earnings calendar gives it beside the
  analysts' consensus and the surprise in %, which sets the report's kind: *above* at +2% or more,
  *below* at −2% or less, *as expected* between.
- **Dow member** — *added 2026-11-19* ([earnings](steps/earnings.md)): one of the 30 companies in
  the Dow Jones Industrial Average on a given day, by the index's dated changes since 2008
  (`data/seed/dow.csv`); a former member counts for the days it was in.
- **HURDAT2** — *added 2026-11-18* ([weather](steps/weather.md)): the National Hurricane Center's
  Atlantic best-track record, every storm since 1851 every six hours, with each landfall as its own
  row at its UTC minute, place and wind; status `HU` is a hurricane, 64 knots or more.
- **Landfall** — *added 2026-11-18* ([weather](steps/weather.md)): a storm's centre crossing the
  coast; step 28's one kind is a storm's first landfall on the US mainland or the Florida Keys as a
  hurricane.
- **Hack** — *added 2026-11-18* ([crypto](steps/crypto.md)): a theft of $100 million or more
  from a crypto exchange, protocol or wallet, by the amount on DefiLlama's list; the one kind of
  `follows --event crypto`.
- **Violent act** — *added 2026-11-18* ([war](steps/war.md)): ICB's trigger type 9, a border
  clash, a border crossing, an invasion of air space, a sinking, a bombardment or an invasion that
  sets off an international crisis; the one kind of `follows --event war`, known the day it
  happens.
- **ISM** (Institute for Supply Management) — publishes the US manufacturing PMI at 10:00 New
  York on the month's first working day ([the ISM survey](steps/ism-manufacturing.md)).
- **ZEW** (Leibniz Centre for European Economic Research) — its *Economic Sentiment Index* asks
  financial analysts whether Germany's economy will be better or worse in six months, out at 11:00
  Frankfurt in the month's second or third week ([Germany's calendar](steps/germany-calendar.md)).
- **Ifo** (Ifo Institute, Munich) — its *Business Climate* index surveys German firms on their
  current business and their outlook, out at 10:00 Frankfurt late in the month.
- **German flash CPI** (TradingView's *Inflation Rate YoY Prel*) — Destatis's first print of the
  month's German inflation, at 14:00 Frankfurt, after six states have published theirs that
  morning.
- **National election** — a country's vote for its president or parliament, here a dated shock with
  no forecast: its result lands when the polls close, and the market's reaction is the next
  trading day ([elections](steps/elections.md)).
- **Tariff action** — a presidential document that imposes, raises, lowers, suspends or ends an
  additional US import duty, dated by its signing; a dated shock with no forecast
  ([tariff actions](steps/tariffs.md)). Under **Section 232** (national security), **Section 301**
  (unfair trade practices), **Section 201** (safeguards against a surge of imports) or **IEEPA**
  (the International Emergency Economic Powers Act).
- **Debt limit** (debt ceiling) — the most the US Treasury may borrow, set by law; when it is
  reached Treasury uses **extraordinary measures** (accounting steps that free room under the
  limit) until Congress raises or suspends it, or until the **X-date**, the day Treasury expects
  to run out of cash ([the debt limit](steps/debt-limit.md)).
- **G7 / G8** (Group of Seven) — the yearly summit of the leaders of the US, Japan, Germany, France,
  the UK, Italy and Canada, with the EU; the G8 with Russia, 1997–2013 ([summits](steps/summits.md)).
- **G20** (Group of Twenty) — nineteen countries, the EU and since 2023 the African Union; its
  leaders have met since the crisis of 2008.
- **Communiqué** — the joint statement a summit's leaders issue, normally on its last day.
- **Too few** (raw move) — a cell with fewer than ten event days, given no verdict.
- **PMI** (Purchasing Managers' Index) — a survey-based activity gauge where above 50 means
  expansion, below 50 contraction.
- **NBS** (National Bureau of Statistics of China) — *added 2026-11-23* ([China](steps/china.md)):
  publishes China's inflation, factory output, retail sales and GDP, and with a purchasing
  federation the official PMIs, manufacturing and services.
- **PPI** (producer price index) — prices factories charge; China publishes it at the same minute
  as its CPI, so the two share one flow ([China](steps/china.md)). The US's, `ppi`, is a flow of its
  own, from 2026-11-28 ([the US releases](steps/us-releases.md)).
- **Release moment** — *added 2026-11-23* ([China](steps/china.md)): the minute a country publishes
  one or more reports; reports of one moment cannot be told apart, so they make one flow, its
  kind read from one report named in its spec.
- **Reference month** — the month a release *measures*, as opposed to the day it is *published*.
  August CPI has an August reference month and a mid-September release date. Confusing the two is
  the classic way to measure the wrong days.
- **Release calendar** — the published schedule of when economic data comes out. Needed to know
  which days to measure.
- **Revision** — a later correction to an already-published figure. Real, but invisible to the
  market on release day; see **initial release**.
- **Seasonal adjustment (SA)** — smoothing out predictable within-year patterns so months are
  comparable. `CPIAUCSL` is the seasonally adjusted headline series.
- **Surprise** — `actual − expected`. The thing that actually moves prices: the expected part is
  already in the price before the release.
- **Surprise_sd / standardized surprise** — the surprise divided by how big surprises usually are
  for that release (its standard deviation). Makes a CPI miss and a payrolls miss comparable on one
  scale. `"unknown"` when there is too little history to standardize.
- **Tone / Net Index** — how hawkish a Fed statement sounds, counted from adjective–noun phrases
  ("higher inflation" hawkish, "slower growth" dovish) on a published word list: hawkish over all
  phrases minus dovish over all phrases, plus 1, so 0 is all dovish and 2 all hawkish. No phrase,
  no tone ([the Fed statement's tone](steps/fed-statement-tone.md)).
- **Hold** — a Fed decision after which the target rate is the one of the day before it.
- **Sentiment index** — how strong a Fed statement reads on Gardner, Scotti and Vega's dictionary
  built from the FOMC's own statements: each **keyword** (a topic word such as "unemployment" or
  "inflation") times its closest **modifier** (a word such as "declined" or "elevated", scored 1, 0
  or −1), plus long phrases and future-policy rules, summed over the square root of the words. About
  −1 to 1; positive means a stronger economy or higher inflation
  ([the Fed statement's sentiment](steps/fed-statement-sentiment.md)).

## Instruments & markets

- **Asset class** — the family an instrument belongs to: equity index, single stock, rates/bond, FX,
  commodity, crypto, volatility, credit, freight.
- **BDI** (Baltic Dry Index) — cost of shipping dry bulk cargo; a gauge of global trade demand.
- **Basis point** (bp, "bip") — one hundredth of a percent (0.01%). Bond and rate moves are quoted
  in bps: "10Y up 8 bps" means the yield rose 0.08 percentage points.
- **ALL** (Allstate) — *added 2026-11-18* ([weather](steps/weather.md)): the shares of a large US
  home and car insurer, listed 1993-06-03; closes 16:00 New York. Yahoo's `ALL`. No expected sign.
- **BRN** (Brent crude) — the global oil price benchmark, traded on ICE. Measured from
  2026-10-27 ([more outcomes](steps/more-outcomes.md)) as Yahoo's `BZ=F`, the front month, at its
  14:30 New York settlement.
- **BTC** (Bitcoin) — the crypto bellwether. Measured from 2026-10-27 as Yahoo's `BTC-USD`, the
  UTC day's last price; its weekend bars are dropped, as every market's are. *Amended 2026-11-25*
  ([step 59](steps/crypto-weekends.md)): its weekend closes are stored, read only to grade a guess (*weekend close*).
- **BUND / FGBL** — the German 10-year government bond and its futures contract (Eurex); the
  eurozone's risk-free benchmark. Free price history is awkward, which is why the MVP uses the US
  10-year instead.
- **Carry trade** — borrowing in a low-interest currency (classically the yen) to buy
  higher-yielding assets elsewhere. Profitable while calm; unwinds violently when the funding
  currency's rates rise.
- **CDS** (Credit Default Swap) — insurance against a borrower defaulting; its price is a direct
  read on perceived default risk.
- **COIN** (Coinbase) — *added 2026-11-18* ([crypto](steps/crypto.md)): the shares of the largest
  US crypto exchange, listed 2021-04-14; closes 16:00 New York. Yahoo's `COIN`. No expected sign.
- **COMP** (Nasdaq Composite) — the index of every Nasdaq-listed stock, the growth end of US
  equities; closes 16:00 New York. Yahoo's `^IXIC`. Takes the S&P 500's expected sign.
- **Contagion** — a shock spreading from where it started to firms or markets exposed to it: one
  bank's failure raising doubts about similar banks.
- **DAX** — Germany's index of its 40 largest listed companies, closing 17:30 Frankfurt time. One
  of the two European markets in [cross-country effects](steps/cross-country.md), with the
  **Euro Stoxx 50** (`SX5E`), the euro area's 50 largest.
- **DXY** (US Dollar Index) — the dollar measured against a basket of major currencies (mostly the
  euro). Rises on risk-off and on hawkish Fed expectations.
- **ETH** (Ether) — *added 2026-11-18* ([crypto](steps/crypto.md)): the second-largest coin, as
  Yahoo's `ETH-USD` from 2017-11-09, the UTC day's last price as bitcoin's; weekend bars dropped
  (*amended 2026-11-25*, [step 59](steps/crypto-weekends.md): stored, read only to grade a guess, as bitcoin's).
  No expected sign.
- **ES** (E-mini S&P 500 future) — the futures contract on the S&P 500, which trades nearly around
  the clock and therefore reacts to releases outside US stock-market hours.
- **GBPUSD** — the pound in dollars; *up* is the pound stronger (step 25).
- **USDJPY** — dollars in yen, Yahoo's `JPY=X`; *up* is the yen weaker (step 25).
- **USDCAD** — *added 2026-11-22*: dollars in Canadian dollars, Yahoo's `CAD=X`, closed as the
  euro is, at 00:00 London; *up* is the Canadian dollar weaker ([Canada](steps/canada.md)).
- **USDCHF** — *added 2026-11-23*: dollars in francs, Yahoo's `CHF=X`, closed as the euro is, at
  00:00 London; *up* is the franc weaker ([Switzerland](steps/switzerland.md)).
- **USDCNY** — *added 2026-11-23*: dollars in yuan (onshore), FRED's `DEXCHUS`, the Federal
  Reserve's noon buying rate in New York, kept from 2010-06-21; *up* is the yuan weaker. Held to the dollar from 2008-07 to 2010-06 and kept within a
  daily band around the central bank's fixing since ([China](steps/china.md)).
- **EURUSD** — the euro in dollars, the dollar index's largest weight (58%), so mostly its mirror;
  it takes the dollar index's expected sign reversed. Yahoo's `EURUSD=X`, whose daily close is the
  price at 00:00 London of the bar's own day, so the bar after a US release is the next London
  day's.
- **Flight to safety** — money leaving risky assets for havens (Treasuries, gold, the dollar, the
  yen) during a shock. Usually lowers Treasury yields; see scenario 6 for when it did not.
- **Front-month / continuous futures** — a futures contract expires, so a long price history is
  stitched together from the contract nearest expiry (the *front month*), switching to the next one
  at each expiry (the *roll*). Yahoo's `GC=F`, `BZ=F` and `KC=F` are such series; their price can jump on a roll day
  for reasons unrelated to any event.
- **Area** — *added 2026-11-22* ([predicts](steps/predicts.md)): one of eight groups of the
  markets: stocks, interest rates and
  inflation, currencies, energy, gold, food, crypto, homes (`AREAS` in the code). Each day's five
  new guesses on the front page are in five areas where the day allows (since 2026-12-02,
  [step 70](steps/five-a-day.md)); from 2026-11-25 to then, one card per area.
- **Region** — *added 2026-12-04* ([step 80](steps/new-page.md)): one of nine groups of the
  markets by place, the page's top row: World markets, the United States, the Euro area, the
  United Kingdom, Germany, Canada, Switzerland, China, Japan. Not an *area*, which is a kind of
  market.
- **Thread** — *added 2026-12-04* ([step 80](steps/new-page.md)): every guess on one market, in
  the order made, each marked *said*, *held* (the same way as the one before) or *changed to*,
  each with its own grade.
- **Front page** — the predictions page, `docs/predicts/index.html`: the tested forecasts, then
  the newest day's guesses as cards, and the earlier open ones folded below (since 2026-12-02,
  [step 70](steps/five-a-day.md); one card per area from 2026-11-25, five cards at most before).
- **Front pull request** — *added 2026-11-22* ([step 51](steps/front-staging.md)): the pull
  request `front-DAY` the evening score opens with that evening's proposal of the front page's
  guesses in `docs/predicts/front.csv`, five new guesses of the day (since 2026-12-02, [step
  70](steps/five-a-day.md)); the owner rewords or removes them and merges it, and the job never
  does.
- **Hand-made guess** — *added 2026-11-24* ([step 56](steps/honest-page.md)): a ledger row
  whose `prompt` is `by-hand`, written outside the evening job and approved by the owner; on the
  stats page and the front page as any guess, in neither guesser's record, lessons or comparison.
- **FX** (Foreign Exchange) — the currency market.
- **Gold / XAU / GC** — gold; `XAU` is its currency-style code, `GC` its COMEX futures symbol. A
  haven asset, sensitive to real interest rates.
- **CORN, WEAT, SOYB** — the Teucrium corn, wheat and soybean funds, which hold those grains'
  futures and roll them over days, so their price has no roll jump; bread, feed and cooking oil
  ([the markets people feel](steps/markets-people-feel.md)). Close 16:00 New York; no expected sign.
- **ITA** — the iShares U.S. Aerospace & Defense ETF; the defence outcome of dated shocks. Closes
  16:00 New York; no expected sign.
- **ITB** — the iShares U.S. Home Construction ETF, US homebuilders; housing and mortgages. Closes
  16:00 New York; no expected sign yet.
- **KC** — arabica coffee, read through ICE's front-month future `KC=F`, which rolls five times a
  year ([coffee](steps/coffee.md)). Settles 13:30 New York; no expected sign.
- **KRE** — an ETF of US regional-bank shares; the market's read on regional-bank stress. Not in
  the instrument universe.
- **Liquidity** — how easily something can be traded without moving its own price. The MVP sticks to
  highly liquid instruments so measured moves reflect the event, not thin trading.
- **Nikkei 225** (`NKY`) — Japan's main stock index, closing at 15:30 Tokyo (15:00 before
  2024-11-05); in the universe from step 25 ([other central banks](steps/other-central-banks.md)).
- **Rates** — the government-bond / interest-rate market. Note the inversion: when bond **prices**
  rise, **yields** fall.
- **Risk-on / risk-off** — the market mood. Risk-on: money into stocks and commodities. Risk-off:
  money into dollars, gold, Treasuries, and volatility spikes.
- **S&P 500** — the index of 500 large US companies; the default "the market" benchmark.
- **SPY** — the largest ETF tracking the S&P 500; a cheap, free-data stand-in for the index.
- **Stablecoin depeg** — a coin meant to hold a fixed value (USDC at $1) trading away from it. A
  systemic-stress signal.
- **SXXP** (STOXX Europe 600) — 600 companies across Europe, computed in Zurich, closing 17:30
  there. Yahoo's `^STOXX`. Takes the DAX's expected sign.
- **TSX** (S&P/TSX Composite) — *added 2026-11-22* ([Canada](steps/canada.md)): Toronto's main
  stock index, Canada's largest listed companies, as Yahoo's `^GSPTSE`, closing at 16:00 Toronto
  (New York's hour and zone). No expected sign.
- **SHCOMP** (Shanghai Composite) — *added 2026-11-23* ([China](steps/china.md)): every share
  listed in Shanghai, Yahoo's `000001.SS`, closing at 15:00 Shanghai. No expected sign.
- **SMI** (Swiss Market Index) — *added 2026-11-23* ([Switzerland](steps/switzerland.md)):
  Zurich's main stock index, Switzerland's largest listed companies, Yahoo's `^SSMI`, closing at
  17:30 Zurich. No expected sign.
- **SIX** (SIX Swiss Exchange) — *added 2026-11-23* ([Switzerland](steps/switzerland.md)): Zurich's
  stock exchange, which computes the SMI and publishes its official close, the one the SMI's
  closes are checked against.
- **Ticker / symbol** — the short code identifying an instrument (`SPY`, `^VIX`). **These strings
  are load-bearing here** — they are join keys between seed data, measurements, and predictions, so
  drift silently breaks lookups.
- **UGA, UNG** — the United States Gasoline Fund and Natural Gas Fund, holding gasoline and
  natural gas futures; petrol at the pump and heating. Close 16:00 New York; no expected sign.
- **UKX** (FTSE 100) — London's 100 largest listed companies, closing 16:30 London (the closing
  auction). Yahoo's `^FTSE`. Takes the DAX's expected sign.
- **UST 10Y** (US Treasury 10-year) — the 10-year US government bond yield; the world's benchmark
  interest rate and the most direct read on an inflation release. Its canonical symbol in
  `instruments.csv` is **`UST10Y / ZN`** (the cash note and its CBOT futures code), mirroring
  `BUND / FGBL`. Measured as a **yield in bps**, so it moves opposite to the bond's price.
- **UST 5Y** (US Treasury 5-year) — the 5-year yield, the front end of the curve and the most
  policy-sensitive maturity. Symbol **`UST5Y / ZF`** (the note and its CBOT futures code), Yahoo's
  `^FVX`, in bps like the 10-year, whose expected sign it takes.
- **UST 2Y** (US Treasury 2-year) — *added 2026-11-27*: the 2-year yield, the short end of the
  curve, moved most by what traders expect the Fed to do next. Symbol **`UST2Y / ZT`** (the note
  and its CBOT futures code), FRED's `DGS2` with a 15:30 New York close, a day late; in bps like
  the 10-year, whose expected sign it takes ([the 2-year yield](steps/two-year-yield.md)).
- **VIX** — the Cboe Volatility Index, the market's expected S&P 500 volatility over the next 30
  days, derived from option prices. The "fear gauge": spikes on shocks.
- **^TNX** — Yahoo Finance's symbol for the US 10-year yield. A *vendor* ticker, deliberately not
  the canonical symbol: keys must not move when the data source does — see **UST 10Y**. Quotes the
  yield in percent (`4.2`); checked on 2026-09-25 against FRED's `DGS10`, which it matches to about
  1 bp.
- **Vendor ticker** — a data provider's own code for an instrument, as opposed to the project's
  canonical symbol. Step 2 maps five: `^GSPC` (S&P 500 index), `^TNX`, `DX-Y.NYB` (dollar index),
  `GC=F` (gold futures), `^VIX`; cross-country two, `^GDAXI` and `^STOXX50E`; more outcomes nine,
  `BZ=F`, `EURUSD=X`, `^IXIC`, `^FVX`, `^FTSE`, `^STOXX`, `BTC-USD`, `ITA` and `XLE`; the markets
  people feel seven, each its own symbol; coffee `KC=F`; step 25 `GBPUSD=X`, `JPY=X` and `^N225`; step 27 `ETH-USD` and `COIN`; step 28 `ALL`; step 52 `CAD=X` and `^GSPTSE`. FRED's series for the breakeven is
  stored as `fred:T5YIE`.
- **XLE** — the Energy Select Sector SPDR ETF, the US energy sector; oil's equity echo. Closes
  16:00 New York; no expected sign.
- **XLU** — the Utilities Select Sector SPDR ETF, US utilities; household bills, bought for their
  rates. Closes 16:00 New York; no expected sign yet.

## Measuring the effect

- **Abnormal return** — the part of a move that is *not* explained by the instrument's ordinary
  behaviour: actual return minus expected return. The honest way to say "the event caused this".
- **Aftershock** — what follows a market shock over the next days to weeks: contagion, a policy
  response, a reversal, the next failure. Used with *shock* (the first reaction, up to the first
  close) and *resolution* (what ends it) in [scenarios](scenarios.md).
- **Baseline** — the ordinary behaviour an abnormal return is measured against: a typical day, or a
  simple model of one.
- **CAR** (Cumulative Abnormal Return) — abnormal returns added up across an event window, to
  capture a move that builds over hours rather than landing at once.
- **Computed baseline / 12-month trend** — step 4's always-available expected value: the average of
  the previous 12 months' first-published m/m changes. Surprise against it is surprise against the
  trend, not against what the market expected.
- **Close-to-close return** — the move from one day's closing price to a later day's closing
  price. The MVP's measure of a release-day reaction, because old price history has closes only.
  Each market's close is at its own time: stocks 16:00 New York, while gold futures' daily close
  is the COMEX *settlement*, 13:30 New York — before a 14:00 Fed decision, so gold's reaction to
  one lands on the next day's close.
- **Ordinary day** — step 3's baseline: a trading day that is no stored event's reaction day (no
  CPI, jobs report or Fed decision), since rung 1's sub-step 6; and, since
  [own years](steps/own-years-baseline.md), none before the flow's first reaction day on that market.
- **The food basket** — *added 2026-11-30* ([step 65](steps/food-basket.md)): the 52 foods and
  drinks of BLS's average prices and CPI's three food indexes, each tested and forecast on its
  own over the year.
- **ONS, mm23, RPI** — *added 2026-12-01* ([the UK's food basket](steps/uk-food-basket.md)): the
  Office for National Statistics, the UK's statistics office; `mm23`, its monthly consumer price
  dataset, each series named by a four-letter ID (CDID) such as CZNT; the Retail Prices Index, the
  UK's older measure of shop prices, kept beside CPI.
- **StatCan, vector** — *added 2026-12-01* ([Canada's food basket](steps/canada-food-basket.md)):
  Statistics Canada, Canada's statistics office; a *vector* is its number for one series, such as
  v41690994 for the CPI's fresh milk index.
- **OECD, MEI, Bundesbank** — *added 2026-12-02* ([Germany's food basket](steps/germany-food-basket.md)):
  the Organisation for Economic Co-operation and Development, whose Main Economic Indicators (MEI)
  gave each member's price indexes on one footing, some on FRED to 2018; the Bundesbank, Germany's
  central bank, which publishes German statistics free through its own web service.
- **Join check** — *added 2026-12-02* ([Switzerland's food basket](steps/swiss-food-basket.md)):
  the test before one series is carried on by another: over ten Januaries, the two must go the
  same way in at least 8 and their rises must be within 0.75 to 1.33 of each other
  (`study.join_check`, from [the UK's food basket](steps/uk-food-basket.md)).
- **Joined price** — *added 2026-12-01* ([the UK's food basket](steps/uk-food-basket.md)): an
  item's price carried forward after its last published month by its own price index: the last
  price times the index's rise since. Used only where the item's own price and its index went the
  same way in at least 8 of 10 years.
- **Day made / day decided** — *added 2026-11-30* ([day by day](steps/day-by-day.md)): a
  prediction's day made is the day it was stated (a live call's release day); its day decided is
  the last day of its span, whose close settles whether it came true.
- **Span** — *added 2026-11-04* ([Legend](legend.md#the-target)): how long after an event its
  move is measured: a day, a week (5 closes), a month (21), a quarter (63) or a year (252).
  *Amended 2026-12-05* ([step 84](steps/mortgage-after-fed.md)): on a weekly series, a week,
  month, quarter and year are 1, 4, 13 and 52 readings.
  *Amended 2026-12-08* ([step 93](steps/unemployment-after-layoffs.md)): on a monthly series, a
  month, quarter and year are 1, 3 and 12 readings.
- **Average price (BLS)** — *added 2026-11-30* ([food basket](steps/food-basket.md)): the US
  city average price of one item in shops, such as a dozen eggs or a pound of white bread, that
  the Bureau of Labor Statistics publishes monthly with CPI; FRED's series `APU0000…`.
- **Base rate** — *added 2026-11-04*: how often a market went one way over every span of a length
  in a kind's own years, events or not. Unlike an *ordinary day*, a span is never "alone": other
  events fall inside a month or a year by design. Unlike the *drift probability*, it counts every
  span, not earlier releases.
  *Amended 2026-11-23* ([step 55](steps/guesses-vs-base-rate.md)): for a guess, which has no kind,
  every run of its length in the market's stored closes before the evening.
- **Cycle** — *added 2026-11-12* ([part 2](steps/what-follows-long.md)): Fed decisions taken as one
  story. A cut cycle runs from a cut to the last cut before the next hike, holds between included;
  a hike cycle likewise; a run of holds is consecutive holds. Over a quarter or a year an answer
  stands only if it also holds counting each cycle once.
- **Excess** — *added 2026-11-23* ([step 55](steps/guesses-vs-base-rate.md)): over a set of
  graded guesses, the number that came true minus the sum of their base rates, often per guess. A
  guesser that only follows a market's drift scores near zero.
- **News guesser / grounded guesser** — *added 2026-11-23* ([step 55](steps/guesses-vs-base-rate.md)):
  the two evening guessers. The news guesser is the guess ledger's, unchanged, the control; the
  grounded guesser also reads the base rates and the forecasts that hold, and its prompt is
  refined one numbered change at a time.
- **Excess move** — *added 2026-11-13* ([step 20, part 1](steps/ceo-scandals.md)): a company's
  move over a span less the S&P 500's over the same closes, in percent: what the company did
  beyond the market.
- **Dev set / test set** — *added 2026-11-14*: the two halves of a labelled set, split by a rule fixed beforehand:
  rules are written and tried on the dev set only, then frozen, and the test set is read once to
  grade them ([a pasted article](steps/article-to-trigger.md)).
- **Exposure score / rubric / spread** — *added 2026-11-21* ([step 42](steps/exposure-scores.md)):
  a model's signed score, −5 to +5, of how a company gains or loses from one thing (oil, rates,
  consumer spending), read from its 10-K by a *rubric* whose bands are named by examples; an
  event's *spread* is the mean excess move of the high scorers less that of the low scorers.
- **10-K / SIC** — *added 2026-11-21*: the 10-K is a US company's annual report to the SEC; its
  Item 1 describes the business. SIC is the Standard Industrial Classification code the SEC files
  each company under; its first two digits are the major group.
- **8-K / EDGAR** — *added 2026-11-14*: an 8-K is the filing a US-listed company makes with the SEC
  within days of a major event, such as a chief executive leaving; its exhibit 99 is usually the
  press release. EDGAR is the SEC's public archive of filings. An 8-K with *Item 2.02* furnishes a
  company's quarterly results; [step 31](steps/earnings.md) places each report at its acceptance
  minute (UTC).
- **Big move / member-day / lift** — *added 2026-11-21* ([step 40](steps/news-moves.md)): a
  member-day is one S&P 500 member on one day it was a member; a big move is its excess day move
  against the index at three standard deviations or more of the 504 before; an 8-K item's lift is
  its share of big moves over the share on all member-days, so 1 means no more than any day.
- **Market big move / news scan / market to add** — *added 2026-11-26*
  ([step 62](steps/big-moves-explained.md)): a market big move is a tracked market's weekday move
  of 3 standard deviations or more of the 504 weekday moves before it (step 40's threshold, on the
  market's own move). The news scan is the evening's one question to the Subscription LLM, with web
  search, for the day's reports of big price moves in any market. A market to add is one the scan
  names on 3 or more days of a month, with 10 years of free daily history.
- **Expert reader / rule / pack** — *added 2026-11-21* ([step 41](steps/expert-hypotheses.md)):
  a language model asked to act as an economics and statistics expert; it writes *rules* (a kind,
  an optional condition before the event, a market, a span, a direction) from a *pack*, the records
  as they stood on a fixed day. A rule is tested by the code, never answered by the model.
- **Subscription LLM** — *added 2026-11-21* ([step 41](steps/expert-hypotheses.md)): the hosted
  language model of the owner's subscription, run by hand in a session, not called by the code;
  each use records its model name. *Amended 2026-11-22:* the evening job calls it for *our
  guesses* through `claude -p` ([step 49](steps/our-guesses.md)), the one use by the code;
  since step 50 ([the guess ledger](steps/guess-ledger.md)) also for each graded guess's review
  and the monthly lessons. An API model paid by tokens may replace it later.
- **Chance line** — how many cells, or items, would pass a test at its p by luck alone: each
  test's chance summed, or 0.01 times the tests run at p < 0.01. A count at or under it plus two
  is read as chance ([step 31](steps/earnings.md)).
- **Wayback Machine / User-Agent** — *added 2026-11-15*: the Wayback Machine is the Internet
  Archive's store of web pages as they were captured on given days; a page gone from its address
  can often be read there. A User-Agent is the name a client gives a site with each request;
  some sites refuse a script's, and EDGAR asks for a contact in it
  ([a pasted article](steps/article-to-trigger.md)).
- **Umami / unique visitor** — *added 2026-11-15* ([be seen](steps/be-seen.md)): Umami is a
  cookie-free web analytics service; its free cloud tier counts the scoreboard page's visits. A
  unique visitor is one browser on one address in a month, by a hash Umami re-salts monthly;
  step 23 counts them per week, Monday to Sunday UTC.
- **Impressions / members reached** — *added 2026-11-30* ([be seen](steps/be-seen.md)): LinkedIn's
  counts in a post's analytics export. Impressions are the times the post was shown on a screen;
  members reached, the distinct LinkedIn members it was shown to. Kept per post in
  `docs/steps/be-seen-posts.csv`; neither is a bar.
- **Disabled flag / seen / not seen** — *added 2026-11-15* ([be seen](steps/be-seen.md)): the
  disabled flag is Umami's browser storage key `umami.disabled`, set to `1` in the owner's browsers
  so their visits are not counted. *Seen* is step 23's verdict when one week of the window reaches
  100 unique visitors; *not seen* when none does.
- **Cell** — *added 2026-11-21* ([a page a stranger reads](steps/readers.md)): one kind of event,
  one market and one span, with its counts, its answer and its replay's verdict, as `follows`
  prints a line and *Ask* shows a row. A *kind cell* was read off the kind's own definition (Brent on
  OPEC+'s *oil up*), so it said nothing beyond the kind; retired 2026-11-24 by [step 57's
  R3](steps/technical-fixes.md), as OPEC's cells now start after the close that reads the kind. A
  *group* is one kind of event's set of
  kinds as *Ask*'s menu groups them (the jobs report's above, as expected and below).
- **Made** (a guess) — *added 2026-11-24* ([step 56](steps/honest-page.md)): the UTC time a guess
  was written; its baseline is its market's first close after it, so its writer never sees past
  the price it is graded from. A row without it counts as made at 23:59 New York on its stated day.
- **Shown** (a guess) — *added 2026-11-24* ([step 56](steps/honest-page.md)): the ledger's date
  of the evening the job first found a guess on the published front page; a shown guess stays
  there until it is graded, and the page's tally *Shown on this page* counts every one.
- **Staying card** — *added 2026-11-25* ([step 61](steps/front-by-area.md)): a guess already shown
  on the front page and not yet graded; it keeps its place until graded, shown until its last
  day. From 2026-12-02 it no longer holds its area.
- **The usual way** — *added 2026-11-24* ([step 56](steps/honest-page.md)): the page's label for a
  long-run forecast: the direction a market most often took over a stretch of time, its normal
  drift, not a forecast from news.
- **Withdrawn** (a front-page card) — *added 2026-11-24* ([step 56](steps/honest-page.md)): a guess
  the owner takes off the front page while it is open; it stays shown, marked with its date,
  until its end date, stays in the evening's proposal until it is graded, and is graded in the
  ledger as any other.
- **Stated forecast** — *added 2026-11-21* ([stated forecasts](steps/stated-forecasts.md)): a
  forecast the predictions page gives outright, with no *if*: a **long-run forecast** (a market's
  own direction over a span, where the direction most past spans took holds walk-forward over
  spans that do not overlap) or an **after-news forecast** (what follows news that has landed,
  where its cell holds). Each is kept in `docs/predicts/forecasts.csv` and graded when its span
  ends.
- **Predictions page** — *added 2026-11-21* ([Fortuneteller predicts](steps/predicts.md)): the
  page at `/fortuneteller/predicts/` with one to five cards. Each card is an *if* about an event
  ahead, or an answer that holds, with its record as counts. A card is not a *prediction* in the
  sense above (a link's direction with its band).
- **The answers that hold / the workings** — *added 2026-11-21* ([a page a stranger
  reads](steps/readers.md)): the answers that hold are the page's first list, every cell whose
  verdict is *holds* less those read off the kind's own definition or read as the period. The workings is the page's
  closed part holding the replay, *does the move follow* and *release days* sections.
- **OPEC+ / oil supply surprise** — *added 2026-11-17* ([OPEC+ decisions](steps/opec.md)): OPEC is
  the Organization of the Petroleum Exporting Countries; OPEC+ is OPEC with Russia and other
  producers, deciding together since late 2016. An oil supply surprise is how far oil futures moved
  over an OPEC announcement's day (Känzig 2021); its sign gives step 24's kind, *oil up* or *oil
  down*.
- **Share link** — *added 2026-11-17* ([be seen](steps/be-seen.md)): Umami's public address for a
  site's dashboard, `cloud.umami.is/share/CODE`. Asked through Umami's API, the code gives the site
  and a signed token that reads its stats; step 23 counts the week's visitors with it, since the
  free plan has no API key.
- **Reads / doesn't read / too few texts** — *added 2026-11-14*: step 20, part 2's verdict on its
  rules for reading a kind from a text, against the bars in [its spec](steps/article-to-trigger.md).
- **Kind (of event)** — *added 2026-11-04*: what a reader names ("the Fed cuts rates"); in the
  code an event flow, and for a decision what was decided (cut, hold or hike).
- **Up / down / about the same / can't say** — *added 2026-11-04*: a span's four answers against
  its base rate, by the rule in [what follows](steps/what-follows.md); under ten events, *too few*.
  *Can't say* is shown and counted, never graded.
- **Above / as expected / below** — *added 2026-11-04*: a release's kind for a reader of the
  headline, its surprise against the consensus at least the rule's noticeable size either way, or
  between ([what follows a jobs report](steps/what-follows-jobs.md)).
- **Breakeven inflation** — *added 2026-11-04*: the inflation bond markets expect, a Treasury
  yield less the inflation-protected yield of the same maturity; FRED's 5-year series `T5YIE`.
- **Vintage / new-and-revised view** — a series' values as they stood on one release day. FRED's
  `output_type=3` returns one column per release day; payrolls need it because every jobs report
  revises the two months before. FRED keeps every vintage, which is how a release's first print
  and its publication date are recovered.
- **Event flow** — one event type's way in from one origin country (`flows.py`, from step 2 of
  [event flows](steps/event-flows.md)): fetch from its own source, run its own checks, return the
  common records. Identified by (event type, country), so UK CPI would be a flow apart from US CPI
  ([country-aware events](steps/country-aware-events.md)).
- **Expectation source** — one way of saying what was expected (`expectations.py`): the 12-month
  trend, the Cleveland Fed's nowcast. Each returns `Expectation`s, checked against their event before
  a surprise is computed.
- **Least squares (OLS)** — fitting a straight-line formula by making the squared misses as small
  as possible (`stats.least_squares`). The payroll model fits payrolls on ADP's change, the claims
  change and the 12-month trend this way, refitted before every report on earlier reports only.
- **Nasdaq consensus** — the `Consensus` column of Nasdaq's economic calendar, 2008 to today; the
  `nasdaq_consensus` expectation source, checked against TradingView's calendar, whose forecast
  fills in where Nasdaq has no row ([consensus fallback](steps/consensus-fallback.md)). Compared with
  other free sources in [Data sources](data-sources.md#which-free-consensus-is-best).
- **Walk-forward** — replaying history one release at a time, each decision made only from the
  releases before it, so that what is graded was never seen when deciding
  ([rung 2](steps/rung-2-predict.md)).
- **Link** — one event flow and one market, as a pair whose move is measured against the flow's
  surprise. A **signed link** has a direction written down first (a hotter CPI lifts the yield);
  a link **holds** when its direction is right walk-forward by the bar in
  [rung 2](steps/rung-2-predict.md). Only links that hold are called live.
- **Moves / unclear / doesn't** (raw move) — MVP step 3's verdict on whether an event's days move
  a market more than ordinary days: *moves* if the ratio of event-day to ordinary-day moves is at
  least 1.10 **and** p < 0.01; *unclear* if only one holds; *doesn't* if neither
  ([step 3](steps/step-3-raw-move.md)).
- **Tracks / unclear / doesn't** (surprise) — MVP step 4's verdict on whether the move follows the
  surprise: a rank correlation in the expected direction at p < 0.01 **and** the direction right on
  at least 60% of noticeable surprises; *unclear* if only one holds; *doesn't* if neither
  ([step 4](steps/step-4-surprise.md)).
- **Holds** — rung 2's verdict on a link replayed walk-forward: at least 30 calls, right on at
  least 60%, one-sided binomial p < 0.01 ([rung 2](steps/rung-2-predict.md)).
- **Noticeable surprise** — one at least the size its flow's rule sets (0.1 pp for core CPI);
  hit rates count only these, since a tiny surprise has no direction worth grading.
- **Placebo** — the same test run with each event's key close moved away (10 closes earlier and
  10 later, or a span's length if longer), so an answer the period alone would give is caught
  ([what follows](steps/what-follows.md)). *Amended 2026-12-06*: on a weekly series, 2 readings
  ([step 84](steps/mortgage-after-fed.md), [step 85](steps/pump-after-opec.md)).
  *Amended 2026-12-08* ([step 93](steps/unemployment-after-layoffs.md)): on a monthly series, 1
  reading, or the span's length if longer, not skipped when it lands on another month's key.
  *Amended 2026-12-08* ([step 94](steps/sports-results.md)): against a same-weekday base, 5
  closes, so the moved key keeps its weekday.
- **Open link** — in rung 2, an event × market link allowed to predict at a release because it
  passes the surprise test on earlier releases; a closed link stays silent.
- **Payroll model** — the jobs report's free forecast, the `payroll_model` expectation source
  (`expectations.PayrollModel`, [nfp-forecast](steps/nfp-forecast.md)). It leaves out
  March 2020 – April 2021 when fitting, so COVID's prints cannot dominate the formula.
- **First reaction day** — the first day whose close can carry an event: its own day if it came
  before the instrument's close, otherwise the next (`study.first_reaction_day`).
- **Daily bar / OHLC** — one row per trading day holding Open, High, Low, Close prices. The MVP's
  data resolution; enough to prove an effect exists.
- **Crumb** — the token Yahoo's `quoteSummary` asks for beside a cookie from `fc.yahoo.com`, got
  from `/v1/test/getcrumb`; the chart endpoint the prices come from needs neither
  ([a same-day source](steps/earnings-same-day.md)).
- **Effective day** — the day an index change takes effect, after S&P announced it, usually a week
  before ([S&P 500 additions](steps/sp500-additions.md)).
- **Alone** — a stock split announced on its own, not in an earnings release; *with a report*
  is the other kind ([stock splits](steps/stock-splits.md)).
- **Forward split** — a stock split that gives more shares, each worth less (2-for-1, 10-for-1); a
  reverse split gives fewer ([stock splits](steps/stock-splits.md)).
- **Split day** — the first day a company's shares trade split, weeks after the split was
  announced ([stock splits](steps/stock-splits.md)).
- **With a report** — a stock split announced in an earnings release, so the report's own news
  moves the shares too ([stock splits](steps/stock-splits.md)).
- **Effect size** — how much an instrument moves per unit of event, the core number the whole system
  is built to estimate. Here: **`mag_per_sd`**, percent moved per one standard deviation of
  surprise.
- **Event study** — the standard finance method behind the MVP: take many past occurrences of the
  same event, measure returns in a window around each, and ask whether the average is distinguishable
  from a normal day.
- **Event window** — the stretch of time around an event over which the move is measured (the first
  hour, the day, the week).
- **Exchange time zone** — the time zone of the market where an instrument trades, which decides
  what calendar date a price belongs to. Yahoo reports it per ticker; reading a bar's timestamp in
  any other zone can shift it to the wrong day.
- **Half-life** — how long until a move decays halfway back. Distinguishes a lasting repricing from
  a spike that round-trips in minutes.
- **Hit rate** — the fraction of past occurrences where the predicted direction was correct. 50% is
  a coin flip and therefore worthless.
- **Median** — the middle value once a list is sorted. Used instead of the average where one
  extreme day (a crash) would otherwise decide the answer.
- **Move ratio** — step 3's measure: the median absolute move on CPI days divided by the median on
  ordinary days. `1.00` means CPI days are ordinary; `1.30` means they move 30% more.
- **n / n_obs** — how many observations a number is based on. **Always shown next to any estimate
  here**: an effect size from n=4 is a story, not a measurement.
- **Nowcast** — an estimate of a number for the current period, made before the official figure is
  published.
- **Permutation test** — a way to ask "could chance alone give this?" without assuming a
  distribution: relabel days at random many times and see how often the made-up labels produce a
  result as extreme as the real one.
- **p-value** — the share of those random relabellings that did at least as well as the real data.
  Small means chance rarely does it; `p < 0.01` means fewer than 1 in 100.
- **Return** — the percentage price change over a period.
- **Shared day** — a day holding releases of two event flows, so its close-to-close move carries
  both. From [step 4](steps/step-4-more-events.md#shared-days), a new flow's release on one is
  left out of its surprise and prediction tables.
- **Spearman rank correlation** — how consistently one quantity rises with another, computed on
  their ranks instead of their values: +1 always together, 0 unrelated, −1 always opposite. One
  extreme day can shift it only by one rank.
- **Standard deviation (SD)** — the typical size of variation in a series. Used both to standardize
  surprises and to judge whether a move is unusual.
- **Theil–Sen slope** — the median of the slopes between every pair of points. A line fit that one
  extreme point cannot drag. Step 4's "move per 0.1 pp of surprise".
- **t0 / t1** — the two closes a release-day move is measured between: `t0` is the last trading day
  before the release date, `t1` the first trading day on or after it.
- **T5YIE** — FRED's 5-year breakeven inflation, the 5-year Treasury yield less the 5-year TIPS
  yield, read at 15:30 New York and published a day later ([the breakeven](steps/breakeven.md)); its
  move is in basis points; no expected sign.
- **Tick data** — every individual trade and quote, the highest-resolution (and most expensive)
  market data. Deliberately deferred: daily bars can prove the loop.

## Confidence & calibration

- **Backtest** — replaying the system over history to see how it would have performed, under strict
  rules against peeking.
- **Brier score** — the accuracy score for probabilistic forecasts: the mean squared gap between
  the probability said and what happened (0 is perfect).
- **Calibration** — making stated confidence match reality: of everything called "70% likely", about
  70% should actually occur. The project's central promise.
- **Conformal prediction** — a method producing ranges with a guaranteed hit-rate ("this move will
  land in this band 90% of the time") without assuming a distribution shape.
- **Drift probability** — in rung 3, how often a market moved a call's way on the earlier
  noticeable releases, whatever the surprise. The baseline a stated probability must beat: a call
  no better than it only rides the market's drift.
- **ECE** (Expected Calibration Error) — a single number summarizing how far stated probabilities
  drift from observed frequencies.
- **Gate** — the rule that keeps a cell silent until its numbers are good enough (enough
  observations, passing calibration). Prevents confident nonsense from reaching a reader.
- **Isotonic regression** — a calibration method that fits a flexible, always-increasing curve from
  raw scores to true probabilities. Needs more data than Platt scaling.
- **Live call** — in rung 4, a call written to `data/calls.csv` on the release day, before its
  market's close, and graded afterwards. Unlike a replayed call, it cannot have been fitted to the
  outcome. A logged call outside that window, or on a mistyped actual, is **void**; a release with
  no logged rows is **missed**; a call whose release, surprise or move is not loaded yet is
  **pending**.
- **Look-ahead bias** — accidentally using information that was not available at prediction time.
  The classic way a backtest produces results that evaporate in live use.
- **Magnitude band / prediction interval** — the range a move is expected to fall in, rather than a
  single number.
- **Forecast range** — *added 2026-12-03* ([step 75](steps/usda-food-forecasts.md)): the USDA's
  forecast of a year's food price change as a low and a high end, 1 point apart for retail food,
  as it published them until 2023.
- **Prediction interval, the USDA's** — *added 2026-12-03* ([step 75](steps/usda-food-forecasts.md)):
  the range its current method gives a year's food price change, which ERS expects to hold the
  actual change 19 times in 20 (95%); wide a year ahead, narrowing as the year's months come in.
- **Sign-flip test** — a paired permutation test: each pair's difference keeps its size but gets a
  random sign, many times over; p is the share of draws that sum to at least the real total. Rung
  3 uses it to ask whether a link's Brier score beats a coin's or the drift's by more than chance.
- **Power** — how often a test detects an effect that is really there. Rung 3's Brier check has
  little at today's call counts: a perfectly honest 68% probability on 80 calls passes it about one
  time in five ([the record, not a probability](steps/record-not-probability.md)).
- **Too close to tell** — rung 3's verdict for a link whose Brier score is below a coin's and the
  drift's, but not by enough to rule out chance (sign-flip p not under 0.05). Not honest.
- **Move band** — in rung 3, a call's 50% band: the slope times the surprise, plus the 25th to
  75th percentile of earlier misses. Its **coverage** is the share of moves that land inside;
  about half if the band is honest.
- **Overfitting** — tuning to the quirks of past data so well that the result does not generalize.
- **Platt scaling** — a simple calibration method mapping raw scores to probabilities with a
  logistic curve.
- **Regime** — the prevailing market state (calm vs panicked, rate-hiking vs rate-cutting). The same
  event can move markets in opposite directions in different regimes — the "good news is bad news"
  effect.
- **Reliability diagram** — the plot of predicted probability against observed frequency. A
  perfectly calibrated system sits on the diagonal.

## Data sources

- **RSS feed** — a web address that lists a site's latest items in a fixed format (XML), for
  programs to read; no account needed.
- **Bloomberg's RSS feeds** — *added 2026-12-02* ([step 71](steps/bloomberg-headlines.md)):
  Bloomberg's free lists of its latest stories (Markets, Economics, Businessweek), each a headline,
  a short summary, a link and a time. The articles behind the links are paywalled.
- **Paywalled** — *added 2026-12-13* ([step 101](steps/free-links.md)): a page that a reader
  can open only by paying or signing in, as Bloomberg's articles are.
- **Contrast ratio** — *added 2026-12-13* ([step 102](steps/chart-fixes.md)): how far a
  colour stands out from what is behind it, from 1:1 (the same) to 21:1 (black on white), by
  WCAG's formula. Text needs 4.5:1 or 7:1 by its size; a chart's mark needs 3:1.
- **WCAG** (Web Content Accessibility Guidelines) — *added 2026-12-13*: the web's standard
  rules for pages people with poor sight or other needs can use.
- **SEO** (search engine optimisation) — *added 2026-12-14* (step 103): making a page easy for
  search engines such as Google or Bing to find, read and rank.
- **AEO** (answer engine optimisation) — *added 2026-12-14* (step 103): making a page the source
  of a direct answer, such as a search engine's answer box or a voice assistant's reply.
- **GEO** (generative engine optimisation) — *added 2026-12-14* (step 103): making a page one
  that AI chat tools, which write answers from the web, read, quote and link.
- **AIO** (AI optimisation; also AI Overviews) — *added 2026-12-14* (step 103): making a page
  show in AI-written summaries at the top of search results, such as Google's AI Overviews.
- **canonical** — *added 2026-12-14* ([found online](steps/found-online.md)): a tag in a page's
  head naming its one true address, so a search engine counts copies of it as one page.
- **hreflang** — *added 2026-12-14* ([found online](steps/found-online.md)): tags in a page's
  head naming the same page in each other language, so a search engine shows each reader theirs.
- **Sitemap** — *added 2026-12-14* ([found online](steps/found-online.md)): `sitemap.xml`, a list
  of a site's pages and their dates that search engines read to find them.
- **Structured data (JSON-LD)** — *added 2026-12-14* ([found online](steps/found-online.md)): a
  block in a page saying, in a format search engines share (schema.org), what the page is.
- **Open Graph** — *added 2026-12-15* ([found online](steps/found-online.md)): `og:` tags in a
  page's head giving the title, description, address and image that a link preview shows.
- **x-default** — *added 2026-12-15* ([found online](steps/found-online.md)): the `hreflang`
  value naming the page to show a reader whose language has no page of its own.
- **Search Console** — *added 2026-12-15* ([found online](steps/found-online.md)): Google's free
  tool for a site's owner, showing which pages Google has indexed and the searches that showed them.
- **llms.txt** — *added 2026-12-14* ([found online](steps/found-online.md)): a plain text file at
  a site's root describing the site and its pages for AI tools; a proposal, not a standard.
- **IndexNow** — *added 2026-12-31* ([step 106](steps/visibility.md)): a free way for a site to tell
  search engines, Bing among them, that a page changed, instead of waiting to be visited.
- **Study page** — *added 2026-12-31* ([step 106](steps/visibility.md)): a page of its own for one
  study, its question as the title.
- **Cited** — *added 2026-12-31* ([step 106](steps/visibility.md)): an AI tool's answer, or its
  list of sources, links to our site or our repository.
- **CVD** (colour vision deficiency) — *added 2026-12-13*: colour blindness, most often of
  red and green; about 1 man in 12 has some form.
- **ERS** (Economic Research Service) — *added 2026-12-03* ([step 75](steps/usda-food-forecasts.md)):
  the US Department of Agriculture's research agency; it publishes the *Food Price Outlook*.
- **Food Price Outlook** — *added 2026-12-03*: ERS's monthly forecasts of the change of food
  prices this year and next, for 22 food groups of the consumer price index, as CSV files with
  the forecasts it made since 2003.
- **Ofgem** — *added 2026-12-06* ([step 86](steps/ofgem-cap.md)): Britain's energy regulator
  for gas and electricity.
- **Price cap** (Ofgem's) — *added 2026-12-06*: the most a British supplier may charge a household
  on a standard tariff for each unit of gas and electricity and each day's standing charge, set
  by Ofgem since 1 January 2019, every six months to September 2022 and every three months since,
  announced about five weeks ahead. Quoted as a *typical* household's yearly dual-fuel bill.
- **TDCV** (typical domestic consumption values) — *added 2026-12-06*: the yearly gas and
  electricity use Ofgem takes as typical when it quotes the cap as a bill; changed from time to
  time, so bills either side of a change are not comparable, only Ofgem's stated change is.
- **TTF** (Title Transfer Facility) — *added 2026-12-06*: the Dutch wholesale gas hub; its
  front-month future (Yahoo `TTF=F`, euros a megawatt hour) is Europe's benchmark gas price.
- **NBP** (National Balancing Point) — *added 2026-12-06*: Britain's wholesale gas hub, whose
  forward prices Ofgem uses for the cap; no free daily history, so step 86 reads *TTF* instead.
- **Energy Price Guarantee** — *added 2026-12-06*: the UK government's limit on a typical
  household's bill from October 2022 to June 2023, below the cap then; while it ran it, not the
  cap, set what households paid.
- **Cap window** — *added 2026-12-06* ([step 86](steps/ofgem-cap.md)): for one Ofgem
  announcement, the days from the day after the previous one to 8 days before it, over which
  *our guess* of the cap reads TTF's mean; a stand-in for Ofgem's own observation window.
- **BLS** (Bureau of Labor Statistics) — the US agency that publishes CPI and Non-Farm Payrolls.
- **CPIAUCSL** — the **FRED series ID** for seasonally adjusted headline US CPI. The MVP's source
  for actuals.
- **Cleveland Fed nowcast** — the Federal Reserve Bank of Cleveland's daily model estimate of this
  month's CPI change, from oil and gasoline prices and past inflation, published since 2013 with
  free history. Step 4's market-like expected value: a model, not a survey.
- **CPILFESL** — the FRED series ID for seasonally adjusted core US CPI (all items less food and
  energy). Its first-release history on FRED starts in 1997.
- **DefiLlama** — *added 2026-11-18* ([crypto](steps/crypto.md)): a free site tracking crypto
  protocols; its hacks list (`api.llama.fi/hacks`) gives each hack's day, amount, target and
  technique since 2011.
- **Economic calendar** — a commercial listing of upcoming releases with forecasts. The usual source
  of **consensus**, and rarely free for long histories.
- **Federal Register** — the US government's daily journal of rules and presidential documents,
  with a free API; the source of the tariff actions' signing days and document numbers.
- **FRED** (Federal Reserve Economic Data) — the St. Louis Fed's free database and API of economic
  series, including CPI. Free, keyed, reliable; carries actuals but not market expectations.
- **FRED new-and-revised view** (`output_type=3`) — one column per release day, holding the month
  first published that day and the months revised that day. Rung 1 reads NFP's first-published
  changes from it in one request.
- **GDELT** (Global Database of Events, Language and Tone) — a free, machine-coded record of the
  world's news as dated events since 2015 (daily since 1979), each with its actors, type and tone.
  The only free history of statements and shocks as events, and noisy: [roadmap](roadmap.md) step
  11 measures one narrow question against a bar fixed first.
- **News spike** — *added 2026-12-04* ([step 79](steps/gdelt-probe.md)): a day whose share of
  GDELT's English articles matching a search is at least twice the median of the 28 days before
  it; days in a row that are spikes count as one.
- **Trump Twitter Archive** — a public dump of the president's tweets, each with its time to the
  second, to the 2021 ban; with **CNN's Truth Social archive** (his posts since 2022), the source
  of [the president's trade posts](steps/presidential-posts.md) and its
  [part 2](steps/presidential-posts-2.md).
- **CAMEO / GKG** — GDELT's event codes (who did what to whom) and its Global Knowledge Graph
  (themes tagged per article). Neither has a trade-statement code or a speaker.
- **PAYEMS** — the FRED series ID for total US non-farm payrolls, in thousands of jobs: the NFP
  headline number.
- **Prediction market** — a market in contracts that pay on an event's outcome (an election, a
  rate decision); its price is a crowd's probability, the nearest thing to a consensus for a
  political event. Polymarket's history is free from 2020. Not used yet.
- **Series ID** — a data provider's unique code for one time series (e.g. `CPIAUCSL`). Load-bearing
  the way instrument symbols are: the wrong ID silently fetches the wrong data.
- **DFEDTAR / DFEDTARU** — FRED series IDs for the Fed's federal funds target: a single rate until
  2008-12-15 (`DFEDTAR`), then the upper end of a range (`DFEDTARU`). Rung 1 uses them to check that
  no Fed decision is missing from the calendar.
- **DGS10** — the FRED series ID for the daily 10-year Treasury yield. Used to cross-check Yahoo's
  `^TNX`.
- **Second source** — *added 2026-12-04* ([step 77](steps/second-sources.md)): a free source other
  than Yahoo for a market's closes, at the same moment of the day, used only for the days Yahoo
  fails to send: FRED's, Nasdaq's, Kraken's or Frankfurter's.
- **Way flip** — *added 2026-12-04* ([step 77](steps/second-sources.md)): a release's move whose
  way (up or down) changes when the second source's reaction close replaces Yahoo's.
- **DBnomics** — *added 2026-12-04* ([step 78](steps/dbnomics.md)): a free service of the French
  research centre CEPREMAP that copies the statistics of about 90 official institutions (China's
  NBS and Germany's Destatis among them) into one API, with no account.
- **Open Prices, ODbL, proof** — *added 2026-12-04* ([step 81](steps/open-prices.md)): Open
  Prices is Open Food Facts's free database of shop prices, each sent in by a shopper with a
  *proof*, a photo of the receipt or the price tag. Its data is under the ODbL (Open Database
  Licence), which asks that the source be named and that a copy of the database be shared
  under the same licence.
- **Stooq** — a free source of historical price data. Since at least 2026-09 it sits behind a
  JavaScript bot check and cannot be read by a program, so the MVP does not use it.
- **Yahoo Finance chart API** — the unofficial endpoint (`query1.finance.yahoo.com/v8/finance/chart`)
  behind Yahoo's charts; returns daily history as JSON with no key. Step 2's price source.
- **yfinance** — a Python library pulling free price history from Yahoo Finance. Convenient and
  unofficial: fine for research, not something to depend on in production.

## Codebase & toolchain

- **CLI** (Command-Line Interface) — the project's only surface: `fortuneteller <subcommand>`.
- **DDL** (Data Definition Language) — the SQL that defines tables. Kept as plain SQL in
  `schema.sql` so moving to another database later stays cheap.
- **Determinism** — same inputs, same outputs, every time: no clock reads, no randomness, no
  network. What makes results reproducible and testable.
- **DuckDB** — an embedded analytical database: one file, no server, fast at exactly the
  column-crunching this project does. The store for the whole MVP.
- **Golden file** — a committed copy of expected output that a test compares against byte for byte.
- **mypy** — the static type checker, run in `--strict` mode here.
- **Naive datetime** — a Python `datetime` with no time zone attached (as opposed to an *aware*
  one). `event_ts` is stored naive but always means UTC, because DuckDB converts an aware value to
  the session's time zone on write.
- **ORM** (Object-Relational Mapper) — a library that hides SQL behind objects. **Deliberately not
  used**: Pydantic models plus plain parameterized SQL keep the data layer obvious.
- **Parquet** — a compact file format for tables that keeps each column's type. `db.insert_models`
  writes rows to a temporary Parquet file and loads it in one statement; row-by-row inserts took
  about four minutes for the 58,000 daily bars, the file takes a fraction of a second.
- **Pydantic** — the library that validates data against typed models, so malformed rows fail loudly
  at the edge instead of silently later.
- **pytest** — the test runner. Tests use `# given` / `# when` / `# then` comments.
- **Delivery** — rung 6: a logged call reaching a person unasked. Here, a desktop popup on this
  laptop for each logged call and each failed job run ([rung 6](steps/rung-6-delivery.md)).
- **Evening score** — the second timer on this machine: weekdays at 18:00 New York it loads the
  day's data, runs `score`, and opens a pull request when the result changes; every day since
  2026-11-25, and it publishes the day's front pull request ([step 58](steps/publishing-schedule.md)). See
  [the evening score](steps/evening-score.md). *Amended 2026-12-16:* on weekdays GitHub's runner
  grades and writes the page, and this timer only where it has not by 20:00 New York
  ([the jobs moved](steps/move-to-runner.md)).
- **Draft** (the guesses') — *added 2026-11-25* ([step 58](steps/publishing-schedule.md)): the
  job's run at 14:00 New York every day: the day's guesses made and kept, and the front pull
  request opened with a notification; a reminder follows at 16:00 if it is still open, and
  `fortuneteller approve` prints it card by card and merges it on a yes.
- **Weekend close** — *added 2026-11-25* ([step 59](steps/crypto-weekends.md)): bitcoin's or
  ether's close on a Saturday or Sunday, the UTC day's last price from Yahoo; kept in the store for
  those two markets alone, read only to grade a guess, never by a measurement.
- **Release-day job** — the timer on this machine that runs `fortuneteller live` at 08:30 New
  York every weekday and opens the release's pull request, or an issue if it fails. See
  [the release-day job](steps/release-day-job.md). *Amended 2026-12-16:* GitHub's runner logs the
  calls; this timer compares its own and logs those the runner missed
  ([the jobs moved](steps/move-to-runner.md)).
- **ruff** — the linter and formatter (100-character lines).
- **Schema** — the table definitions in `schema.sql`, executed by `init`.
- **Seed data / seed CSV** — the committed reference tables in `data/seed/` that the pipeline reads
  as configuration: event types, instruments, starting effect-size guesses. Tuning happens by editing
  data, not code.
- **systemd user timer** — Linux's scheduler for a user's own jobs: a `.timer` unit starts a
  `.service` unit at set times, here in New York's time zone.
- **uv** — the Python package and environment manager used for every command (`uv run …`).

## Project shorthand

- **`effect_size_matrix`** — the table of **measured** effect sizes, written by calibration. Empty
  until the MVP fills it.
- **`effect_size_seed`** — the table of **guessed** effect sizes shipped as seed data. Illustrative
  placeholders, explicitly not ground truth; the MVP exists to replace them with measurements.
- **`event_instances`** — one row per occurrence of an event: when it happened, what printed, what
  the surprise was. MVP step 1 fills it.
- **Episode** (legacy) — a JSON file describing a pre-detected event, fed to the replay harness.
  Appears in legacy docs only.
- **Elephant, goldfish** — the author of a spec, who carries the whole conversation behind it, and
  a reviewer who has seen none of it and reads only the page and its links. Every spec is read by
  a goldfish before measuring and again when its results are in
  ([Legend](legend.md#how-a-step-is-reviewed-the-elephant-and-the-goldfish)).
- **Workflow, runner, artifact, cache** — GitHub Actions' words: a workflow is a job file in
  `.github/workflows/`, run on a runner (a fresh GitHub machine) on a schedule or on demand; an
  artifact is a file a run uploads, kept 90 days; a cache is a saved directory a later run restores,
  evicted when unused (step 21). A release asset is a file attached to a GitHub release; step 21
  keeps the encrypted store as one.
- **Outside timer** — a service outside GitHub that asks GitHub's API to start a workflow at a set
  time, since GitHub's own schedule can start hours late; step 21's is two jobs at cron-job.org.
- **Safety net** — a check that tells of a failure the failing part cannot report itself: a
  machine that slept, a timer that never asked, a source down for a minute (roadmap step 46).
- **Shadow run** — a new way of running a job beside the old one, both logging, every row compared,
  before the old one is retired (roadmap step 21).
- **The gate** — a dated check of several steps together against bars fixed in advance; a miss is
  answered with a decisions entry before new work starts. The current one is 2027-01-31
  ([roadmap phase 4](roadmap.md#phase-4-prove-the-loop-show-the-page-be-seen)).
- **Same-day source** — a free source that has a report's figures within hours, so a live call can
  be made on its day; Nasdaq's calendar is not one for earnings
  ([a same-day source](steps/earnings-same-day.md)).
- **Zoom-out** — the monthly goldfish read of the whole plan, not one spec
  ([Legend](legend.md#how-a-step-is-reviewed-the-elephant-and-the-goldfish)).
- **Feature ladder** — the ordered list of what gets built after the MVP, in
  [the roadmap](roadmap.md).
- **Step** — a word with three uses, told apart by what comes with it:
  - **MVP step 1 to 4**: the four sequential experiments of the MVP, files step-1-releases.md to
    step-4-surprise.md.
  - **Roadmap step N** (1 to 20, with 1a, 4a, 4b, 8a): one numbered entry in the roadmap's "Next
    steps" tables, planned after the ladder's rungs 1 to 6. Its spec is named for its subject, as
    in ceo-scandals.md; step-4-more-events.md is roadmap step 4, not MVP step 4.
  - **A step inside a spec**: one row of that spec's "The steps" table, each with its own "done
    when". "Step 18, part 2, step 3" means roadmap step 18, its part 2 spec, that spec's third row.
- **Part** — one spec of a roadmap step too big for one: roadmap step 17 has parts 1 to 2, with
  1b to 1f between. Each part has its own spec, bars and pull requests.
- **Rung** — one entry of the feature ladder, 1 to 7; each is built only because the one below it
  worked. Specs are named rung-N-name.md.
- **Legacy docs** — everything under [`docs/legacy/`](legacy/README.md): the pre-reset design
  corpus, kept for reference, not authoritative.
- **M0 … M7** — the superseded milestone scheme from the old roadmap. **M0 (the data spine) shipped
  and is real**; M1–M7 describe a plan that has been replaced by the MVP and the feature ladder.
- **`main_05082026`** — the branch preserving the implementation discarded in the reset.
- **Lesser release** — a flow whose days count as no other flow's shared or busy days, and whose
  own tables keep only the days it has alone: [jobless claims](steps/jobless-claims.md), out on a
  fifth of all trading days, is the first.
- **Kind-defining close** — *added 2026-11-24* ([step 57](steps/technical-fixes.md)): the close
  whose move sets an event's kind, as Brent's on an OPEC decision's reaction day; a cell whose span
  starts before it is partly true by construction, so it is not judged.
- **Days alone** — *added 2026-11-23*: a lesser flow's release days that no flow that is not
  lesser also holds; Canada's, China's and Switzerland's inflation tables keep only these.
- **Statement flow** — a lesser flow of one person's scheduled speeches and testimonies, with no
  number and so no surprise: the Fed chair's and the ECB president's, in
  [scheduled statements](steps/scheduled-statements.md). `fedchair` and `ecbchief` on the command
  line, **FCH** and **ECP** in its tables.
- **Preview** — the morning job's line about a statement still ahead that day: its time and the
  markets that *move* on its flow's past days, a record and never a direction.
- **MVP** (Minimum Viable Product) — here, specifically: the measured answer to *does the edge
  exist*, defined in [the roadmap](roadmap.md). Not a shipped product.
- **`observations`** — one row per event per instrument: the prices and returns around that event.
  MVP step 2 fills it.
- **Provable core** — the scope discipline of measuring a narrow slice before widening: it began as
  one event type × five liquid instruments (the MVP), and widens one flow or one set of markets per
  pull request, each with its bars written first.
- **Replay harness** (legacy) — the discarded mechanism for running canned events through the
  prediction core. Appears in legacy docs; not part of the current plan.
- **Scoreboard** — the static page `fortuneteller scoreboard` writes to `docs/scoreboard/` and the
  evening job rewrites with the score ([roadmap](roadmap.md) step 5): every call graded, every
  link's record, every event's verdicts for every market, and the chance count beside each grid.
  The first thing delivered to anyone but this laptop: GitHub Pages serves it at
  <https://diykorey.github.io/fortuneteller/scoreboard/> since 2026-10-27.
- **Horizon** — *added 2026-11-22* ([the guess ledger](steps/guess-ledger.md)): how far ahead an
  *our guess* ends, by weekdays: *week* (up to 5), *month* (21), *quarter* (63), *year* (261).
- **Try** (the guess ledger) — one evening's guesses of one kind, counted once when all are
  graded, right if more than half came true; a kind is **promoted** when its tries pass rung 2's
  bar, and the front page prefers it.
- **Lessons** (the guess ledger) — `docs/predicts/lessons.md`, numbered and dated versions the
  guesser reads each evening, rewritten once a month by the Subscription LLM from its reviews.
- **Our guess** — *added 2026-11-22* ([our guesses](steps/our-guesses.md)): the Subscription
  LLM's guess from the day's news, one market up or down over a week or a month, kept in
  `docs/predicts/our-guesses.csv` before its span starts and graded with its own tally. Not a
  *guess* (below), which is a person's call on a release.
- **Study guess** — *added 2026-12-09* ([step 98](steps/study-guesses.md)): *our guess from our
  studies*, a study's answer copied into the guess ledger by code on its event's day, guesser
  `study`; shown with the study's count and that it did not hold walk-forward, never as a forecast.
- **Guesser** — *added 2026-12-03* ([step 76](steps/oil-expert.md)): one of the evening's model
  runs that write *our guesses*, each with its own prompt, lessons and record: *news* (from the
  day's news), *grounded* (given the base rates and tested forecasts, the control) and *oil*
  (given the *oil brief*). The ledger's `guesser` column names it.
- **EIA** (Energy Information Administration) — *added 2026-12-03* ([step 76](steps/oil-expert.md)):
  the US agency for energy statistics; its weekly report each Wednesday gives the US stocks of
  crude oil, petrol and other fuels.
- **SPR** (Strategic Petroleum Reserve) — the US government's emergency stock of crude oil, left
  out of the oil brief's crude figure.
- **Oil brief** — *added 2026-12-03* ([step 76](steps/oil-expert.md)): the facts the oil guesser
  is handed before it guesses: EIA's weekly US stocks of crude oil, petrol and distillate against
  a week and a year before, the oil markets' last closes and base rates, our tested oil forecasts
  and OPEC+ answers, and the day's oil headlines.
- **Guess** — a person's call on a release, up or down for one market, in a file
  `data/guesses/<day>-<handle>.csv` added through a pull request; graded beside the machine's call
  ([beat the fortune teller](steps/beat-the-fortune-teller.md)).
- **Handle** — the name a player picks in a guess file's name, lowercase, unchecked.
- **Void guess** — a guess listed with why and never graded: not a flow `live` calls, not one of its
  links, not merged through a pull request before the release, no release that day, or a repeat.
- **Waiting** — a logged call whose close FRED publishes a day late and has not published yet; `score`
  lists it under `waiting:` and, unlike a *pending* row, it stops nothing
  ([the breakeven's sign](steps/breakeven-sign.md)).
- **Trigger** — an event the owner files after it happens, a row `flow,day,kind` (with a `ticker` for a CEO scandal) in a CSV under
  `data/triggers/` added through a pull request; answered from the reaction close on each market it
  was merged in time for, logged in `data/trigger-log.csv` and graded when the span ends
  ([a trigger arrives](steps/trigger-file.md)). It stands in for a news item until step 20 reads
  the news. Not a *graduation trigger*.
- **Key reading** — *added 2026-12-05* ([step 84](steps/mortgage-after-fed.md)): for a weekly
  series, the first reading dated after an event's day; its spans run from it, as a daily
  market's run from its close before. *Amended 2026-12-06* ([step 85](steps/pump-after-opec.md)):
  for OPEC+, the first reading dated after Brent's reaction close's day, after the kind is known.
  *Amended 2026-12-08* ([step 93](steps/unemployment-after-layoffs.md)): for layoff filings, the
  rate for the month before the filings' month.
- **Saying** — *added 2026-12-05* ([step 83](steps/market-sayings.md)): an old market saying
  graded on the S&P 500's closes each year: the *Santa Claus rally* (the last 5 trading days of
  December and the first 2 of January rise), the *January barometer* (February to December goes
  January's way), *Sell in May* (May to October gains less than the November to April after it),
  the *Super Bowl indicator* (the year rises if an old NFL team wins) and the *presidential cycle*
  (the year before an election rises).
- **Chance rate** — *added 2026-12-05* ([step 83](steps/market-sayings.md)): how often a
  saying's claim would come true in the same years without the saying; it replaces 50% in the
  binomial test of *holds* for a saying.
- **The reset** — 2026-08-05, when `main` was rolled back to the M0 spine because the
  implementation had become over-engineered for the stage. Recorded in [CLAUDE.md](../CLAUDE.md).
- **The spine** — the M0 data layer: models, schema, store, seed loader, CLI. Shipped.
- **Studies** — *added 2026-12-07* ([step 87](steps/today-list.md)): the predictions page's
  fourth tab, holding the fixed sections from earlier steps (old sayings, mortgage rates, pump
  prices, the UK's energy cap, the food baskets), as against Today's forecasts.
- **IMF commodity price** — *added 2026-12-07* ([step 88](steps/shop-after-world.md)): the
  International Monetary Fund's monthly average world price of a raw material (cocoa, oranges,
  sugar …) in US dollars, from its Primary Commodity Prices, republished on FRED (`PCOCOUSDM` …).
- **Sugar No. 16** — *added 2026-12-07* ([step 88](steps/shop-after-world.md)): the price of raw
  cane sugar delivered in the US, set behind import quotas; *Sugar No. 11* is the world price.
  Named after their ICE futures contracts.
- **BLS average price** — *added 2026-12-07* ([step 88](steps/shop-after-world.md)): the US Bureau
  of Labor Statistics' monthly average shop price of one product in one size (a 12 oz can of
  frozen orange juice concentrate …), from the prices it collects for the CPI; on FRED as
  `APU…`.
- **ICE Futures US** — *added 2026-12-07* ([step 89](steps/soft-seasons.md)): the exchange in New
  York where cocoa, sugar No. 11, orange juice and arabica coffee futures trade; the New York Board
  of Trade until ICE bought it in 2007.
- **Per-contract prices** — *added 2026-12-07* ([step 89](steps/soft-seasons.md)): the daily
  prices of one futures contract, such as cocoa for March 1996, from its listing to its expiry;
  unlike a *front-month* series, no day's move spans two contracts.
- **Roll day** — *added 2026-12-07* ([step 90](steps/softs-after-events.md)): the first trading
  day after a futures contract's last one, when a *front-month* series moves to the next contract;
  its move is partly the gap between the two.
- **NASS** — *added 2026-12-07* ([step 90](steps/softs-after-events.md)): the US Department of
  Agriculture's National Agricultural Statistics Service, which forecasts Florida's orange crop
  each month from October to July.
- **Storm Events database** — *added 2026-12-07* ([step 90](steps/softs-after-events.md)): NOAA's
  free record of US storms and other weather events by county and day, frosts and freezes among
  them.
- **Always up** — *added 2026-12-07* ([step 88](steps/shop-after-world.md); first used in
  [step 86](steps/ofgem-cap.md)): the comparison that guesses a price rises every time, right on
  every rise; a rule for a price that drifts up must beat it, not only a coin.
- **Weekly Oil Bulletin** — *added 2026-12-07* ([step 91](steps/germany-pump-after-opec.md)): the
  European Commission's weekly table of pump and heating-oil prices in each EU country, with
  taxes and without, each a Monday's price, its history free since 2005.
- **Tankerkönig** — *added 2026-12-07* ([step 91](steps/germany-pump-after-opec.md)): a free
  service, with a key, giving German petrol stations' current prices from the Federal Cartel
  Office's Market Transparency Unit, to which every station reports its prices.
- **E5, E10** — *added 2026-12-08* ([step 92](steps/germany-pump-today.md)): Germany's two
  grades of petrol, Super E5 with up to 5% ethanol (the Bulletin's Euro-super 95) and Super E10
  with up to 10%, usually a few cents cheaper.
- **CC BY 4.0** — *added 2026-12-08* ([step 92](steps/germany-pump-today.md)): a licence that lets
  anyone reuse data as long as the source is credited.
- **Item 2.05** — *added 2026-12-08* ([step 93](steps/unemployment-after-layoffs.md)): the 8-K item
  a US-listed company files within four business days of committing to an exit or disposal plan,
  such as cutting jobs or closing a site, when it expects material costs; in use since 2004-08-23.
- **Unemployment rate (`UNRATE`)** — *added 2026-12-08* ([step 93](steps/unemployment-after-layoffs.md)):
  the share of the US labour force without a job and looking for one, from BLS's monthly survey of
  households in the week holding the 12th, seasonally adjusted; FRED's `UNRATE`.
- **More / as many / fewer (layoff filings)** — *added 2026-12-08* ([step 93](steps/unemployment-after-layoffs.md)):
  a month's kind by its Item 2.05 8-Ks against the same month a year earlier: at least 1.25
  times, at most 0.8 times, or between. On the monthly unemployment rate, a span is 1, 3 or 12
  readings; the key reading is the rate for the month before; a hole is a span over a month with
  no reading; the placebo moves the key 1 reading, or the span's length if longer.
- **Host vote** — *added 2026-12-12* ([step 95](steps/hosting.md)): the day the IOC or FIFA
  chose a country to host the Olympics or the World Cup, local to the vote; step 95's *chosen*
  kind, keyed on the host's index's first close on a day after it. Its *held* kind is the opening
  day: the Games' opening ceremony, the World Cup's first match.
- **Same-weekday base** — *added 2026-12-08* ([step 94](steps/sports-results.md)): an event's base
  from its market's day moves keyed on the same weekday as its own in the 504 closes before, so a
  Monday after a weekend game is set against Mondays.
- **Shootout** — *added 2026-12-08* ([step 94](steps/sports-results.md)): penalty kicks that decide
  a knockout soccer match still level after extra time; its winner goes through.
- **Walkover** — *added 2026-12-09* ([step 94](steps/sports-results.md)): a game awarded to one
  side because the other did not play, recorded 2–0 in basketball; not played, so left out.
- **Language** — *added 2026-12-09* ([step 96](steps/languages.md)): one of the nine the page is
  written in, each with a code (`en`, `fr`, `de`, `it`, `es`, `nl`, `zh-Hans`, `ja`, `uk`).
- **Catalog** — *added 2026-12-09* ([step 96](steps/languages.md)): one language's words for the
  page, a JSON file of keys and strings in `src/fortuneteller/catalog/`; the page shows the chosen
  language's.
- **Fact sheet** — *added 2026-12-09* ([step 96](steps/languages.md)): a text's facts apart from
  its words, as JSON: market, direction, end date, counts, *label*, *hedge*, and the points the
  text makes, in order, as neutral notes; each language's words are written from it and checked
  against it.
- **Native write-up** — *added 2026-12-09* ([step 96](steps/languages.md)): a text written in a
  language from its fact sheet, in that language's usual phrasing, not translated from another.
- **Changed end, reversed point** — *added 2026-12-23* ([step 96](steps/languages.md)): two faults
  of a translated guess, named by a fresh reader given it and its English: a date, direction or end
  price lost or changed; and a reason or risk said to push the market the other way.
- **Fact check** — *added 2026-12-09* ([step 96](steps/languages.md)): part 1, code finds every
  number and date of a text on its fact sheet and every count of the sheet in the text; part 2, a
  fresh reader given only the text fills a fixed JSON form, which code compares with the sheet
  field by field. A text failing twice is *held back* in its language, where its guess shows in
  English followed by "(in English)" (*amended 2026-12-12*, row 4a: before, in no language).
- **Ledger pair, front pair** — *added 2026-12-12* ([step 96](steps/languages.md), row 4a): a
  guess's two English texts, the ledger's statement and reasoning (History, the stats sub-page)
  and, when the front page carries it, `front.csv`'s statement and why (Today), each written and
  checked in nine languages with its own `en_hash`, the SHA-256 of the English it came from.
- **Scale word** — *added 2026-12-12* ([step 96](steps/languages.md), row 4a): a word after a
  number that multiplies it (billion, Milliarden, 亿, 万); part 1 reads the number and its scale
  word as one value, so "1.858 billion" and "18.58亿" agree.
- **`langs/` file** — *added 2026-12-12* ([step 96](steps/languages.md), row 4a):
  `docs/predicts/langs/<day>.json`, a day's guesses' texts in nine languages, each with the
  English it was written from and that English's `en_hash`, written by `fortuneteller languages`.
- **Label** — *added 2026-12-09* ([step 96](steps/languages.md)): what kind of forecast a text
  says it is: a *tested forecast* (a stated forecast, as the page names it) or *our guess*.
- **Hedge** — *added 2026-12-09* ([step 96](steps/languages.md)): how sure a text says it is: a
  guess's confidence (`low`, `medium`, `high`), or *a tested link* for a stated forecast.
- **Babel** — *added 2026-12-09* ([step 96](steps/languages.md)): a Python library holding each
  language's plural rules and number formats from the same source browsers use (CLDR); the
  stats sub-page is worded with it.
- **Intl–Babel test** — *added 2026-12-09* ([step 96](steps/languages.md)): a test that words every
  catalog message once by the page's code in the browser's engine and once by the Python, and
  requires the same text.
- **Keyed parts** — *added 2026-12-10* ([step 96](steps/languages.md)): a study line in the
  page's data as a catalog key for its bold name and a list of `[key, args]` parts, no sentence;
  the page, or Python's `line_words`, words them in the reader's language.
- **Kept guesses** — *added 2026-12-12* ([step 100](steps/outage-guesses.md)): a day's guesses
  the draft made while GitHub could not be reached, committed on a local `kept-<day>` branch in
  the job's tree and pushed by the next run that reaches GitHub.
