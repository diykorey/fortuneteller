"""CPI initial-release history: fetch, parse, and map to events, on a trimmed real response."""

import csv
import io
import json
import urllib.error
from datetime import UTC, date, datetime
from email.message import Message
from pathlib import Path
from typing import Any, NoReturn

import duckdb
import pytest
from pydantic import SecretStr

from fortuneteller import db, flows, sources
from fortuneteller.__main__ import main
from fortuneteller.config import settings
from fortuneteller.sources import (
    FomcDecision,
    CPI_SERIES_ID,
    FirstRelease,
    FredError,
    parse_first_releases,
)
from fortuneteller.flows import (
    CPI_FLOW,
    store_releases,
    to_event_instance,
)

FIXTURE = Path(__file__).parent / "data" / "fred_cpi_initial_release.json"
# Shaped like FRED's reply for PAYEMS: October and November 2025 first published on one day.
NFP_FIXTURE = Path(__file__).parent / "data" / "fred_nfp_initial_release.json"


# Two real first prints of each step 4 series: (reference month, release day, level).
LEVEL_PRINTS = {
    sources.RETAIL_SALES_SERIES_ID: [
        ("2026-06-01", "2026-07-16", "768553"),
        ("2026-07-01", "2026-08-14", "763602"),
    ],
    sources.CORE_PCE_SERIES_ID: [
        ("2026-06-01", "2026-07-30", "130.266"),
        ("2026-07-01", "2026-08-26", "130.658"),
    ],
    sources.GDP_SERIES_ID: [
        ("2026-01-01", "2026-04-30", "24174.527"),
        ("2026-04-01", "2026-07-30", "24270.599"),
    ],
}


def _first_release_payload(prints: list[tuple[str, str, str]]) -> bytes:
    rows = [{"date": m, "realtime_start": day, "value": value} for m, day, value in prints]
    return json.dumps({"count": len(rows), "observations": rows}).encode()


def _fred_answers(monkeypatch: pytest.MonkeyPatch) -> None:
    def fetch(_key: str, series_id: str) -> bytes:
        if series_id in LEVEL_PRINTS:
            return _first_release_payload(LEVEL_PRINTS[series_id])
        return (NFP_FIXTURE if series_id == sources.NFP_SERIES_ID else FIXTURE).read_bytes()

    monkeypatch.setattr(sources, "fetch_first_releases", fetch)


def _payload(mutate: Any = None) -> bytes:
    document = json.loads(FIXTURE.read_bytes())
    if mutate is not None:
        mutate(document)
    return json.dumps(document).encode()


def test_release_date_comes_from_realtime_start_not_reference_month() -> None:
    # given the saved FRED initial-release response
    payload = FIXTURE.read_bytes()

    # when it is parsed
    releases, _ = parse_first_releases(payload, CPI_SERIES_ID)

    # then the first print is dated by publication, six weeks after the month it measures
    assert releases[0] == FirstRelease(date(1972, 7, 1), date(1972, 8, 22), 125.31)
    assert all(r.released > r.reference_month for r in releases)


def test_valueless_print_is_skipped_and_reported() -> None:
    # given a response where 2025-10 was published without a number
    payload = FIXTURE.read_bytes()

    # when it is parsed
    releases, valueless = parse_first_releases(payload, CPI_SERIES_ID)

    # then that month is reported, not stored, and every other row survives
    assert valueless == [date(2025, 10, 1)]
    assert date(2025, 10, 1) not in {r.reference_month for r in releases}
    assert len(releases) == 6


def test_shared_release_date_and_irregular_schedule_are_kept() -> None:
    # given rows with a shared release date, a corrected release date, and a 62-day lag
    payload = FIXTURE.read_bytes()

    # when it is parsed
    releases, _ = parse_first_releases(payload, CPI_SERIES_ID)

    # then each is kept as published
    by_month = {r.reference_month: r for r in releases}
    assert by_month[date(2025, 11, 1)].released == date(2025, 12, 18)
    assert by_month[date(1992, 11, 1)].released == date(1992, 12, 11)
    assert by_month[date(1995, 12, 1)].released == date(1996, 2, 1)
    assert releases[-1] == FirstRelease(date(2026, 8, 1), date(2026, 9, 11), 334.131)


def test_release_on_its_reference_month_is_rejected() -> None:
    # given a row dated by reference month, as the plain series view would return it
    def series_view(document: dict[str, Any]) -> None:
        document["observations"][0]["realtime_start"] = document["observations"][0]["date"]

    payload = _payload(series_view)

    # when / then parsing refuses it
    with pytest.raises(FredError, match="1972-07-01"):
        parse_first_releases(payload, CPI_SERIES_ID)


def test_truncated_response_is_rejected() -> None:
    # given a response whose count disagrees with the rows sent
    def truncate(document: dict[str, Any]) -> None:
        document["observations"].pop()

    payload = _payload(truncate)

    # when / then parsing refuses it
    with pytest.raises(FredError, match="reported 7 rows but sent 6"):
        parse_first_releases(payload, CPI_SERIES_ID)


def test_http_error_does_not_leak_the_api_key(monkeypatch: pytest.MonkeyPatch) -> None:
    # given FRED rejecting the request and echoing the key back in both the URL and the body
    key = "abcdef0123456789abcdef0123456789"
    url = f"{sources.FRED_OBSERVATIONS_URL}?api_key={key}"
    body = f'{{"error_message": "Bad Request. {url}"}}'.encode()

    def reject(*_args: Any, **_kwargs: Any) -> NoReturn:
        raise urllib.error.HTTPError(url, 400, "Bad Request", Message(), io.BytesIO(body))

    monkeypatch.setattr(sources.urllib.request, "urlopen", reject)

    # when the fetch fails
    with pytest.raises(FredError) as caught:
        sources.fetch_first_releases(key)

    # then neither the message nor the exception chain carries the key
    assert "HTTP 400" in str(caught.value)
    assert key not in str(caught.value)
    assert caught.value.__cause__ is None
    assert caught.value.__suppress_context__


def _events_by_month() -> dict[str, datetime]:
    releases, _ = parse_first_releases(FIXTURE.read_bytes(), CPI_SERIES_ID)
    return {
        r.reference_month.strftime("%Y-%m"): to_event_instance(r, CPI_FLOW).event_ts
        for r in releases
    }


def test_event_ts_is_release_day_at_0830_new_york_in_naive_utc() -> None:
    # given prints released in summer time, in winter, and during the 1974 year-round summer time
    # when they are mapped to events
    event_ts = _events_by_month()

    # then each lands on its release day at 08:30 New York, expressed as naive UTC
    assert event_ts["2026-08"] == datetime(2026, 9, 11, 12, 30)
    assert event_ts["2025-11"] == datetime(2025, 12, 18, 13, 30)
    assert event_ts["1973-12"] == datetime(1974, 1, 22, 12, 30)
    assert all(ts.tzinfo is None for ts in event_ts.values())


def test_event_is_keyed_by_type_and_release_day_and_names_its_month() -> None:
    # given the November 2025 print, first published on 2025-12-18
    release = FirstRelease(date(2025, 11, 1), date(2025, 12, 18), 325.031)

    # when the print is mapped
    event = to_event_instance(release, CPI_FLOW)

    # then the id is CPI's code and the release day, and the detail names the month measured
    assert event.event_id == 1_2025_12_18
    assert event.detail == "2025-11"
    assert event.event_ts.date() == date(2025, 12, 18)
    assert event.actual == 325.031
    assert event.scheduled
    assert event.quality == "first_release"
    assert event.consensus is None
    assert event.surprise is None


def test_event_ids_are_stable_and_unique() -> None:
    # given every print in the fixture, including two sharing a release date
    releases, _ = parse_first_releases(FIXTURE.read_bytes(), CPI_SERIES_ID)

    # when they are mapped twice
    first = [to_event_instance(r, CPI_FLOW).event_id for r in releases]
    second = [to_event_instance(r, CPI_FLOW).event_id for r in releases]

    # then the ids repeat exactly and never collide
    assert first == second
    assert len(set(first)) == len(first)


def test_event_keys_match_the_seed_reference_tables() -> None:
    # given the committed event-type and country CSVs
    def column(filename: str, name: str) -> set[str]:
        with (settings.seed_dir / filename).open(newline="", encoding="utf-8") as handle:
            return {row[name] for row in csv.DictReader(handle)}

    # when a mapped event is built
    event = to_event_instance(FirstRelease(date(2026, 8, 1), date(2026, 9, 11), 334.131), CPI_FLOW)

    # then its join keys exist exactly as written, and every flow's event type and country too
    assert event.event_type in column("event_types.csv", "event_type")
    assert event.country in column("countries.csv", "country")
    assert {f.event_type for f in flows.EVENT_FLOWS} <= column("event_types.csv", "event_type")
    assert {f.country for f in flows.EVENT_FLOWS} <= column("countries.csv", "country")


def _store(time_zone: str = "UTC") -> duckdb.DuckDBPyConnection:
    con = duckdb.connect(":memory:")
    con.execute(f"SET TimeZone = '{time_zone}'")
    db.init_db(con=con)
    releases, _ = parse_first_releases(FIXTURE.read_bytes(), CPI_SERIES_ID)
    store_releases(CPI_FLOW, releases, con=con)
    return con


def test_rerunning_the_store_changes_no_row_count() -> None:
    # given the fixture releases already stored once
    con = _store()
    releases, _ = parse_first_releases(FIXTURE.read_bytes(), CPI_SERIES_ID)

    # when they are stored again
    written = store_releases(CPI_FLOW, releases, con=con)

    # then every row is overwritten in place, not appended
    assert written == 6
    assert db.count_rows("event_instances", con=con) == 6


def test_event_ts_round_trips_as_utc_under_a_non_utc_session() -> None:
    # given a store whose session time zone is not UTC, as on a developer machine
    con = _store("Europe/Kyiv")

    # when the August 2026 print is read back
    row = con.execute("SELECT event_ts FROM event_instances WHERE event_id = 120260911").fetchone()

    # then it is still 08:30 New York in UTC, not shifted to the session zone
    assert row == (datetime(2026, 9, 11, 12, 30),)


def test_load_releases_prints_count_range_and_skipped_months(
    tmp_db: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    # given a configured key, FRED answering with the saved response, and two Fed decisions
    monkeypatch.setattr(settings, "fred_api_key", SecretStr("test-key"))
    _fred_answers(monkeypatch)
    decisions = [FomcDecision(date(2020, 3, 3), False), FomcDecision(date(2020, 3, 18), True)]
    monkeypatch.setattr(flows, "load_fomc_decisions", lambda _key: decisions)
    ecb = [datetime(2025, 1, 30, 13, 15, tzinfo=UTC), datetime(2025, 3, 6, 13, 15, tzinfo=UTC)]
    monkeypatch.setattr(flows, "load_ecb_decisions", lambda _cache_dir: ecb)
    flash = datetime(2025, 2, 3, 10, 0, tzinfo=UTC)
    releases = {
        sources.EURO_CORE: [
            sources.TradingViewRelease(sources.EURO_CORE, flash, date(2025, 1, 1), 2.5, 2.4)
        ],
        sources.EURO_HEADLINE: [
            sources.TradingViewRelease(sources.EURO_HEADLINE, flash, date(2025, 1, 1), 2.5, 2.4)
        ],
        sources.ISM_PMI: [
            sources.TradingViewRelease(
                sources.ISM_PMI,
                datetime(2025, 2, 3, 15, 0, tzinfo=UTC),
                date(2025, 1, 1),
                50.9,
                49.8,
            )
        ],
        sources.INITIAL_CLAIMS: [
            sources.TradingViewRelease(
                sources.INITIAL_CLAIMS,
                datetime(2025, 2, 6, 13, 30, tzinfo=UTC),
                date(2025, 2, 1),
                219.0,
                213.0,
            )
        ],
        **{
            measure: [
                sources.TradingViewRelease(
                    measure, datetime(2025, 2, day, hour, 0, tzinfo=UTC), date(2025, 1, 1), 1.0, 0.5
                )
            ]
            for measure, day, hour in (
                (sources.DE_ZEW, 18, 10),
                (sources.DE_IFO, 24, 9),
                (sources.DE_CPI, 14, 13),
                (sources.CA_CPI, 18, 13),
                (sources.CN_CPI, 12, 1),
                (sources.CN_PMI, 28, 1),
                (sources.CN_IP, 17, 2),
                (sources.CN_EXPORTS, 7, 3),
                (sources.CH_CPI, 13, 7),
                (sources.US_PPI, 13, 13),
                (sources.US_HOUSING, 19, 13),
                (sources.US_DURABLE, 26, 13),
                (sources.US_JOLTS, 4, 15),
                (sources.US_UMICH, 7, 15),
            )
        },
    }
    monkeypatch.setattr(
        sources,
        "tradingview_releases",
        lambda _cache_dir, measures: [r for m in measures for r in releases[m]],
    )
    statements = {
        "US": ("Fed Chair Powell Speech", "2025-02-07T15:00:00.000Z"),
        "EU": ("ECB President Lagarde Speech", "2025-02-10T09:00:00.000Z"),
        "GB": (sources.RATE_DECISION, "2025-02-06T12:00:00.000Z"),
        "JP": (sources.RATE_DECISION, "2025-01-24T03:00:00.000Z"),
        "CA": (sources.RATE_DECISION, "2025-01-29T14:45:00.000Z"),
        "CH": (sources.SNB_DECISION, "2025-03-20T08:30:00.000Z"),
    }
    monkeypatch.setattr(
        sources,
        "fetch_tradingview_since",
        lambda _start, _cache_dir, _today, country: [
            json.dumps(
                {
                    "status": "ok",
                    "result": [
                        {
                            "title": statements[country][0],
                            "date": statements[country][1],
                            "actual": 4.5,
                        }
                    ],
                }
            ).encode()
        ],
    )

    votes = [
        ("United States", "2024-11-05", "20:00"),
        ("United Kingdom", "2024-07-04", "22:00"),
        ("Germany", "2025-02-23", "18:00"),
        ("France", "2022-04-24", "20:00"),
        ("European Union", "2024-06-09", "23:00"),
    ]
    (tmp_db.parent / "elections.csv").write_text(
        "electorate,vote_day,polls_close,office\n"
        + "".join(f"{who},{day},{close},general\n" for who, day, close in votes)
    )
    (tmp_db.parent / "tariffs.csv").write_text(
        "signing_day,document_number,title\n2025-03-26,2025-05930,Adjusting Imports of Automobiles\n"
    )
    (tmp_db.parent / "debt_limit.csv").write_text(
        "cleared,time,signed,public_law,action,vehicle\n2023-06-01,22:37,2023-06-03,118-5,suspend,rider\n"
    )
    (tmp_db.parent / "summits.csv").write_text(
        "last_day,time,summit,source_url\n"
        "2024-06-15,20:00,G7 Apulia,https://www.g7.utoronto.ca/summit/2024apulia/index.html\n"
    )
    (tmp_db.parent / "presidential_posts.csv").write_text(
        "day,time,posts,rate_time\n2019-05-05,12:08,1,12:08\n"
    )
    (tmp_db.parent / "presidential_posts_2.csv").write_text(
        "day,time,posts,rate_time\n2025-04-09,13:18,2,\n"
    )
    (tmp_db.parent / "ceo_scandals.csv").write_text(
        "day,time,ticker,company,ceo,conduct,source\n"
        "2018-06-21,09:25,INTC,Intel,Brian M. Krzanich,relationship with an employee,https://x\n"
    )
    (tmp_db.parent / "opec.csv").write_text("day,time,kind\n2020-04-12,08:00,oil up\n")
    (tmp_db.parent / "war.csv").write_text(
        "day,time,kind,crisis\n1990-08-02,04:00,violent act,GULF WAR\n"
    )
    (tmp_db.parent / "crypto.csv").write_text(
        "day,time,kind,target,amount\n2025-02-21,04:00,hack,Bybit,1400000000\n"
    )
    (tmp_db.parent / "hurricanes.csv").write_text(
        "day,time,kind,storm,knots,lat,lon\n2018-10-10,17:30,landfall,Michael,140,30.0,-85.5\n"
    )
    (tmp_db.parent / "floods.csv").write_text(
        "day,name,cost\n2024-06-16,Upper Midwest Flooding (June 2024),1113.0\n"
    )
    (tmp_db.parent / "earnings.csv").write_text(
        "day,time,ticker,eps,forecast,surprise,kind\n2026-10-28,20:04,MSFT,4.89,4.71,3.82,above\n"
    )
    (tmp_db.parent / "sp500_additions.csv").write_text(
        "day,time,ticker,kind,effective\n2026-10-01,21:15,TWLO,added,2026-10-06\n"
    )
    (tmp_db.parent / "earnings_sp500.csv").write_text(
        "day,time,ticker,eps,forecast,surprise,kind\n2026-10-29,20:05,AAPL,1.85,1.77,4.52,above\n"
    )
    (tmp_db.parent / "stock_splits.csv").write_text(
        "day,time,ticker,ratio,split_day,kind,accession\n"
        "2024-05-22,20:20,NVDA,10-for-1,2024-06-10,with a report,0001045810-24-000113\n"
    )
    (tmp_db.parent / "boe-changes.csv").write_text("day,time,rate\n2020-03-11,07:00,0.25\n")
    (tmp_db.parent / "boc-changes.csv").write_text("day,time,rate\n2020-03-13,11:00,0.75\n")
    (tmp_db.parent / "snb-changes.csv").write_text("day,time,rate\n2015-01-15,10:30,-0.75\n")
    monkeypatch.setattr(settings, "seed_dir", tmp_db.parent)

    # when the command runs twice
    first = main(["load-releases"])
    second = main(["load-releases"])

    # then each run reports the same load, and the table holds one row per print and decision
    assert (first, second) == (0, 0)
    report = "loaded 6 CPI releases, 1972-08-22 … 2026-09-11\n"
    report += "  skipped 1 printed without a value: 2025-10\n"
    report += "loaded 3 NFP releases, 2025-11-20 … 2026-01-09\n"
    report += "  1 first published with a later month: 2025-10\n"
    report += "loaded 2 Fed decisions, 2020-03-03 … 2020-03-18 (1 unscheduled)\n"
    report += "loaded 2 RET releases, 2026-07-16 … 2026-08-14\n"
    report += "loaded 2 PCE releases, 2026-07-30 … 2026-08-26\n"
    report += "loaded 2 GDP releases, 2026-04-30 … 2026-07-30\n"
    report += "loaded 2 ECB decisions, 2025-01-30 … 2025-03-06\n"
    report += "loaded 1 euro-area flash estimates, 2025-02-03 … 2025-02-03\n"
    report += "loaded 1 ISM manufacturing surveys, 2025-02-03 … 2025-02-03\n"
    report += "loaded 1 jobless claims reports, 2025-02-06 … 2025-02-06\n"
    report += "loaded 1 Fed chair statements, 2025-02-07 … 2025-02-07\n"
    report += "loaded 1 ECB president statements, 2025-02-10 … 2025-02-10\n"
    report += "loaded 1 ZEW surveys, 2025-02-18 … 2025-02-18\n"
    report += "loaded 1 Ifo surveys, 2025-02-24 … 2025-02-24\n"
    report += "loaded 1 German flash CPI estimates, 2025-02-14 … 2025-02-14\n"
    report += "loaded 1 United States votes, 2024-11-05 … 2024-11-05\n"
    report += "loaded 1 United Kingdom votes, 2024-07-04 … 2024-07-04\n"
    report += "loaded 1 Germany votes, 2025-02-23 … 2025-02-23\n"
    report += "loaded 1 France votes, 2022-04-24 … 2022-04-24\n"
    report += "loaded 1 European Union votes, 2024-06-09 … 2024-06-09\n"
    report += "loaded 1 United States tariff actions, 2025-03-26 … 2025-03-26\n"
    report += "loaded 1 United States debt-limit laws, 2023-06-01 … 2023-06-01\n"
    report += "loaded 1 G7 / G20 summits, 2024-06-15 … 2024-06-15\n"
    report += "loaded 1 United States tweet days, 2019-05-05 … 2019-05-05\n"
    report += "loaded 1 United States post days, 2025-04-09 … 2025-04-09\n"
    report += "loaded 1 United States CEO scandals, 2018-06-21 … 2018-06-21\n"
    report += "loaded 1 OPEC announcements, 2020-04-12 … 2020-04-12\n"
    report += "loaded 2 BoE decisions, 2020-03-11 … 2025-02-06\n"
    report += "  1 from the Bank's changes the calendar lacks: 2020-03-11\n"
    report += "loaded 1 BoJ decisions, 2025-01-24 … 2025-01-24\n"
    report += "loaded 1 World violent acts, 1990-08-02 … 1990-08-02\n"
    report += "loaded 1 World crypto hacks, 2025-02-21 … 2025-02-21\n"
    report += "loaded 1 United States hurricane landfalls, 2018-10-10 … 2018-10-10\n"
    report += "loaded 1 United States floods, 2024-06-16 … 2024-06-16\n"
    report += "loaded 1 earnings reports, 2026-10-28 … 2026-10-28\n"
    report += "loaded 1 S&P 500 additions, 2026-10-01 … 2026-10-01\n"
    report += "loaded 1 S&P 500 earnings reports, 2026-10-29 … 2026-10-29\n"
    report += "loaded 1 stock splits, 2024-05-22 … 2024-05-22\n"
    report += "loaded 2 BoC decisions, 2020-03-13 … 2025-01-29\n"
    report += "  1 from the Bank's changes the calendar lacks: 2020-03-13\n"
    report += "loaded 1 Canadian CPI releases, 2025-02-18 … 2025-02-18\n"
    report += "loaded 1 Chinese CPI releases, 2025-02-12 … 2025-02-12\n"
    report += "loaded 1 Chinese PMI releases, 2025-02-28 … 2025-02-28\n"
    report += "loaded 1 Chinese output releases, 2025-02-17 … 2025-02-17\n"
    report += "loaded 1 Chinese trade releases, 2025-02-07 … 2025-02-07\n"
    report += "loaded 2 SNB decisions, 2015-01-15 … 2025-03-20\n"
    report += "  1 from the Bank's changes the calendar lacks: 2015-01-15\n"
    report += "loaded 1 Swiss CPI releases, 2025-02-13 … 2025-02-13\n"
    report += "loaded 1 producer price releases, 2025-02-13 … 2025-02-13\n"
    report += "loaded 1 housing starts releases, 2025-02-19 … 2025-02-19\n"
    report += "loaded 1 durable goods releases, 2025-02-26 … 2025-02-26\n"
    report += "loaded 1 job openings releases, 2025-02-04 … 2025-02-04\n"
    report += "loaded 1 Michigan sentiment releases, 2025-02-07 … 2025-02-07\n"
    assert capsys.readouterr().out == report * 2
    assert db.count_rows("event_instances", con=db.get_connection()) == 65


def test_load_releases_stores_nothing_when_any_flow_fails(
    tmp_db: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    # given FRED answering for CPI and NFP, and the Fed's pages failing
    monkeypatch.setattr(settings, "fred_api_key", SecretStr("test-key"))
    _fred_answers(monkeypatch)

    def unreachable(_key: str) -> NoReturn:
        raise sources.FedError("the Fed's page did not answer")

    monkeypatch.setattr(flows, "load_fomc_decisions", unreachable)

    # when the command runs
    code = main(["load-releases"])

    # then it fails with the Fed named, and not even CPI's releases are stored
    assert code == 1
    assert "the Fed's page did not answer" in capsys.readouterr().err
    assert db.count_rows("event_instances", con=db.get_connection()) == 0


def test_load_releases_without_a_key_fails_before_fetching(
    tmp_db: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    # given no key configured
    monkeypatch.setattr(settings, "fred_api_key", None)

    def fetch(_key: str, series_id: str) -> NoReturn:
        raise AssertionError("fetched without a key")

    monkeypatch.setattr(sources, "fetch_first_releases", fetch)

    # when the command runs
    code = main(["load-releases"])

    # then it exits non-zero and says which setting is missing
    assert code == 1
    assert "FT_FRED_API_KEY" in capsys.readouterr().err


def test_load_releases_with_an_empty_key_fails_before_fetching(
    tmp_db: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    # given the key set to an empty value, as a bare FT_FRED_API_KEY= line in .env gives
    monkeypatch.setattr(settings, "fred_api_key", SecretStr(""))

    def fetch(_key: str, series_id: str) -> NoReturn:
        raise AssertionError("fetched with an empty key")

    monkeypatch.setattr(sources, "fetch_first_releases", fetch)

    # when the command runs
    code = main(["load-releases"])

    # then it exits non-zero and says which setting is missing
    assert code == 1
    assert "FT_FRED_API_KEY" in capsys.readouterr().err


def test_fetch_refuses_an_empty_key() -> None:
    # given an empty key, which would also make error redaction replace every empty substring
    # when / then the fetch refuses before any request is made
    with pytest.raises(FredError, match="empty"):
        sources.fetch_first_releases("")


def test_load_releases_reports_a_fred_failure(
    tmp_db: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    # given FRED rejecting the request
    monkeypatch.setattr(settings, "fred_api_key", SecretStr("test-key"))

    def fetch(_key: str, series_id: str) -> NoReturn:
        raise FredError("FRED returned HTTP 400: Bad Request")

    monkeypatch.setattr(sources, "fetch_first_releases", fetch)

    # when the command runs
    code = main(["load-releases"])

    # then it exits non-zero with the reason and writes nothing
    assert code == 1
    assert "HTTP 400" in capsys.readouterr().err
    assert db.count_rows("event_instances", con=db.get_connection()) == 0


def test_non_json_fred_reply_is_a_fred_error() -> None:
    # given FRED answering with something that is not JSON
    # when / then parsing reports it as a FRED failure, not a JSON traceback
    with pytest.raises(FredError, match="unexpected reply"):
        parse_first_releases(b"<html>Service Unavailable</html>", CPI_SERIES_ID)


def test_fred_read_timeout_is_a_fred_error_without_the_key(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # given a connection that stalls, with the key in the failing URL
    key = "abcdef0123456789abcdef0123456789"

    def stall(url: str, timeout: float) -> NoReturn:
        raise TimeoutError(f"timed out fetching {url}")

    monkeypatch.setattr(sources.urllib.request, "urlopen", stall)

    # when the fetch fails
    with pytest.raises(FredError) as caught:
        sources.fetch_first_releases(key)

    # then the error is a FRED failure that does not carry the key
    assert "timed out" in str(caught.value)
    assert key not in str(caught.value)


def test_load_releases_reports_a_malformed_reply(
    tmp_db: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    # given a configured key and FRED answering with something that is not JSON
    monkeypatch.setattr(settings, "fred_api_key", SecretStr("test-key"))
    monkeypatch.setattr(sources, "fetch_first_releases", lambda _key, series_id: b"not json")

    # when the command runs
    code = main(["load-releases"])

    # then it exits non-zero with a message instead of a traceback
    assert code == 1
    assert "load-releases:" in capsys.readouterr().err


def test_known_wrong_release_date_is_corrected_from_bls() -> None:
    # given FRED dating the November 1992 print Sunday 1992-12-13
    payload = FIXTURE.read_bytes()

    # when the response is parsed
    releases, _ = parse_first_releases(payload, CPI_SERIES_ID)

    # then the date BLS scheduled and published, Friday 1992-12-11, is used instead
    by_month = {r.reference_month: r for r in releases}
    assert by_month[date(1992, 11, 1)].released == date(1992, 12, 11)


def test_release_date_on_a_weekend_is_rejected() -> None:
    # given a print FRED dates on a Saturday, with no correction known for it
    def saturday(document: dict[str, Any]) -> None:
        document["observations"][0]["realtime_start"] = "1972-08-19"

    payload = _payload(saturday)

    # when / then parsing refuses it: BLS does not publish CPI on weekends
    with pytest.raises(FredError, match="1972-07-01: released Saturday 1972-08-19"):
        parse_first_releases(payload, CPI_SERIES_ID)


def test_two_event_types_on_the_same_day_get_different_ids() -> None:
    # given the CPI code and another type's code on one day
    day = date(2022, 9, 13)

    # when the ids are built
    cpi = flows.event_id(flows.CPI_FLOW, day)

    # then the type code leads, so another type on that day cannot collide
    assert cpi == 1_2022_09_13
    assert cpi // 10**8 == flows.CpiFlow.type_code


def test_months_first_published_on_one_day_are_one_release() -> None:
    # given October and November 2025 payrolls, both first published on 2025-12-16
    releases, _ = parse_first_releases(NFP_FIXTURE.read_bytes(), sources.NFP_SERIES_ID)

    # when they are reduced to one release per day
    kept, carried = flows.one_release_per_day(releases)

    # then the release day is November's event, and October is reported as carried by it
    assert [r.reference_month for r in kept] == [
        date(2025, 9, 1),
        date(2025, 11, 1),
        date(2025, 12, 1),
    ]
    assert [r.reference_month for r in carried] == [date(2025, 10, 1)]


def test_two_releases_on_one_day_are_refused_rather_than_overwritten() -> None:
    # given October and November 2025 payrolls on one day, not yet merged
    releases, _ = parse_first_releases(NFP_FIXTURE.read_bytes(), sources.NFP_SERIES_ID)
    con = duckdb.connect(":memory:")
    db.init_db(con=con)

    # when / then storing them is refused: they would share an event_id
    with pytest.raises(ValueError, match="two releases on one day"):
        flows.store_releases(flows.NFP_FLOW, releases, con=con)


def test_a_date_correction_belongs_to_its_own_series() -> None:
    # given a payrolls release for November 1992, the month CPI's date is corrected for
    payload = json.dumps(
        {
            "count": 1,
            "observations": [
                {"date": "1992-11-01", "realtime_start": "1992-12-04", "value": "108000"}
            ],
        }
    ).encode()

    # when it is parsed as payrolls
    releases, _ = parse_first_releases(payload, sources.NFP_SERIES_ID)

    # then FRED's date stands: CPI's correction does not apply to another series
    assert releases[0].released == date(1992, 12, 4)


def test_a_payrolls_release_is_keyed_with_its_own_type_code() -> None:
    # given the September 2026 jobs report, released 2026-10-02
    release = FirstRelease(date(2026, 9, 1), date(2026, 10, 2), 160000.0)

    # when it is mapped
    event = to_event_instance(release, flows.NFP_FLOW)

    # then it is an NFP event at 08:30 New York, keyed 2 + its release day
    assert event.event_id == 2_2026_10_02
    assert event.event_type == "NFP / labor data"
    assert event.event_ts == datetime(2026, 10, 2, 12, 30)
