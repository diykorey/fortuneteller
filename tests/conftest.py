"""Shared pytest fixtures for the M0-08 smoke tests."""

import json
import os
from collections.abc import Callable, Iterator, Sequence
from datetime import date, timedelta
from pathlib import Path

import duckdb
import pytest
from pydantic import SecretStr

import fortuneteller.__main__ as cli
from fortuneteller import db, expectations, flows, sources
from fortuneteller.config import settings


@pytest.fixture
def tmp_db(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    # given settings.db_path redirected to a throwaway temp file (test_ prefix marks the artifact)
    db_path = tmp_path / "test_fortuneteller.duckdb"
    monkeypatch.setattr(settings, "db_path", db_path)
    # when the schema is applied to the fresh temp store
    db.init_db()
    # then tests get an initialized, empty on-disk DB that never touches data/fortuneteller.duckdb
    return db_path


@pytest.fixture(autouse=True, scope="session")
def chrome_profiles_in_temp(tmp_path_factory: pytest.TempPathFactory) -> Iterator[None]:
    # Headless Chrome leaves a profile folder under $XDG_CACHE_HOME on every run; 12,121 of them
    # had filled the laptop's disk by 2026-12-18. Pytest's own temp folders, of which it keeps the
    # last three runs, take them instead.
    before = os.environ.get("XDG_CACHE_HOME")
    os.environ["XDG_CACHE_HOME"] = str(tmp_path_factory.mktemp("cache_home"))
    yield
    if before is None:
        del os.environ["XDG_CACHE_HOME"]
    else:
        os.environ["XDG_CACHE_HOME"] = before


@pytest.fixture(autouse=True)
def no_calendars(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    # Nasdaq's and TradingView's calendars are never asked in tests, and nothing is cached in data/;
    # a test that needs calendar rows patches expectations.fetch_calendars itself.
    monkeypatch.setattr(settings, "cache_dir", tmp_path / "cache")
    # Nor is data/'s store opened: two tests at once would lock each other out of it.
    monkeypatch.setattr(settings, "db_path", tmp_path / "test_default.duckdb")
    monkeypatch.setattr(settings, "calls_path", tmp_path / "calls.csv")
    monkeypatch.setattr(settings, "guesses_dir", tmp_path / "guesses")
    monkeypatch.setattr(expectations, "fetch_calendars", lambda days, cache_dir: ([], [], []))

    def refuse(url: str, what: str, timeout: float) -> bytes:
        raise AssertionError(f"a test asked {what}")

    monkeypatch.setattr(sources, "_calendar_get", refuse)

    def no_bloomberg(name: str, timeout: float = 30.0) -> bytes:
        raise sources.BloombergError(f"Bloomberg {name}: not asked in tests")

    monkeypatch.setattr(sources, "fetch_bloomberg_feed", no_bloomberg)

    def no_eurostat(geo: str, timeout: float = 90.0) -> bytes:
        raise sources.EurostatError("Eurostat: not asked in tests")

    monkeypatch.setattr(sources, "fetch_eurostat_hicp", no_eurostat)

    def no_nbs(path: str, body: dict[str, object] | None = None, timeout: float = 90.0) -> bytes:
        raise sources.NbsError("NBS: not asked in tests")

    monkeypatch.setattr(sources, "ask_nbs", no_nbs)

    def no_eia(series: str, api_key: str, timeout: float = 60.0) -> bytes:
        raise sources.EiaError("EIA: not asked in tests")

    monkeypatch.setattr(sources, "fetch_eia_series", no_eia)

    def no_ers(path: str, timeout: float = 90.0) -> bytes:
        raise sources.ErsError("ERS: not asked in tests")

    monkeypatch.setattr(sources, "fetch_ers", no_ers)

    # Nor a second source (step 77): a market Yahoo fails for in a test keeps what it has.
    def no_second(*_args: object, **_kwargs: object) -> bytes:
        raise sources.SecondSourceError("second source: not asked in tests")

    for name in ("fetch_nasdaq_history", "fetch_kraken_daily", "fetch_frankfurter"):
        monkeypatch.setattr(sources, name, no_second)
    monkeypatch.setattr(cli, "oil_prompts_dir", lambda: tmp_path / "oil-prompts")
    # A source that fails is asked again (step 46) without waiting, each test with the whole budget.
    monkeypatch.setattr(sources, "sleep", lambda seconds: None)
    monkeypatch.setattr(sources, "_waited", 0)
    # Nor Nasdaq's earnings calendar (step 44): no report is ahead unless a test serves some.
    monkeypatch.setattr(sources, "fetch_earnings_day", lambda day: [])
    # The S&P 500's frozen groups (step 45) join the page only where a test gives a file.
    monkeypatch.setattr(cli, "SP500_ASK", tmp_path / "no_ask_sp500.json")

    # No FRED series is fetched either, unless a test serves it (the breakeven: fred_breakeven).
    def refuse_fred(api_key: str, series_id: str, timeout: float = 30.0) -> bytes:
        raise AssertionError(f"a test asked FRED for {series_id}")

    monkeypatch.setattr(sources, "fetch_series", refuse_fred)
    fetch_first_releases = sources.fetch_first_releases

    def refuse_claims(
        api_key: str, series_id: str = sources.CPI_SERIES_ID, timeout: float = 30.0
    ) -> bytes:
        if series_id == sources.CLAIMS_SERIES_ID:
            raise AssertionError("a test asked FRED for the claims' first prints")
        return fetch_first_releases(api_key, series_id, timeout)

    monkeypatch.setattr(sources, "fetch_first_releases", refuse_claims)

    # No statement is ahead on a test's day unless the test says so.
    monkeypatch.setattr(flows.StatementFlow, "ahead", lambda self, cache_dir, now: None)


@pytest.fixture
def fred_breakeven(monkeypatch: pytest.MonkeyPatch) -> None:
    # FRED answers the breakeven and the yuan on five days around 2022-09-13, the Yahoo fixtures',
    # one without a value, and a key is set; every other FRED series is refused, so no test reaches
    # FRED
    monkeypatch.setattr(settings, "fred_api_key", SecretStr("test-key"))
    observations = [
        {"date": "2022-09-09", "value": "2.54"},
        {"date": "2022-09-12", "value": "2.56"},
        {"date": "2022-09-13", "value": "2.63"},
        {"date": "2022-09-14", "value": "."},
        {"date": "2022-09-15", "value": "2.60"},
    ]

    # the yuan's also has a close of its peg, 2009-01-05, which is not kept
    pegged = [{"date": "2009-01-05", "value": "6.83"}]

    def fetch(api_key: str, series_id: str, timeout: float = 30.0) -> bytes:
        if series_id not in ("T5YIE", "DEXCHUS", "DGS2"):
            raise AssertionError(f"a test asked FRED for {series_id}")
        sent = pegged + observations if series_id == "DEXCHUS" else observations
        return json.dumps({"observations": sent}).encode()

    monkeypatch.setattr(sources, "fetch_series", fetch)


@pytest.fixture
def weekday_closes() -> Callable[..., None]:
    # stores a close on every weekday from ``first`` to ``last`` in each market, so a release's
    # reaction close can be read (step 57's R4 decides a shared release by it)
    def store(
        markets: Sequence[str],
        first: date,
        last: date,
        con: duckdb.DuckDBPyConnection | None = None,
    ) -> None:
        connection = con if con is not None else db.get_connection()
        days = [first + timedelta(days=i) for i in range((last - first).days + 1)]
        connection.executemany(
            "INSERT INTO daily_bars (instrument, day, close, source) VALUES (?, ?, ?, 'test')",
            [[m, d, 100.0 + i] for m in markets for i, d in enumerate(days) if d.weekday() < 5],
        )

    return store
