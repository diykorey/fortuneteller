"""Step 77 (docs/steps/second-sources.md): second sources read, and checked against Yahoo's closes
by the moves whose way they would flip."""

import json
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

import duckdb
import pytest

from fortuneteller import __main__ as cli
from fortuneteller import db, sources, study
from fortuneteller.models import EventInstance
from fortuneteller.sources import DailyClosingPrice, YahooError


def _nasdaq(rows: list[tuple[str, str]]) -> bytes:
    return json.dumps(
        {"data": {"tradesTable": {"rows": [{"date": d, "close": c} for d, c in rows]}}}
    ).encode()


def test_nasdaqs_funds_and_companies_are_read_oldest_first() -> None:
    # given a fund's reply and a company's, newest first as Nasdaq sends them
    fund = _nasdaq([("12/02/2026", "63.64"), ("12/01/2026", "63.09")])
    company = _nasdaq([("12/02/2026", "$1,108.10")])

    # when
    closes = sources.parse_nasdaq_history(fund)
    priced = sources.parse_nasdaq_history(company)

    # then
    assert closes == [
        DailyClosingPrice(date(2026, 12, 1), 63.09),
        DailyClosingPrice(date(2026, 12, 2), 63.64),
    ]
    assert priced == [DailyClosingPrice(date(2026, 12, 2), 1108.10)]


def test_krakens_candle_closes_on_its_utc_day() -> None:
    # given two daily candles, opening 00:00 UTC on 2024-12-13 and 2024-12-14
    reply = json.dumps(
        {
            "error": [],
            "result": {
                "XXBTZUSD": [
                    [1734048000, "100050.1", "101905.2", "99250.0", "101483.1", "0", "0", 0],
                    [1734134400, "101483.1", "102000.0", "100000.0", "101400.5", "0", "0", 0],
                ],
                "last": 1734134400,
            },
        }
    ).encode()

    # when
    closes = sources.parse_kraken_daily(reply)

    # then
    assert closes == [
        DailyClosingPrice(date(2024, 12, 13), 101483.1),
        DailyClosingPrice(date(2024, 12, 14), 101400.5),
    ]


def test_an_error_from_kraken_is_its_own() -> None:
    # given
    reply = json.dumps({"error": ["EQuery:Unknown asset pair"], "result": {}}).encode()

    # when, then
    with pytest.raises(sources.SecondSourceError, match="Unknown asset pair"):
        sources.parse_kraken_daily(reply)


def test_frankfurters_rates_are_turned_to_the_pairs_way() -> None:
    # given the ECB's yen and euros per dollar on one day
    yen = json.dumps({"rates": {"2026-11-02": {"JPY": 157.9}}}).encode()
    euro = json.dumps({"rates": {"2026-11-02": {"EUR": 0.8}}}).encode()

    # when
    usdjpy = sources.parse_frankfurter(yen, "USDJPY")
    eurusd = sources.parse_frankfurter(euro, "EURUSD")

    # then yen per dollar as sent, dollars per euro turned over
    assert usdjpy == [DailyClosingPrice(date(2026, 11, 2), 157.9)]
    assert eurusd == [DailyClosingPrice(date(2026, 11, 2), 1.25)]


def _event(event_id: int, at: datetime) -> EventInstance:
    return EventInstance(
        event_id=event_id,
        event_type="CPI / inflation surprise",
        event_ts=at,
        country="US",
        detail=None,
        scheduled=True,
        consensus=None,
        actual=None,
        surprise=None,
        surprise_sd=None,
        surprise_source=None,
        priced_in_prior=None,
        vix_t0=None,
        rate_regime=None,
        quality="first_release",
    )


def _closes(prices: dict[int, float]) -> list[DailyClosingPrice]:
    return [DailyClosingPrice(date(2025, 3, d), p) for d, p in sorted(prices.items())]


def test_a_flip_is_a_sign_changed_and_zero_against_a_move_counts() -> None:
    # given XLE's Yahoo closes from Monday 2025-03-03, and a second source that differs on
    # Wednesday, lacks Thursday and agrees on Friday
    yahoo = _closes({3: 100.0, 4: 101.0, 5: 101.0, 6: 100.0, 7: 100.0})
    second = _closes({3: 100.0, 4: 101.0, 5: 101.5, 7: 100.0})
    # releases at 08:30 New York, each reacting in that day's close; one before the window
    events = [_event(i, datetime(2025, 3, d, 13, 30)) for i, d in enumerate((4, 5, 6, 7))]
    events.append(_event(9, datetime(2024, 12, 11, 13, 30)))

    # when
    check = study.second_source_check("XLE", yahoo, second, events)

    # then Tuesday up in both; Wednesday flat against up, a flip; Thursday missing; Friday flat
    # in both, no flip; the 2024 release outside the window
    assert (check.moves, check.flips, check.missing) == (3, 1, 1)
    assert (check.shared, check.equal) == (4, 3)
    assert check.median_gap == 0.0
    assert check.largest_gap == pytest.approx(0.495, abs=0.001)
    assert check.flips_allowed == 1


# Step 2: the fallback.

GSPC_2022 = Path(__file__).parent / "data" / "yahoo_gspc_2022_09.json"
# 16:30 New York on Friday 2026-12-04: after the S&P 500's close, before bitcoin's (23:59 UTC).
FRIDAY_EVENING = datetime(2026, 12, 4, 21, 30, tzinfo=UTC)


def _store() -> duckdb.DuckDBPyConnection:
    con = duckdb.connect(":memory:")
    con.execute("SET TimeZone = 'UTC'")
    db.init_db(con=con)
    return con


def _days(first: date, prices: list[float], weekends: bool = False) -> list[DailyClosingPrice]:
    days = [first + timedelta(days=i) for i in range(40)]
    days = [d for d in days if weekends or d.weekday() < 5]
    return [DailyClosingPrice(d, p) for d, p in zip(days, prices, strict=False)]


def _yahoo_down(monkeypatch: pytest.MonkeyPatch) -> None:
    def down(ticker: str, timeout: float = 30.0) -> bytes:
        raise YahooError(f"Yahoo returned HTTP 503 for {ticker}")

    def fred(api_key: str, series_id: str, timeout: float = 30.0) -> bytes:
        return b'{"observations": [{"date": "2026-12-02", "value": "2.5"}]}'

    monkeypatch.setattr(sources, "fetch_daily_bars", down)
    monkeypatch.setattr(sources, "fetch_series", fred)


def _stored(con: duckdb.DuckDBPyConnection, market: str) -> list[tuple[date, float, str]]:
    return con.execute(
        "SELECT day, close, source FROM daily_bars WHERE instrument = ? ORDER BY day", [market]
    ).fetchall()


def test_a_yahoo_failure_keeps_each_market_and_adds_its_second_sources_later_days(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # given four markets stored to Wednesday 2026-12-02, and Yahoo down for every ticker
    con = _store()
    monday = date(2026, 11, 30)
    study.store_daily_bars("SPY / ES", "^GSPC", _days(monday, [100.0, 101.0, 102.0]), con=con)
    study.store_daily_bars("XLE", "XLE", _days(monday, [50.0, 50.0, 50.0]), con=con)
    study.store_daily_bars("DAX", "^GDAXI", _days(monday, [20.0, 20.0, 20.0]), con=con)
    study.store_daily_bars("BTC", "BTC-USD", _days(monday, [60.0, 61.0, 62.0], True), con=con)
    _yahoo_down(monkeypatch)
    # FRED has Wednesday to Friday; Nasdaq a 40% jump on Thursday; Kraken Thursday and Friday,
    # Friday's candle still open at 16:30 New York
    second = {
        "fred:SP500": _days(date(2026, 12, 2), [102.0, 103.0, 104.0]),
        "nasdaq:XLE": _days(date(2026, 12, 3), [70.0, 71.0]),
        "kraken:XBTUSD": _days(date(2026, 12, 3), [63.0, 64.0], True),
    }
    monkeypatch.setattr(study, "second_closes", lambda source, key, today: second[source])

    # when every market is loaded
    counts, failed = study.load_daily_bars("test-key", con=con, now=FRIDAY_EVENING)

    # then each kept market says what it has; FRED's and Kraken's closed days are added
    said = {line.split(":")[0]: line for line in failed}
    assert (
        said["SPY / ES"]
        == "SPY / ES: Yahoo failed (Yahoo returned HTTP 503 for ^GSPC); fred:SP500 to 2026-12-04"
    )
    assert (
        said["BTC"]
        == "BTC: Yahoo failed (Yahoo returned HTTP 503 for BTC-USD); kraken:XBTUSD to 2026-12-03"
    )
    assert said["XLE"] == (
        "XLE: Yahoo failed (Yahoo returned HTTP 503 for XLE); kept to 2026-12-02; 2026-12-03 not"
        " stored, +40% from the close before"
    )
    assert (
        said["DAX"] == "DAX: Yahoo failed (Yahoo returned HTTP 503 for ^GDAXI); kept to 2026-12-02"
    )
    assert _stored(con, "SPY / ES")[-3:] == [
        (date(2026, 12, 2), 102.0, "yahoo:^GSPC"),
        (date(2026, 12, 3), 103.0, "fred:SP500"),
        (date(2026, 12, 4), 104.0, "fred:SP500"),
    ]
    assert _stored(con, "BTC")[-1] == (date(2026, 12, 3), 63.0, "kraken:XBTUSD")
    assert len(_stored(con, "XLE")) == 3 and len(_stored(con, "DAX")) == 3
    assert set(counts) == {"T5YIE", "USDCNY", "UST2Y / ZT"}


def test_a_failed_second_source_leaves_the_market_as_it_was(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # given the S&P 500 stored to Wednesday, Yahoo down, and FRED's second source failing
    con = _store()
    study.store_daily_bars("SPY / ES", "^GSPC", _days(date(2026, 11, 30), [1.0, 2.0, 3.0]), con=con)
    _yahoo_down(monkeypatch)

    def fails(source: str, key: str, today: date) -> list[DailyClosingPrice]:
        raise sources.SecondSourceError("FRED is down too")

    monkeypatch.setattr(study, "second_closes", fails)

    # when
    _, failed = study.load_daily_bars("test-key", con=con, now=FRIDAY_EVENING)

    # then
    assert (
        "SPY / ES: Yahoo failed (Yahoo returned HTTP 503 for ^GSPC); kept to 2026-12-02;"
        " fred:SP500 failed too: FRED is down too" in (failed)
    )
    assert [r[2] for r in _stored(con, "SPY / ES")] == ["yahoo:^GSPC"] * 3


def test_the_next_yahoo_load_replaces_the_second_sources_rows(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # given the S&P 500's later days from FRED after a failed load
    con = _store()
    study.store_daily_bars("SPY / ES", "^GSPC", _days(date(2026, 11, 30), [1.0, 2.0, 3.0]), con=con)
    _yahoo_down(monkeypatch)
    monkeypatch.setattr(
        study, "second_closes", lambda s, k, t: _days(date(2026, 12, 3), [3.0, 3.1])
    )
    study.load_daily_bars("test-key", con=con, now=FRIDAY_EVENING)

    # when Yahoo answers again
    monkeypatch.setattr(sources, "fetch_daily_bars", lambda ticker: GSPC_2022.read_bytes())
    study.load_daily_bars("test-key", con=con, now=FRIDAY_EVENING)

    # then every stored close of the market is Yahoo's
    assert {r[2] for r in _stored(con, "SPY / ES")} == {"yahoo:^GSPC"}


def test_load_prices_names_each_failed_market_and_exits_0(
    tmp_db: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    # given a load in which Yahoo failed for one market
    monkeypatch.setattr(cli, "company_tickers", lambda: [])
    monkeypatch.setattr(cli, "_fred_key", lambda _command: "key")
    line = "XLE: Yahoo failed; nasdaq:XLE to 2026-12-03"
    monkeypatch.setattr(study, "load_daily_bars", lambda _key, con=None: ({}, [line]))
    monkeypatch.setattr(study, "store_observations", lambda con=None: {})
    monkeypatch.setattr(db, "count_rows", lambda _table, con=None: 1)

    # when
    code = cli.main(["load-prices"])

    # then
    assert code == 0
    assert f"load-prices: {line}" in capsys.readouterr().err
