"""Command-line entry point for FortuneTeller.

Subcommands: ``init`` creates the store (M0-05 ``db.init_db``); ``seed`` / ``query-demo`` load and
read the seed data (M0-07 ``seed``); ``load-releases`` loads the CPI and jobs-report release
histories from FRED (MVP step 1 ``study``) and the Fed's decisions (rung 1); ``load-prices`` loads
every market's daily closes, from Yahoo and FRED, and measures their move around each release (MVP step 2);
``raw-move`` compares each instrument's moves on an event's days with ordinary days, which no
stored event touched (MVP step 3); ``load-surprises`` stores each release's CPI and payroll surprise
and ``surprise`` measures how the moves follow it (MVP step 4, rung 1); ``scoreboard`` writes what
they print, and the graded calls, as the page's data (roadmap step 5).
"""

from __future__ import annotations

import argparse
import csv
import json
import calendar
import re
import math
import os
import statistics
import subprocess
import sys
import tempfile
import textwrap
import time
from dataclasses import replace
from collections.abc import Callable, Collection, Iterable, Mapping, Sequence
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
from importlib.resources import files
from typing import Any, NamedTuple
from urllib.parse import urlsplit

import duckdb

from . import stats, db, expectations, flows, seed, sources, study
from .config import settings
from .models import EventInstance, Surprise

Handler = Callable[[argparse.Namespace], int]


def _init(_args: argparse.Namespace) -> int:
    db.init_db()
    print(f"init: created {settings.db_path}")
    return 0


def _seed(_args: argparse.Namespace) -> int:
    con = db.get_connection()
    db.init_db(con=con)
    counts = seed.load_all(con=con)
    for table, count in counts.items():
        print(f"{table}: {count}")
    return 0


def _query_demo(_args: argparse.Namespace) -> int:
    con = db.get_connection()
    db.init_db(con=con)
    row = seed.query_demo(con=con)
    if row is None:
        print("query-demo: no effect-size rows (run `fortuneteller seed` first)")
        return 1
    print(
        f"{row.event_type} x {row.instrument}: direction={row.direction} "
        f"magnitude={row.typical_magnitude} confidence={row.direction_confidence}"
    )
    return 0


def _fred_key(command: str) -> str:
    api_key = settings.fred_api_key.get_secret_value() if settings.fred_api_key else ""
    if not api_key:
        print(f"{command}: FT_FRED_API_KEY is not set (see docs/accounts.md)", file=sys.stderr)
    return api_key


def _load_releases(_args: argparse.Namespace) -> int:
    api_key = _fred_key("load-releases")
    if not api_key:
        return 1
    con = db.get_connection()
    db.init_db(con=con)
    try:
        report = flows.load_releases(api_key, con=con)
    except (sources.FredError, sources.FedError, sources.CalendarError, ValueError) as exc:
        print(f"load-releases: {exc}", file=sys.stderr)
        return 1
    for line in report:
        print(line)
    return 0


def describe_release_counts(instrument: str, counts: study.ReleaseCounts) -> str:
    """One report line: how many releases were measured for ``instrument``, and why others were not."""
    parts = [f"{instrument:<12} {counts.measured} observations"]
    if counts.skipped_before_history:
        parts.append(f"{counts.skipped_before_history} skipped (before its history)")
    if counts.skipped_no_close_nearby:
        gap = study.MAX_CLOSE_GAP_DAYS
        parts.append(f"{counts.skipped_no_close_nearby} skipped (no close within {gap} days)")
    return ", ".join(parts)


def _load_prices(args: argparse.Namespace) -> int:
    con = db.get_connection()
    db.init_db(con=con)
    if args.companies:
        return _load_companies(con, args.seed)
    if db.count_rows("event_instances", con=con) == 0:
        print(
            "load-prices: no releases stored; run `fortuneteller load-releases` first",
            file=sys.stderr,
        )
        return 1
    api_key = _fred_key("load-prices")
    if not api_key:
        return 1
    try:
        _counts, fell_back = study.load_daily_bars(api_key, con=con)
        for line in fell_back:
            print(f"load-prices: {line}", file=sys.stderr)
        release_counts = study.store_observations(con=con)
    except (sources.YahooError, sources.FredError, ValueError) as exc:
        print(f"load-prices: {exc}", file=sys.stderr)
        return 1
    for flow, by_instrument in release_counts.items():
        print(flow.event_type)
        for instrument, counts in by_instrument.items():
            print(describe_release_counts(instrument, counts))
        first = next(iter(by_instrument.values()))
        releases = first.measured + first.skipped_before_history + first.skipped_no_close_nearby
        total = sum(counts.measured for counts in by_instrument.values())
        print(f"{len(by_instrument)} instruments × {releases} releases = {total} observations")
    # The companies too, so the evening keeps them current (docs/steps/ask-earnings.md); one Yahoo
    # fails on is reported and left out, as the page shows it, and does not fail the load.
    tickers = company_tickers()
    loaded, failed = study.load_company_bars(tickers, con=con)
    for note in failed:
        print(f"load-prices: {note}", file=sys.stderr)
    print(f"{len(loaded)} of {len(tickers)} companies loaded")
    return 0


def company_tickers() -> list[str]:
    """The CEO flow's, the earnings' and the S&P 500 additions' companies, each once, in their
    seeds' order."""
    tickers: list[str] = []
    company_flows = (flows.CEO_FLOW, flows.EARNINGS_FLOW, flows.ADDITIONS_FLOW)
    for seed_file in (flow.seed_file for flow in company_flows):
        with (settings.seed_dir / seed_file).open(newline="") as file:
            tickers += [row["ticker"] for row in csv.DictReader(file)]
    return list(dict.fromkeys(tickers))


def _second_sources(_args: argparse.Namespace) -> int:
    """Step 77 (docs/steps/second-sources.md): each second source against Yahoo's stored closes."""
    api_key = _fred_key("second-sources")
    if not api_key:
        return 1
    con = db.get_connection()
    events = [e for flow in flows.EVENT_FLOWS for e in flows.stored_events(flow, con=con)]
    today = datetime.now(sources.NEW_YORK).date()
    print(
        f"releases {study.CHECK_FROM} to {study.CHECK_TO}; gaps in % of Yahoo's close\n"
        "market\tsource\tshared\tequal\tmedian gap\tlargest gap\tmoves\tflips\tmissing"
        "\tverdict"
    )
    for instrument, source in study.SECOND_SOURCES.items():
        try:
            second = study.second_closes(source, api_key, today)
        except (sources.SecondSourceError, sources.FredError) as exc:
            print(f"{instrument}\t{source}\tfailed: {exc}")
            continue
        yahoo = study.stored_closes(instrument, con=con)
        c = study.second_source_check(instrument, yahoo, second, events)
        same = study.SAME_MOMENT[source.split(":")[0]]
        verdict = (
            "passes"
            if same and c.flips <= c.flips_allowed
            else "fails: "
            + ", ".join(
                why
                for why, failed in (("moment", not same), ("flips", c.flips > c.flips_allowed))
                if failed
            )
        )
        print(
            f"{instrument}\t{source}\t{c.shared}\t{c.equal}\t{c.median_gap:.3f}"
            f"\t{c.largest_gap:.3f}\t{c.moves}\t{c.flips}\t{c.missing}\t{verdict}"
        )
    return 0


def _load_companies(con: duckdb.DuckDBPyConnection, seed: Path | None = None) -> int:
    """The companies' closes alone, the evening's or, with ``seed``, that seed's (step 36,
    docs/steps/earnings-sp500.md); a company Yahoo fails on is reported, the rest load, and the
    exit is 1."""
    if seed is None:
        tickers = company_tickers()
    else:
        with seed.open(newline="") as file:
            tickers = list(dict.fromkeys(row["ticker"] for row in csv.DictReader(file)))
    counts, failed = study.load_company_bars(tickers, con=con)
    for ticker, n in counts.items():
        print(f"{ticker}: {n} closes")
    for note in failed:
        print(f"load-prices: {note}", file=sys.stderr)
    print(f"{len(counts)} of {len(tickers)} companies loaded")
    return 1 if failed else 0


def describe_surprises(rows: Sequence[Surprise]) -> list[str]:
    """One report line per measure and expected value, in the order the rows came: how many
    surprises, over which release days."""
    lines = []
    for measure, baseline in dict.fromkeys((r.measure, r.baseline) for r in rows):
        ids = sorted(r.event_id for r in rows if r.measure == measure and r.baseline == baseline)
        first, last = (flows.event_date(i) for i in (ids[0], ids[-1]))
        lines.append(
            f"{measure:<9} {baseline:<10} {len(ids):>3} surprises, released {first} … {last}"
        )
    return lines


# One-sided p < 0.01 on a rank correlation of n pairs needs about this times 1/sqrt(n - 1).
Z_ONE_SIDED_01 = 2.326


def describe_tone(
    load: flows.ToneLoad,
    con: duckdb.DuckDBPyConnection,
    signed: Sequence[str] = flows.TONE_SIGNED,
    word: str = "tone",
    checks: Sequence[tuple[str, bool]] = (),
) -> list[str]:
    """``load-tone``'s report, written before any move is read: the statements scored, each signed
    link's count of holds with a non-zero surprise and a move (shared days left out) with the
    smallest correlation it could detect, the noticeable surprise, and the holds with the highest
    and the lowest tone, with their phrases; ``load-sentiment``'s too, with its checks against
    the paper."""
    toned = sum(tone is not None for tone, _ in load.tones.values())
    holds = {i: s for i, s in load.surprises.items() if i in load.holds}
    shared = study.shared_by_market(flows.FED_FLOW, con=con, markets=dict.fromkeys(signed))
    lone = {i: s for i, s in holds.items() if not any(i in ids for ids in shared.values())}
    lines = [
        f"statements: {len(load.tones)} since {flows.TONE_FROM}, {toned} with a {word}, "
        f"{len(load.holds)} holds",
        f"surprises: {len(load.surprises)} on every decision, {len(holds)} on holds, "
        f"{len(lone)} of them alone at their close in every signed market",
        "signed links, holds with a non-zero surprise and a move:",
    ]
    for instrument in signed:
        moving = [i for i, s in holds.items() if s != 0 and i not in shared[instrument]]
        n = 0
        if moving:
            marks = ", ".join("?" * len(moving))
            (n,) = con.execute(
                "SELECT count(*) FROM observations WHERE instrument = ? AND ret_1d IS NOT NULL "
                f"AND event_id IN ({marks})",
                [instrument, *moving],
            ).fetchone() or (0,)
        smallest = f"{Z_ONE_SIDED_01 / math.sqrt(n - 1):.2f}" if n > 1 else "-"
        verdict = "" if n >= flows.TONE_MIN_PAIRS else ", too few"
        lines.append(f"  {instrument:<12} {n:>4}, smallest detectable {smallest}{verdict}")
    sizes = sorted(abs(s) for s in lone.values() if s != 0)
    lines.append(f"noticeable: {statistics.median(sizes):.4f}" if sizes else "noticeable: none")
    lines += [f"check, {'pass' if passed else 'fail'}: {name}" for name, passed in checks]
    by_tone = sorted(
        (tone, flows.event_date(i), phrases)
        for i, (tone, phrases) in load.tones.items()
        if i in load.holds and tone is not None
    )
    for label, chosen in (("lowest", by_tone[:5]), ("highest", by_tone[::-1][:5])):
        lines.append(f"holds with the {label} {word}:")
        for tone, day, phrases in chosen:
            lines.append(f"  {day} {tone:.2f}: {'; '.join(phrases)}")
    return lines


def _load_tone(_args: argparse.Namespace) -> int:
    api_key = _fred_key("load-tone")
    if not api_key:
        return 1
    con = db.get_connection()
    db.init_db(con=con)
    try:
        load = flows.load_tone(api_key, settings.cache_dir, con=con)
    except (sources.FredError, sources.FedError, ValueError) as exc:
        print(f"load-tone: {exc}", file=sys.stderr)
        return 1
    for line in describe_tone(load, con):
        print(line)
    return 0


def _load_sentiment(_args: argparse.Namespace) -> int:
    api_key = _fred_key("load-sentiment")
    if not api_key:
        return 1
    con = db.get_connection()
    db.init_db(con=con)
    try:
        load = flows.load_sentiment(api_key, settings.cache_dir, con=con)
    except (sources.FredError, sources.FedError, ValueError) as exc:
        print(f"load-sentiment: {exc}", file=sys.stderr)
        return 1
    checks = flows.sentiment_checks(load)
    for line in describe_tone(load, con, flows.SENTIMENT_SIGNED, "sentiment", checks):
        print(line)
    if not all(passed for _, passed in checks):
        print("not stored: a check against the paper failed")
        return 1
    print(f"stored: {flows.store_sentiment(load, con=con)} surprises")
    return 0


def _load_surprises(_args: argparse.Namespace) -> int:
    api_key = _fred_key("load-surprises")
    if not api_key:
        return 1
    con = db.get_connection()
    db.init_db(con=con)
    try:
        rows = flows.load_surprises(api_key, con=con)
    except (sources.FredError, sources.ClevelandError, sources.CalendarError, ValueError) as exc:
        print(f"load-surprises: {exc}", file=sys.stderr)
        return 1
    for line in describe_surprises(rows):
        print(line)
    for source in expectations.EXPECTATION_SOURCES:
        if isinstance(source, expectations.NasdaqConsensus):
            for line in nasdaq_notes(source):
                print(line)
    return 0


def nasdaq_notes(source: expectations.NasdaqConsensus) -> list[str]:
    """What ``load-surprises`` says of Nasdaq's consensus: the days it did not answer, the
    releases left out and those filled in from TradingView."""
    return [
        *(f"  Nasdaq did not answer for {day}" for day in source.unanswered),
        *(f"  no consensus: {note}" for note in source.left_out),
        *(f"  Nasdaq has none, TradingView's forecast taken: {note}" for note in source.filled_in),
    ]


def _direction(sign: int) -> str:
    return {1: "up", -1: "down"}.get(sign, "either")


def _hit_rate(tracking: study.SurpriseTracking) -> str:
    if tracking.hit_rate is None:
        return "—"
    return f"{tracking.hit_rate:.0%} ({tracking.hit_n})"


def describe_surprise_tracking(
    results: dict[tuple[str, str], dict[str, study.SurpriseTracking]],
    rule: flows.SurpriseRule,
) -> list[str]:
    """The report: the verdict table, the context table if the rule has one, and the rule."""
    verdict_combination = rule.combinations[0]
    lines = [
        f"{verdict_combination[0]} against {_source_label(verdict_combination[1])}",
        f"instrument   n    expected  rank corr  p       hit rate (n)  per {rule.step:<5}  verdict",
    ]
    for instrument, t in results.get(verdict_combination, {}).items():
        unit = study.MVP_PRICE_SERIES[instrument].unit
        lines.append(
            f"{instrument:<12} {t.n:<4} {_direction(rule.expected_sign[instrument]):<9} "
            f"{t.rank_corr:<10.2f} {t.p:<7.4f} {_hit_rate(t):<13} "
            f"{_move_size(t.slope, unit):<10} {t.verdict}"
        )
    width = max(10, *(len(baseline) for _measure, baseline in rule.combinations))
    named = max(9, *(len(measure) for measure, _baseline in rule.combinations))
    if len(rule.combinations) > 1:
        lines += [
            "",
            "context, no verdict",
            f"instrument   {'measure':<{named}} {'baseline':<{width}} n    rank corr  p       "
            "hit rate (n)",
        ]
    for (measure, baseline), by_instrument in results.items():
        if (measure, baseline) == verdict_combination:
            continue
        for instrument, t in by_instrument.items():
            lines.append(
                f"{instrument:<12} {measure:<{named}} {baseline:<{width}} {t.n:<4} "
                f"{t.rank_corr:<10.2f} {t.p:<7.4f} {_hit_rate(t)}"
            )
    lines += ["", _track_rule()]
    return [line.rstrip() for line in lines]


def _move_rule() -> str:
    return (
        f"{study.MOVES} = ratio >= {study.MOVE_RATIO_BAR:.2f} and p < {study.MOVE_P_BAR}; "
        f"{study.UNCLEAR} = one of the two; {study.DOESNT_MOVE} = neither; "
        f"other = days with no {_any_of(f.label for f in flows.EVENT_FLOWS if not f.lesser)} reaction"
    )


def _track_rule() -> str:
    return (
        f"{study.TRACKS} = corr as expected, p < {study.TRACK_P_BAR}, hit rate >= "
        f"{study.HIT_RATE_BAR:.0%}; {study.UNCLEAR} = one of the two; "
        f"{study.DOESNT_TRACK} = neither"
    )


def _hold_rule() -> str:
    return (
        f"{study.HOLDS} = right on at least {study.HIT_RATE_BAR:.0%} of at least "
        f"{study.MIN_PREDICTIONS} predictions, binomial p < {study.TRACK_P_BAR} against 50%; "
        f"{study.TOO_FEW} = under {study.MIN_PREDICTIONS} predictions"
    )


def _surprises_stored(
    flow: flows.EventFlow, measure: str, baseline: str, con: duckdb.DuckDBPyConnection
) -> bool:
    """Whether any of the flow's releases has its surprise of ``measure`` against ``baseline``."""
    stored = con.execute(
        "SELECT count(*) FROM surprises s JOIN event_instances e ON e.event_id = s.event_id "
        "WHERE e.event_type = ? AND e.country = ? AND s.measure = ? AND s.baseline = ?",
        [flow.event_type, flow.country, measure, baseline],
    ).fetchone()
    return stored is not None and stored[0] > 0


def _surprise_command(flow: flows.EventFlow) -> str:
    """The command that stores a flow's surprises: the Fed's sentiment is loaded on its own."""
    return "load-sentiment" if flow is flows.FED_FLOW else "load-surprises"


def _surprise(args: argparse.Namespace) -> int:
    flow = flows.flow_named(args.event)
    rule = flow.surprise_rule
    if rule is None:
        print(
            f"surprise: {flow.event_type} has no surprise: no free record of what the market "
            "expected",
            file=sys.stderr,
        )
        return 1
    con = db.get_connection()
    db.init_db(con=con)
    measure, baseline = rule.combinations[0]
    for missing, command in (
        (not flows.stored_events(flow, con=con), "load-releases"),
        (db.count_rows("observations", con=con) == 0, "load-prices"),
        (not _surprises_stored(flow, measure, baseline, con), _surprise_command(flow)),
    ):
        if missing:
            print(
                f"surprise: nothing for {args.event} yet; run `fortuneteller {command}` first",
                file=sys.stderr,
            )
            return 1
    results = study.track_surprises(flow, con=con)
    for line in describe_surprise_tracking(results, rule):
        print(line)
    covid = expectations.COVID_MONTHS
    for pair in rule.compared:
        for leave_out, scope in ((None, "all"), (covid, f"without {_months_between(*covid)}")):
            side_by_side = study.side_by_side(flow, pair, leave_out, con=con)
            if not side_by_side:
                continue
            for line in describe_side_by_side(side_by_side, rule, scope):
                print(line)
    for line in describe_shared_days(flow, con):
        print(line)
    return 0


def describe_shared_days(flow: flows.EventFlow, con: duckdb.DuckDBPyConnection) -> list[str]:
    """The releases a rule leaves out, in each market, for sharing their close there with another
    flow's event (step 57, R4)."""
    rule = flow.surprise_rule
    shared = study.shared_by_market(flow, con=con) if rule and rule.alone else {}
    counts = [f"{market} {len(ids)}" for market, ids in shared.items() if ids]
    if not counts:
        return []
    return [
        "",
        f"left out, by market: the {flow.label} releases another event reaches at the same close",
        *textwrap.wrap(", ".join(counts), 100),
    ]


def _months_between(first: date, last: date) -> str:
    return f"{first:%Y-%m} … {last:%Y-%m}"


def describe_side_by_side(
    results: dict[str, dict[str, study.SurpriseTracking]], rule: flows.SurpriseRule, scope: str
) -> list[str]:
    """The compared baselines judged on the same reports; the official verdict stays above."""
    measure = rule.combinations[0][0]
    width = max(14, *(len(baseline) for baseline in results))
    lines = [
        "",
        f"{measure} against {' and '.join(_source_label(b) for b in results)}, "
        f"on the same reports ({scope}); not the official verdict",
        f"instrument   {'baseline':<{width}} n    rank corr  p       hit rate (n)  "
        f"per {rule.step:<5}  verdict",
    ]
    for instrument in study.MVP_PRICE_SERIES:
        unit = study.MVP_PRICE_SERIES[instrument].unit
        for baseline, by_instrument in results.items():
            t = by_instrument[instrument]
            lines.append(
                f"{instrument:<12} {baseline:<{width}} {t.n:<4} {t.rank_corr:<10.2f} {t.p:<7.4f} "
                f"{_hit_rate(t):<13} {_move_size(t.slope, unit):<10} {t.verdict}"
            )
    return [line.rstrip() for line in lines]


def _source_label(name: str) -> str:
    return next(s.label for s in expectations.EXPECTATION_SOURCES if s.name == name)


def _any_of(labels: Iterable[str]) -> str:
    *rest, last = labels
    return f"{', '.join(rest)} or {last}" if rest else last


def _move_size(value: float, unit: str, signed: bool = False) -> str:
    if math.isnan(value):
        return "—"
    sign = "+" if signed else ""
    return f"{value:{sign}.1f} bp" if unit == "bps" else f"{value * 100:{sign}.2f}%"


def _ratio_p(c: study.MoveComparison) -> str:
    if c.verdict == study.TOO_FEW:
        return f"{'—':>5}  {'—':<6}"
    return f"{c.ratio:>5.2f}  {c.p:.4f}"


def describe_raw_moves(results: dict[str, study.RawMove], label: str) -> list[str]:
    """The report: a verdict line per instrument, an era line per instrument, and the rule.

    ``label`` names the event in the headers: a three-letter name keeps the columns aligned.
    """
    lines = [f"instrument   {label} days  median {label}  median other  ratio  p       verdict"]
    for instrument, raw in results.items():
        c = raw.overall
        lines.append(
            f"{instrument:<12} {c.event_days:>8}  {_move_size(c.median_event, raw.unit):>10}  "
            f"{_move_size(c.median_other, raw.unit):>12}  {_ratio_p(c)}  {c.verdict}"
        )
    eras = next(iter(results.values())).eras
    lines += [
        "",
        f"by era: ratio ({label} days)",
        " ".join(["instrument  ", *(f"{e:<12}" for e in eras)]),
    ]
    for instrument, raw in results.items():
        cells = [
            "—" if era.ratio is None else f"{era.ratio:.2f} ({era.event_days})"
            for era in raw.eras.values()
        ]
        lines.append(" ".join([f"{instrument:<12}", *(f"{cell:<12}" for cell in cells)]).rstrip())
    lines += ["", _move_rule()]
    return [line.rstrip() for line in lines]


def _raw_move(args: argparse.Namespace) -> int:
    flow = flows.flow_named(args.event)
    event_type = flow.event_type
    con = db.get_connection()
    db.init_db(con=con)
    if not flows.stored_events(flow, con=con):
        print(
            f"raw-move: no {event_type} releases stored; run `fortuneteller load-releases` first",
            file=sys.stderr,
        )
        return 1
    if db.count_rows("daily_bars", con=con) == 0:
        print(
            "raw-move: no daily_bars stored; run `fortuneteller load-prices` first", file=sys.stderr
        )
        return 1
    try:
        results = study.measure_raw_moves(flow, con=con, week=args.week)
    except ValueError as exc:
        print(f"raw-move: {exc}", file=sys.stderr)
        return 1
    if args.week:
        print(
            f"over a week: the move from the close before each day to the {study.WEEK_CLOSES}th close"
        )
    for line in describe_raw_moves(results, label=flow.label):
        print(line)
    return 0


def follow_row(
    kind: str, span: str, market: str, f: study.Follow, width: int, span_width: int
) -> str:
    """One cell of ``follows``' table, up to its walk-forward record."""
    n = sum(f.counts.values())
    base = "/".join(f"{f.base.rates[o]:.2f}" for o in study.OUTCOMES) if f.base else "—"
    chance = f"{f.chance:.4f}" if not math.isnan(f.chance) else "—"
    placebo = "period" if f.period else "-"
    return (
        f"{kind:<{width}} {span:<{span_width}} {market:<12} {n:>3} {f.counts[study.UP]:>3} "
        f"{f.counts[study.SAME]:>4} {f.counts[study.DOWN]:>4} {f'{f.overlapped}/{f.holes}':>8}  "
        f"{base:<18} {f.answer:<15} {chance:<7} {placebo:<8} "
    )


def describe_follows(
    events: Sequence[EventInstance],
    kinds: Mapping[int, str],
    cells: Sequence[tuple[str, str, str, study.Follow]],
    order: Sequence[str] = study.KINDS,
    noun: str = "Fed decisions",
    after: bool = False,
    long: bool = False,
    judged: bool = True,
) -> list[str]:
    """``follows``' table: a row per kind, span and market, then what chance alone would give;
    with ``long``, each cell's answer counting each cycle once. A run not ``judged``, OPEC's from
    the close before (step 57, R3), marks every row and gives no chance line."""
    counted = [kinds[e.event_id] for e in events if e.event_id in kinds]
    first, last = (flows.release_date(e) for e in (events[0], events[-1]))
    plural = (
        "s"
        if tuple(order)
        in (
            study.KINDS,
            (study.SCANDAL,),
            (study.VIOLENT_ACT,),
            (study.HACK,),
            (study.LANDFALL,),
            (study.FLOOD,),
        )
        else ""
    )
    width = max(5, *(len(kind) for kind in order))
    span_width = max(6, *(len(span) + 1 for _, span, _, _ in cells))
    lines = [
        f"follows: {len(events)} {noun} {first} … {last}: "
        + ", ".join(f"{counted.count(kind)} {kind}{plural}" for kind in order)
        + (", spans from the reaction close" if after else ""),
        f"{'kind':<{width}} {'span':<{span_width}} market        n  up same down  out/hole  base up/same/down  "
        "answer          chance  placebo  "
        + ("cycles             " if long else "")
        + "walk-forward",
    ]
    for kind, span, market, f in cells:
        walk = f"{f.graded}: {f.right} right, {f.verdict}"
        if long and f.by_cycle is not None:
            walk = f"{f'{f.by_cycle[0]}: {f.by_cycle[1]}':<18} {walk}"
        if not judged:
            walk += "  (not judged)"
        lines.append(follow_row(kind, span, market, f, width, span_width) + walk)
    if not judged:
        lines.append(
            "not judged: each span starts before Brent's reaction close, which reads the kind"
        )
        return [line.rstrip() for line in lines]
    answered = sum(f.answer != study.TOO_FEW for _, _, _, f in cells)
    walked = sum(f.graded >= study.MIN_PREDICTIONS for _, _, _, f in cells)
    lines.append(
        f"by chance: about {answered * len(study.OUTCOMES) * study.FOLLOW_P_BAR:.1f} answers on "
        f"all history, {walked * study.FOLLOW_P_BAR:.1f} holds walk-forward"
    )
    return [line.rstrip() for line in lines]


# What ``follows`` calls each flow's events in its header.
FOLLOWS_NOUNS = {
    "fomc": "Fed decisions",
    "nfp": "jobs reports",
    "retail": "retail sales releases",
    "cpi": "CPI releases",
    "claims": "jobless claims reports",
    "ecb": "ECB decisions",
    "ceo": "CEO scandals",
    "opec": "OPEC announcements",
    "boe": "BoE decisions",
    "boj": "BoJ decisions",
    "war": "violent acts",
    "crypto": "crypto hacks",
    "weather": "hurricane landfalls",
    "flood": "floods",
    "earnings": "earnings reports",
    "additions": "S&P 500 additions",
    "earnings500": "S&P 500 earnings reports",
    "splits": "stock splits",
    "boc": "BoC decisions",
    "snb": "SNB decisions",
    "chcpi": "Swiss CPI releases",
    "ppi": "producer price releases",
    "housing": "housing starts releases",
    "durable": "durable goods releases",
    "jolts": "job openings releases",
    "umich": "Michigan sentiment releases",
    "cacpi": "Canadian CPI releases",
    "cncpi": "Chinese CPI releases",
    "cnpmi": "Chinese PMI releases",
    "cnip": "Chinese output releases",
    "cntrade": "Chinese trade releases",
}


def _decision_kinds(
    flow: flows.EventFlow, events: list[EventInstance], command: str
) -> dict[int, str] | None:
    """A central bank's decisions' kinds: the Fed's from FRED's target rate, ``None`` without a
    key; the ECB's from the calendar's rates; the BoE's and the BoC's from the Bank's changes."""
    if flow is flows.ECB_FLOW:
        return study.ecb_kinds(events, flows.load_ecb_rates(settings.cache_dir))
    if flow is flows.BOE_FLOW:
        return study.boe_kinds(events, _boe_rates())
    if flow is flows.BOC_FLOW:
        return study.boe_kinds(events, _boc_rates(), study.BOC_RATE_BEFORE)
    if flow is flows.SNB_FLOW:
        return study.boe_kinds(events, _snb_rates(), study.SNB_RATE_BEFORE)
    if flow is flows.BOJ_FLOW:
        return study.ecb_kinds(events, _boj_rates())
    api_key = _fred_key(command)
    if not api_key:
        return None
    return study.fed_kinds(events, dict(flows.target_rates(api_key)))


def _boj_rates() -> dict[date, float]:
    rates = flows.load_boj_rates(settings.cache_dir)
    return {at.astimezone(flows.BOJ_FLOW.zone).date(): rate for at, rate in rates.items()}


def _boe_rates() -> dict[date, float]:
    return {day: rate for day, (_, rate) in flows.boe_changes(settings.seed_dir).items()}


def _boc_rates() -> dict[date, float]:
    return {day: rate for day, (_, rate) in flows.boc_changes(settings.seed_dir).items()}


def _snb_rates() -> dict[date, float]:
    return {day: rate for day, (_, rate) in flows.snb_changes(settings.seed_dir).items()}


class FollowsUnavailable(Exception):
    """Why a flow's ``follows`` cells cannot be computed, worded as ``follows`` prints it."""


class FollowCells(NamedTuple):
    """A flow's ``follows`` cells: its events with a kind, the kinds, their order, a record per kind,
    span and market, and what its events are called."""

    events: list[EventInstance]
    kinds: dict[int, str]
    order: Sequence[str]
    cells: list[tuple[str, str, str, study.Follow]]
    noun: str


def follows_kinds(
    flow: flows.EventFlow, con: duckdb.DuckDBPyConnection
) -> tuple[list[EventInstance], dict[int, str], Sequence[str]]:
    """A flow's stored events, each one's kind by event id, and the kinds' order, as ``follows``
    reads them; raises ``FollowsUnavailable`` with the reason it cannot."""
    events = flows.stored_events(flow, con=con)
    if flow is flows.CEO_FLOW:
        return events, dict.fromkeys((e.event_id for e in events), study.SCANDAL), (study.SCANDAL,)
    if flow in (
        flows.EARNINGS_FLOW,
        flows.EARNINGS_500_FLOW,
        flows.ADDITIONS_FLOW,
        flows.SPLITS_FLOW,
    ):
        order = {
            flows.ADDITIONS_FLOW.cli_name: (study.ADDED,),
            flows.SPLITS_FLOW.cli_name: study.SPLIT_KINDS,
        }.get(flow.cli_name, study.SURPRISE_KINDS)
        return events, study.earnings_kinds(events), order
    if flow is flows.OPEC_FLOW:
        return events, study.detail_kinds(events), study.OPEC_KINDS
    if flow.cli_name in study.ONE_KIND:
        return events, study.one_kind(flow, events), (study.ONE_KIND[flow.cli_name],)
    if flow is flows.BOE_FLOW:
        return events, study.boe_kinds(events, _boe_rates()), study.KINDS
    if flow is flows.BOC_FLOW:
        return events, study.boe_kinds(events, _boc_rates(), study.BOC_RATE_BEFORE), study.KINDS
    if flow is flows.SNB_FLOW:
        return events, study.boe_kinds(events, _snb_rates(), study.SNB_RATE_BEFORE), study.KINDS
    if flow is flows.BOJ_FLOW:
        try:
            boj_rates = _boj_rates()
        except sources.CalendarError as exc:
            raise FollowsUnavailable(
                f"the BoJ's rates could not be read from TradingView: {exc}"
            ) from None
        return events, study.ecb_kinds(events, boj_rates), study.KINDS
    if flow is flows.ECB_FLOW:
        return (
            events,
            study.ecb_kinds(events, flows.load_ecb_rates(settings.cache_dir)),
            study.KINDS,
        )
    if flow is flows.FED_FLOW:
        api_key = settings.fred_api_key.get_secret_value() if settings.fred_api_key else ""
        if not api_key:
            raise FollowsUnavailable("FT_FRED_API_KEY is not set (see docs/accounts.md)")
        return events, study.fed_kinds(events, dict(flows.target_rates(api_key))), study.KINDS
    if flow in study.ALONE_FOLLOWED:
        kinds = study.lone_release_kinds(flow, con=con)
    else:
        kinds = study.release_kinds(flow, con=con)
    if not kinds:
        raise FollowsUnavailable(
            f"no surprises for {flow.cli_name} yet; run `fortuneteller load-surprises` first"
        )
    return events, kinds, study.SURPRISE_KINDS


def follows_of(
    flow: flows.EventFlow,
    events: list[EventInstance],
    kinds: dict[int, str],
    order: Sequence[str],
    con: duckdb.DuckDBPyConnection,
    after: bool = False,
    long: bool = False,
) -> tuple[list[EventInstance], list[tuple[str, str, str, study.Follow]]]:
    """The flow's events with a kind and a record per kind, span and market, on ``kinds``' events."""
    if flow is flows.CEO_FLOW:
        return events, study.follow_ceo(events, con=con, after=after)
    if flow in (
        flows.EARNINGS_FLOW,
        flows.EARNINGS_500_FLOW,
        flows.ADDITIONS_FLOW,
        flows.SPLITS_FLOW,
    ):
        return events, study.follow_companies(events, kinds, order, con=con, after=after)
    return study.follow_decisions(flow, kinds, order, con=con, after=after, long=long)


def follows_cells(
    name: str, con: duckdb.DuckDBPyConnection, after: bool = False, long: bool = False
) -> FollowCells:
    """What ``follows`` prints for the flow ``name``, computed once for the command and the
    scoreboard's *ask* (docs/steps/ask-the-fortune-teller.md); raises ``FollowsUnavailable`` with
    the reason it cannot be."""
    if long and name != "fomc":
        raise FollowsUnavailable(
            "the quarter and the year are measured on the Fed's decisions only"
        )
    flow = flows.flow_named(name)
    noun = FOLLOWS_NOUNS[name]
    if not flows.stored_events(flow, con=con):
        raise FollowsUnavailable(f"no {noun} stored; run `fortuneteller load-releases` first")
    if db.count_rows("daily_bars", con=con) == 0:
        raise FollowsUnavailable("no daily_bars stored; run `fortuneteller load-prices` first")
    try:
        stored, kinds, order = follows_kinds(flow, con)
        events, cells = follows_of(flow, stored, kinds, order, con, after, long)
    except (sources.FredError, sources.CalendarError, ValueError) as exc:
        raise FollowsUnavailable(str(exc)) from exc
    if not events:
        raise FollowsUnavailable(f"no {noun} with a kind yet")
    return FollowCells(events, kinds, order, cells, noun)


def mortgage_follows(
    con: duckdb.DuckDBPyConnection, fetch: Callable[[str, str], bytes] = sources.fetch_series
) -> tuple[FollowCells, list[sources.DailyClosingPrice]]:
    """Step 84 (docs/steps/mortgage-after-fed.md): the Fed's decisions and the mortgage rate's
    record per kind and span, with the readings; raises ``FollowsUnavailable`` with the reason."""
    flow = flows.FED_FLOW
    try:
        stored, kinds, order = follows_kinds(flow, con)
        key = _fred_key("follows")
        payload = fetch(key, study.MORTGAGE_SERIES)
        readings = [sources.DailyClosingPrice(d, v) for d, v in sources.parse_series(payload)]
    except (sources.FredError, ValueError) as exc:
        raise FollowsUnavailable(str(exc)) from exc
    events = [e for e in stored if e.event_id in kinds]
    if not events or not readings:
        raise FollowsUnavailable("no Fed decisions with a kind, or no mortgage readings")
    cells = study.follow_mortgage(events, kinds, order, readings)
    return FollowCells(events, kinds, order, cells, FOLLOWS_NOUNS["fomc"]), readings


def pump_follows(
    con: duckdb.DuckDBPyConnection,
    fetch: Callable[[str, str], bytes] = sources.fetch_series,
    country: str = "us",
    net: bool = False,
) -> tuple[
    FollowCells, dict[str, list[sources.DailyClosingPrice]], list[sources.DailyClosingPrice]
]:
    """Step 85 (docs/steps/pump-after-opec.md): OPEC+'s announcements and the pump prices' record
    per kind, span and fuel, with the readings and Brent's closes; raises ``FollowsUnavailable``
    with the reason; step 91 (docs/steps/germany-pump-after-opec.md): Germany's, with ``country``
    ``de``, from the seed, with taxes or, with ``net``, without."""
    flow = flows.OPEC_FLOW
    try:
        stored, kinds, order = follows_kinds(flow, con)
        if country == "de":
            readings = study.de_pump_readings(settings.seed_dir, net)
        else:
            readings = _us_pump(fetch)
    except (sources.FredError, ValueError) as exc:
        raise FollowsUnavailable(str(exc)) from exc
    brent = study.stored_closes(study.KIND_MARKET, con=con)
    events = [e for e in stored if e.event_id in kinds]
    if not events or not brent or not all(readings.values()):
        raise FollowsUnavailable("no OPEC announcements, no Brent closes, or no pump readings")
    cells = study.follow_pump(events, kinds, order, brent, readings)
    return FollowCells(events, kinds, order, cells, FOLLOWS_NOUNS["opec"]), readings, brent


def _us_pump(
    fetch: Callable[[str, str], bytes],
) -> dict[str, list[sources.DailyClosingPrice]]:
    """Step 85's US petrol and diesel readings from FRED."""
    key = _fred_key("follows")
    return {
        market: [
            sources.DailyClosingPrice(d, v) for d, v in sources.parse_series(fetch(key, series))
        ]
        for market, series in study.PUMP_SERIES.items()
    }


def softs_follows(
    fetch: Callable[[str], bytes] = sources.fetch_daily_bars,
) -> tuple[dict[str, list[tuple[datetime, str | None, str]]], list[study.SoftCell]]:
    """Step 90 (docs/steps/softs-after-events.md): the events by future and each cell, the three
    front months fetched from Yahoo; raises ``FollowsUnavailable`` with the reason."""
    events = study.soft_events(settings.seed_dir)
    try:
        closes = {
            future: sources.parse_daily_bars(fetch(series.ticker))
            for future, series in study.SOFT_SERIES.items()
        }
    except (sources.YahooError, ValueError) as exc:
        raise FollowsUnavailable(str(exc)) from exc
    if not all(closes.values()):
        raise FollowsUnavailable("Yahoo gave no closes for a future")
    return events, study.follow_softs(events, closes)


def describe_softs(
    events: Mapping[str, Sequence[tuple[datetime, str | None, str]]],
    cells: Sequence[study.SoftCell],
) -> list[str]:
    """``follows --event softs``' table: each future's events by kind, a row per kind, span and
    future, the events a roll left out, and what chance alone would give."""
    lines = []
    for future, listed in events.items():
        kinds = [kind for _, kind, _ in listed]
        counts = ", ".join(f"{kinds.count(k)} {k}" for k in study.SOFT_KINDS[future])
        lines.append(
            f"follows: {future}, {len(listed)} events {listed[0][0]:%Y-%m-%d} … "
            f"{listed[-1][0]:%Y-%m-%d}: {counts}, {kinds.count(None)} with no kind"
        )
    width = max(len(cell.kind) for cell in cells)
    lines.append(
        f"{'kind':<{width}} {'span':<6} market        n  up same down  out/hole  base up/same/down  "
        "answer          chance  placebo  roll  walk-forward"
    )
    for cell in cells:
        f = cell.follow
        row = follow_row(cell.kind, cell.span, cell.future, f, width, 6)
        lines.append(f"{row}{cell.rolled:>4}  {f.graded}: {f.right} right, {f.verdict}")
    answered = sum(cell.follow.answer != study.TOO_FEW for cell in cells)
    walked = sum(cell.follow.graded >= study.MIN_PREDICTIONS for cell in cells)
    lines.append(
        f"by chance: about {answered * len(study.OUTCOMES) * study.FOLLOW_P_BAR:.1f} answers on "
        f"all history, {walked * study.FOLLOW_P_BAR:.1f} holds walk-forward"
    )
    return [line.rstrip() for line in lines]


OFGEM_GUESS_COLUMNS = (
    "stated",
    "announced",
    "window_mean",
    "previous_mean",
    "guess",
    "change_pct",
    "grade",
)


# Step 92 (docs/steps/germany-pump-today.md): today's pump prices near five German city centres.
PUMP_TODAY_COLUMNS = ("place", "fuel", "price", "stations", "read")
# Tankerkönig's terms allow about one request a minute.
PUMP_WAIT_S = 61


def _pump_today(args: argparse.Namespace) -> int:
    """Asks Tankerkönig for the stations near each place, a minute apart, and writes each fuel's
    median over the open ones to docs/predicts/pump-today.csv; --replies reads saved replies."""
    key = os.environ.get("FT_TANKERKOENIG_API_KEY", "")
    if args.replies is None and not key:
        print("pump-today: FT_TANKERKOENIG_API_KEY is not set", file=sys.stderr)
        return 1
    rows = []
    for i, (place, lat, lng) in enumerate(study.PUMP_PLACES):
        if args.replies is not None:
            body = (args.replies / f"{place}.json").read_bytes()
        else:
            if i:
                _sleep(PUMP_WAIT_S)
            try:
                body = sources.fetch_tankerkoenig(lat, lng, study.PUMP_RADIUS_KM, key)
            except sources.TankerkoenigError as exc:
                print(f"pump-today: {place}: {exc}", file=sys.stderr)
                return 1
        read = _now().astimezone(sources.FRANKFURT).isoformat(timespec="minutes")
        if args.save is not None:
            args.save.mkdir(parents=True, exist_ok=True)
            text = body.decode()
            (args.save / f"{place}.json").write_text(text.replace(key, "<key>") if key else text)
        try:
            prices = study.place_prices(json.loads(body))
        except (*sources.MALFORMED_REPLY, json.JSONDecodeError) as exc:
            print(f"pump-today: {place}: {exc}", file=sys.stderr)
            return 1
        for fuel, (price, n) in prices.items():
            shown = "" if price is None else str(price)
            rows.append(
                {"place": place, "fuel": fuel, "price": shown, "stations": str(n), "read": read}
            )
            print(f"pump-today: {place} {fuel} {shown or 'no price'} over {n} open stations")
    path = settings.scoreboard_dir.parent / "predicts" / "pump-today.csv"
    _write_rows(path, PUMP_TODAY_COLUMNS, rows)
    print(f"pump-today: written to {path}")
    return 0


def pump_today_shown(predicts: Path, seed_dir: Path) -> dict[str, object] | None:
    """Step 92: today's pump prices for the page, each place's three fuels and their station
    counts, the first and last time read, and the Bulletin's latest Monday a litre; None
    without a file."""
    path = predicts / "pump-today.csv"
    rows = _read_rows(path) if path.exists() else []
    if not rows:
        return None
    places: dict[str, dict[str, object]] = {}
    for r in rows:
        place = places.setdefault(r["place"], {"place": r["place"]})
        place[r["fuel"]] = float(r["price"]) if r["price"] else None
        place[r["fuel"] + "_n"] = int(r["stations"])
    reads = sorted(r["read"] for r in rows)
    last = _read_rows(seed_dir / study.DE_PUMP)[-1]
    return {
        "first": reads[0],
        "last": reads[-1],
        "places": list(places.values()),
        "bulletin": {
            "day": last["day"],
            "e5": float(last["petrol"]) / 1000,
            "diesel": float(last["diesel"]) / 1000,
        },
    }


def _ofgem_ttf(reply: Path | None) -> list[sources.DailyClosingPrice]:
    payload = reply.read_bytes() if reply else sources.fetch_daily_bars(study.TTF_TICKER)
    return sources.parse_daily_bars(payload)


def _ofgem(args: argparse.Namespace) -> int:
    """Step 86 (docs/steps/ofgem-cap.md): the rule's guess for every past Ofgem announcement,
    or, with ``--next``, our guess for the next one written to the guesses file."""
    caps = study.read_caps(settings.seed_dir / study.OFGEM_CAPS)
    try:
        ttf = _ofgem_ttf(args.reply)
    except sources.YahooError as exc:
        print(f"ofgem: {exc}", file=sys.stderr)
        return 1
    if args.next:
        return _ofgem_next(args.next, caps, ttf, _now().astimezone(sources.LONDON).date())
    lines = study.cap_lines(caps, ttf)
    for line in lines:
        print(
            f"{line.announced}  window {line.window[0]}..{line.window[1]}  mean {line.mean:.2f}"
            f"  previous {line.previous:.2f}  gas {(line.mean / line.previous - 1) * 100:+.1f}%"
            f"  guess {line.guess:<4}  Ofgem {line.change:+g}%"
            f"  {'right' if line.right else 'wrong'}"
        )
    right = sum(line.right for line in lines)
    always_up = sum(line.always_up_right for line in lines)
    print(
        f"right {right} of {len(lines)} graded; always up right {always_up};"
        f" chance {stats.binomial_p(right, len(lines)):.2g}"
    )
    return 0


def _shop_after_world(args: argparse.Namespace) -> int:
    """Step 88 (docs/steps/shop-after-world.md): each pair's years, its counts and verdict, and
    the guess for the year ahead; each series' title, units and adjustment checked first."""
    replies: Path | None = args.replies
    key = "" if replies else _fred_key("shop-after-world")
    if not replies and not key:
        return 1

    def read(series_id: str, info: bool) -> bytes:
        if replies:
            return (replies / f"{series_id}{'.info' if info else ''}.json").read_bytes()
        if info:
            return sources.fetch_series_info(key, series_id)
        return sources.fetch_series(key, series_id)

    def fmt(v: float | None) -> str:
        return "—" if v is None else f"{v:g}"

    try:
        for pair in study.SHOP_PAIRS:
            series = {}
            for series_id, words in ((pair.world, pair.world_title), (pair.shop, pair.shop_title)):
                title, units, adjustment = sources.parse_series_info(read(series_id, True))
                print(f"{series_id}: {title} | {units} | {adjustment}")
                if words not in title or adjustment != "NSA":
                    print(f"shop-after-world: {series_id} is not {words}, NSA", file=sys.stderr)
                    return 1
                series[series_id] = dict(sources.parse_series(read(series_id, False)))
            world, shop = series[pair.world], series[pair.shop]
            years = study.shop_years(world, shop)
            for y in years:
                w = y.world or (None, None)
                s = y.shop or (None, None)
                verdict = "left out" if y.right is None else "right" if y.right else "wrong"
                print(
                    f"{pair.name}  M {y.month:%Y-%m}  world {fmt(w[0])} to {fmt(w[1])}"
                    f"  guess {y.guess or '—'}  shop {fmt(s[0])} to {fmt(s[1])}  {verdict}"
                )
            right, graded, always, chance, verdict = study.shop_verdict(years)
            print(
                f"{pair.name}: right {right} of {graded} graded; always up right {always};"
                f" chance {chance:.2g}; {verdict}; left out {len(years) - graded}"
            )
            ahead = study.shop_ahead(world, shop)
            if ahead and ahead.world:
                print(
                    f"{pair.name}: guess for {study.months_on(ahead.month, 12):%Y-%m}: {ahead.guess}"
                    f" (world {fmt(ahead.world[0])} to {fmt(ahead.world[1])})"
                )
    except (sources.FredError, OSError) as exc:
        print(f"shop-after-world: {exc}", file=sys.stderr)
        return 1
    return 0


def _ofgem_next(
    announced: date,
    caps: Sequence[study.Cap],
    ttf: Sequence[sources.DailyClosingPrice],
    today: date,
) -> int:
    window = study.cap_window(announced, caps[-1].announced)
    if today >= announced:
        print(f"ofgem: {announced} has come; a guess is kept only before it", file=sys.stderr)
        return 1
    if today <= window[1]:
        print(f"ofgem: the window closes on {window[1]}; guess after it", file=sys.stderr)
        return 1
    previous_window = study.cap_window(
        caps[-1].announced, caps[-2].announced if len(caps) > 1 else None
    )
    mean, previous = study.cap_mean(window, ttf), study.cap_mean(previous_window, ttf)
    if mean is None or previous is None:
        print("ofgem: no TTF close in a window", file=sys.stderr)
        return 1
    path = settings.scoreboard_dir.parent / "predicts" / "ofgem-guesses.csv"
    rows = _read_rows(path) if path.exists() else []
    if any(row["announced"] == announced.isoformat() for row in rows):
        print(f"ofgem: a guess for {announced} is kept already")
        return 0
    guess = study.cap_guess(mean, previous)
    with path.open("a", newline="") as file:
        writer = csv.DictWriter(file, OFGEM_GUESS_COLUMNS, lineterminator="\n")
        if not rows:
            writer.writeheader()
        writer.writerow(
            {
                "stated": today.isoformat(),
                "announced": announced.isoformat(),
                "window_mean": f"{mean:.2f}",
                "previous_mean": f"{previous:.2f}",
                "guess": guess,
                "change_pct": "",
                "grade": "",
            }
        )
    print(f"ofgem: our guess for {announced}: {guess} (mean {mean:.2f}, previous {previous:.2f})")
    return 0


def _span_ends(
    readings: Sequence[sources.DailyClosingPrice],
    k: int,
    spans: Mapping[str, int],
    unit: str,
    taxes: bool = False,
) -> str:
    """A key reading and each span's end reading and move: basis points, or percent; with
    ``taxes``, a span holding a German tax step is marked."""
    parts = [f"key {readings[k].day.isoformat()} {readings[k].price:.3f}"]
    for span, c in spans.items():
        if k + c >= len(readings):
            parts.append(f"{span} open")
            continue
        end = readings[k + c]
        move = study.release_move(readings[k], end, unit)
        shown = f"{move:+.0f}" if unit == "bps" else f"{move * 100:+.2f}%"
        mark = " tax" if taxes and study.holds_tax_step(readings[k].day, end.day) else ""
        parts.append(f"{span} {end.day.isoformat()} {end.price:.3f} {shown}{mark}")
    return "  ".join(parts)


def pump_each(
    events: Sequence[EventInstance],
    kinds: Mapping[int, str],
    readings: Mapping[str, Sequence[sources.DailyClosingPrice]],
    brent: Sequence[sources.DailyClosingPrice],
    taxes: bool = False,
) -> list[str]:
    """A line per fuel and announcement: its day and weekday, kind and reaction day, its key
    reading, and each span's end reading and move in percent, or why there is none; with
    ``taxes``, each span holding a German tax step marked."""
    lines = []
    for market, series in readings.items():
        for e in sorted(events, key=lambda e: e.event_ts):
            day = e.event_ts.date()
            head = f"{market} {day.isoformat()} {day:%a} {kinds[e.event_id]:<8}"
            reaction = study.opec_reaction_day(e, brent)
            if reaction is None:
                lines.append(f"{head} no reaction close")
                continue
            k = study.key_reading(series, reaction)
            if reaction < series[0].day:
                lines.append(f"{head} reaction {reaction.isoformat()} before the series")
            elif k is None:
                lines.append(f"{head} reaction {reaction.isoformat()} no key reading")
            elif k > 0 and (series[k].day - series[k - 1].day).days > study.WEEKLY_GAP_DAYS:
                lines.append(f"{head} reaction {reaction.isoformat()} in a hole")
            else:
                ends = _span_ends(series, k, study.PUMP_SPANS, "pct", taxes)
                lines.append(f"{head} reaction {reaction.isoformat()} {ends}")
    return lines


def mortgage_each(
    events: Sequence[EventInstance],
    kinds: Mapping[int, str],
    readings: Sequence[sources.DailyClosingPrice],
) -> list[str]:
    """A line per decision: its day and weekday, its kind, its key reading, and each span's end
    reading and move in basis points, or why there is none."""
    lines = []
    for e in sorted(events, key=study.decision_day):
        day = study.decision_day(e)
        k = study.key_reading(readings, day)
        head = f"{day.isoformat()} {day:%a} {kinds[e.event_id]:<5}"
        if k is None:
            lines.append(f"{head} no key reading")
            continue
        parts = [f"key {readings[k].day.isoformat()} {readings[k].price:.2f}"]
        for span, c in study.MORTGAGE_SPANS.items():
            if k + c >= len(readings):
                parts.append(f"{span} open")
                continue
            end = readings[k + c]
            move = study.release_move(readings[k], end, "bps")
            parts.append(f"{span} {end.day.isoformat()} {end.price:.2f} {move:+.0f}")
        lines.append(f"{head} " + "  ".join(parts))
    return lines


def layoffs_follows(
    fetch: Callable[[str, str], bytes] | None = None,
) -> tuple[
    list[tuple[date, str | None]],
    dict[date, int],
    list[sources.DailyClosingPrice],
    list[tuple[str, str, str, study.Follow]],
]:
    """Step 93 (docs/steps/unemployment-after-layoffs.md): each month's kind and count from the
    seed, the unemployment rate's readings, and its record per kind and span; raises
    ``FollowsUnavailable`` with the reason."""
    counts = study.layoff_counts(settings.seed_dir)
    kinds = study.layoff_kinds(counts)
    try:
        payload = (fetch or sources.fetch_series)(_fred_key("follows"), study.UNEMPLOYMENT_SERIES)
        readings = [sources.DailyClosingPrice(d, v) for d, v in sources.parse_series(payload)]
    except (sources.FredError, ValueError) as exc:
        raise FollowsUnavailable(str(exc)) from exc
    if not kinds or not readings:
        raise FollowsUnavailable("no month with a kind, or no unemployment readings")
    return kinds, counts, readings, study.follow_layoffs(kinds, readings)


def describe_layoffs(
    kinds: Sequence[tuple[date, str | None]],
    cells: Sequence[tuple[str, str, str, study.Follow]],
) -> list[str]:
    """``follows --event layoffs``' table: the months by kind, a row per kind and span, each answer
    over the quarter and the year also counting each run once, and what chance alone would give."""
    named = [kind for _, kind in kinds]
    counts = ", ".join(f"{named.count(k)} {k}" for k in study.LAYOFF_KINDS)
    lines = [
        f"follows: {len(kinds)} months {kinds[0][0]:%Y-%m} … {kinds[-1][0]:%Y-%m}: {counts}, "
        f"{named.count(None)} with no kind",
        f"{'kind':<7} {'span':<8} market        n  up same down  out/hole  base up/same/down  "
        "answer          chance  placebo  cycles             walk-forward",
    ]
    for kind, span, market, f in cells:
        walk = f"{f.graded}: {f.right} right, {f.verdict}"
        cycles = f"{f.by_cycle[0]}: {f.by_cycle[1]}" if f.by_cycle is not None else "-"
        lines.append(f"{follow_row(kind, span, market, f, 7, 8)}{cycles:<18} {walk}")
    answered = sum(f.answer != study.TOO_FEW for *_, f in cells)
    walked = sum(f.graded >= study.MIN_PREDICTIONS for *_, f in cells)
    lines.append(
        f"by chance: about {answered * len(study.OUTCOMES) * study.FOLLOW_P_BAR:.1f} answers on "
        f"all history, {walked * study.FOLLOW_P_BAR:.1f} holds walk-forward"
    )
    return [line.rstrip() for line in lines]


def sports_follows(
    fetch: Callable[[str], bytes] | None = None,
) -> tuple[
    list[study.SportEvent],
    dict[str, list[sources.DailyClosingPrice]],
    dict[str, str],
    list[tuple[str, str, study.SportCell]],
]:
    """Step 94 (docs/steps/sports-results.md): the seed's games, each index's closes and Yahoo's
    name for it, and the record per set and kind; raises ``FollowsUnavailable`` with the reason."""
    events = study.sport_events(settings.seed_dir)
    closes: dict[str, list[sources.DailyClosingPrice]] = {}
    names: dict[str, str] = {}
    for ticker in sorted(set(study.SPORT_INDEXES.values())):
        try:
            payload = (fetch or sources.fetch_daily_bars)(ticker)
            closes[ticker] = sources.parse_daily_bars(
                payload, weekends=ticker in study.SPORT_WEEKENDS
            )
            meta = json.loads(payload)["chart"]["result"][0]["meta"]
            names[ticker] = meta.get("longName") or meta.get("shortName") or ""
        except (sources.YahooError, ValueError, KeyError) as exc:
            raise FollowsUnavailable(f"{ticker}: {exc}") from exc
        if not closes[ticker]:
            raise FollowsUnavailable(f"{ticker}: no closes")
    return events, closes, names, study.follow_sports(events, closes)


def describe_sports(
    events: Sequence[study.SportEvent],
    names: Mapping[str, str],
    cells: Sequence[tuple[str, str, study.SportCell]],
) -> list[str]:
    """``follows --event sports``' table: each team's index as Yahoo names it, a row per set and
    kind over the day after, the events no index could take, the key closes carrying more than one
    event, and what chance alone would give."""
    teams = sorted(
        {(e.team, study.SPORT_INDEXES[e.team]) for e in events if e.team in study.SPORT_INDEXES}
    )
    lines = [f"follows: {len(events)} games {events[0].day} … {events[-1].day}; indexes:"]
    lines += [f"  {team:<14} {ticker:<11} {names.get(ticker, '')}" for team, ticker in teams]
    lines.append(
        f"{'set':<10} {'kind':<5} market        n  up same down  out/hole  base up/same/down  "
        "answer          chance  placebo  no index/one/before  walk-forward"
    )
    for name, kind, cell in cells:
        f = cell.follow
        walk = f"{f.graded}: {f.right} right, {f.verdict}"
        left = f"{cell.no_index}/{cell.one_index}/{cell.before}"
        lines.append(f"{name:<10} {follow_row(kind, 'day', 'own index', f, 5, 3)}{left:<20} {walk}")
    keyed: dict[tuple[str, date], int] = {}
    for e in events:
        ticker = study.SPORT_INDEXES.get(e.team)
        if ticker is not None and study.SPORT_INDEXES.get(e.against) != ticker:
            keyed[(e.set, e.day)] = keyed.get((e.set, e.day), 0) + 1
    shared = sum(n for n in keyed.values() if n > 1)
    lines.append(f"games sharing a day with another of their set on an index: {shared}")
    answered = sum(c.follow.answer != study.TOO_FEW for *_, c in cells)
    walked = sum(c.follow.graded >= study.MIN_PREDICTIONS for *_, c in cells)
    lines.append(
        f"by chance: about {answered * len(study.OUTCOMES) * study.FOLLOW_P_BAR:.2f} answers on "
        f"all history, {walked * study.FOLLOW_P_BAR:.2f} holds walk-forward"
    )
    return [line.rstrip() for line in lines]


def sports_each(
    events: Sequence[study.SportEvent], closes: Mapping[str, Sequence[sources.DailyClosingPrice]]
) -> list[str]:
    """A line per game: its day, set, team and kind, its index, the close before and the key close
    with the move between, or why it has none."""
    lines = []
    for e in events:
        head = f"{e.day} {e.set:<10} {e.team:<14} {e.kind:<5}"
        ticker = study.SPORT_INDEXES.get(e.team)
        if ticker is None:
            lines.append(f"{head} no index")
            continue
        if study.SPORT_INDEXES.get(e.against) == ticker:
            lines.append(f"{head} {ticker:<11} one index with {e.against}")
            continue
        pair = study.closing_price_before_after(closes[ticker], e.day + timedelta(days=1))
        if isinstance(pair, str):
            lines.append(f"{head} {ticker:<11} {pair}")
            continue
        before, after = pair
        move = study.release_move(before, after, "pct")
        lines.append(
            f"{head} {ticker:<11} {before.day} {before.price:.4f} {after.day} {after.price:.4f}"
            f" {move:+.6f}"
        )
    return lines


def hosting_follows(
    fetch: Callable[[str], bytes] | None = None,
) -> tuple[
    list[study.HostEvent],
    dict[str, list[sources.DailyClosingPrice]],
    dict[str, str],
    list[tuple[str, str, study.HostCell]],
]:
    """Step 95 (docs/steps/hosting.md): the seed's host votes and openings, each host's index's
    closes and Yahoo's name for it, and the record per kind and span; raises
    ``FollowsUnavailable`` with the reason."""
    events = study.host_events(settings.seed_dir)
    closes: dict[str, list[sources.DailyClosingPrice]] = {}
    names: dict[str, str] = {}
    tickers = {study.SPORT_INDEXES[e.country] for e in events if e.country in study.SPORT_INDEXES}
    for ticker in sorted(tickers):
        try:
            payload = (fetch or sources.fetch_daily_bars)(ticker)
            closes[ticker] = sources.parse_daily_bars(
                payload, weekends=ticker in study.SPORT_WEEKENDS
            )
            meta = json.loads(payload)["chart"]["result"][0]["meta"]
            names[ticker] = meta.get("longName") or meta.get("shortName") or ""
        except (sources.YahooError, ValueError, KeyError) as exc:
            raise FollowsUnavailable(f"{ticker}: {exc}") from exc
        if not closes[ticker]:
            raise FollowsUnavailable(f"{ticker}: no closes")
    return events, closes, names, study.follow_hosting(events, closes)


def describe_hosting(
    events: Sequence[study.HostEvent],
    names: Mapping[str, str],
    cells: Sequence[tuple[str, str, study.HostCell]],
) -> list[str]:
    """``follows --event hosting``' table: each host's index as Yahoo names it, a row per kind and
    span with the events left out, the years and games that alone make an answer, and what chance
    alone would give."""
    hosts = sorted({e.country for e in events})
    lines = [f"follows: {len(events)} host votes and openings {events[0].day} … {events[-1].day}"]
    for host in hosts:
        ticker = study.SPORT_INDEXES.get(host)
        index = f"{ticker:<11} {names.get(ticker, '')}" if ticker else "no index on the table"
        lines.append(f"  {host:<14} {index}")
    lines.append(
        f"{'kind':<6} {'span':<14} market        n  up same down  out/hole  base up/same/down  "
        "answer          chance  placebo  short/no index/open  walk-forward"
    )
    for kind, span, cell in cells:
        f = cell.follow
        walk = f"{f.graded}: {f.right} right, {f.verdict}"
        left = f"{cell.count(study.SHORT)}/{cell.count(study.NO_INDEX)}/{cell.count(study.OPEN)}"
        lines.append(f"{follow_row(kind, span, 'own index', f, 6, 14)}{left:<20} {walk}")
        if cell.one_year:
            lines.append(f"  one year: {', '.join(map(str, cell.one_year))}")
        if cell.one_games:
            lines.append(f"  one games: {', '.join(cell.one_games)}")
    answered = sum(c.follow.answer != study.TOO_FEW for *_, c in cells)
    walked = sum(c.follow.graded >= study.MIN_PREDICTIONS for *_, c in cells)
    lines.append(
        f"by chance: about {answered * len(study.OUTCOMES) * study.FOLLOW_P_BAR:.2f} answers on "
        f"all history, {walked * study.FOLLOW_P_BAR:.2f} holds walk-forward"
    )
    return [line.rstrip() for line in lines]


def hosting_each(cells: Sequence[tuple[str, str, study.HostCell]]) -> list[str]:
    """A line per event and span: its day, games, country, kind, index and span, the close before
    and the end close with the move between, its status, and a kept one's cut and outcome."""
    lines = []
    for _kind, _span, cell in cells:
        for line in sorted(cell.lines, key=lambda line: (line.event, line.ticker or "")):
            e = line.event
            head = f"{e.day} {e.games:<20} {e.country:<14} {e.kind:<6} {line.ticker or '-':<11}"
            head += f" {line.span:<14}"
            if line.before is None or line.end is None:
                lines.append(f"{head} {line.status}")
                continue
            move = study.release_move(line.before, line.end, "pct")
            text = (
                f"{head} {line.before.day} {line.before.price:.4f} {line.end.day}"
                f" {line.end.price:.4f} {move:+.6f} {line.status}"
            )
            if line.kept is not None:
                text += f" cut {line.kept.base.cut:.6f} {line.kept.outcome}"
            lines.append(text)
    return lines


def layoffs_each(
    kinds: Sequence[tuple[date, str | None]],
    counts: Mapping[date, int],
    readings: Sequence[sources.DailyClosingPrice],
) -> list[str]:
    """A line per month: its count against a year earlier, its kind, its key reading (the rate for
    the month before) and each span's end reading and move in percentage points, or why none."""
    index = {r.day: i for i, r in enumerate(readings)}
    lines = []
    for month, kind in kinds:
        before = month.replace(year=month.year - 1)
        head = f"{month:%Y-%m} {counts[month]:>4} against {counts[before]:>4} {kind or 'none':<7}"
        start = month.replace(
            year=month.year - (month.month == 1), month=(month.month - 2) % 12 + 1
        )
        k = index.get(start)
        if k is None:
            lines.append(f"{head} no key reading")
            continue
        parts = [f"from {start:%Y-%m} {readings[k].price:.1f}"]
        for span, c in study.LAYOFF_SPANS.items():
            end_month = start
            for _ in range(c):
                end_month = study._next_month(end_month)
            e = index.get(end_month)
            if e is None:
                parts.append(f"{span} {'open' if end_month > readings[-1].day else 'hole'}")
            elif any(
                study._next_month(readings[i].day) != readings[i + 1].day for i in range(k, e)
            ):
                parts.append(f"{span} hole")
            else:
                move = study.release_move(readings[k], readings[e], "pp")
                parts.append(f"{span} {end_month:%Y-%m} {readings[e].price:.1f} {move:+.1f}")
        lines.append(f"{head} " + "  ".join(parts))
    return lines


def _follows(args: argparse.Namespace) -> int:
    if args.event == "softs":
        if (
            args.long
            or args.after_the_day
            or args.mortgage
            or args.pump
            or args.each
            or args.net
            or args.country != "us"
        ):
            print("follows: the softs are measured from the close before alone", file=sys.stderr)
            return 1
        try:
            events, cells = softs_follows()
        except FollowsUnavailable as exc:
            print(f"follows: {exc}", file=sys.stderr)
            return 1
        for line in describe_softs(events, cells):
            print(line)
        return 0
    if args.event == "sports":
        if (
            args.long
            or args.after_the_day
            or args.mortgage
            or args.pump
            or args.net
            or args.country != "us"
        ):
            print(
                "follows: sports are measured on each team's own index over the day after, without"
                " --long, --after-the-day, --mortgage, --pump, --country or --net",
                file=sys.stderr,
            )
            return 1
        try:
            sport, closes, names, sport_cells = sports_follows()
        except FollowsUnavailable as exc:
            print(f"follows: {exc}", file=sys.stderr)
            return 1
        for line in describe_sports(sport, names, sport_cells):
            print(line)
        if args.each:
            print()
            for line in sports_each(sport, closes):
                print(line)
        return 0
    if args.event == "hosting":
        if (
            args.long
            or args.after_the_day
            or args.mortgage
            or args.pump
            or args.net
            or args.country != "us"
        ):
            print(
                "follows: hosting is measured on each host's own index over its own spans, without"
                " --long, --after-the-day, --mortgage, --pump, --country or --net",
                file=sys.stderr,
            )
            return 1
        try:
            host, _closes, names, host_cells = hosting_follows()
        except FollowsUnavailable as exc:
            print(f"follows: {exc}", file=sys.stderr)
            return 1
        for line in describe_hosting(host, names, host_cells):
            print(line)
        if args.each:
            print()
            for line in hosting_each(host_cells):
                print(line)
        return 0
    if args.event == "layoffs":
        if (
            args.long
            or args.after_the_day
            or args.mortgage
            or args.pump
            or args.net
            or args.country != "us"
        ):
            print(
                "follows: layoffs are measured on the unemployment rate alone, without --long,"
                " --after-the-day, --mortgage, --pump, --country or --net",
                file=sys.stderr,
            )
            return 1
        try:
            months, counts, readings, rows = layoffs_follows()
        except FollowsUnavailable as exc:
            print(f"follows: {exc}", file=sys.stderr)
            return 1
        for line in describe_layoffs(months, rows):
            print(line)
        if args.each:
            print()
            for line in layoffs_each(months, counts, readings):
                print(line)
        return 0
    if args.mortgage and (args.event != "fomc" or args.long or args.after_the_day):
        print(
            "follows: the mortgage rate is measured on the Fed's decisions alone, without"
            " --long or --after-the-day",
            file=sys.stderr,
        )
        return 1
    if args.pump and (args.event != "opec" or args.long or args.after_the_day or args.mortgage):
        print(
            "follows: pump prices are measured on OPEC's announcements alone, without --long,"
            " --after-the-day or --mortgage",
            file=sys.stderr,
        )
        return 1
    if (args.country != "us" and not args.pump) or (args.net and args.country != "de"):
        print("follows: --country is for --pump, and --net for --country de", file=sys.stderr)
        return 1
    con = db.get_connection()
    db.init_db(con=con)
    if args.pump:
        try:
            f, pumps, brent = pump_follows(con, country=args.country, net=args.net)
        except FollowsUnavailable as exc:
            print(f"follows: {exc}", file=sys.stderr)
            return 1
        for line in describe_follows(f.events, f.kinds, f.cells, f.order, f.noun):
            print(line)
        if args.each:
            print()
            for line in pump_each(f.events, f.kinds, pumps, brent, args.country == "de"):
                print(line)
        return 0
    if args.mortgage:
        try:
            f, readings = mortgage_follows(con)
        except FollowsUnavailable as exc:
            print(f"follows: {exc}", file=sys.stderr)
            return 1
        for line in describe_follows(f.events, f.kinds, f.cells, f.order, f.noun, long=True):
            print(line)
        if args.each:
            print()
            for line in mortgage_each(f.events, f.kinds, readings):
                print(line)
        return 0
    try:
        f = follows_cells(args.event, con, args.after_the_day, args.long)
    except FollowsUnavailable as exc:
        print(f"follows: {exc}", file=sys.stderr)
        return 1
    for line in describe_follows(
        f.events, f.kinds, f.cells, f.order, f.noun, args.after_the_day, args.long
    ):
        print(line)
    if args.event == flows.OPEC_FLOW.cli_name and not args.after_the_day:
        _, before = study.follow_decisions(
            flows.OPEC_FLOW, f.kinds, f.order, con=con, before_kind=True
        )
        print()
        print("from the close before:")
        for line in describe_follows(f.events, f.kinds, before, f.order, f.noun, judged=False)[1:]:
            print(line)
    return 0


def _trigger_companies(
    triggers: Sequence[study.Trigger],
    events: Sequence[EventInstance],
    con: duckdb.DuckDBPyConnection,
) -> dict[str, list[sources.DailyClosingPrice]]:
    """For `ceo` triggers alone: each named company's closes fetched from Yahoo and stored, and the
    stored scandals' companies' closes, fetched only when none are stored, by ticker; a company
    Yahoo fails on is reported."""
    named = sorted({t.ticker for t in triggers if t.flow == flows.CEO_FLOW.cli_name and t.ticker})
    if not named:
        return {}

    def load() -> dict[str, list[sources.DailyClosingPrice]]:
        companies = {}
        for ticker in {*named, *(e.detail or "" for e in events)}:
            try:
                companies[ticker] = study.stored_closes(ticker, con=con)
            except ValueError:
                continue
        return companies

    unloaded = {e.detail or "" for e in events} - set(load())
    for note in study.load_company_bars(sorted({*named, *unloaded}), con=con)[1]:
        print(f"triggers: {note}")
    return load()


def _triggers(_args: argparse.Namespace) -> int:
    con = db.get_connection()
    db.init_db(con=con)
    try:
        triggers, bad = study.read_triggers(study.guess_files(settings.triggers_dir))
    except (OSError, subprocess.CalledProcessError) as exc:
        print(f"triggers: the files cannot be read: {exc}", file=sys.stderr)
        return 1
    for note in bad:
        print(note)
    if not triggers:
        print("triggers: none filed")
        return 0
    names = {t.flow for t in triggers if t.flow in study.TRIGGER_KINDS}
    events: dict[str, list[EventInstance]] = {}
    kinds: dict[str, dict[int, str]] = {}
    try:
        for name in sorted(names):
            flow = flows.flow_named(name)
            events[name] = flows.stored_events(flow, con=con)
            if flow in (
                flows.FED_FLOW,
                flows.ECB_FLOW,
                flows.BOE_FLOW,
                flows.BOJ_FLOW,
                flows.BOC_FLOW,
                flows.SNB_FLOW,
            ):
                decided = _decision_kinds(flow, events[name], "triggers")
                if decided is None:
                    return 1
                kinds[name] = decided
            elif flow is flows.CEO_FLOW:
                kinds[name] = {}
            elif flow is flows.OPEC_FLOW:
                kinds[name] = study.detail_kinds(events[name])
            elif name in study.ONE_KIND:
                kinds[name] = study.one_kind(flow, events[name])
            elif flow in study.ALONE_FOLLOWED:
                kinds[name] = study.lone_release_kinds(flow, con=con)
            else:
                kinds[name] = study.release_kinds(flow, con=con)
        closes = {m: study.stored_closes(m, con=con) for m in study.MVP_PRICE_SERIES}
        companies = _trigger_companies(triggers, events.get(flows.CEO_FLOW.cli_name, []), con)
        times: dict[str, datetime | None] = {}

        def merged(sha: str) -> datetime | None:
            if sha not in times:
                times[sha] = study.merged_at(settings.triggers_dir, sha)
            return times[sha]

        log = study.read_trigger_log(settings.trigger_log_path)
        rows, lines = study.answer_triggers(triggers, merged, events, kinds, closes, log, companies)
    except (
        sources.FredError,
        sources.CalendarError,
        ValueError,
        subprocess.CalledProcessError,
    ) as exc:
        print(f"triggers: {exc}", file=sys.stderr)
        return 1
    for line in lines:
        print(line)
    study.write_trigger_log(settings.trigger_log_path, rows)
    return 0


def _read_article(args: argparse.Namespace) -> int:
    """A pasted text read into a kind (docs/steps/article-to-trigger.md): a trigger row the owner
    could file, with the answers a trigger on its day would get; the second kind, not answered;
    or not a measured kind. It files nothing."""
    try:
        text = Path(args.file).read_text()
    except OSError as exc:
        print(f"read-article: {exc}", file=sys.stderr)
        return 1
    reading = study.read_article(text)
    if reading is None:
        print("not a measured kind")
        return 0
    if reading.kind == study.CONDUCT_NO_DEPARTURE:
        print(
            "a CEO's conduct, no departure: not measured yet"
            + (f" ({reading.ticker})" if reading.ticker else "")
        )
        return 0
    con = db.get_connection()
    db.init_db(con=con)
    closes = {m: study.stored_closes(m, con=con) for m in study.MVP_PRICE_SERIES}
    days = [c.day for c in closes[study.EXCESS_OVER]]
    day = study.article_day(reading, days) or reading.day
    print(f"trigger: ceo,{day or ''},scandal,{reading.ticker}")
    if reading.day is None:
        print("  no date in the text: fill the day")
        return 0
    if reading.at is None:
        print("  time not given: check it")
    if not reading.ticker:
        print("  no ticker in the text: fill it to get the answer")
        return 0
    assert day is not None
    trigger = study.Trigger(
        "article", 1, "", flows.CEO_FLOW.cli_name, day, "scandal", reading.ticker
    )
    events = {trigger.flow: flows.stored_events(flows.CEO_FLOW, con=con)}
    companies = _trigger_companies([trigger], events[trigger.flow], con)
    at = datetime.combine(day, datetime.min.time(), tzinfo=sources.NEW_YORK)
    lines = study.answer_triggers(
        [trigger], lambda _: at, events, {trigger.flow: {}}, closes, [], companies
    )[1]
    head = lines[0].split(": ", 1)
    if ", merged " not in lines[0]:
        print(f"  {head[-1]}")
    for line in lines[1:]:
        print(line)
    return 0


# Step 23 (docs/steps/be-seen.md): the page the weekly post links to, and the code of its Umami
# share link, public by design.
SCOREBOARD_URL = "https://diykorey.github.io/fortuneteller/scoreboard/"
UMAMI_SHARE = "7PW46kYjf9EyzI0H"
DISCLAIMER = "An entertainment tool, not advice."
# Step 56 (docs/steps/honest-page.md): a cell of the day of the news, wherever a reader meets it.
DAY_NOTE = (
    "A move on the day is counted from the close before the news, so much of it can come before"
    " you read the headline."
)
# The releases the morning job calls, as a post names them.
POST_NAMES = {
    "cpi": "CPI",
    "nfp": "the jobs report",
    "retail": "retail sales",
    "claims": "jobless claims",
    "pce": "core PCE",
    "gdp": "GDP",
    "ism": "the ISM survey",
}


def _post_name(flow: str) -> str:
    return POST_NAMES.get(flow, flows.flow_named(flow).event_type)


def weekly_post_lines(
    rows: Sequence[study.LoggedCall],
    grades: Mapping[int, str],
    start: datetime,
    end: datetime,
    names: Mapping[str, str],
    page: Mapping[str, object] | None = None,
) -> list[str]:
    """The week's post: its releases, each call logged in it and its grade, the record of graded
    calls so far, the page's first answer that holds and its Dow reports ahead (step 44), the link
    and the disclaimer. ``grades`` holds ``_grade``'s word for each row
    with a direction, by its place in ``rows``; a call is a row whose outcome is ``call``."""
    week = [r for r in rows if start <= r.logged_at < end]
    last = (end - timedelta(days=1)).date()
    lines = [f"The fortune teller, {start:%Y-%m-%d} to {last:%Y-%m-%d}", ""]
    releases = sorted({(r.day, _post_name(r.flow)) for r in week})
    if releases:
        lines.append("Releases: " + "; ".join(f"{label} {day}" for day, label in releases) + ".")
    else:
        lines.append("No release this week.")
    calls = [(i, r) for i, r in enumerate(rows) if r.outcome == "call"]
    said = [(i, r) for i, r in calls if start <= r.logged_at < end]
    for i, r in said:
        lines.append(
            f"{_post_name(r.flow)} {r.day}: {names.get(r.instrument, r.instrument)} "
            f"{_direction(r.direction or 0)}, {grades.get(i, 'pending')}."
        )
    if not said:
        lines.append("No call this week.")
    right = sum(grades.get(i) == "right" for i, _ in calls)
    wrong = sum(grades.get(i) == "wrong" for i, _ in calls)
    lines += ["", f"The record so far: {right} right, {wrong} wrong."]
    lines += _post_page_lines(page or {}, end.date())
    lines += [SCOREBOARD_URL, DISCLAIMER]
    return lines


POST_REPORTS = 5


def _post_page_lines(page: Mapping[str, object], since: date) -> list[str]:
    """The page's first answer that holds, and the S&P 500 earnings kinds' lines with the five
    largest companies reporting from ``since``, as the page has them."""
    lines: list[str] = []
    holds = page.get("holds") or []
    assert isinstance(holds, list)
    if holds:
        lines += ["", "An answer that holds: " + str(holds[0]["say"]), DAY_NOTE]
    ahead = page.get("earnings_ahead") or {}
    assert isinstance(ahead, dict)
    reports = [
        {**r, "day": d["day"]}
        for d in ahead.get("days", [])
        if date.fromisoformat(d["day"]) >= since
        for r in d["reports"]
    ]
    if reports:
        largest = sorted(reports, key=lambda r: -r["cap"])[:POST_REPORTS]
        lines += ["", f"S&P 500 companies reporting ({len(reports)}), the largest:"]
        lines += [f"{r['name']} ({r['symbol']}), {r['day']}, {r['time']}." for r in largest]
        lines += ["What followed past S&P 500 reports, on the day against the index:"]
        lines += ahead["lines"]
        if not holds:
            lines.append(DAY_NOTE)
    return lines


LONG_RUN_MARKETS = ("SPY / ES", "COMP", "GC / XAU", "BRN", "DXY", "UST10Y / ZN", "BTC")
HOME = "US home prices"


def home_prices(fred_key: str, series: str = study.HOME_SERIES) -> list[sources.DailyClosingPrice]:
    """A monthly FRED series, the Case-Shiller national index unless ``series`` names another;
    none without a key."""
    if not fred_key:
        return []
    payload = sources.fetch_series(fred_key, series)
    return [sources.DailyClosingPrice(d, v) for d, v in sources.parse_series(payload)]


def year_change(months: Sequence[sources.DailyClosingPrice]) -> dict[str, object]:
    """The change on the same month a year before, in percent, as a food basket line's ``change``,
    for the latest month that has one, named in ``change_month`` when it is not the latest month
    (as where a month is missing); nothing where no month has one."""
    price = {m.day: m.price for m in months}
    for m in reversed(months):
        before = price.get(m.day.replace(year=m.day.year - 1))
        if before:
            got: dict[str, object] = {"change": round((m.price / before - 1) * 100, 1)}
            if m.day != months[-1].day:
                got["change_month"] = m.day.isoformat()
            return got
    return {}


def us_food_changes(
    food: Mapping[str, Sequence[sources.DailyClosingPrice]],
) -> dict[str, dict[str, object]]:
    """The US CPI lines' 12-month change, so they say how much food rose rather than an index."""
    return {
        name: year_change(food[name])
        for _, name in study.FOOD_SERIES
        if name.endswith("(CPI)") and name in food and year_change(food[name])
    }


def food_prices(fred_key: str) -> dict[str, list[sources.DailyClosingPrice]]:
    """Step 65 (docs/steps/food-basket.md): each item of the food basket by month, keyed by its
    plain name; an item FRED does not answer is named on stderr and left out."""
    food = {}
    for series, name in study.FOOD_SERIES:
        try:
            months = home_prices(fred_key, series)
        except sources.FredError as exc:
            print(f"food basket: {name}: {exc}", file=sys.stderr)
            continue
        if months:
            food[name] = months
    return food


def uk_food(
    fetch: Callable[[str], bytes] = sources.fetch_ons_series,
) -> tuple[dict[str, list[sources.DailyClosingPrice]], dict[str, dict[str, object]]]:
    """Step 67 (docs/steps/uk-food-basket.md): each UK item by month, named with ``study.UK``,
    joined forward by its index where its join check passes and its own prices alone where not,
    and RPI food as levels; with what each line needs to say so. A series ONS does not answer is
    named on stderr and left out."""
    got: dict[str, list[sources.DailyClosingPrice]] = {}

    def series(cdid: str) -> list[sources.DailyClosingPrice]:
        if cdid not in got:
            got[cdid] = sources.parse_ons_months(fetch(cdid))
        return got[cdid]

    food: dict[str, list[sources.DailyClosingPrice]] = {}
    meta: dict[str, dict[str, object]] = {}
    for item, cdid, first, index_id, index_title in study.UK_FOOD_SERIES:
        name = study.UK + item
        try:
            own = [c for c in series(cdid) if c.day >= date.fromisoformat(first + "-01")]
            index = series(index_id)
        except sources.OnsError as exc:
            print(f"food basket: {name}: {exc}", file=sys.stderr)
            continue
        same, years, ratio, passed = study.join_check(own, index)
        food[name] = study.join_forward(own, index) if passed else own
        meta[name] = {
            "currency": "£",
            "joined_by": index_title,
            "join": f"{same} of {years}, ratio {ratio:.2f}" if ratio else f"{same} of {years}",
            "joined": passed,
            "own_last": own[-1].day.isoformat(),
        }
    cdid, name = study.UK_FOOD_CHANGE
    try:
        changes = series(cdid)
    except sources.OnsError as exc:
        print(f"food basket: {name}: {exc}", file=sys.stderr)
    else:
        food[name] = study.levels_from_changes(changes)
        meta[name] = {"change": changes[-1].price}
    return food, meta


def canada_food(
    fetch: Callable[[list[tuple[str, int]]], bytes] = sources.fetch_statcan_vectors,
) -> tuple[dict[str, list[sources.DailyClosingPrice]], dict[str, dict[str, object]]]:
    """Step 68 (docs/steps/canada-food-basket.md): each Canadian food's CPI index by month, named
    with ``study.CANADA``, and food bought in shops; with the example product's latest price, or
    where a food has none, the index's latest 12-month change. The indexes and the prices are
    asked apart. If StatCan does not send the indexes, it is named on stderr and Canada is left
    out; if it does not send the prices, as while it updates their table, each line shows its
    index's change instead."""
    vector, basket_name = study.CANADA_FOOD_BASKET
    indexes = [(v, 1000) for _, v, _, _ in study.CANADA_FOOD] + [(vector, 1000)]
    prices = [(v, 3) for _, _, _, v in study.CANADA_FOOD if v]
    try:
        got = sources.parse_statcan_vectors(fetch(indexes))
    except sources.StatCanError as exc:
        print(f"food basket: Canada: {exc}", file=sys.stderr)
        return {}, {}
    try:
        got |= sources.parse_statcan_vectors(fetch(prices))
    except sources.StatCanError as exc:
        print(f"food basket: Canada's shop prices: {exc}", file=sys.stderr)
    food: dict[str, list[sources.DailyClosingPrice]] = {}
    meta: dict[str, dict[str, object]] = {}
    for name, index, product, price in (
        *study.CANADA_FOOD,
        (basket_name.removeprefix(study.CANADA), vector, "", ""),
    ):
        months = got.get(index, [])
        if not months:
            print(f"food basket: {study.CANADA + name}: StatCan sent no months", file=sys.stderr)
            continue
        food[study.CANADA + name] = months
        shown = got.get(price, []) if price else []
        if shown:
            meta[study.CANADA + name] = {
                "example": product,
                "example_price": shown[-1].price,
                "example_month": shown[-1].day.isoformat(),
            }
        elif year_change(months):
            meta[study.CANADA + name] = year_change(months)
    return food, meta


def germany_food(
    fetch_oecd: Callable[[str], bytes] = sources.fetch_oecd_prices,
    fetch: Callable[[str], bytes] = sources.fetch_bundesbank_series,
    fetch_eurostat: Callable[[str], bytes] | None = None,
) -> tuple[dict[str, list[sources.DailyClosingPrice]], dict[str, dict[str, object]]]:
    """Germany's food as a whole (step 69) and its kinds of food (step 72), each part left out
    alone when its source does not answer."""
    food, meta = germany_whole(fetch_oecd, fetch)
    try:
        kinds = sources.parse_eurostat_months(
            (fetch_eurostat or sources.fetch_eurostat_hicp)("DE"),
            [code for code, _ in study.GERMANY_KINDS],
        )
    except sources.EurostatError as exc:
        print(f"food basket: Germany's kinds of food: {exc}", file=sys.stderr)
        return food, meta
    more, more_meta = eurostat_kinds(kinds, study.GERMANY)
    return food | more, meta | more_meta


def eurostat_kinds(
    kinds: Mapping[str, list[sources.DailyClosingPrice]], prefix: str
) -> tuple[dict[str, list[sources.DailyClosingPrice]], dict[str, dict[str, object]]]:
    """Steps 72 and 73: each kind of food Eurostat sent, named with ``prefix``, with its year's
    change; a kind it did not send is named on stderr."""
    food: dict[str, list[sources.DailyClosingPrice]] = {}
    meta: dict[str, dict[str, object]] = {}
    for code, name in study.GERMANY_KINDS:
        if code not in kinds:
            print(f"food basket: {prefix + name}: Eurostat sent no months", file=sys.stderr)
            continue
        food[prefix + name] = kinds[code]
        meta[prefix + name] = year_change(kinds[code])
    return food, meta


def china_food(
    fetch_oecd: Callable[[str], bytes] = sources.fetch_oecd_prices,
    ask_nbs: Callable[[str, dict[str, object] | None], bytes] | None = None,
) -> tuple[dict[str, list[sources.DailyClosingPrice]], dict[str, dict[str, object]]]:
    """Step 74 (docs/steps/china-food-basket.md): Chinese food by month, the OECD's index, with
    the year's change China published for its latest month, or the index's own where that is
    missing; and step 82's kinds of food from NBS. Each source failing leaves out what it feeds,
    named on stderr."""
    food, kinds_meta = china_kinds(ask_nbs or sources.ask_nbs)
    key, name = study.CHINA_FOOD
    try:
        months = sources.parse_oecd_months(fetch_oecd(key))
    except sources.OecdError as exc:
        print(f"food basket: {name}: {exc}", file=sys.stderr)
        return food, kinds_meta
    if not months:
        return food, kinds_meta
    meta = year_change(months)
    try:
        published = sources.parse_oecd_months(fetch_oecd(study.CHINA_FOOD_YEAR))
    except sources.OecdError as exc:
        print(f"food basket: {name}, China's year-on-year: {exc}", file=sys.stderr)
        published = []
    if published and published[-1].day == months[-1].day:
        meta = {"change": round(published[-1].price, 1)}
    return {name: months} | food, {name: meta} | kinds_meta


def china_kinds(
    ask_nbs: Callable[[str, dict[str, object] | None], bytes],
) -> tuple[dict[str, list[sources.DailyClosingPrice]], dict[str, dict[str, object]]]:
    """Step 82 (docs/steps/china-foods.md): each kind of food NBS sends, its national figures of
    the same month a year before = 100, with the year's change NBS published for its latest month
    with one; a series stopped more than 12 months before the newest is left out. NBS failing
    leaves the kinds out, and a kind it does not send is left out alone, each named on stderr."""
    try:
        root, catalogue, ids = sources.parse_nbs_catalogue(
            ask_nbs("getCatalogsAndIndexTree?code=1", None), study.CHINA_KINDS_CATALOGUE
        )
    except sources.NbsError as exc:
        print(f"food basket: China's kinds of food: {exc}", file=sys.stderr)
        return {}, {}
    months = [f"{y}{m:02d}MM" for y in range(1990, date.today().year + 1) for m in range(1, 13)]
    got: dict[str, list[sources.DailyClosingPrice]] = {}
    for nbs_name, name in study.CHINA_KINDS:
        body: dict[str, object] = {
            "cid": catalogue,
            "id": ids.get(nbs_name, ""),
            "da": sources.NBS_NATIONAL,
            "dt": "",
            "rootId": root,
            "dts": months,
        }
        try:
            if nbs_name not in ids:
                raise sources.NbsError("NBS: not in its catalogue")
            figures = sources.parse_nbs_months(ask_nbs("getEsDataByIndicatorIdAndDa", body))
        except sources.NbsError as exc:
            print(f"food basket: {study.CHINA + name}: {exc}", file=sys.stderr)
            continue
        if figures:
            got[study.CHINA + name] = figures
    newest = max((f[-1].day for f in got.values()), default=None)
    food: dict[str, list[sources.DailyClosingPrice]] = {}
    meta: dict[str, dict[str, object]] = {}
    for name, figures in got.items():
        if newest and _months_after(figures[-1].day, 12) < newest:
            print(f"food basket: {name}: NBS stopped in {figures[-1].day:%Y-%m}", file=sys.stderr)
            continue
        food[name] = figures
        meta[name] = {"change": round(figures[-1].price - 100, 1)}
    return food, meta


def swiss_food(
    fetch_oecd: Callable[[str], bytes] = sources.fetch_oecd_prices,
    fetch_eurostat: Callable[[str], bytes] | None = None,
) -> tuple[dict[str, list[sources.DailyClosingPrice]], dict[str, dict[str, object]]]:
    """Step 73 (docs/steps/swiss-food-basket.md): Swiss food and drinks by month, the OECD's index
    joined forward by Eurostat's where the join check passes, with no forecast where not or where
    Eurostat does not answer; and Eurostat's kinds of food. The OECD failing leaves the whole
    line out; Eurostat failing leaves the kinds out. Each failure is named on stderr."""
    oecd_key, eurostat_code, name = study.SWISS_FOOD
    codes = [eurostat_code, *(code for code, _ in study.GERMANY_KINDS)]
    try:
        eurostat = sources.parse_eurostat_months(
            (fetch_eurostat or sources.fetch_eurostat_hicp)("CH"), codes
        )
    except sources.EurostatError as exc:
        print(f"food basket: Switzerland, Eurostat: {exc}", file=sys.stderr)
        eurostat = {}
    food, meta = eurostat_kinds(eurostat, study.SWISS) if eurostat else ({}, {})
    try:
        oecd = [
            c
            for c in sources.parse_oecd_months(fetch_oecd(oecd_key))
            if c.day <= study.SWISS_OECD_LAST
        ]
    except sources.OecdError as exc:
        print(f"food basket: {name}: {exc}", file=sys.stderr)
        return food, meta
    if not oecd:
        return food, meta
    index = eurostat.get(eurostat_code, [])
    line: dict[str, object] = {"own_last": oecd[-1].day.isoformat()}
    if index:
        same, years, ratio, passed = study.join_check(oecd, index)
        line["join"] = f"{same} of {years}, ratio {ratio:.2f}" if ratio else f"{same} of {years}"
        line["joined"] = passed
    else:
        line["join"] = "the newer series did not answer"
        line["joined"] = False
        line["unanswered"] = True
    months = study.join_forward(oecd, index) if line["joined"] else oecd
    food[name], meta[name] = months, line | year_change(months)
    return food, meta


def germany_whole(
    fetch_oecd: Callable[[str], bytes], fetch: Callable[[str], bytes]
) -> tuple[dict[str, list[sources.DailyClosingPrice]], dict[str, dict[str, object]]]:
    """Step 69 (docs/steps/germany-food-basket.md): German food as a whole by month, the OECD's
    index joined forward by the Bundesbank's where the join check passes and the OECD's alone
    where not; with the join and the latest 12-month change. A source that does not answer is
    named on stderr and the line is left out."""
    oecd_key, bundesbank_key, name = study.GERMANY_FOOD
    try:
        oecd = [
            c
            for c in sources.parse_oecd_months(fetch_oecd(oecd_key))
            if c.day <= study.GERMANY_OECD_LAST
        ]
        bundesbank = sources.parse_bundesbank_months(fetch(bundesbank_key))
    except (sources.OecdError, sources.BundesbankError) as exc:
        print(f"food basket: {name}: {exc}", file=sys.stderr)
        return {}, {}
    if not oecd:
        return {}, {}
    same, years, ratio, passed = study.join_check(oecd, bundesbank, study.GERMANY_JOIN)
    months = study.join_forward(oecd, bundesbank) if passed else oecd
    meta: dict[str, object] = {
        "join": f"{same} of {years}, ratio {ratio:.2f}" if ratio else f"{same} of {years}",
        "joined": passed,
    }
    meta |= year_change(months)
    return {name: months}, {name: meta}


def long_runs(
    con: duckdb.DuckDBPyConnection,
    home: Sequence[sources.DailyClosingPrice] = (),
    food: Mapping[str, Sequence[sources.DailyClosingPrice]] | None = None,
) -> list[dict[str, object]]:
    """Step 48's pairs: each market's long run over each span, home prices' when ``home`` holds
    their months, and each food basket item's over the year (step 65) in ``food``."""
    food = food or {}
    runs: list[tuple[str, str, study.LongRun]] = []
    for market in LONG_RUN_MARKETS:
        try:
            closes = study.stored_closes(market, con)
        except ValueError:
            continue
        runs += [(market, s, study.long_run(closes, n)) for s, n in study.LONG_RUN_SPANS.items()]
    if home:
        runs += [(HOME, s, study.long_run(home, n)) for s, n in study.HOME_SPANS.items()]
    kinds = {study.CHINA + name for _, name in study.CHINA_KINDS}
    runs += [
        (
            name,
            "year",
            study.long_run_changes(months) if name in kinds else study.long_run_months(months, 12),
        )
        for name, months in food.items()
    ]
    latest = {HOME: home[-1].day.isoformat() if home else None}
    latest.update({name: months[-1].day.isoformat() for name, months in food.items()})
    price = {name: months[-1].price for name, months in food.items()}
    return [
        {
            "market": m,
            "span": s,
            "first": r.first.isoformat(),
            "spans": r.spans,
            "up": r.up,
            "down": r.down,
            "right": r.right,
            "called": r.called,
            "p": r.p,
            "verdict": r.verdict,
            "now": r.now,
            "latest": latest.get(m),
            "price": price.get(m),
        }
        for m, s, r in runs
    ]


def _forecasts(_args: argparse.Namespace) -> int:
    con = db.get_connection()
    key = _fred_key("forecasts")
    uk, meta = uk_food()
    canada, _ = canada_food()
    germany, germany_meta = germany_food()
    swiss, swiss_meta = swiss_food()
    china, china_meta = china_food()
    meta |= germany_meta | swiss_meta | china_meta
    for name, m in meta.items():
        if "join" in m:
            verdict = "joined" if m["joined"] else "own prices only"
            print(f"{name:<48} join {m['join']:<20} {verdict}")
    rows = long_runs(
        con, home_prices(key), {**food_prices(key), **uk, **canada, **germany, **swiss, **china}
    )
    for r in rows:
        print(
            f"{r['market']:<14} {r['span']:<9} from {r['first']}  spans {r['spans']:>5}"
            f"  up {r['up']:>5}"
            f"  down {r['down']:>5}  right {r['right']:>5} of {r['called']:>5}"
            f"  p {r['p']:.2g}  {r['verdict']:<12} now {r['now']}"
        )
    holding = sum(r["verdict"] == "holds" for r in rows)
    print(f"{len(rows)} pairs, {holding} hold; by chance at p 0.01: {len(rows) * 0.01:.1f}")
    return 0


def _weekly_post(_args: argparse.Namespace) -> int:
    try:
        rows = study.read_calls(settings.calls_path)
    except ValueError as exc:
        print(f"weekly-post: {exc}", file=sys.stderr)
        return 1
    con = db.get_connection()
    db.init_db(con=con)
    scores = {
        flow.cli_name: study.score_calls(flow, rows, con=con)
        for flow in flows.EVENT_FLOWS
        if flow.surprise_rule is not None and any(r.flow == flow.cli_name for r in rows)
    }
    grades = {
        i: _grade(r, scores[r.flow])[0]
        for i, r in enumerate(rows)
        if r.direction is not None and r.flow in scores
    }
    start, end = study.last_full_week(_now())
    page = None
    try:
        page = json.loads((settings.scoreboard_dir / "data.json").read_text())
    except (OSError, ValueError) as exc:
        print(f"weekly-post: the page's data: {exc}", file=sys.stderr)
    for line in weekly_post_lines(rows, grades, start, end, market_names(), page):
        print(line)
    print()

    def ask(a: datetime, b: datetime) -> int:
        return sources.fetch_umami_visitors(UMAMI_SHARE, a, b - timedelta(milliseconds=1))

    try:
        visitors, crosses = study.week_visitors(start, end, ask)
    except sources.UmamiError as exc:
        print(f"weekly-post: {exc}", file=sys.stderr)
        return 1
    print(f"visitors: {visitors}" + (" (the larger of the week's two months)" if crosses else ""))
    return 0


def describe_grades(
    grades: dict[str, study.LinkGrade], expected_sign: dict[str, int], scope: str
) -> list[str]:
    """One walk-forward table: a row per link, its record and its verdict."""
    lines = [
        f"walk-forward ({scope})",
        "instrument   expected  from     predicted  right  hit rate  p       always expected  verdict",
    ]
    for instrument, g in grades.items():
        hit = f"{g.right / g.predictions:.0%}" if g.predictions else "—"
        always = f"{g.always_right / g.predictions:.0%}" if g.predictions else "—"
        p = f"{g.p:.4f}" if g.predictions else "—"
        lines.append(
            f"{instrument:<12} {_direction(expected_sign[instrument]):<9} {g.first or '—':<8} "
            f"{g.predictions:<10} {g.right:<6} {hit:<9} {p:<7} {always:<16} {g.verdict}"
        )
    return [line.rstrip() for line in lines]


def describe_confidence(
    grades: dict[str, study.ConfidenceGrade], scope: str, step: str
) -> list[str]:
    """Rung 3's tables: each link's stated confidence graded, its calibration groups, and its hit
    rate by surprise size."""
    lines = [
        f"confidence ({scope})",
        "instrument   calls  stated  right  Brier   coin p  drift Brier  drift p  in band (allowed)  "
        "verdict",
    ]
    for instrument, g in grades.items():
        if not g.calls:
            lines.append(
                f"{instrument:<12} {0:<6} {'—':<7} {'—':<6} {'—':<7} {'—':<7} "
                f"{'—':<12} {'—':<8} {'—':<18} {g.verdict}"
            )
            continue
        reasons = [", ".join(g.missed)] if g.missed else []
        if g.unproven:
            reasons.append(f"{', '.join(g.unproven)} unproven")
        verdict = f"{g.verdict} ({'; '.join(reasons)})" if reasons else g.verdict
        low, high = g.band_allowed
        band = f"{g.inside}/{g.banded} ({low}–{high})"
        lines.append(
            f"{instrument:<12} {g.calls:<6} {g.stated:<7.0%} {g.right / g.calls:<6.0%} "
            f"{g.brier:<7.4f} {g.coin_p:<7.4f} {g.drift_brier:<12.4f} {g.drift_p:<8.4f} "
            f"{band:<18} {verdict}"
        )
    lines += [
        "",
        f"calibration ({scope})",
        "instrument   group          calls  stated  right  allowed",
    ]
    for instrument, g in grades.items():
        for group in g.groups:
            if group.calls:
                low, high = group.allowed
                mark = "" if group.passes else "  outside"
                if group.calls < study.MIN_GROUP:
                    mark = "  too few to check"
                lines.append(
                    f"{instrument:<12} {group.label:<14} {group.calls:<6} {group.stated:<7.0%} "
                    f"{group.right:<6} {low}–{high}{mark}"
                )
    lines += [
        "",
        f"hit rate by surprise size, calls with a probability ({scope})",
        f"instrument   {'under 2×' + step:<15} 2×{step} and over",
    ]
    for instrument, g in grades.items():
        cells = [f"{right}/{calls}" if calls else "—" for right, calls in g.by_size]
        lines.append(f"{instrument:<12} {cells[0]:<15} {cells[1]}")
    return [line.rstrip() for line in lines]


def _graded_confidence(
    confident: dict[str, list[study.ConfidentCall]], rule: flows.SurpriseRule
) -> list[tuple[str, dict[str, study.ConfidenceGrade]]]:
    """Each link's stated confidence graded on all its calls, then without COVID's months."""
    first, last = (f"{month:%Y-%m}" for month in expectations.COVID_MONTHS)
    return [
        (
            scope,
            {
                instrument: study.grade_confidence(
                    [c for c in calls if not (leave_out and first <= c.call.month <= last)],
                    rule.noticeable,
                )
                for instrument, calls in confident.items()
            },
        )
        for leave_out, scope in ((False, "all"), (True, f"without {first} … {last}"))
    ]


def _predict(args: argparse.Namespace) -> int:
    flow = flows.flow_named(args.event)
    rule = flow.surprise_rule
    if rule is None:
        print(f"predict: {flow.event_type} has no expected value to predict from", file=sys.stderr)
        return 1
    con = db.get_connection()
    db.init_db(con=con)
    baseline = rule.predicted_from
    if (
        not _surprises_stored(flow, rule.combinations[0][0], baseline, con)
        or db.count_rows("observations", con=con) == 0
    ):
        print(
            f"predict: no {baseline} surprises or moves for {args.event} yet; run "
            f"`fortuneteller load-prices` and `fortuneteller {_surprise_command(flow)}` first",
            file=sys.stderr,
        )
        return 1
    if args.actual is not None or args.fetch:
        return _predict_release(flow, rule, args.actual, con)
    confident = study.confident_links(flow, baseline, con=con)
    predictions = {instrument: [c.call for c in calls] for instrument, calls in confident.items()}
    first, last = (f"{month:%Y-%m}" for month in expectations.COVID_MONTHS)
    print(
        f"{rule.combinations[0][0]} against {_source_label(baseline)}: each release predicted "
        "only from the ones before it"
    )
    for leave_out, scope in ((False, "all"), (True, f"without {first} … {last}")):
        grades = {
            instrument: study.grade(
                [p for p in made if not (leave_out and first <= p.month <= last)],
                rule.expected_sign[instrument],
            )
            for instrument, made in predictions.items()
        }
        print()
        for line in describe_grades(grades, dict(rule.expected_sign), scope):
            print(line)
    print()
    print(_hold_rule())
    graded = _graded_confidence(confident, rule)
    for scope, confidence in graded:
        print()
        for line in describe_confidence(confidence, scope, rule.step):
            print(line)
    print()
    print("confidence verdict (honest only if honest with and without COVID)")
    for instrument in confident:
        overall = study.overall_confidence([grades[instrument] for _, grades in graded])
        print(f"{instrument:<12} {overall}")
    print()
    print(
        f"{study.HONEST} = on at least {study.MIN_STATED} calls with a probability (from call "
        f"{study.MIN_CALLS + 1} on):\n"
        f"  each group of at least {study.MIN_GROUP} calls right as often as it states;\n"
        f"  Brier below a coin's and the drift's, each with sign-flip p < {study.BRIER_P_BAR};\n"
        "  the moves inside their band as often as a coin would put them there.\n"
        f"{study.TOO_CLOSE} = Brier below, but p not under {study.BRIER_P_BAR}"
    )
    for line in describe_shared_days(flow, con):
        print(line)
    return 0


def _predict_release(
    flow: flows.EventFlow,
    rule: flows.SurpriseRule,
    typed: float | None,
    con: duckdb.DuckDBPyConnection,
) -> int:
    """The prediction for the next release, from its actual, typed in or else fetched, and the
    calendars."""
    measure = rule.combinations[0][0]
    if measure not in expectations.CONSENSUS_ROWS:
        print(f"predict: {flow.cli_name} has no live path, only the replay", file=sys.stderr)
        return 1
    _nasdaq_name, _check_name, _decimals, gap = expectations.CONSENSUS_ROWS[measure]
    now = _now()
    today = now.astimezone(sources.NEW_YORK).date()
    try:
        upcoming = expectations.next_consensus(measure, today, settings.cache_dir)
    except sources.CalendarError as exc:
        print(f"predict: {exc}", file=sys.stderr)
        return 1
    if upcoming is None:
        print(f"predict: no {measure} release with a consensus from {today} on", file=sys.stderr)
        return 1
    if upcoming.nasdaq is not None and abs(upcoming.nasdaq - upcoming.tradingview) > gap + 1e-9:
        print(
            f"predict: the calendars disagree for {measure} on {upcoming.day}: Nasdaq "
            f"{upcoming.nasdaq:g}, TradingView {upcoming.tradingview:g}; no prediction",
            file=sys.stderr,
        )
        return 1
    released = datetime.combine(upcoming.day, flows.RELEASE_TIME, tzinfo=sources.NEW_YORK)
    live = upcoming.day == today and now >= released
    try:
        logged_before = study.read_calls(settings.calls_path)
    except ValueError as exc:
        print(f"predict: {exc}", file=sys.stderr)
        return 1
    if live and any(c.flow == flow.cli_name and c.day == upcoming.day for c in logged_before):
        print(
            f"predict: {flow.cli_name} on {upcoming.day} is already in {settings.calls_path}; "
            "a release is logged once",
            file=sys.stderr,
        )
        return 1
    try:
        shared = (
            expectations.other_releases(
                [m for m, _ in rule.combinations],
                upcoming.day,
                settings.cache_dir,
                lesser=_lesser_measures(),
            )
            if rule.alone
            else []
        )
    except sources.CalendarError as exc:
        print(f"predict: {exc}", file=sys.stderr)
        return 1
    if typed is not None:
        actual = typed
    else:
        fetched = _fetch_actual(measure, upcoming.day, live, released)
        if fetched is None:
            return 1
        actual = fetched
    if upcoming.nasdaq is None:
        expected, label = upcoming.tradingview, "TradingView's forecast (Nasdaq has none)"
    else:
        expected, label = upcoming.nasdaq, _source_label(expectations.NASDAQ_CONSENSUS)
    surprise = round(actual - expected, 9)
    print(
        f"{measure} on {upcoming.day}: actual {actual:g}, {label} {expected:g}, "
        f"surprise {surprise:+g}"
    )
    if (line := _trigger_line(flow, rule, upcoming, actual)) is not None:
        print(line)
    links = [instrument for instrument, sign in rule.expected_sign.items() if sign]

    def logged(
        instrument: str,
        outcome: str,
        direction: int | None = None,
        probability: float | None = None,
        band: tuple[float, float] | None = None,
    ) -> study.LoggedCall:
        return study.LoggedCall(
            now,
            flow.cli_name,
            upcoming.day,
            actual,
            instrument,
            outcome,
            direction,
            probability,
            band,
        )

    if shared or abs(surprise) < rule.noticeable:
        if shared:
            print(f"no prediction: {upcoming.day} also holds {', '.join(shared)}")
        else:
            print(f"no prediction: the surprise is under {rule.step}")
        outcome = study.SILENT if shared else study.SMALL
        return _log_calls([logged(instrument, outcome) for instrument in links], live, released)
    calls = []
    confident = study.confident_links(
        flow, expectations.NASDAQ_CONSENSUS, con, next_surprise=surprise
    )
    for instrument, made in confident.items():
        if not made or made[-1].call.event_id != study.NEXT_RELEASE:
            print(
                f"{instrument:<12} {'—':<6} silent: the link does not pass on the releases so far"
            )
            calls.append(logged(instrument, study.SILENT))
            continue
        latest = made[-1]
        call = _direction(latest.call.direction)
        if latest.probability is None:
            print(f"{instrument:<12} {call:<6} closes {call} today; too few calls so far")
            calls.append(logged(instrument, study.TOO_FEW_CALLS, direction=latest.call.direction))
            continue
        band = _band(latest.band, study.MVP_PRICE_SERIES[instrument].unit) or "no band"
        right = sum(c.call.right for c in made[:-1])
        print(
            f"{instrument:<12} {call:<6} closes {call} today: right on {right} of {len(made) - 1} "
            f"calls before, {band}"
        )
        calls.append(
            logged(
                instrument,
                study.CALLED,
                direction=latest.call.direction,
                probability=latest.probability,
                band=latest.band,
            )
        )
    print(
        "record = the link's calls so far, walk-forward; band = where half its moves land; "
        f"both graded by `fortuneteller predict --event {flow.cli_name}`"
    )
    return _log_calls(calls, live, released)


def _lesser_measures() -> list[str]:
    """The measures of the lesser flows, whose releases share nobody's day."""
    return [
        measure
        for flow in flows.EVENT_FLOWS
        if flow.lesser and flow.surprise_rule is not None
        for measure, _baseline in flow.surprise_rule.combinations
    ]


def _live(_args: argparse.Namespace) -> int:
    """Each flow released today, fetched and logged as by ``predict --fetch``: 0 on a day without
    a release, 1 if any release today, or the check for one, fails (the release-day job's spec)."""
    now = _now().astimezone(sources.NEW_YORK)
    if now.time() < flows.RELEASE_TIME:
        print(f"live: before {flows.RELEASE_TIME:%H:%M} New York; the timer runs it then")
        return 0
    today = now.date()
    try:
        logged = {c.flow for c in study.read_calls(settings.calls_path) if c.day == today}
    except ValueError as exc:
        print(f"live: {exc}", file=sys.stderr)
        return 1
    released, failed = [], False
    for flow in flows.EVENT_FLOWS:
        if not flows.called_live(flow) or flow.surprise_rule is None:
            continue
        measure = flow.surprise_rule.combinations[0][0]
        try:
            upcoming = expectations.next_consensus(measure, today, settings.cache_dir)
        except sources.CalendarError as exc:
            print(f"live: {flow.cli_name}: {exc}", file=sys.stderr)
            failed = True
            continue
        if upcoming is None or upcoming.day != today:
            continue
        released.append(flow.cli_name)
        if flow.cli_name in logged:
            print(f"live: {flow.cli_name} is already in {settings.calls_path}")
            continue
        print(f"live: {flow.cli_name} is released today")
        args = argparse.Namespace(event=flow.cli_name, actual=None, fetch=True)
        failed = _predict(args) != 0 or failed
    if not released and not failed:
        print(f"live: no release today ({today})")
    try:
        for line in _previews(now):
            print(line)
    except (sources.CalendarError, OSError, ValueError, KeyError) as exc:
        print(f"live: the statements' preview: {exc!r}", file=sys.stderr)
        failed = True
    rows = [c for c in study.read_calls(settings.calls_path) if c.day == today]
    if rows:
        spoke = sum(c.outcome != study.SILENT for c in rows)
        print(
            f"live: {len(rows)} row{'s' if len(rows) != 1 else ''} logged today, "
            f"{f'{spoke} not silent' if spoke else 'all silent'}"
        )
    return 1 if failed else 0


def _previews(now: datetime) -> list[str]:
    """A line for each statement still ahead today, with the markets that moved on its flow's lone
    days, read from the scoreboard's data; the record only, never a direction (scheduled
    statements, step 3)."""
    statements = [
        (flow, given)
        for flow in flows.EVENT_FLOWS
        if isinstance(flow, flows.StatementFlow)
        and (given := flow.ahead(settings.cache_dir, now)) is not None
    ]
    if not statements:
        return []
    data = json.loads((settings.scoreboard_dir / "data.json").read_text())
    measured = {event["name"]: event["raw_move"] for event in data["events"]}
    lines = []
    for flow, (at, title) in statements:
        cells = measured[flow.cli_name]
        days = max(cell["days"] for cell in cells.values())
        movers = [
            f"{market} {cell['ratio']:.2f}"
            for market, cell in cells.items()
            if cell["verdict"] == study.MOVES
        ]
        record = (
            f"moved more than on ordinary days: {', '.join(movers)}"
            if movers
            else "no market moved more than on ordinary days"
        )
        lines.append(
            f"preview: {title} at {at.astimezone(sources.NEW_YORK):%H:%M} New York; "
            f"on the {flow.office}'s {days} days alone before, {record}"
        )
    return lines


def _now() -> datetime:
    return datetime.now(UTC)


def _sleep(seconds: float) -> None:
    time.sleep(seconds)


# How often, and for how long from the release time, --fetch reads the calendar (rung 5's spec).
FETCH_EVERY_S = 15
FETCH_FOR = timedelta(minutes=30)


def _trigger_line(
    flow: flows.EventFlow,
    rule: flows.SurpriseRule,
    upcoming: expectations.NextConsensus,
    actual: float,
) -> str | None:
    """The row a trigger for this release is filed with, its kind read as ``release_kinds`` will
    read it from the store, or why it has none; nothing for a flow no trigger may name."""
    if study.TRIGGER_KINDS.get(flow.cli_name) != study.SURPRISE_KINDS:
        return None
    nasdaq = rule.predicted_from == expectations.NASDAQ_CONSENSUS
    expected = upcoming.nasdaq if nasdaq else upcoming.tradingview
    if expected is None:
        label = _source_label(rule.predicted_from)
        return f"trigger: none, {label} has none to read the kind against"
    kind = study.surprise_kind(rule, actual, expected)
    return f"trigger: {flow.cli_name},{upcoming.day},{kind}"


def _fetch_actual(measure: str, day: date, live: bool, released: datetime) -> float | None:
    """The release's actual from TradingView's calendar, read until it appears or ``FETCH_FOR``
    after the release time has passed; ``None``, with the reason printed, if it does not."""
    if not live:
        print(
            f"predict: --fetch reads {measure} on {day} from its release at "
            f"{released:%H:%M} New York that day",
            file=sys.stderr,
        )
        return None
    until = released + FETCH_FOR
    while True:
        try:
            actual = expectations.published_actual(measure, day, settings.cache_dir)
        except sources.CalendarError as exc:
            print(f"predict: {exc}; reading again", file=sys.stderr)
            actual = None
        now = _now().astimezone(sources.NEW_YORK)
        if actual is not None:
            print(f"actual {actual:g} from TradingView at {now:%H:%M:%S} New York")
            return actual
        if now >= until:
            print(
                f"predict: TradingView shows no actual for {measure} on {day} by "
                f"{until:%H:%M} New York; type it with --actual",
                file=sys.stderr,
            )
            return None
        _sleep(FETCH_EVERY_S)


def _log_calls(calls: Sequence[study.LoggedCall], live: bool, released: datetime) -> int:
    """Logs the calls only on the release's day, from its release time: any other run is a what-if
    and must not take the release's one entry in the log. Each row carries the time it is written,
    not when the run began waiting for the actual, which can come minutes after the release."""
    if not live:
        print(f"not logged: a release is logged on its day from {released:%H:%M} New York")
        return 0
    written = _now()
    study.append_calls(settings.calls_path, [replace(c, logged_at=written) for c in calls])
    print(f"logged {len(calls)} rows to {settings.calls_path}")
    return 0


def unlogged(day: date, ours: Path, theirs: Sequence[Path]) -> list[tuple[str, str]]:
    """Each (flow, market) row of ``day`` in the log ``ours`` that no log of ``theirs`` holds; an
    empty file holds none. Only the three columns are read, so a log of any age can be compared."""

    def rows(path: Path) -> list[tuple[str, str]]:
        with path.open(newline="") as log:
            return [
                (r["flow"], r["instrument"])
                for r in csv.DictReader(log)
                if r["day"] == day.isoformat()
            ]

    held = {row for path in theirs for row in rows(path)}
    return [row for row in dict.fromkeys(rows(ours)) if row not in held]


def differing(day: date, ours: Path, theirs: Sequence[Path]) -> list[str]:
    """Each row of ``day`` in the log ``ours`` that a log of ``theirs`` holds otherwise, in any
    column but ``logged_at``, one line a column: the market, our value and theirs."""

    def rows(path: Path) -> list[dict[str, str]]:
        with path.open(newline="") as log:
            return [r for r in csv.DictReader(log) if r["day"] == day.isoformat()]

    held = [row for path in theirs for row in rows(path)]
    return list(
        dict.fromkeys(
            f"{day} {r['flow']}: {r['instrument']}: {column} {value or 'blank'}, "
            f"theirs {other.get(column) or 'blank'}"
            for r in rows(ours)
            for other in held
            if (other["flow"], other["instrument"]) == (r["flow"], r["instrument"])
            for column, value in r.items()
            if column != "logged_at" and other.get(column) != value
        )
    )


def _unlogged(args: argparse.Namespace) -> int:
    if args.differs:
        for line in differing(args.day, args.ours, args.theirs):
            print(line)
        return 0
    missing = unlogged(args.day, args.ours, args.theirs)
    if args.rows:
        with args.ours.open(newline="") as log:
            reader = csv.DictReader(log)
            out = csv.DictWriter(sys.stdout, reader.fieldnames or [], lineterminator="\n")
            out.writerows(
                r
                for r in reader
                if r["day"] == args.day.isoformat() and (r["flow"], r["instrument"]) in missing
            )
        return 0
    for flow, market in missing:
        print(f"{args.day} {flow}: {market}")
    return 0


# When the outside timer asks the runner (docs/steps/loop-off-the-laptop.md), in UTC: the morning at
# 07:30 New York, 11:30 or 12:30 UTC; the evening at 18:30 New York, 22:30 or 23:30 UTC.
MORNING_ASKED = (11, 6)
EVENING_ASKED = (22, 8)


def unstarted(day: date, runs: Sequence[Mapping[str, str]], evening: bool) -> str | None:
    """The run of ``day`` the outside timer asked for and nobody started, if any: none among
    ``runs``, the jobs workflow's runs as ``gh run list --json createdAt,event`` gives them, was
    started on demand in its window. The schedule's runs are not the timer's."""
    hour, hours = EVENING_ASKED if evening else MORNING_ASKED
    start = datetime.combine(day, datetime.min.time(), UTC) + timedelta(hours=hour)
    end = start + timedelta(hours=hours)
    for run in runs:
        created = datetime.fromisoformat(run["createdAt"])
        if run["event"] == "workflow_dispatch" and start <= created < end:
            return None
    which = "evening" if evening else "morning"
    return (
        f"the runner's {which} of {day} was not started: no workflow_dispatch run was created "
        f"from {start:%Y-%m-%d %H:%M} to {end:%Y-%m-%d %H:%M} UTC"
    )


def _unstarted(args: argparse.Namespace) -> int:
    missing = unstarted(args.day, json.loads(args.runs.read_text()), args.evening)
    if missing is not None:
        print(missing)
    return 0


def _score(_args: argparse.Namespace) -> int:
    try:
        rows = study.read_calls(settings.calls_path)
    except ValueError as exc:
        print(f"score: {exc}", file=sys.stderr)
        return 1
    con = db.get_connection()
    db.init_db(con=con)
    print(
        f"{len(rows)} rows in {settings.calls_path}, each call graded on its market's close that "
        "day beside the replay of every stored release"
    )
    baseline = expectations.NASDAQ_CONSENSUS
    for flow in flows.EVENT_FLOWS:
        rule = flow.surprise_rule
        if rule is None or not any(r.flow == flow.cli_name for r in rows):
            continue
        live = study.score_calls(flow, rows, con=con)
        replay = study.confident_links(flow, baseline, con=con)
        signs = dict(rule.expected_sign)
        print()
        print(f"{flow.cli_name}: {rule.combinations[0][0]} against {_source_label(baseline)}")
        for scope, linked in (("live", live.calls), ("replay", replay)):
            print()
            grades = {
                instrument: study.grade([c.call for c in calls], signs[instrument])
                for instrument, calls in linked.items()
            }
            for line in describe_grades(grades, signs, scope):
                print(line)
        print()
        confidence = {
            instrument: study.grade_confidence(calls, rule.noticeable)
            for instrument, calls in live.calls.items()
        }
        for line in describe_confidence(confidence, "live", rule.step):
            print(line)
        for label, notes in (
            ("void", live.void),
            ("pending", live.pending),
            ("waiting", live.waiting),
        ):
            if notes:
                print()
                print(f"{label}: {len(notes)}")
                for note in notes:
                    print(f"  {note}")
    try:
        graded, bad = _read_guesses(con)
    except (OSError, subprocess.CalledProcessError) as exc:
        print(f"score: the guesses cannot be read: {exc}", file=sys.stderr)
        return 1
    for line in describe_guesses(graded, bad, rows, con):
        print(line)
    missed = study.missed_releases(rows, con=con)
    print()
    later = [
        f"{flow.cli_name} since {rule.logged_since}"
        for flow in flows.EVENT_FLOWS
        if (rule := flow.surprise_rule) is not None and rule.logged_since != flows.LOG_SINCE
    ]
    print(
        f"missed: {len(missed)} releases since {flows.LOG_SINCE} with no rows"
        + (f" ({', '.join(later)})" if later else "")
    )
    for note in missed:
        print(f"  {note}")
    return 0


def _band(band: tuple[float, float] | None, unit: str) -> str | None:
    if band is None:
        return None
    low, high = (_move_size(edge, unit, signed=True) for edge in band)
    return f"{low} to {high}"


def _record(replay: Sequence[study.ConfidentCall], before: date) -> dict[str, int]:
    """A link's record as counts on the replay's calls before ``before``: what the popup said."""
    earlier = [c for c in replay if flows.event_date(c.call.event_id) < before]
    return {"right": sum(c.call.right for c in earlier), "calls": len(earlier)}


def _read_guesses(
    con: duckdb.DuckDBPyConnection,
) -> tuple[list[study.GradedGuess], list[str]]:
    """Every guess file on ``main``'s history, graded or voided, and a note for each bad file; a
    failure of git or GitHub raises, so an outage cannot void every guess."""
    guesses, bad = study.read_guesses(study.guess_files(settings.guesses_dir))
    graded = study.score_guesses(
        guesses, lambda sha: study.merged_at(settings.guesses_dir, sha), con=con
    )
    return graded, bad


def guess_rows(
    graded: Sequence[study.GradedGuess],
    rows: Sequence[study.LoggedCall],
    con: duckdb.DuckDBPyConnection,
) -> list[dict[str, str | None]]:
    """Each guess with its state and the machine's row beside it: right or wrong, void or waiting
    as ``score`` grades the row, "no call" for a row without a direction, "not logged" for none."""
    lives: dict[str, study.LiveScore] = {}
    out: list[dict[str, str | None]] = []
    for g in graded:
        guess = g.guess
        row = next(
            (
                r
                for r in rows
                if (r.flow, r.day, r.instrument) == (guess.flow, guess.day, guess.instrument)
            ),
            None,
        )
        if row is None:
            machine = "not logged"
        elif row.direction is None:
            machine = "no call"
        else:
            if row.flow not in lives:
                lives[row.flow] = study.score_calls(flows.flow_named(row.flow), rows, con=con)
            grade = _grade(row, lives[row.flow])[0]
            machine = study.WAITING if grade == "pending" else grade
        out.append(
            {
                "day": guess.day.isoformat(),
                "who": guess.who,
                "event": guess.flow,
                "market": guess.instrument,
                "direction": "up" if guess.direction > 0 else "down",
                "state": g.state,
                "reason": g.reason,
                "machine": machine,
            }
        )
    return out


def handle_counts(graded: Sequence[study.GradedGuess]) -> list[dict[str, object]]:
    """Each handle's record as counts: right out of graded, never a share."""
    counts = []
    for who in sorted({g.guess.who for g in graded}):
        mine = [g for g in graded if g.guess.who == who and g.state in (study.RIGHT, study.WRONG)]
        right = sum(g.state == study.RIGHT for g in mine)
        counts.append({"who": who, "right": right, "graded": len(mine)})
    return counts


def describe_guesses(
    graded: Sequence[study.GradedGuess],
    bad: Sequence[str],
    rows: Sequence[study.LoggedCall],
    con: duckdb.DuckDBPyConnection,
) -> list[str]:
    """``score``'s guesses block: each guess and the machine's row beside it, then each handle's
    count; nothing when there are no guesses. No line starts with ``pending:``, which the evening
    job waits on."""
    if not graded and not bad:
        return []
    lines = ["", f"guesses: {len(graded) + len(bad)}"]
    for g in guess_rows(graded, rows, con):
        state = g["state"] if g["reason"] is None else f"{g['state']}, {g['reason']}"
        lines.append(
            f"  {g['day']} {g['who']} {g['event']} {g['market']} {g['direction']}: {state}; "
            f"machine: {g['machine']}"
        )
    lines += [f"  {note}" for note in bad]
    lines += [f"  {h['who']}: {h['right']} of {h['graded']} right" for h in handle_counts(graded)]
    return lines


def _grade(row: study.LoggedCall, live: study.LiveScore) -> tuple[str, str | None]:
    """A logged row with a direction: right or wrong on its close, else void or pending with
    ``score``'s note on it."""
    for c in live.calls.get(row.instrument, []):
        if flows.event_date(c.call.event_id) == row.day:
            return ("right" if c.call.right else "wrong"), None
    where = f"{row.flow} {row.day}"
    for grade, notes in (
        ("void", live.void),
        ("pending", live.pending),
        ("pending", live.waiting),
    ):
        prefixes = (f"{where}:", f"{where} {row.instrument}:")
        note = next((n for n in notes if n.startswith(prefixes)), None)
        if note is not None:
            return grade, note
    return "pending", None


def scoreboard_data(
    rows: Sequence[study.LoggedCall],
    con: duckdb.DuckDBPyConnection,
    today: date,
    graded: Sequence[study.GradedGuess] = (),
    bad: Sequence[str] = (),
    ahead: list[dict[str, object]] | None = None,
    watch: list[dict[str, object]] | None = None,
    earnings_days: Callable[[date], list[dict[str, str]]] | None = None,
) -> dict[str, object]:
    """The page's numbers: what ``raw-move``, ``surprise`` and ``predict`` print for every flow
    with releases stored, the calls and the guesses as ``score`` grades them, and the chance count
    by each grid."""
    events: list[dict[str, object]] = []
    replays: dict[str, dict[str, list[study.ConfidentCall]]] = {}
    cells = {"raw_move": 0, "surprise": 0, "walk_forward": 0}
    for flow in flows.EVENT_FLOWS:
        stored = flows.stored_events(flow, con=con)
        if not stored:
            continue
        raw = study.measure_raw_moves(flow, con=con)
        cells["raw_move"] += sum(r.overall.verdict != study.TOO_FEW for r in raw.values())
        entry: dict[str, object] = {
            "name": flow.cli_name,
            "label": flow.label,
            "event_type": flow.event_type,
            "country": flow.country,
            "releases": len(stored),
            "first": flows.release_date(stored[0]).isoformat(),
            "last": flows.release_date(stored[-1]).isoformat(),
            "raw_move": {
                instrument: (
                    {"days": r.overall.event_days, "verdict": r.overall.verdict}
                    if r.overall.verdict == study.TOO_FEW
                    else {
                        "days": r.overall.event_days,
                        "median_event": _move_size(r.overall.median_event, r.unit),
                        "median_other": _move_size(r.overall.median_other, r.unit),
                        "ratio": round(r.overall.ratio, 2),
                        "p": round(r.overall.p, 4),
                        "verdict": r.overall.verdict,
                    }
                )
                for instrument, r in raw.items()
            },
            "surprise": None,
            "walk_forward": None,
        }
        rule = flow.surprise_rule
        if rule is not None:
            measure, baseline = rule.combinations[0]
            if _surprises_stored(flow, measure, baseline, con):
                tracking = study.track_surprises(flow, con=con)[(measure, baseline)]
                cells["surprise"] += len(tracking)
                entry["surprise"] = {
                    "measure": measure,
                    "against": _source_label(baseline),
                    "left_out": {
                        market: len(ids)
                        for market, ids in study.shared_by_market(flow, con=con).items()
                        if ids
                    }
                    if rule.alone
                    else {},
                    "links": {
                        instrument: {
                            "expected": _direction(rule.expected_sign[instrument]),
                            "n": t.n,
                            "rank_corr": round(t.rank_corr, 2),
                            "p": round(t.p, 4),
                            "hit_rate": None if t.hit_rate is None else round(t.hit_rate, 2),
                            "hit_n": t.hit_n,
                            "verdict": t.verdict,
                        }
                        for instrument, t in tracking.items()
                    },
                }
            if _surprises_stored(flow, measure, rule.predicted_from, con):
                replay = study.confident_links(flow, rule.predicted_from, con=con)
                replays[flow.cli_name] = replay
                cells["walk_forward"] += len(replay)
                grades = {
                    instrument: study.grade([c.call for c in calls], rule.expected_sign[instrument])
                    for instrument, calls in replay.items()
                }
                entry["walk_forward"] = {
                    "measure": measure,
                    "against": _source_label(rule.predicted_from),
                    "links": {
                        instrument: {
                            "expected": _direction(rule.expected_sign[instrument]),
                            "first": g.first,
                            "predictions": g.predictions,
                            "right": g.right,
                            "p": round(g.p, 4),
                            "always_right": g.always_right,
                            "verdict": g.verdict,
                        }
                        for instrument, g in grades.items()
                    },
                }
        events.append(entry)
    scores = {
        flow.cli_name: study.score_calls(flow, rows, con=con)
        for flow in flows.EVENT_FLOWS
        if flow.surprise_rule is not None and any(r.flow == flow.cli_name for r in rows)
    }
    calls: list[dict[str, object]] = []
    for r in rows:
        flow = flows.flow_named(r.flow)
        call: dict[str, object] = {
            "day": r.day.isoformat(),
            "event": flow.cli_name,
            "label": flow.label,
            "actual": r.actual,
            "market": r.instrument,
            "outcome": r.outcome,
            "direction": None if r.direction is None else _direction(r.direction),
            "record": None,
            "band": _band(r.band, study.MVP_PRICE_SERIES[r.instrument].unit),
            "grade": None,
            "note": None,
        }
        if r.direction is not None:
            call["record"] = _record(replays.get(r.flow, {}).get(r.instrument, []), r.day)
            call["grade"], call["note"] = _grade(r, scores[r.flow])
        calls.append(call)
    missed = [note.split() for note in study.missed_releases(rows, con=con)]
    last_close = study.stored_until(con)
    bars = {
        "raw_move": study.MOVE_P_BAR,
        "surprise": study.TRACK_P_BAR,
        "walk_forward": study.TRACK_P_BAR,
    }
    asked = ask_data(con)
    earnings: dict[str, object] | None = None
    if earnings_days is not None:
        try:
            earnings = earnings_ahead(today, asked["ask"], earnings_days)
        except sources.CalendarError as exc:
            print(f"scoreboard: the earnings calendar: {exc}", file=sys.stderr)
    return {
        "written": today.isoformat(),
        "data_until": None if last_close is None else last_close.isoformat(),
        "markets": list(study.MVP_PRICE_SERIES),
        "rules": {
            "raw_move": _move_rule(),
            "surprise": _track_rule(),
            "walk_forward": _hold_rule(),
        },
        "chance": {
            grid: {"cells": n, "p": bars[grid], "by_chance": round(n * bars[grid], 2)}
            for grid, n in cells.items()
        },
        "events": events,
        "calls": calls,
        "missed": [{"event": name, "day": day} for name, day in missed],
        "guesses": guess_rows(graded, rows, con),
        "bad_guesses": list(bad),
        "handles": handle_counts(graded),
        "ahead": ahead,
        "watch": watch,
        "market_names": market_names(),
        **asked,
        "holds": answers_that_hold(asked["ask"]),
        "earnings_ahead": earnings,
    }


# Step 22, ask the fortune teller (docs/steps/ask-the-fortune-teller.md): each kind of event, in
# the words the page gives it.
ASK_DECISIONS = {
    "fomc": {
        study.CUT: "a Fed rate cut",
        study.HOLD: "the Fed holding its rate",
        study.HIKE: "a Fed rate hike",
    },
    "ecb": {
        study.CUT: "an ECB rate cut",
        study.HOLD: "the ECB holding its rate",
        study.HIKE: "an ECB rate hike",
    },
    "ceo": {study.SCANDAL: "a CEO's conduct in question"},
    "opec": {
        study.OIL_UP: "an OPEC+ decision that sent oil up",
        study.OIL_DOWN: "an OPEC+ decision that sent oil down",
    },
    "boe": {
        study.CUT: "a Bank of England rate cut",
        study.HOLD: "the Bank of England holding its rate",
        study.HIKE: "a Bank of England rate hike",
    },
    "boj": {
        study.CUT: "a Bank of Japan rate cut",
        study.HOLD: "the Bank of Japan holding its rate",
        study.HIKE: "a Bank of Japan rate hike",
    },
    "boc": {
        study.CUT: "a Bank of Canada rate cut",
        study.HOLD: "the Bank of Canada holding its rate",
        study.HIKE: "a Bank of Canada rate hike",
    },
    "snb": {
        study.CUT: "an SNB rate cut",
        study.HOLD: "the SNB holding its rate",
        study.HIKE: "an SNB rate hike",
    },
    "war": {study.VIOLENT_ACT: "a violent act setting off an international crisis"},
    "crypto": {study.HACK: "a crypto hack of $100 million or more"},
    "weather": {study.LANDFALL: "a US hurricane landfall"},
    "flood": {study.FLOOD: "a billion-dollar US flood"},
    "earnings500": {
        study.ABOVE: "an S&P 500 company's earnings above the consensus",
        study.AS_EXPECTED: "an S&P 500 company's earnings in line with the consensus",
        study.BELOW: "an S&P 500 company's earnings below the consensus",
    },
    "additions": {study.ADDED: "a company announced as joining the S&P 500"},
    "splits": {
        "alone": "a stock split announced alone",
        "with a report": "a stock split announced with an earnings report",
    },
    "earnings": {
        study.ABOVE: "a Dow company's earnings above the consensus",
        study.AS_EXPECTED: "a Dow company's earnings in line with the consensus",
        study.BELOW: "a Dow company's earnings below the consensus",
    },
}
# Brent's day after an OPEC+ decision is how its kind is read (docs/steps/ask-phase-5.md).
# A cell the placebo marks (docs/steps/ask-earnings.md).
PERIOD_WORDS = (
    "With each event moved ten closes or a span away, the same answer comes: it reads as the "
    "period, not the event."
)
# A release on a fixed weekday lands on that weekday again when moved (what-follows-jobs.md).
WEEKDAY_PERIOD_WORDS = (
    "With each event moved ten closes or a span away, the same answer comes: it reads as the "
    "period or the weekday, not the event."
)
WEEKDAY_FLOWS = ("nfp", "claims")


ASK_RELEASES = {
    "nfp": "a jobs report",
    "retail": "a retail sales release",
    "cpi": "a CPI release",
    "claims": "a jobless claims report",
    "cacpi": "a Canadian CPI release",
    "chcpi": "a Swiss CPI release",
    "ppi": "a US producer price release",
    "housing": "a US housing starts release",
    "durable": "a US durable goods release",
    "jolts": "a US job openings release",
    "umich": "a Michigan consumer sentiment release",
    "cncpi": "a Chinese CPI release",
    "cnpmi": "a Chinese factory survey",
    "cnip": "a Chinese industrial output release",
    "cntrade": "a Chinese trade release",
}
ASK_SURPRISE = {
    study.ABOVE: "above the consensus",
    study.AS_EXPECTED: "as expected",
    study.BELOW: "below the consensus",
}
# OPEC's spans start once oil's price has closed, which tells its kind (step 57, R3).
OPEC_ASK_SPANS = {
    "day": "over the next day, counted from when oil's price closed",
    "week": "over the next week, counted from when oil's price closed",
    "month": "over the next month, counted from when oil's price closed",
}
ASK_SPANS = {
    "day": "on the day",
    "week": "over the next week",
    "month": "over the next month",
    "quarter": "over the next quarter",
    "year": "over the next year",
}


def market_names() -> dict[str, str]:
    """Each market's name from data/seed/instruments.csv, the CEO kind's in words; a market not
    there keeps its symbol."""
    with (settings.seed_dir / "instruments.csv").open(newline="") as f:
        names = {row["symbol"]: row["name"] for row in csv.DictReader(f)}
    names[study.EXCESS_MARKET] = "the company against the S&P 500"
    return names


def ask_kind(name: str, kind: str) -> str:
    """A kind of event as the page names it: "a jobs report above the consensus"."""
    if name in ASK_DECISIONS:
        return ASK_DECISIONS[name][kind]
    return f"{ASK_RELEASES[name]} {ASK_SURPRISE[kind]}"


def _counts(up: int, same: int, down: int) -> str:
    return f"up {up}, about the same {same}, down {down}, of {up + same + down}"


def ask_say(
    name: str, kind: str, span: str, market: str, f: study.Follow, market_name: str | None = None
) -> str:
    """One cell in plain words: the events' counts, the base's counts, the answer and its replay;
    counts only, never a percentage."""
    counts = [f.counts[o] for o in study.OUTCOMES]
    shown = market if market_name is None else market_name
    when = OPEC_ASK_SPANS[span] if name == flows.OPEC_FLOW.cli_name else ASK_SPANS[span]
    words = [f"After {ask_kind(name, kind)}, {shown} {when}: {_counts(*counts)}."]
    if f.base is not None and f.base.n:
        base = [round(f.base.rates[o] * f.base.n) for o in study.OUTCOMES]
        every = "On every day" if span == "day" else f"Over every {span}"
        words.append(f"{every} of its history: {_counts(*base)}.")
    elif f.base is not None:
        words.append(
            "Its base is each company's own past two years, averaged, so it has no single count."
        )
    n = sum(counts)
    if f.answer == study.TOO_FEW:
        words.append(f"Too few events to answer: {n}, against the {study.MIN_EVENT_DAYS} it needs.")
    else:
        words.append(f"Answer: {f.answer}.")
    if f.graded == 0:
        words.append("Not replayed.")
    elif f.verdict == study.HOLDS:
        words.append(f"Replayed, it held: right {f.right} of {f.graded}.")
    elif f.verdict == study.DOESNT_HOLD:
        words.append(f"Replayed, it did not hold: right {f.right} of {f.graded}.")
    else:
        words.append(f"Too few replayed to judge: right {f.right} of {f.graded}.")
    if f.by_cycle is not None:
        words.append(
            f"Counting each rate cycle once: {f.by_cycle[1]}, from {f.by_cycle[0]} cycles."
        )
    if f.period:
        words.append(WEEKDAY_PERIOD_WORDS if name in WEEKDAY_FLOWS else PERIOD_WORDS)
    return " ".join(words)


def ask_cell(
    name: str, kind: str, span: str, market: str, f: study.Follow, names: Mapping[str, str]
) -> dict[str, object]:
    """One cell's numbers, as ``follows`` prints them, and its sentence."""
    base = f.base
    return {
        "kind": kind,
        "span": span,
        "market": market,
        "market_name": names.get(market, market),
        "up": f.counts[study.UP],
        "same": f.counts[study.SAME],
        "down": f.counts[study.DOWN],
        "base_up": None if base is None else round(base.rates[study.UP], 4),
        "base_same": None if base is None else round(base.rates[study.SAME], 4),
        "base_down": None if base is None else round(base.rates[study.DOWN], 4),
        "base_n": None if base is None else base.n,
        "answer": f.answer,
        "graded": f.graded,
        "right": f.right,
        "verdict": f.verdict,
        "cycles": None if f.by_cycle is None else list(f.by_cycle),
        "period": f.period,
        "say": ask_say(name, kind, span, market, f, names.get(market, market)),
    }


# Step 45 (docs/steps/sp500-on-the-page.md): the S&P 500's kinds need its members' closes, which
# only a copy of the store holds, and `follows` on them takes most of an hour; their *ask* is
# measured once there and frozen here, shown with the day it was measured.
SP500_FLOWS = ("earnings500", "additions", "splits")
SP500_ASK = settings.seed_dir / "ask_sp500.json"


def ask_data(con: duckdb.DuckDBPyConnection) -> dict[str, list[dict[str, object]]]:
    """The page's *ask*: for each flow ``follows`` measures, its kinds and every cell, the Fed's
    with the quarter and the year; and each flow that cannot be computed, with the reason."""
    ask: list[dict[str, object]] = []
    left_out: list[dict[str, object]] = []
    names = market_names()
    for name, noun in FOLLOWS_NOUNS.items():
        if name in SP500_FLOWS:
            continue  # measured on a copy of the store, frozen in SP500_ASK (step 45)
        try:
            ask.append(ask_entry(name, noun, con, names))
        except FollowsUnavailable as exc:
            left_out.append({"name": name, "noun": noun, "reason": str(exc)})
    if SP500_ASK.exists():
        frozen = json.loads(SP500_ASK.read_text())
        ask += [{**entry, "measured": frozen["measured"]} for entry in frozen["ask"]]
    return {"ask": ask, "ask_left_out": left_out}


def ask_entry(
    name: str, noun: str, con: duckdb.DuckDBPyConnection, names: Mapping[str, str]
) -> dict[str, object]:
    """One flow's *ask*: its kinds with their counts, its first and last day, and every cell."""
    f = follows_cells(name, con)
    cells = list(f.cells)
    if name == "fomc":
        cells += follows_cells(name, con, long=True).cells
    counted = [f.kinds[e.event_id] for e in f.events if e.event_id in f.kinds]
    latest = f.events[-1]
    asked = [ask_cell(name, *cell, names) for cell in cells]
    for c in asked:
        series = study.MVP_PRICE_SERIES.get(str(c["market"]))
        if c["kind"] == f.kinds.get(latest.event_id) and series and c["span"] in study.SPANS:
            first = study.first_reaction_day(latest, series)
            c["open_until"] = _weekdays_after(first, study.SPANS[str(c["span"])] - 1).isoformat()
    return {
        "name": name,
        "noun": noun,
        "kinds": [
            {"kind": k, "label": ask_kind(name, k), "events": counted.count(k)} for k in f.order
        ],
        "first": flows.release_date(f.events[0]).isoformat(),
        "last": flows.release_date(f.events[-1]).isoformat(),
        "latest": {
            "day": flows.release_date(latest).isoformat(),
            "kind": f.kinds.get(latest.event_id),
        },
        "cells": asked,
    }


def _weekdays_after(day: date, count: int) -> date:
    """The weekday ``count`` weekdays after ``day``; holidays are not known here."""
    while count:
        day += timedelta(days=1)
        count -= day.weekday() < 5
    return day


# The week ahead (docs/steps/week-ahead.md): the releases `live` calls in the next seven days.
AHEAD_DAYS = 7


def week_ahead(
    con: duckdb.DuckDBPyConnection, today: date, cache_dir: Path
) -> list[dict[str, object]]:
    """Each release `live` calls from the day after ``today`` to ``AHEAD_DAYS`` after it, oldest
    first: its consensus, the thresholds either side, and what each signed link would call for a
    noticeable surprise, with its replay record; every link silent on a shared day."""
    ahead = []
    for flow in flows.EVENT_FLOWS:
        rule = flow.surprise_rule
        if rule is None or not flows.called_live(flow):
            continue
        measure = rule.combinations[0][0]
        upcoming = expectations.next_consensus(measure, today + timedelta(days=1), cache_dir)
        if upcoming is None or upcoming.day > today + timedelta(days=AHEAD_DAYS):
            continue
        consensus = upcoming.tradingview if upcoming.nasdaq is None else upcoming.nasdaq
        shared = (
            expectations.other_releases(
                [m for m, _ in rule.combinations],
                upcoming.day,
                cache_dir,
                lesser=_lesser_measures(),
            )
            if rule.alone
            else []
        )
        replay = study.confident_links(
            flow, rule.predicted_from, con, next_surprise=rule.noticeable
        )
        links: dict[str, dict[str, object]] = {}
        for instrument, made in replay.items():
            sign = rule.expected_sign[instrument]
            calls = made[:-1] if made and made[-1].call.event_id == study.NEXT_RELEASE else made
            g = study.grade([c.call for c in calls], sign)
            calling = not shared and len(calls) < len(made)
            links[instrument] = {
                "above": _direction(made[-1].call.direction) if calling else None,
                "below": _direction(-made[-1].call.direction) if calling else None,
                "right": g.right,
                "predictions": g.predictions,
                "always_right": g.always_right,
                "verdict": g.verdict,
            }
        ahead.append(
            {
                "day": upcoming.day.isoformat(),
                "time": f"{flows.RELEASE_TIME:%H:%M}",
                "event": flow.cli_name,
                "label": flow.label,
                "measure": measure,
                "consensus": consensus,
                "consensus_from": "TradingView" if upcoming.nasdaq is None else "Nasdaq",
                "below": round(consensus - rule.noticeable, 9),
                "above": round(consensus + rule.noticeable, 9),
                "step": rule.step,
                "shared": shared,
                "links": links,
            }
        )
    return sorted(ahead, key=lambda release: str(release["day"]))


# Step 44, a page a stranger reads (docs/steps/readers.md): the answers that hold first, and the
# Dow's reports of the next seven weekdays with what followed each kind.
EARNINGS_WORDS = {
    "above": "If it beats",
    "as expected": "If it is in line",
    "below": "If it misses",
}
EARNINGS_TIMES = {"time-pre-market": "before the open", "time-after-hours": "after the close"}


def _answered(cell: Mapping[str, object]) -> bool:
    return cell["verdict"] == "holds" and not cell["period"]


def answers_that_hold(ask: Sequence[Mapping[str, object]]) -> list[dict[str, str]]:
    """Every cell that holds, less those read as the period, in *Ask*'s order
    of flows, kinds and cells; each its sentence and the kind it opens."""
    held = []
    for flow in ask:
        kinds = flow["kinds"]
        cells = flow["cells"]
        assert isinstance(kinds, list) and isinstance(cells, list)
        order = [k["kind"] for k in kinds]
        for c in sorted(filter(_answered, cells), key=lambda c: order.index(c["kind"])):
            held.append({"flow": str(flow["name"]), "kind": c["kind"], "say": c["say"]})
    return held


def earnings_line(kind: str, cell: Mapping[str, object] | None) -> str:
    """One kind's line for a report ahead: a direction only from a cell that holds."""
    word = EARNINGS_WORDS[kind]
    if cell is None:
        return f"{word}: not measured."
    if _answered(cell):
        return f"{word}: {cell['answer']}, right {cell['right']} of {cell['graded']} replayed."
    if cell["verdict"] == "holds" and cell["period"]:
        return f"{word}: it reads as the period, not the report."
    if cell["verdict"] == "too few":
        return f"{word}: too few to say."
    return f"{word}: did not hold."


def sp500_members(day: date) -> set[str]:
    """The S&P 500's members on ``day`` by data/seed/sp500.csv's dated changes."""
    members: set[str] = set()
    with (settings.seed_dir / "sp500.csv").open(newline="") as f:
        for row in csv.DictReader(f):
            if date.fromisoformat(row["day"]) <= day:
                (members.add if row["change"] == "in" else members.discard)(row["ticker"])
    return members


def _dollars(text: str) -> float:
    try:
        return float(text.replace("$", "").replace(",", ""))
    except ValueError:
        return 0.0


def earnings_ahead(
    today: date,
    ask: Sequence[Mapping[str, object]],
    fetch: Callable[[date], list[dict[str, str]]],
) -> dict[str, object]:
    """The S&P 500 earnings kinds' lines, from *Ask*'s day cells against the index, and each
    member's report Nasdaq lists in the ``AHEAD_DAYS`` weekdays after ``today``, by day."""
    group = next((f for f in ask if f["name"] == "earnings500"), None)
    cells: dict[object, Mapping[str, object]] = {}
    if group is not None:
        listed = group["cells"]
        assert isinstance(listed, list)
        cells = {
            c["kind"]: c
            for c in listed
            if c["span"] == "day" and c["market"] == study.EXCESS_MARKET
        }
    days: list[dict[str, object]] = []
    day, counted = today, 0
    while counted < AHEAD_DAYS:
        day += timedelta(days=1)
        if day.weekday() >= 5:
            continue
        counted += 1
        members = sp500_members(day)
        reports = [
            {
                "symbol": r["symbol"],
                "name": r["name"],
                "time": EARNINGS_TIMES.get(r["time"], "time not given"),
                "cap": _dollars(r.get("marketCap", "")),
            }
            for r in fetch(day)
            if r["symbol"].replace("/", "-").replace(".", "-") in members
        ]
        if reports:
            days.append({"day": day.isoformat(), "reports": reports})
    return {"lines": [earnings_line(k, cells.get(k)) for k in EARNINGS_WORDS], "days": days}


# Step 47, the predictions page (docs/steps/predicts.md), in words a reader without financial
# training follows (amended 2026-11-21): no code, no term unexplained, counts and never a
# probability. Since 2026-11-22 it states forecasts only (step 48), no if-then cards.
PLAIN_MARKETS = {
    "SPY / ES": "the US stock market",
    "COMP": "US tech stocks",
    "GC / XAU": "the price of gold",
    "BRN": "the price of oil",
    "UGA": "US gasoline prices",
    "UNG": "US natural gas prices",
    "DXY": "the US dollar",
    "EURUSD": "the euro against the dollar",
    "GBPUSD": "the British pound against the dollar",
    "USDJPY": "the dollar against the Japanese yen",
    "USDCAD": "the dollar against the Canadian dollar",
    "USDCNY": "the dollar against the Chinese yuan",
    "USDCHF": "the dollar against the Swiss franc",
    "UST10Y / ZN": "the interest the US government pays to borrow money for 10 years",
    "UST5Y / ZF": "the interest the US government pays to borrow money for 5 years",
    "UST2Y / ZT": "the interest the US government pays to borrow money for 2 years",
    "T5YIE": "the inflation investors expect over the next 5 years",
    "VIX": "the stock market's fear gauge",
    "XLE": "US energy company stocks",
    "XLU": "US power and water company stocks",
    "ITB": "US homebuilder stocks",
    "ITA": "US defence company stocks",
    "TSX": "the Canadian stock market",
    "SHCOMP": "the Chinese stock market",
    "SMI": "the Swiss stock market",
    "BTC": "the price of bitcoin",
    "ETH": "the price of ether",
}
# Step 48, stated forecasts (docs/steps/stated-forecasts.md): what will happen, from a market's
# own long run where it holds, and after news that has landed where its cell holds; each kept once
# in forecasts.csv and graded when its span ends.
STATED_MAX = 3
# The front page shows one card per area (the owner, 2026-11-22, docs/steps/predicts.md).
AREAS = {
    **dict.fromkeys(
        ("SPY / ES", "COMP", "VIX", "DAX", "SX5E", "UKX", "SXXP", "NKY", "ITA", "XLE", "XLU"),
        "stocks",
    ),
    **dict.fromkeys(("ITB", "COIN", "ALL", "TSX", "SHCOMP", "SMI"), "stocks"),
    **dict.fromkeys(
        ("UST10Y / ZN", "UST5Y / ZF", "UST2Y / ZT", "T5YIE"), "interest rates and inflation"
    ),
    **dict.fromkeys(
        ("DXY", "EURUSD", "GBPUSD", "USDJPY", "USDCAD", "USDCNY", "USDCHF"),
        "currencies",
    ),
    **dict.fromkeys(("BRN", "UGA", "UNG"), "energy"),
    "GC / XAU": "gold",
    **dict.fromkeys(("CORN", "WEAT", "SOYB", "KC"), "food"),
    **dict.fromkeys(("BTC", "ETH"), "crypto"),
    "US home prices": "homes",
}


def one_per_area[T](
    items: Sequence[T], market: Callable[[T], str], taken: Iterable[str]
) -> list[T]:
    """The first item of each area not in ``taken``, in order; a market with no area is its own."""
    seen, out = set(taken), []
    for item in items:
        area = AREAS.get(market(item), market(item))
        if area not in seen:
            seen.add(area)
            out.append(item)
    return out


FORECAST_FIELDS = (
    "stated",
    "kind",
    "market",
    "span",
    "direction",
    "first",
    "last",
    "event",
    "grade",
)


def _plain_month(iso: str) -> str:
    return date.fromisoformat(iso).strftime("%B %Y")


def _months_after(day: date, months: int) -> date:
    total = day.year * 12 + day.month - 1 + months
    return date(total // 12, total % 12 + 1, 1)


def stated(
    data: Mapping[str, object], today: date, kept: Sequence[Mapping[str, str]] = ()
) -> list[dict[str, object]]:
    """The forecasts the page states on ``today``'s evening, after-news ones first, then one long
    run per market at its shortest span that holds; ``STATED_MAX`` at most. Each carries the row
    ``forecasts.csv`` would keep for it under ``row``; a long run still open in ``kept`` is shown
    as it was kept."""
    out: list[dict[str, object]] = []
    ask = data.get("ask") or []
    assert isinstance(ask, list)
    for f in ask:
        latest = f.get("latest") or {}
        for c in filter(_answered, f["cells"]):
            until = c.get("open_until")
            if until is None or c["span"] == "day" or until < today.isoformat():
                continue
            out.append(
                {
                    "stated": True,
                    "shape": "news",
                    "market": c["market"],
                    "day": None,
                    "until": until,
                    "made": today.isoformat(),
                    "direction": c["answer"],
                    "right": c["right"],
                    "called": c["graded"],
                    "unit": "cases",
                    "link": f"#ask/{f['name']}/{c['kind']}",
                    "row": {
                        "kind": "after news",
                        "market": c["market"],
                        "span": c["span"],
                        "direction": c["answer"],
                        "first": latest["day"],
                        "last": until,
                        "event": f"{f['name']} {latest['day']}",
                    },
                }
            )
    runs = data.get("forecasts") or []
    assert isinstance(runs, list)
    seen: set[str] = set()
    for r in runs:
        if r["verdict"] != "holds" or r["now"] is None or r["market"] in seen:
            continue
        seen.add(r["market"])
        held = [
            k
            for k in kept
            if (k["kind"], k["market"], k["span"]) == ("long run", r["market"], r["span"])
            and k["last"] >= today.isoformat()
        ]
        direction = held[-1]["direction"] if held else str(r["now"])
        if r["market"] == HOME:
            home_latest = date.fromisoformat(str(r["latest"]))
            first, last = _months_after(home_latest, 1), _months_after(home_latest, 12)
            if held:
                last = date.fromisoformat(held[-1]["last"])
                first, home_latest = date.fromisoformat(held[-1]["first"]), _months_after(last, -12)
            shape, base = "home", home_latest
        else:
            length = study.LONG_RUN_SPANS[r["span"]]
            first, last = _weekdays_after(today, 1), _weekdays_after(today, length)
            if held:
                first, last = (
                    date.fromisoformat(held[-1]["first"]),
                    date.fromisoformat(held[-1]["last"]),
                )
            base = first - timedelta(days=1)
            while base.weekday() >= 5:
                base -= timedelta(days=1)
            shape = "run"
        stated_on = held[-1]["stated"] if held else today.isoformat()
        out.append(
            {
                "stated": True,
                "shape": shape,
                "market": r["market"],
                "day": None,
                "made": stated_on,
                "until": last.isoformat(),
                "base": base.isoformat(),
                "direction": direction,
                "right": r["right"],
                "called": r["called"],
                "unit": r["span"],
                "link": "",
                "row": {
                    "kind": "long run",
                    "market": r["market"],
                    "span": r["span"],
                    "direction": direction,
                    "first": first.isoformat(),
                    "last": last.isoformat(),
                    "event": "",
                },
            }
        )
    return one_per_area(out, lambda t: str(t["market"]), ())[:STATED_MAX]


def basket(
    runs: Sequence[Mapping[str, object]],
    kept: Sequence[Mapping[str, str]],
    today: date,
    meta: Mapping[str, Mapping[str, object]] | None = None,
) -> list[dict[str, object]]:
    """Step 65 (docs/steps/food-basket.md): a line per food basket item in ``runs``, its latest
    month and its record; an item that holds carries, under ``row``, the forecast ``basket.csv``
    keeps for the 12 months after its latest month, or the one still open in ``kept``."""
    lines: list[dict[str, object]] = []
    for r in runs:
        latest = date.fromisoformat(str(r["latest"]))
        line: dict[str, object] = {
            k: r[k] for k in ("market", "verdict", "now", "up", "down", "right", "called", "first")
        }
        line["latest"] = latest.isoformat()
        line["price"] = r.get("price")
        line.update((meta or {}).get(str(r["market"]), {}))
        held = [k for k in kept if k["market"] == r["market"] and k["last"] >= today.isoformat()]
        if r["verdict"] == "holds" and r["now"] is not None and line.get("joined", True):
            first, last = _months_after(latest, 1), _months_after(latest, 12)
            direction = str(r["now"])
            if held:
                first, last = (
                    date.fromisoformat(held[-1]["first"]),
                    date.fromisoformat(held[-1]["last"]),
                )
                direction = held[-1]["direction"]
            line["row"] = {
                "kind": "long run",
                "market": r["market"],
                "span": "year",
                "direction": direction,
                "first": first.isoformat(),
                "last": last.isoformat(),
                "event": "",
            }
        line.update(basket_parts(line))
        for english in ("example", "joined_by", "join"):
            line.pop(english, None)
        lines.append(line)
    return lines


def basket_words(line: Mapping[str, object]) -> str:
    """Step 65's line for one food basket item in plain English: its latest price, and its
    forecast over the year with its record, or why it has none."""
    return line_words("en", basket_parts(line))


def _fixed_arg(value: float, digits: int) -> dict[str, object]:
    """``value`` as an f-string with ``digits`` decimals shows it, so the page cannot round a tie
    the other way."""
    return {"n": float(f"{value:.{digits}f}"), "digits": digits}


def _month_arg(iso: str) -> dict[str, str]:
    return {"month": iso[:7]}


def basket_parts(line: Mapping[str, object]) -> dict[str, object]:
    """Step 96, row 3c: a food basket line as a name and keyed parts (``line_words``): its latest
    figure, then its forecast with its record, or why it has none, then how often it rose."""
    market = str(line["market"])
    latest = str(line["latest"])
    price, change = line.get("price"), line.get("change")
    index = market.endswith(("(CPI)", "(RPI)"))
    month = _month_arg(latest)
    out: dict[str, object] = {"name": f"food.{market}"}
    says: list[list[object]] = []
    if line.get("example"):
        says.append(
            [
                "basket.example",
                {
                    "product": {"key": f"food.example.{line['example']}"},
                    "price": _fixed_arg(float(str(line["example_price"])), 2),
                    "month": _month_arg(str(line["example_month"])),
                },
            ]
        )
    elif change is not None:
        pct = float(str(change))
        to = _month_arg(str(line.get("change_month") or latest))
        way = "up" if pct > 0 else "down" if pct < 0 else "unchanged"
        args: dict[str, object] = {"month": to}
        if pct:
            args["size"] = _fixed_arg(abs(pct), 1)
        says.append([f"basket.change.{way}", args])
        if line.get("change_month"):
            gap = date.fromisoformat(latest)
            before = gap.replace(year=gap.year - 1).isoformat()
            says.append(["basket.gap", {"month": month, "before": _month_arg(before)}])
    elif price is None:
        out["after"] = "lines.stop"
    elif index:
        says.append(["basket.index", {"n": _fixed_arg(float(str(price)), 1), "month": month}])
    elif line.get("currency") == "£":
        pounds = _fixed_arg(float(str(price)) / 100, 2)
        own_last = str(line.get("own_last") or latest)
        if line.get("joined") and own_last < latest:
            says.append(
                [
                    "basket.pound_carried",
                    {
                        "price": pounds,
                        "month": month,
                        "from": _month_arg(own_last),
                        "index": {"key": f"food.ons.{line['joined_by']}"},
                    },
                ]
            )
        else:
            says.append(["basket.pound", {"price": pounds, "month": month}])
    else:
        says.append(["basket.dollar", {"price": _fixed_arg(float(str(price)), 2), "month": month}])
    up, down = int(str(line["up"])), int(str(line["down"]))
    right, called = int(str(line["right"])), int(str(line["called"]))
    abroad = market.startswith((study.CANADA, study.GERMANY, study.SWISS, study.CHINA))
    its = "index" if index else "prices" if abroad else "price"
    rose: list[object] = [f"basket.rose.{its}", {"up": up, "years": up + down}]
    out["says"] = says
    if line.get("joined") is False and market.startswith(study.GERMANY):
        says += [["basket.no.de_stopped", {}], rose]
        return out
    if line.get("joined") is False and market.startswith(study.SWISS):
        why = "ch_unread" if line.get("unanswered") else "ch_stopped"
        says += [[f"basket.no.{why}", {"month": _month_arg(str(line["own_last"]))}], rose]
        return out
    if line.get("joined") is False:
        says += [["basket.no.ons_stopped", {"month": month}], rose]
        return out
    row = line.get("row")
    if isinstance(row, dict):
        last = date.fromisoformat(str(row["last"]))
        up_way = row["direction"] == "up"
        more = ("higher" if up_way else "lower") if index else ("more" if up_way else "less")
        says += [
            [
                f"basket.likely.{more}",
                {
                    "month": _month_arg(last.isoformat()),
                    "before": _month_arg(_months_after(last, -12).isoformat()),
                },
            ],
            ["basket.record", {"called": called, "right": right, "wrong": called - right}],
            rose,
        ]
        if up_way:
            says.append(["basket.usual", {}])
        return out
    if line["verdict"] == "too few":
        says.append(
            ["basket.no.too_few", {"called": called}] if called else ["basket.no.none_yet", {}]
        )
    else:
        says.append(
            ["basket.no.not_often", {"called": called, "right": right, "wrong": called - right}]
        )
    says.append(rose)
    return out


def keep_forecasts(
    rows: list[dict[str, str]], told: Sequence[Mapping[str, object]], today: date
) -> list[dict[str, str]]:
    """``rows`` with each forecast in ``told`` added once: a long run only when its span starts
    after every kept row of its market and span has ended, an after-news one once per event,
    market and span."""
    kept = list(rows)
    for t in told:
        new = t["row"]
        assert isinstance(new, dict)
        same = [
            r
            for r in kept
            if (r["kind"], r["market"], r["span"]) == (new["kind"], new["market"], new["span"])
        ]
        if new["kind"] == "long run" and any(r["last"] >= new["first"] for r in same):
            continue
        if new["kind"] == "after news" and any(r["event"] == new["event"] for r in same):
            continue
        kept.append(
            {"stated": today.isoformat(), **{k: str(v) for k, v in new.items()}, "grade": ""}
        )
    return kept


def grade_forecasts(
    rows: list[dict[str, str]], closes: Callable[[str], Sequence[sources.DailyClosingPrice]]
) -> list[dict[str, str]]:
    """Each ungraded row whose last day has a close: *came true* if the close of its last day is
    beyond the last close before its first day in its direction, else *did not*."""
    graded = []
    for r in rows:
        if not r["grade"]:
            series = closes(r["market"])
            first, last = date.fromisoformat(r["first"]), date.fromisoformat(r["last"])
            before = [c for c in series if c.day < first]
            upto = [c for c in series if c.day <= last]
            if before and series and series[-1].day >= last:
                move = upto[-1].price - before[-1].price
                right = move > 0 if r["direction"] == "up" else move < 0
                r = {**r, "grade": "came true" if right else "did not"}
        graded.append(r)
    return graded


def forecast_tally(rows: Sequence[Mapping[str, str]]) -> dict[str, int]:
    grades = [r["grade"] for r in rows]
    return {
        "came_true": grades.count("came true"),
        "did_not": grades.count("did not"),
        "open": grades.count(""),
    }


def week_watch(today: date, cache_dir: Path) -> list[dict[str, object]]:
    """Each scheduled event `live` does not call, from the day after ``today`` to ``AHEAD_DAYS``
    after it, oldest first, at its New York time (docs/steps/watch-ahead.md)."""
    start, end = today + timedelta(days=1), today + timedelta(days=AHEAD_DAYS)
    watch = []
    for flow in flows.EVENT_FLOWS:
        if flows.called_live(flow) or not isinstance(
            flow, flows.FedFlow | flows.EcbFlow | flows.StatementFlow | flows.TradingViewFlow
        ):
            continue
        for at, title in flow.scheduled(cache_dir, start, end):
            local = at.astimezone(sources.NEW_YORK)
            if not start <= local.date() <= end:
                continue
            watch.append(
                {
                    "day": local.date().isoformat(),
                    "time": f"{local:%H:%M}",
                    "event": flow.cli_name,
                    "label": flow.label,
                    "title": title,
                    "lesser": flow.lesser,
                }
            )
    return sorted(watch, key=lambda event: (str(event["day"]), str(event["time"])))


SCOREBOARD_DATA_MARK = "__SCOREBOARD_DATA__"
PREDICTS_DATA_MARK = "__PREDICTS_DATA__"
CATALOGS_MARK = "__CATALOGS__"
# Step 96 (docs/steps/languages.md): the page's languages, each a catalog of its words.
LANGUAGES = ("en", "fr", "de", "it", "es", "nl", "zh-Hans", "ja", "uk")


def catalogs() -> dict[str, dict[str, object]]:
    """Every language's catalog, from ``catalog/<code>.json``; a language with none is left out."""
    folder = files("fortuneteller").joinpath("catalog")
    return {
        code: json.loads(folder.joinpath(f"{code}.json").read_text())
        for code in LANGUAGES
        if folder.joinpath(f"{code}.json").is_file()
    }


def num(lang: str, n: float, digits: int | None = None) -> str:
    """The page's ``num``: ``n`` in ``lang``'s way, with ``digits`` fixed fraction digits or up to
    three, ties rounded away from zero as ``Intl`` rounds them. Babel lacks CLDR's minimum grouping
    digits, so ``MIN_GROUPING`` gives them: Spanish and Italian group no four-digit number."""
    from copy import copy
    from decimal import ROUND_HALF_UP, Decimal, localcontext

    from babel import Locale

    where = Locale.parse({"en": "en_US", "zh-Hans": "zh_Hans"}.get(lang, lang))
    pattern = copy(where.decimal_formats[None])
    if digits is not None:
        pattern.frac_prec = (digits, digits)
    grouped = abs(n) >= 10 ** (2 + MIN_GROUPING.get(lang, 1))
    with localcontext() as context:
        context.rounding = ROUND_HALF_UP
        return str(pattern.apply(Decimal(repr(n)), where, group_separator=grouped))


MIN_GROUPING = {"es": 2, "it": 2}


def say(lang: str, key: str, **args: object) -> str:
    """The page's ``say`` in Python: ``key``'s message in ``lang`` (else English) with ICU
    MessageFormat's {name}, plural (with #, by Babel's plural rules) and select filled in."""
    from babel import Locale

    words = CATALOGS_CACHE or catalogs()
    if not CATALOGS_CACHE:
        CATALOGS_CACHE.update(words)
    msg = words.get(lang, {}).get(key, words["en"].get(key))
    if msg is None:
        return key
    text, i = str(msg), 0
    plural = Locale.parse({"en": "en_US", "zh-Hans": "zh_Hans"}.get(lang, lang)).plural_form

    def value(v: object) -> str:
        if isinstance(v, (int, float)) and not isinstance(v, bool):
            return num(lang, v)
        return "" if v is None else str(v)

    def parse(hash_: str | None) -> str:
        nonlocal i
        out = ""
        while i < len(text):
            c = text[i]
            if c == "}":
                return out
            if c == "#" and hash_ is not None:
                out += hash_
                i += 1
                continue
            if c != "{":
                out += c
                i += 1
                continue
            i += 1
            name = ""
            while text[i] not in ",}":
                name += text[i]
                i += 1
            name = name.strip()
            if text[i] == "}":
                i += 1
                out += value(args.get(name))
                continue
            i += 1
            kind = ""
            while text[i] != ",":
                kind += text[i]
                i += 1
            kind = kind.strip()
            i += 1
            v = args.get(name)
            options: dict[str, str] = {}
            while True:
                while text[i] == " ":
                    i += 1
                if text[i] == "}":
                    i += 1
                    break
                option = ""
                while text[i] not in "{ ":
                    option += text[i]
                    i += 1
                while text[i] == " ":
                    i += 1
                i += 1
                options[option] = parse(value(v) if kind == "plural" else hash_)
                i += 1
            if kind == "plural":
                exact = f"={v}"
                pick = options.get(exact, options.get(plural(v), options.get("other")))  # type: ignore[arg-type]
            else:
                pick = options.get(str(v), options.get("other"))
            out += pick or ""
        return out

    return parse(None)


CATALOGS_CACHE: dict[str, dict[str, object]] = {}
CHARTS_SLOT = '<div id="charts"></div>'


def predicts_page(told: Mapping[str, object]) -> str:
    """The page with ``told`` as its data. The day-by-day charts, our own markup, are written into
    their slot here rather than read from the data in the browser: CodeQL refuses any text the
    page itself turns into HTML (js/xss-through-dom), and the evening's pages wait on it."""
    charts = str(told.get("charts") or "")
    data = {k: v for k, v in told.items() if k != "charts"}
    shown = json.dumps(data, ensure_ascii=False).replace("<", "\\u003c")
    page = predicts_template()
    assert CHARTS_SLOT in page
    return page.replace(PREDICTS_DATA_MARK, shown).replace(
        CHARTS_SLOT, CHARTS_SLOT.replace("></div>", f">{charts}</div>")
    )


def predicts_template() -> str:
    """The page's template with every catalog filled in, its data still to come."""
    words = json.dumps(catalogs(), ensure_ascii=False).replace("<", "\\u003c")
    return (
        files("fortuneteller")
        .joinpath("predicts.html")
        .read_text()
        .replace(CATALOGS_MARK, words)
        .replace("__FONTS__", "fonts/")
        .replace("__LOGO__", logo())
    )


def logo() -> str:
    """Step 97's mark, inline in the text colour; the page's title beside it names the site."""
    svg = files("fortuneteller").joinpath("logo.svg").read_text().strip()
    svg = re.sub(r"<title>.*?</title>", "", svg)
    return svg.replace(
        'role="img" aria-label="FortuneTeller"', 'aria-hidden="true" focusable="false"'
    )


def write_page_files(folder: Path) -> None:
    """The fonts, their licence and the tab icon beside a page in ``folder`` (step 97)."""
    (folder / "fonts").mkdir(parents=True, exist_ok=True)
    for font in files("fortuneteller").joinpath("fonts").iterdir():
        (folder / "fonts" / font.name).write_bytes(font.read_bytes())
    for icon in ("favicon.svg", "favicon-192.png", "apple-touch-icon.png"):
        (folder / icon).write_bytes(files("fortuneteller").joinpath(icon).read_bytes())


# Step 80 (docs/steps/new-page.md): each market's region, the page's top row of chips. A market
# missing here stops the page from being written, so none falls into a region by default.
REGIONS = {
    **dict.fromkeys(("BTC", "ETH", "GC / XAU", "BRN", "KC", "CORN", "WEAT", "SOYB"), "world"),
    **dict.fromkeys(
        (
            "SPY / ES",
            "COMP",
            "UST10Y / ZN",
            "UST5Y / ZF",
            "UST2Y / ZT",
            "DXY",
            "VIX",
            "T5YIE",
            "ITA",
            "ITB",
            "XLE",
            "XLU",
            "UGA",
            "UNG",
            "COIN",
            "ALL",
            "US home prices",
        ),
        "us",
    ),
    **dict.fromkeys(("EURUSD", "SX5E", "SXXP"), "euro"),
    "DAX": "germany",
    **dict.fromkeys(("GBPUSD", "UKX"), "uk"),
    **dict.fromkeys(("USDCAD", "TSX"), "canada"),
    **dict.fromkeys(("USDCHF", "SMI"), "switzerland"),
    **dict.fromkeys(("USDCNY", "SHCOMP"), "china"),
    **dict.fromkeys(("USDJPY", "NKY"), "japan"),
}


def unplaced(markets: Iterable[str]) -> list[str]:
    """The markets with no region in ``REGIONS``, sorted; the page is not written while any is."""
    return sorted({m for m in markets if m not in REGIONS})


# Steps 49 and 50, our guesses and the guess ledger (docs/steps/our-guesses.md,
# docs/steps/guess-ledger.md): the Subscription LLM's guesses from the day's news, up to 50 an
# evening, each checked, kept before its span, graded by the closes, reviewed by the model against
# its own reasoning, and the reviews turned monthly into numbered lessons.
GUESS_MODEL = "claude-opus-5-5"
GUESS_MAX = 50
GUESS_TWINS = {"SPY / ES": "stocks", "COMP": "stocks"}
GUESS_TAGS = (
    "momentum",
    "reversal",
    "interest rates",
    "inflation",
    "jobs",
    "earnings",
    "oil supply",
    "geopolitics",
    "policy",
    "sentiment",
    "season",
    "other",
)
GUESS_CONFIDENCE = ("low", "medium", "high")
HORIZONS = (("week", 5), ("month", 21), ("quarter", 63), ("year", 261))
GUESS_APART = 5
# Step 56 (docs/steps/honest-page.md): no guess on a single company, and a guess written by hand
# (its prompt `by-hand`) counts in neither guesser's record, lessons or comparison.
GUESS_LEFT_OUT = ("COIN", "ALL")
BY_HAND = "by-hand"
GUESS_FIELDS = (
    "stated",
    "market",
    "horizon",
    "direction",
    "first",
    "last",
    "statement",
    "reasoning",
    "tag",
    "confidence",
    "source",
    "model",
    "lessons",
    "grade",
    "move",
    "review",
    "base_rate",
    "guesser",
    "prompt",
    "made",
    "shown",
)
GROUNDED_SPANS = (("week", 5), ("month", 21), ("quarter", 63), ("year", 252))
SENTENCE_END = re.compile(r"[.!?][\"')\]\u2019\u201d]*$")
ABBREVIATION = re.compile(r"\(?(?:(?:[A-Za-z]\.)+|vs\.|[Nn]o\.|approx\.|etc\.)")
LESSONS_HEAD = re.compile(r"^## Version (\d+), (\d{4}-\d{2}-\d{2})$", re.M)


def _weekdays_between(start: date, end: date) -> int:
    count, day = 0, start
    while day < end:
        day += timedelta(days=1)
        count += day.weekday() < 5
    return count


def horizon(today: date, last: date) -> str | None:
    """The horizon of a guess made on ``today``'s evening ending on ``last``; none past a year."""
    ahead = _weekdays_between(today, last)
    return next((name for name, most in HORIZONS if ahead <= most), None)


def _run_model(prompt: str, web: bool) -> str:
    """One fresh Subscription LLM session; its answer's text. It reads untrusted news, so it gets
    no tool but web search, none of the user's settings, hooks or servers, an environment of
    ``PATH`` and ``HOME`` alone and an empty folder (step 57, R6, docs/steps/technical-fixes.md)."""
    tools = "WebSearch" if web else ""
    command = ["claude", "-p", "--model", GUESS_MODEL, "--output-format", "json"]
    command += ["--tools", tools, "--allowedTools", tools, "--strict-mcp-config"]
    command += ["--setting-sources", "project"]
    env = {name: os.environ[name] for name in ("PATH", "HOME") if name in os.environ}
    with tempfile.TemporaryDirectory() as empty:
        done = subprocess.run(
            command,
            input=prompt,  # not an argument: Linux takes none over 128 KB, a day of 100 guesses
            capture_output=True,
            text=True,
            timeout=1800,
            check=True,
            env=env,
            cwd=empty,
        )
    return str(json.loads(done.stdout)["result"])


def _json_list(answer: str) -> list[object] | None:
    """The first JSON list in ``answer``, at any ``[``; none if there is none."""
    decoder = json.JSONDecoder()
    for at in (i for i, ch in enumerate(answer) if ch == "["):
        try:
            found, _ = decoder.raw_decode(answer, at)
        except json.JSONDecodeError:
            continue
        if isinstance(found, list):
            return found
    return None


def _prompt(name: str, **fields: str) -> str:
    return files("fortuneteller").joinpath(name).read_text().format(**fields)


def market_list() -> str:
    names = market_names()
    return "\n".join(
        f"{m}: {PLAIN_MARKETS.get(m, names.get(m, m))}"
        for m in study.MVP_PRICE_SERIES
        if m not in GUESS_LEFT_OUT
    )


def _open(rows: Sequence[Mapping[str, str]]) -> list[Mapping[str, str]]:
    return [r for r in rows if not r.get("grade")]


def _mine(rows: Sequence[Mapping[str, str]], guesser: str) -> list[Mapping[str, str]]:
    return [r for r in rows if r.get("guesser", "news") == guesser and r.get("prompt") != BY_HAND]


def guess_start(r: Mapping[str, str]) -> date:
    """Step 56: the day of the first close in the guess's market after it was made, a weekend
    rolled to Monday, as no weekend close is stored, except a crypto guess stated from
    ``SCHEDULE_FROM`` (step 59); a row without ``made`` counts as made at 23:59 New York on its
    stated day."""
    stated = date.fromisoformat(r["stated"])
    made = (
        datetime.fromisoformat(r["made"])
        if r.get("made")
        else datetime(stated.year, stated.month, stated.day, 23, 59, tzinfo=sources.NEW_YORK)
    )
    day = study.first_close_after(made, study.MVP_PRICE_SERIES[r["market"]])
    if day.weekday() < 5 or (r["market"] in study.CRYPTO and stated >= SCHEDULE_FROM):
        return day
    return day + timedelta(days=7 - day.weekday())


def _guess_fields(today: date, rows: Sequence[Mapping[str, str]], lessons: str) -> dict[str, str]:
    shown = "\n".join(
        f"{r['market']} {r.get('horizon', '')} {r['direction']} to {r['last']}: "
        f"{r.get('statement') or r.get('reason', '')}"
        for r in _open(rows)
    )
    return {
        "today": today.isoformat(),
        "markets": market_list(),
        "tags": ", ".join(GUESS_TAGS),
        "most": str(GUESS_MAX),
        "open": shown or "(none)",
        "lessons": lessons or "(none yet)",
    }


NEWS_PROMPT = "news-3"


def news_prompt(
    today: date,
    rows: Sequence[Mapping[str, str]],
    lessons: str,
    headlines: str = "(no headlines today)",
) -> str:
    """The news guesser's prompt, shown Bloomberg's headlines (step 71), its own open guesses and
    its lessons."""
    fields = _guess_fields(today, _mine(rows, "news"), lessons)
    return _prompt("guess_prompt.txt", **fields, headlines=headlines)


def bloomberg_headlines(
    now: datetime,
    fetch: Callable[[str], bytes] | None = None,
    keep: Path | None = None,
) -> str:
    """Step 71: each Bloomberg feed's items of the 24 hours before ``now`` (aware), a line each,
    the newest first; each reply saved in ``keep`` as it came. A feed that fails is named on
    stderr and left out; with none, "(no headlines today)"."""
    found: list[tuple[str, sources.FeedItem]] = []
    for name in sources.BLOOMBERG_FEEDS:
        try:
            payload = (fetch or sources.fetch_bloomberg_feed)(name)
            items = sources.parse_rss_items(payload)
        except sources.BloombergError as exc:
            print(f"guess: Bloomberg {name}: {exc}", file=sys.stderr)
            continue
        if keep:
            keep.mkdir(parents=True, exist_ok=True)
            day = now.astimezone(sources.NEW_YORK).date().isoformat()
            (keep / f"{day}-{name}.rss").write_bytes(payload)
        found += [(name, i) for i in items if now - timedelta(hours=24) <= i.when <= now]
    found.sort(key=lambda f: f[1].when, reverse=True)
    lines = [
        f"{i.when.astimezone(UTC):%Y-%m-%d %H:%M} GMT | {name.capitalize()} | {i.title}"
        f" | {i.summary} | {i.link}"
        for name, i in found
    ]
    return "\n".join(lines) or "(no headlines today)"


def grounded_version() -> str:
    """The grounded prompt's version, from its first line (docs/steps/guesses-vs-base-rate.md)."""
    first = files("fortuneteller").joinpath("grounded_prompt.txt").read_text().split("\n", 1)[0]
    return "grounded-" + first.removeprefix("version:").strip()


def base_rate_table(
    today: date, closes: Callable[[str], Sequence[sources.DailyClosingPrice]]
) -> str:
    """Each market's base rate up over a week, month, quarter and year, as N in 100."""
    lines = []
    for market in study.MVP_PRICE_SERIES:
        history = closes(market)
        rates = [(name, study.base_rate(history, today, n, "up")) for name, n in GROUNDED_SPANS]
        shown = [f"{name} {round(rate * 100)} in 100" for name, rate in rates if rate is not None]
        if shown:
            lines.append(f"{market}: " + ", ".join(shown))
    return "\n".join(lines)


def open_forecasts(rows: Sequence[Mapping[str, str]]) -> str:
    """The tested forecasts still open in ``forecasts.csv``, one a line."""
    return "\n".join(
        f"{r['market']} {r['direction']} over a {r['span']} to {r['last']} ({r['kind']}"
        + (f", after {r['event']}" if r.get("event") else "")
        + ")"
        for r in rows
        if not r.get("grade")
    )


def grounded_prompt(
    today: date, rows: Sequence[Mapping[str, str]], lessons: str, rates: str, forecasts: str
) -> str:
    """The grounded guesser's prompt: the news guesser's, with the base rates, the open tested
    forecasts and the rule that each guess says why it should beat its base rate."""
    body = files("fortuneteller").joinpath("grounded_prompt.txt").read_text().split("\n", 1)[1]
    fields = _guess_fields(today, _mine(rows, "grounded"), lessons)
    return body.format(**fields, base_rates=rates or "(none)", forecasts=forecasts or "(none)")


# Step 76 (docs/steps/oil-expert.md): the oil guesser, handed the oil brief before it guesses.
OIL_MARKETS = ("BRN", "UGA", "XLE")
OIL_MOST = 3
OIL_WORDS = re.compile(
    r"\b(oil|crude|opec\+?|petrol|gasoline|diesel|refinery|refineries|brent|wti)(?![\w+])", re.I
)
NOT_TODAY = "(not available today)"


def oil_prompts_dir() -> Path:
    """Where each evening's oil prompt is kept, beside Bloomberg's replies."""
    return settings.db_path.parent / "oil-prompts"


def oil_version() -> str:
    """The oil prompt's version, from its first line."""
    first = files("fortuneteller").joinpath("oil_prompt.txt").read_text().split("\n", 1)[0]
    return "oil-" + first.removeprefix("version:").strip()


def oil_headlines(headlines: str) -> str:
    """The day's headline lines whose title or summary names oil, as ``bloomberg_headlines``
    writes them: time | feed | title | summary | link."""
    kept = [
        line
        for line in headlines.splitlines()
        if OIL_WORDS.search(" ".join(line.split(" | ")[2:4]))
    ]
    return "\n".join(kept) or "(no oil headlines today)"


def _eia_part(fetch: Callable[[str], bytes] | None) -> str:
    key = settings.eia_api_key.get_secret_value() if settings.eia_api_key else ""
    try:
        now, before, year, rows = sources.eia_stocks(
            fetch or (lambda series: sources.fetch_eia_series(series, key))
        )
    except sources.EiaError as exc:
        print(f"guess: oil: {exc}", file=sys.stderr)
        return NOT_TODAY
    plain = {
        "Commercial (Excluding SPR)": "Crude oil, without the government's emergency reserve",
        "Total Motor Gasoline": "Petrol (gasoline)",
        "Distillate Fuel Oil": "Diesel and heating oil",
    }
    lines = [
        f"In millions of barrels, the week to {now}, the week to {before} and the week to {year}:"
    ]
    lines += [
        f"{plain[r.name]}: {r.now:g}, a week before {r.week_before:g}, a year before {r.year_before:g}"
        for r in rows
    ]
    return "\n".join(lines)


def _prices_part(today: date, closes: Callable[[str], Sequence[sources.DailyClosingPrice]]) -> str:
    lines = []
    for market in OIL_MARKETS:
        last = [c for c in closes(market) if c.day < today][-21:]
        if last:
            shown = ", ".join(f"{c.day:%m-%d} {c.price:.2f}" for c in last)
            lines.append(f"{market}, last 21 closes: {shown}")
        else:
            lines.append(f"{market}: {NOT_TODAY}")
    return "\n".join(lines)


def _opec_part(data: Mapping[str, object]) -> str:
    holds = data.get("holds")
    said = [
        str(h["say"])
        for h in (holds if isinstance(holds, list) else [])
        if isinstance(h, dict) and h.get("flow") == "opec"
    ]
    return "\n".join(said) or "(none holds yet)"


def oil_brief(
    today: date,
    closes: Callable[[str], Sequence[sources.DailyClosingPrice]],
    forecasts: Sequence[Mapping[str, str]],
    data: Mapping[str, object],
    headlines: str,
    fetch_eia: Callable[[str], bytes] | None = None,
) -> str:
    """The oil brief: EIA's US stocks, the three markets' last closes before ``today``, our open
    tested forecasts on them and what follows an OPEC+ decision where it holds, and the day's
    oil headlines; a part that fails reads "(not available today)"."""
    mine = [r for r in forecasts if r.get("market") in OIL_MARKETS]
    return "\n\n".join(
        [
            "US stocks (EIA's weekly report, table 1):\n" + _eia_part(fetch_eia),
            "Prices:\n" + _prices_part(today, closes),
            "Our tested forecasts still open on these markets:\n"
            + (open_forecasts(mine) or "(none)"),
            "What followed OPEC+ decisions, where it holds:\n" + _opec_part(data),
            "Today's oil headlines (Bloomberg):\n" + oil_headlines(headlines),
        ]
    )


def oil_prompt(
    today: date,
    rows: Sequence[Mapping[str, str]],
    lessons: str,
    rates: str,
    brief: str,
    forecasts: str,
) -> str:
    """The oil guesser's prompt: the grounded guesser's rules, the three oil markets, at most
    ``OIL_MOST`` guesses, and the oil brief."""
    body = files("fortuneteller").joinpath("oil_prompt.txt").read_text().split("\n", 1)[1]
    fields = _guess_fields(today, _mine(rows, "oil"), lessons)
    names = dict(line.split(": ", 1) for line in market_list().splitlines())
    fields["markets"] = "\n".join(f"{m}: {names.get(m, m)}" for m in OIL_MARKETS)
    fields["most"] = str(OIL_MOST)
    oil_rates = "\n".join(line for line in rates.splitlines() if line.split(":")[0] in OIL_MARKETS)
    return body.format(
        **fields, brief=brief, base_rates=oil_rates or "(none)", forecasts=forecasts or "(none)"
    )


GUESS_TEXT_FIELDS = (
    "market",
    "direction",
    "end",
    "statement",
    "reasoning",
    "tag",
    "confidence",
    "source",
)


def _why_not(
    g: Mapping[str, object], kept: Sequence[Mapping[str, str]], today: date, guesser: str = "news"
) -> str | None:
    # Step 57 (docs/steps/technical-fixes.md, R7): a model may answer a field with a list or a
    # number; such a guess is dropped here rather than stopping the evening.
    for name in GUESS_TEXT_FIELDS:
        if name in g and not isinstance(g[name], str):
            return f"{name} not text"
    market, direction = g.get("market"), g.get("direction")
    statement, reasoning = str(g.get("statement", "")).strip(), str(g.get("reasoning", "")).strip()
    source = str(g.get("source", "")).strip()
    try:
        last = date.fromisoformat(str(g.get("end", "")))
    except ValueError:
        return "no end date"
    reach = horizon(today, last)
    if market not in study.MVP_PRICE_SERIES:
        return "a market not listed"
    if market in GUESS_LEFT_OUT:
        return "a single company"
    if direction not in ("up", "down"):
        return "a direction not up or down"
    if last.weekday() >= 5 or _weekdays_between(today, last) < 2 or reach is None:
        return "an end date not a weekday from the second after tonight to a year"
    if not statement or len(statement.split()) > 40:
        return "a statement missing or over 40 words"
    if not 15 <= len(reasoning.split()) <= 150:
        return "reasoning not 15 to 150 words"
    if "%" in statement or "%" in reasoning:
        return "a percent sign"
    if g.get("tag") not in GUESS_TAGS:
        return "a tag not listed"
    if g.get("confidence") not in GUESS_CONFIDENCE:
        return "a confidence not low, medium or high"
    if not source.startswith("https://") or " " in source:
        return "no https link to its news"
    # Step 101 (docs/steps/free-links.md): a link our readers cannot open without paying.
    host = (urlsplit(source).hostname or "").lower()
    if host == "bloomberg.com" or host.endswith(".bloomberg.com"):
        return "a paywalled source"
    group = GUESS_TWINS.get(str(market), str(market))
    for r in _open(_mine(kept, guesser)):
        near = abs(
            _weekdays_between(
                min(last, date.fromisoformat(r["last"])), max(last, date.fromisoformat(r["last"]))
            )
        )
        if GUESS_TWINS.get(r["market"], r["market"]) == group and near < GUESS_APART:
            return f"repeats an open guess on {r['market']} ending {r['last']}"
    return None


def keep_guesses(
    answer: str,
    rows: list[dict[str, str]],
    today: date,
    lessons_version: str = "0",
    guesser: str = "news",
    prompt: str = "news-1",
    made: datetime | None = None,
    markets: Collection[str] | None = None,
    most: int = GUESS_MAX,
) -> tuple[list[dict[str, str]], list[str]]:
    """``rows`` with each acceptable guess in ``answer`` added, and why each other was dropped;
    each kept one written at ``made`` (aware); with ``markets``, a guess on another is dropped,
    and at most ``most`` are kept."""
    guesses = _json_list(answer)
    if guesses is None:
        return rows, ["the answer held no JSON list"]
    kept, dropped = list(rows), []
    first = _weekdays_after(today, 1)
    for g in guesses[:GUESS_MAX]:
        if not isinstance(g, dict):
            dropped.append(f"not a guess: {g!r}")
            continue
        why = _why_not(g, kept, today, guesser)
        if not why and markets is not None and g.get("market") not in markets:
            why = "a market not this guesser's"
        if not why and len(kept) - len(rows) >= most:
            why = f"more than {most}"
        if why:
            dropped.append(f"{g.get('market')} to {g.get('end')}: {why}")
            continue
        last = date.fromisoformat(str(g["end"]))
        kept.append(
            {
                "stated": today.isoformat(),
                "market": str(g["market"]),
                "horizon": str(horizon(today, last)),
                "direction": str(g["direction"]),
                "first": first.isoformat(),
                "last": last.isoformat(),
                "statement": str(g["statement"]).strip(),
                "reasoning": str(g["reasoning"]).strip(),
                "tag": str(g["tag"]),
                "confidence": str(g["confidence"]),
                "source": str(g["source"]).strip(),
                "model": GUESS_MODEL,
                "lessons": lessons_version,
                "grade": "",
                "move": "",
                "review": "",
                "base_rate": "",
                "guesser": guesser,
                "prompt": prompt,
                "made": made.astimezone(UTC).isoformat(timespec="seconds") if made else "",
                "shown": "",
            }
        )
    return kept, dropped


def with_base_rates(
    rows: list[dict[str, str]], closes: Callable[[str], Sequence[sources.DailyClosingPrice]]
) -> list[dict[str, str]]:
    """``rows`` with each missing base rate filled from its market's closes before its evening,
    over the weekdays from its first day to its end date (docs/steps/guesses-vs-base-rate.md)."""
    out = []
    for r in rows:
        if not r.get("base_rate"):
            stated = date.fromisoformat(r["stated"])
            n = _weekdays_between(guess_start(r), date.fromisoformat(r["last"]))
            rate = study.base_rate(closes(r["market"]), stated, n, r["direction"])
            r = {**r, "base_rate": "" if rate is None else f"{rate:.4f}"}
        out.append(r)
    return out


def grade_guesses(
    rows: list[dict[str, str]], closes: Callable[[str], Sequence[sources.DailyClosingPrice]]
) -> list[dict[str, str]]:
    """Each ungraded ledger row whose end date has a close: *came true* if the last close on or
    before its end date is beyond its baseline, the first close after it was made (step 56), in
    its direction; its move kept with the grade."""
    graded = []
    for r in rows:
        if not r.get("grade"):
            series = closes(r["market"])
            start, last = guess_start(r), date.fromisoformat(r["last"])
            since = [c for c in series if start <= c.day <= last]
            if since and series[-1].day >= last:
                move = since[-1].price - since[0].price
                right = move > 0 if r["direction"] == "up" else move < 0
                grade = "came true" if right else "did not"
                r = {**r, "grade": grade, "move": f"{since[0].price:g} to {since[-1].price:g}"}
        graded.append(r)
    return graded


def whole_sentences(text: str, most: int) -> str:
    """``text`` if it is at most ``most`` words; else its whole sentences within them, or the
    words themselves where no sentence ends."""
    words = text.split()
    if len(words) <= most:
        return " ".join(words)
    kept = words[:most]
    for n in range(most, 0, -1):
        if SENTENCE_END.search(kept[n - 1]) and not ABBREVIATION.fullmatch(kept[n - 1]):
            return " ".join(kept[:n])
    return " ".join(kept)


def review_guesses(rows: list[dict[str, str]], ask: Callable[[str], str]) -> list[dict[str, str]]:
    """Each graded row with no review given the model's review of its own reasoning; the grade is
    never changed."""
    due = [
        i
        for i, r in enumerate(rows)
        if r.get("grade") and not r.get("review") and r.get("reasoning")
    ]
    if not due:
        return rows
    listed = "\n".join(
        json.dumps(
            {
                "id": i,
                "market": rows[i]["market"],
                "statement": rows[i]["statement"],
                "reasoning": rows[i]["reasoning"],
                "grade": rows[i]["grade"],
                "move": rows[i]["move"],
                "from": rows[i]["first"],
                "to": rows[i]["last"],
            }
        )
        for i in due
    )
    reviews = _json_list(ask(_prompt("review_prompt.txt", guesses=listed))) or []
    out = list(rows)
    for item in reviews:
        if isinstance(item, dict) and item.get("id") in due:
            text = whole_sentences(str(item.get("review", "")), 80)
            out[int(item["id"])] = {**out[int(item["id"])], "review": text}
    return out


def lessons_version(text: str) -> tuple[int, str | None]:
    """The latest version's number and date in ``lessons.md``; 0 and none before the first."""
    found = LESSONS_HEAD.findall(text)
    return (int(found[0][0]), found[0][1]) if found else (0, None)


def update_lessons(
    text: str,
    rows: Sequence[Mapping[str, str]],
    today: date,
    ask: Callable[[str], str],
    record: str = "",
) -> str:
    """On the first evening of a month without a version, version N + 1 from the reviews since N,
    newest version first; else ``text`` as it was."""
    number, dated = lessons_version(text)
    if dated is not None and dated[:7] == today.isoformat()[:7]:
        return text
    since = dated or "0000-00-00"
    reviews = [r for r in rows if r.get("review") and r["last"] >= since]
    if not reviews:
        return text
    listed = "\n".join(
        f"- {r['market']} {r['direction']} to {r['last']} ({r['tag']}, {r['confidence']}): "
        f"{r['grade']}. {r['review']}"
        for r in reviews
    )
    if record:
        listed += f"\n\nEach kind of reasoning against its base rates:\n{record}"
    body = ask(_prompt("lessons_prompt.txt", lessons=text or "(none yet)", reviews=listed))
    body = " ".join(body.split()[:400])
    head = f"## Version {number + 1}, {today.isoformat()}"
    title = "# Lessons\n\nWhat the fortune teller's guesser reads each evening, newest first.\n"
    rest = text.split("\n", 3)[3] if text.startswith("# Lessons") else ""
    return f"{title}\n{head}\n\n{body}\n\n{rest}".rstrip() + "\n"


def _read_rows(path: Path) -> list[dict[str, str]]:
    if not path.exists():
        return []
    with path.open(newline="") as fh:
        return list(csv.DictReader(fh))


def _write_rows(path: Path, fields: Sequence[str], rows: Sequence[Mapping[str, str]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="") as fh:
        writer = csv.DictWriter(fh, fields, lineterminator="\n", extrasaction="ignore")
        writer.writeheader()
        writer.writerows([{f: r.get(f, "") for f in fields} for r in rows])


def _ledger_row(r: Mapping[str, str]) -> dict[str, str]:
    """A step 49 row read as the ledger's: its span as a horizon, its reason as its statement."""
    if "horizon" in r:
        row = dict(r)
        row["guesser"] = row.get("guesser") or "news"
        row["prompt"] = row.get("prompt") or "news-1"
        return row
    return {
        "guesser": "news",
        "prompt": "news-1",
        **r,
        "horizon": r.get("span", ""),
        "statement": r.get("reason", ""),
        "reasoning": "",
        "tag": "",
        "confidence": "",
        "lessons": "0",
        "move": "",
        "review": "",
        "base_rate": "",
    }


def _guess(_args: argparse.Namespace) -> int:
    today = _now().astimezone(sources.NEW_YORK).date()
    folder = settings.scoreboard_dir.parent / "predicts"
    path = folder / "our-guesses.csv"
    rows = [_ledger_row(r) for r in _read_rows(path)]
    con = db.get_connection()
    db.init_db(con=con)

    def closes(market: str, weekends: bool = False) -> Sequence[sources.DailyClosingPrice]:
        try:
            return study.stored_closes(market, con, weekends)
        except ValueError:
            return []

    def ask(prompt: str) -> str:
        return _run_model(prompt, web=False)

    rows = grade_guesses(rows, lambda market: closes(market, weekends=True))
    try:
        rows = review_guesses(rows, ask)
    except (OSError, subprocess.SubprocessError, ValueError, KeyError) as exc:
        print(f"guess: the model failed: {exc}", file=sys.stderr)
        _write_rows(path, GUESS_FIELDS, with_base_rates(rows, closes))
        return 0
    rates = base_rate_table(today, closes)
    forecasts = open_forecasts(_read_rows(folder / "forecasts.csv"))
    headlines = bloomberg_headlines(_now(), keep=settings.db_path.parent / "bloomberg")
    guessers = (
        (
            "news",
            NEWS_PROMPT,
            folder / "lessons.md",
            lambda r, les: news_prompt(today, r, les, headlines),
        ),
        (
            "grounded",
            grounded_version(),
            folder / "grounded-lessons.md",
            lambda r, les: grounded_prompt(today, r, les, rates, forecasts),
        ),
    )
    for guesser, version, lessons_path, build in guessers:
        rows = guess_as(guesser, version, lessons_path, build, rows, today, ask)
    data_path = settings.scoreboard_dir / "data.json"
    data = json.loads(data_path.read_text()) if data_path.exists() else {}
    brief = oil_brief(today, closes, _read_rows(folder / "forecasts.csv"), data, headlines)
    kept_prompts = oil_prompts_dir()

    def build_oil(r: Sequence[Mapping[str, str]], les: str) -> str:
        prompt = oil_prompt(today, r, les, rates, brief, "(listed in the brief above)")
        kept_prompts.mkdir(parents=True, exist_ok=True)
        (kept_prompts / f"{today.isoformat()}.txt").write_text(prompt)
        return prompt

    rows = guess_as(
        "oil",
        oil_version(),
        folder / "oil-lessons.md",
        build_oil,
        rows,
        today,
        ask,
        OIL_MARKETS,
        OIL_MOST,
    )
    rows = with_base_rates(rows, closes)
    _write_rows(path, GUESS_FIELDS, rows)
    return 0


def guess_as(
    guesser: str,
    version: str,
    lessons_path: Path,
    build: Callable[[Sequence[Mapping[str, str]], str], str],
    rows: list[dict[str, str]],
    today: date,
    ask: Callable[[str], str],
    markets: Collection[str] | None = None,
    most: int = GUESS_MAX,
) -> list[dict[str, str]]:
    """One guesser's evening: its lessons brought up to date from its own reviews, then its new
    guesses kept, only on ``markets`` where given and at most ``most``; a failed model call keeps
    ``rows`` as they were."""
    lessons = lessons_path.read_text() if lessons_path.exists() else ""
    try:
        mine = _mine(rows, guesser)
        record = tag_against_base(mine) if guesser == "grounded" else ""
        updated = update_lessons(lessons, mine, today, ask, record)
        if updated != lessons:
            lessons_path.write_text(updated)
            lessons = updated
        number = str(lessons_version(lessons)[0])
        kept, dropped = keep_guesses(
            _run_model(build(rows, lessons), web=True),
            rows,
            today,
            number,
            guesser,
            version,
            _now(),
            markets,
            most,
        )
        if dropped == ["the answer held no JSON list"]:
            print(f"guess: {guesser}: no JSON list, asking once more", file=sys.stderr)
            kept, dropped = keep_guesses(
                _run_model(build(rows, lessons), web=True),
                rows,
                today,
                number,
                guesser,
                version,
                _now(),
                markets,
                most,
            )
    except (OSError, subprocess.SubprocessError, ValueError, KeyError, TypeError) as exc:
        print(f"guess: {guesser}: the model failed: {exc}", file=sys.stderr)
        return rows
    for why in dropped:
        print(f"guess: {guesser}: dropped {why}", file=sys.stderr)
    print(f"guess: {guesser}: {len(kept) - len(rows)} kept, {len(dropped)} dropped")
    return kept


FRONT_FIELDS = ("stated", "market", "direction", "last", "statement", "why", "source", "withdrawn")
FRONT_LOCKED = ("stated", "market", "direction", "last", "source")
# The guessers whose guesses the front page picks from (step 70; the oil guesser from step 76).
FRONT_GUESSERS = ("news", "oil")


def front_rows(
    picks: Sequence[Mapping[str, str]], approved: Sequence[Mapping[str, str]]
) -> list[dict[str, str]]:
    """The front page's proposal (docs/steps/front-staging.md): the picked guesses with the
    ledger's words, or the owner's for a guess already approved."""
    kept = {tuple(r.get(f, "") for f in FRONT_LOCKED): r for r in approved}
    out = []
    for g in picks:
        row = {f: g.get(f, "") for f in FRONT_LOCKED}
        row["statement"] = g.get("statement", "")
        row["why"] = g.get("reasoning") or g.get("reason") or g.get("statement", "")
        old = kept.get(tuple(row[f] for f in FRONT_LOCKED))
        out.append({f: (old or row).get(f, "") for f in FRONT_FIELDS})
    return out


def _locked(r: Mapping[str, str]) -> tuple[str, ...]:
    return tuple(r.get(f, "") for f in FRONT_LOCKED)


def mark_shown(
    ledger: Sequence[Mapping[str, str]], front: Sequence[Mapping[str, str]], today: date
) -> list[dict[str, str]]:
    """Step 56 (docs/steps/honest-page.md): the ledger with each row on the published front page
    given ``today`` as ``shown``, the evening the job first finds it there; kept once set."""
    on = {_locked(r) for r in front}
    return [
        {**r, "shown": r.get("shown") or (today.isoformat() if _locked(r) in on else "")}
        for r in ledger
    ]


def staying(
    approved: Sequence[Mapping[str, str]], ledger: Sequence[Mapping[str, str]], today: date
) -> list[dict[str, str]]:
    """Step 56: the front page's cards that stay, each shown guess not yet graded: as the owner
    left it in ``approved``, or, if the owner deleted it, back with the ledger's words and marked
    withdrawn ``today``. They keep the page's order, so a day that changes no card proposes
    nothing; a card brought back follows them."""
    words = {_locked(r): r for r in approved}
    place = {key: i for i, key in enumerate(words)}
    out = []
    for g in ledger:
        if not g.get("shown") or g.get("grade"):
            continue
        old = words.get(_locked(g))
        if old is None:
            old = front_rows([g], [])[0] | {"withdrawn": today.isoformat()}
        out.append({f: old.get(f, "") for f in FRONT_FIELDS})
    return sorted(out, key=lambda r: place.get(_locked(r), len(place)))


FRONT_NEW = 5


def front_proposal(
    approved: Sequence[Mapping[str, str]],
    guesses: Sequence[Mapping[str, str]],
    ledger: Sequence[Mapping[str, str]],
    promoted: set[str],
    today: date,
) -> list[dict[str, str]]:
    """Tonight's front page guesses: the cards that stay first, then the day's five new picks
    from ``guesses`` (step 70, docs/steps/five-a-day.md): only the newest day's open guesses not
    yet shown, in five areas where they allow."""
    stay = staying(approved, ledger, today)
    on = {_locked(r) for r in stay}
    fresh = [
        g
        for g in _open(guesses)
        if _locked(g) not in on and not g.get("shown") and g["stated"] <= today.isoformat()
    ]
    newest = max((g["stated"] for g in fresh), default="")
    day = [g for g in fresh if g["stated"] == newest]
    return stay + front_rows(front_guesses(day, promoted, today), approved)


def unlocked(
    front: Sequence[Mapping[str, str]], ledger: Sequence[Mapping[str, str]]
) -> list[Mapping[str, str]]:
    """The rows of ``front.csv`` whose locked fields match no ledger row."""
    known = {tuple(r.get(f, "") for f in FRONT_LOCKED) for r in ledger}
    return [r for r in front if tuple(r.get(f, "") for f in FRONT_LOCKED) not in known]


def front_guesses(
    rows: Sequence[Mapping[str, str]], promoted: set[str], today: date
) -> list[Mapping[str, str]]:
    """The open guesses the front page takes, five at most: a promoted tag first, then high
    confidence, then the soonest end date; the best of each area first, then the best of the
    rest if fewer than five areas have one (step 70)."""
    rank = {"high": 0, "medium": 1, "low": 2}
    live = [r for r in _open(rows) if r["last"] >= today.isoformat()]
    live.sort(
        key=lambda r: (
            r.get("tag") not in promoted,
            rank.get(r.get("confidence", ""), 3),
            r["last"],
        )
    )
    picks = one_per_area(live, lambda r: r["market"], ())[:FRONT_NEW]
    rest = [r for r in live if not any(r is p for p in picks)]
    return picks + rest[: FRONT_NEW - len(picks)]


# Step 58 (docs/steps/publishing-schedule.md): from its first weekend, guesses are made on Saturday
# and Sunday too, nearly all starting from Monday's close; they are shown and graded but are not
# new tries. Sunday 2026-11-22's, made before the schedule and the only ones of that weekend, count.
SCHEDULE_FROM = date(2026, 11, 28)


def weekend_draft(row: Mapping[str, str]) -> bool:
    """A guess stated on a Saturday or Sunday from ``SCHEDULE_FROM``, left out of every record,
    unless on a market whose weekend closes are stored (step 59)."""
    stated = date.fromisoformat(row["stated"])
    return stated >= SCHEDULE_FROM and stated.weekday() >= 5 and row["market"] not in study.CRYPTO


def guess_record(rows: Sequence[Mapping[str, str]], key: str) -> list[dict[str, object]]:
    """The record by ``key`` (tag, confidence, horizon, market or lessons): each guess, and each
    evening's guesses of the value as one try once all of them are graded, right if more than
    half came true (a tie is not); rung 2's verdict on the evenings."""
    groups: dict[str, dict[str, list[bool]]] = {}
    rows = [r for r in rows if not weekend_draft(r)]
    pending = {(r.get(key) or "(none)", r["stated"]) for r in rows if not r.get("grade")}
    for r in rows:
        value = r.get(key) or "(none)"
        if r.get("grade") not in ("came true", "did not") or (value, r["stated"]) in pending:
            continue
        groups.setdefault(value, {}).setdefault(r["stated"], []).append(r["grade"] == "came true")
    out = []
    for value, evenings in sorted(groups.items()):
        each = [g for day in evenings.values() for g in day]
        tries = [sum(day) * 2 > len(day) for day in evenings.values()]
        right, n = sum(tries), len(tries)
        p = stats.binomial_p(right, n)
        verdict = (
            "too few" if n < 30 else "holds" if right >= 0.6 * n and p < 0.01 else "doesn't hold"
        )
        out.append(
            {
                key: value,
                "guesses": len(each),
                "came_true": sum(each),
                "evenings": n,
                "evenings_right": right,
                "p": p,
                "verdict": verdict,
            }
        )
    return out


# Step 55 (docs/steps/guesses-vs-base-rate.md): the guesses judged against their base rates.
EXCESS_LEAST = 60
EXCESS_CHANCE = 0.01
KEEP_EVENINGS = 15
AGAINST_EVENINGS = 30
AGAINST_P = 0.05
FROZEN_FROM = date(2027, 2, 1)
GRADED = ("came true", "did not")


def counted_guesses(rows: Sequence[Mapping[str, str]]) -> list[Mapping[str, str]]:
    """The graded rows with a base rate, once per guesser, market (the S&P 500 and the Nasdaq as
    one) and ISO week of the end date: the first stated kept, by stated date then row order."""
    seen: set[tuple[object, ...]] = set()
    out = []
    for r in sorted(rows, key=lambda r: r["stated"]):
        if r.get("grade") not in GRADED or not r.get("base_rate") or r.get("prompt") == BY_HAND:
            continue
        if weekend_draft(r):
            continue
        week = date.fromisoformat(r["last"]).isocalendar()[:2]
        key = (r.get("guesser", "news"), GUESS_TWINS.get(r["market"], r["market"]), week)
        if key not in seen:
            seen.add(key)
            out.append(r)
    return out


def _excess(rows: Sequence[Mapping[str, str]]) -> tuple[int, float, int]:
    graded = [r for r in rows if r.get("grade") in GRADED and r.get("base_rate")]
    right = sum(r["grade"] == "came true" for r in graded)
    return right, sum(float(r["base_rate"]) for r in graded), len(graded)


def excess_record(rows: Sequence[Mapping[str, str]], guesser: str) -> dict[str, object]:
    """One guesser's counted guesses against their base rates, and the verdict by step 55's bar."""
    counted = [r for r in counted_guesses(rows) if r.get("guesser", "news") == guesser]
    right, expected, n = _excess(counted)
    chance = stats.poisson_binomial_tail(right, [float(r["base_rate"]) for r in counted])
    if n < EXCESS_LEAST:
        verdict = "too few"
    elif right > expected and chance < EXCESS_CHANCE:
        verdict = "beats its base rate"
    else:
        verdict = "does not beat its base rate"
    return {
        "guesser": guesser,
        "counted": n,
        "right": right,
        "expected": expected,
        "excess": right - expected,
        "chance": chance,
        "verdict": verdict,
    }


def evenings_against(
    rows: Sequence[Mapping[str, str]],
    version: str | None = None,
    since: date | None = None,
    counted: bool = True,
) -> dict[str, int]:
    """The evenings on which both guessers have graded guesses, and on how many the grounded
    guesser's excess per guess was higher or lower than the news guesser's (ties left out).
    With ``version``, only that prompt's evenings, each once all its week-horizon guesses of both
    guessers are graded; with ``counted``, each guesser's guesses once per market and week."""
    higher = lower = 0
    rows = [r for r in rows if not weekend_draft(r)]
    for evening in sorted({r["stated"] for r in rows if r.get("guesser") == "grounded"}):
        if since and evening < since.isoformat():
            continue
        tonight = [r for r in rows if r["stated"] == evening]
        if version and not any(r.get("prompt") == version for r in tonight):
            continue
        if version and any(r.get("horizon") == "week" and not r.get("grade") for r in tonight):
            continue
        per_guess = []
        for guesser in ("news", "grounded"):
            mine = _mine(tonight, guesser)
            right, expected, n = _excess(counted_guesses(mine) if counted else mine)
            per_guess.append((right - expected) / n if n else None)
        news, grounded = per_guess
        if news is None or grounded is None or news == grounded:
            continue
        higher, lower = higher + (grounded > news), lower + (grounded < news)
    return {"higher": higher, "lower": lower}


def version_verdict(tally: Mapping[str, int]) -> str:
    """Step 55's rule for a prompt version: kept or reverted after enough evenings."""
    evenings = tally["higher"] + tally["lower"]
    if evenings < KEEP_EVENINGS:
        return "too few"
    return "keep" if tally["higher"] * 2 > evenings else "revert"


def against_verdict(tally: Mapping[str, int]) -> tuple[str, float]:
    """Step 55's rule for the frozen grounded guesser against the news guesser."""
    evenings = tally["higher"] + tally["lower"]
    p = stats.binomial_p(tally["higher"], evenings)
    if evenings < AGAINST_EVENINGS:
        return "too few", p
    return ("grounded beats news" if p < AGAINST_P else "grounded does not beat news"), p


def tag_against_base(rows: Sequence[Mapping[str, str]]) -> str:
    """Each tag's counted guesses that came true against those its base rates expected."""
    lines = []
    for tag in sorted({r.get("tag", "") for r in rows if r.get("tag")}):
        right, expected, n = _excess(counted_guesses([r for r in rows if r.get("tag") == tag]))
        if n:
            lines.append(
                f"- {tag}: {right} of {n} came true, {expected:.1f} expected from base rates"
            )
    return "\n".join(lines)


USDA_FILES = (
    ("published", sources.ERS_PUBLISHED, "range", study.USDA_PUBLISHED_YEARS),
    ("method", sources.ERS_METHOD, "interval", study.USDA_METHOD_YEARS),
)


def usda_records(
    fetch: Callable[[str], bytes] = sources.fetch_ers,
) -> dict[str, list[study.UsdaRecord]]:
    """Step 75: each ERS file's year-ahead record by group; a failed file is named on stderr and
    left out, and with the changes file failed, both are."""
    try:
        changes = sources.parse_ers_changes(fetch(sources.ERS_CHANGES))
    except sources.ErsError as exc:
        print(f"USDA forecasts: changes: {exc}", file=sys.stderr)
        return {}
    out = {}
    for name, path, kind, years in USDA_FILES:
        try:
            forecasts = sources.parse_ers_forecasts(fetch(path), kind)
            out[name] = study.usda_record(forecasts, changes, years)
        except (sources.ErsError, ValueError) as exc:
            print(f"USDA forecasts: {name}: {exc}", file=sys.stderr)
    return out


def _signed(value: float) -> str:
    return f"{value:+.1f}%".replace("-", "\u2212")


def usda_lines(fetch: Callable[[str], bytes] | None = None) -> list[dict[str, object]]:
    """Step 75's fold on the page: each group's latest forecast for next year by ERS's current
    method, with its two records, all food first, as a name and keyed parts (``line_words``). A
    file that fails gives none, and the page keeps the lines it had (``kept_usda``)."""
    got: dict[str, bytes] = {}

    def once(path: str) -> bytes:
        if path not in got:
            got[path] = (fetch or sources.fetch_ers)(path)
        return got[path]

    records = usda_records(once)
    if set(records) != {name for name, *_ in USDA_FILES}:
        return []
    forecasts = sources.parse_ers_forecasts(once(sources.ERS_METHOD), "interval")
    made = max(f.made for f in forecasts)
    ahead = {f.group: f for f in forecasts if f.made == made and f.year == made.year + 1}
    published = {r.group: r for r in records["published"]}
    method = {r.group: r for r in records["method"]}
    lines: list[dict[str, object]] = []
    for group in sorted(ahead, key=lambda g: (g != "All food", g)):
        f = ahead[group]
        if f.mid is None or group not in method:
            continue
        old = published.get(group)
        new = method[group]
        says: list[list[object]] = [
            [
                "usda.guess",
                {
                    "mid": _signed_arg(f.mid),
                    "year": str(f.year),
                    "low": _signed_arg(f.low),
                    "high": _signed_arg(f.high),
                },
            ],
            [
                "usda.both",
                {
                    "old_held": old.held,
                    "old_graded": old.graded,
                    "held": new.held,
                    "graded": new.graded,
                },
            ]
            if old
            else ["usda.wide", {"held": new.held, "graded": new.graded}],
        ]
        lines.append({"group": group, "name": f"usda.group.{group}", "says": says})
    return lines


def kept_usda(page: Path) -> list[dict[str, object]]:
    """The USDA lines of the page as last written, for an evening ERS does not answer; none
    where there is no page or it holds none."""
    html = page.read_text() if page.exists() else ""
    data = re.search(r'<script id="data" type="application/json">(.*?)</script>', html, re.S)
    lines = json.loads(data.group(1)).get("usda", []) if data else []
    assert isinstance(lines, list)
    return lines


def _signed_arg(value: float) -> dict[str, object]:
    """``value`` as ``_signed`` shows it, one decimal and its sign, rounded as Python rounds it, so
    the page's formatter cannot round a tie the other way."""
    shown = f"{value:+.1f}"
    return {"sign": "minus" if shown[0] == "-" else "plus", "n": float(shown[1:])}


def _line_arg(lang: str, value: object) -> object:
    if isinstance(value, dict) and "sign" in value:
        return say(lang, "lines.signed", sign=value["sign"], n=num(lang, float(value["n"]), 1))
    if isinstance(value, dict) and "key" in value:
        return say(lang, str(value["key"]))
    if isinstance(value, dict) and "digits" in value:
        return num(lang, float(value["n"]), int(value["digits"]))
    if isinstance(value, dict) and "month" in value:
        return month_name(lang, str(value["month"]))
    return value


def month_name(lang: str, month: str) -> str:
    """The page's ``monthName``: a month (``YYYY-MM``) and its year, long, in ``lang``'s way."""
    from babel import Locale
    from babel.dates import format_skeleton

    where = Locale.parse({"en": "en_US", "zh-Hans": "zh_Hans"}.get(lang, lang))
    return format_skeleton("yMMMM", date.fromisoformat(month + "-01"), locale=where)


def line_words(lang: str, line: Mapping[str, object]) -> str:
    """A study line (a saying, a USDA group) in ``lang`` as the page words it: its name, then its
    parts, each a catalog key and its arguments."""
    says = line["says"]
    assert isinstance(says, list)
    parts = [
        say(lang, key, **{k: _line_arg(lang, v) for k, v in args.items()}) for key, args in says
    ]
    after = say(lang, str(line.get("after", "lines.colon")))
    return say(lang, str(line["name"])) + after + say(lang, "lines.gap").join(parts)


def _page_sayings(con: duckdb.DuckDBPyConnection) -> list[dict[str, object]]:
    try:
        closes = study.stored_closes(study.SAYINGS_MARKET, con)
        return saying_lines(study.sayings(closes))
    except ValueError as exc:
        print(f"sayings: {exc}", file=sys.stderr)
        return []


def saying_lines(records: Sequence[study.SayingRecord]) -> list[dict[str, object]]:
    """Step 83's lines on the page, as a name and keyed parts (``line_words``): each saying in
    plain words, how often it came true, how often chance alone would give, and its verdict."""
    lines: list[dict[str, object]] = []
    for r in records:
        first = min(y.year for y in r.years)
        said = {"right": r.right, "graded": r.graded, "first": str(first)}
        verdict: list[object] = (
            ["saying.holds", {}]
            if r.verdict == "holds"
            else ["saying.too_few", {"graded": r.graded}]
            if r.verdict == "too few"
            else ["saying.no", {}]
        )
        lines.append(
            {
                "saying": r.name,
                "verdict": r.verdict,
                "name": f"saying.{r.name}",
                "says": [
                    [f"saying.rule.{r.name}", {}],
                    ["saying.came_true", {**said, "chance": round(r.chance * r.graded)}],
                    verdict,
                ],
            }
        )
    return lines


def _sayings(_args: argparse.Namespace) -> int:
    """Step 83 (docs/steps/market-sayings.md): each saying's years and its record."""
    closes = study.stored_closes(study.SAYINGS_MARKET)
    price = {c.day: c.price for c in closes}
    records = study.sayings(closes)
    for r in records:
        print(f"{r.name}:")
        for y in r.years:
            way = "unchanged" if y.right is None else "right" if y.right else "wrong"
            days = " ".join(f"{d.isoformat()} {price[d]:.2f}" for d in y.days)
            moves = " ".join(f"{m:+.4f}" for m in y.moves)
            print(f"  {y.year} {days} {moves} {way}")
    for r in records:
        print(
            f"{r.name:<22} graded {r.graded:>3}  right {r.right:>3}  chance {r.chance:.4f}"
            f"  p {r.p:.4g}  {r.verdict}"
        )
    tested = sum(r.graded >= 30 for r in records)
    print(f"{tested} tested; by chance at p 0.01: at most {tested * 0.01:.2f}")
    return 0


def _usda_record(_args: argparse.Namespace) -> int:
    records = usda_records()
    for name, _path, _kind, years in USDA_FILES:
        rows = records.get(name)
        if rows is None:
            continue
        print(f"{name}, years {years.start} to {years.stop - 1}:")
        for r in rows:
            print(
                f"  {r.group}: held {r.held} of {r.graded};"
                f" where they differ, ERS right {r.right} of {r.differ}"
            )
        held, graded = sum(r.held for r in rows), sum(r.graded for r in rows)
        right, differ = sum(r.right for r in rows), sum(r.differ for r in rows)
        print(
            f"  pooled: held {held} of {graded}; where they differ, ERS right {right} of {differ}"
        )
    return 0 if records else 1


def _excess_command(_args: argparse.Namespace) -> int:
    folder = settings.scoreboard_dir.parent / "predicts"
    rows = [_ledger_row(r) for r in _read_rows(folder / "our-guesses.csv")]
    for guesser in ("news", "grounded", "oil"):
        r = excess_record(rows, guesser)
        print(
            f"{guesser}: {r['counted']} counted, {r['right']} came true, {r['expected']:.1f}"
            f" expected, excess {r['excess']:+.1f}, chance {r['chance']:.4f}: {r['verdict']}"
        )
    version = grounded_version()
    tally = evenings_against(rows, version=version)
    print(
        f"{version} against news: higher on {tally['higher']}, lower on {tally['lower']}:"
        f" {version_verdict(tally)}"
    )
    frozen = evenings_against(rows, since=FROZEN_FROM, counted=False)
    verdict, p = against_verdict(frozen)
    print(
        f"from {FROZEN_FROM}: higher on {frozen['higher']}, lower on {frozen['lower']},"
        f" p {p:.4f}: {verdict}"
    )
    return 0


STATS_KEYS = (
    ("tag", "sub.by_tag"),
    ("confidence", "sub.by_confidence"),
    ("horizon", "sub.by_horizon"),
    ("lessons", "sub.by_lessons"),
)


# Step 66, day by day (docs/steps/day-by-day.md): each kind of prediction counted by the day it
# was made and the day it was decided; *all together* adds their counts by day made, no score.
CAME_TRUE, DID_NOT = "came true", "did not"
# Step 96's row 2a (docs/steps/languages.md): the Stats tab's kinds, by key; the page names each
# from its catalog (``kind.<key>`` and ``kind.<key>.words``).
KINDS = ("news", "grounded", "long_run", "food", "report_day")


def _t(key: str, attr: str = "t", **args: object) -> str:
    """The attributes by which the page words an element: its catalog key and its arguments."""
    from html import escape

    shown = f" data-{attr}='{key}'"
    return shown + (f" data-{attr}-args='{escape(json.dumps(args))}'" if args else "")


def day_by_day(
    rows: Sequence[Mapping[str, str]],
) -> tuple[list[tuple[str, int, int, int]], list[tuple[str, int, int, int, int]], int]:
    """``rows``' bars by ``stated`` day (came true, did not, still waiting), their points by
    ``last`` day of those graded (that day's came true and decided, and so far), and the void
    rows left out."""
    kept = [r for r in rows if r.get("grade") != "void"]
    made: dict[str, list[int]] = {}
    for r in kept:
        bar = made.setdefault(r["stated"], [0, 0, 0])
        bar[{CAME_TRUE: 0, DID_NOT: 1}.get(r.get("grade") or "", 2)] += 1
    decided: dict[str, list[int]] = {}
    for r in kept:
        if r.get("grade") in (CAME_TRUE, DID_NOT):
            counts = decided.setdefault(r["last"], [0, 0])
            counts[0] += r["grade"] == CAME_TRUE
            counts[1] += 1
    points, right, total = [], 0, 0
    for day, (r_day, n_day) in sorted(decided.items()):
        right, total = right + r_day, total + n_day
        points.append((day, r_day, n_day, right, total))
    bars = [(day, a, b, c) for day, (a, b, c) in sorted(made.items())]
    return bars, points, len(rows) - len(kept)


# Step 102: the second chart is drawn from 30 outcomes known, the page's floor for telling.
CHART_FLOOR = 30


def _label_every(n: int) -> int:
    """How many marks apart the date labels go: at most five on a 360-wide drawing."""
    return max(1, -(-n // 5))


def _labelled(i: int, n: int, every: int) -> bool:
    """Whether mark ``i`` of ``n`` carries its date: the first and the last always, between them
    every ``every``-th, none crowding the last."""
    return i in (0, n - 1) or (i % every == 0 and n - 1 - i >= max(2, every))


def day_charts(kind: str, rows: Sequence[Mapping[str, str]], scored: bool = True) -> str:
    """One kind's two charts as inline SVG, with their numbers in a table beneath; every word is a
    catalog key the page fills in its language. Not ``scored``, the first chart alone."""
    bars, points, void = day_by_day(rows)
    head = (
        f"<section class='kind' data-kind='{kind}'><h3{_t('kind.' + kind)}></h3>"
        f"<p class='meta'{_t('kind.' + kind + '.words')}></p>"
    )
    if not bars:
        return head + f"<p{_t('chart.none_yet')}></p></section>"
    # Step 102 (docs/steps/chart-fixes.md): a drawing 360 wide, so its 16-unit text shows at 15 px
    # or more on a 390 px phone; the page shows it at most 480 px wide.
    w, h, left, bottom, top = 360, 210, 46, 32, 12
    most = max(a + b + c for _, a, b, c in bars)
    step = (w - left - 8) / len(bars)
    width = max(min(step - 3, 32), 2)
    unit = (h - top - bottom) / most

    def y(v: float, top_v: float) -> float:
        return top + (h - top - bottom) * (1 - v / top_v)

    grid = "".join(
        f"<line class='grid' x1='{left}' x2='{w - 8}' y1='{y(v, most):.1f}' y2='{y(v, most):.1f}'/>"
        f"<text class='tick' x='{left - 6}' y='{y(v, most) + 4:.1f}' text-anchor='end'>{v}</text>"
        for v in sorted({0, most // 2, most})
    )
    marks, labels = [], []
    every = _label_every(len(bars))
    for i, (day, a, b, c) in enumerate(bars):
        x = left + i * step + (step - width) / 2
        floor: float = h - bottom
        tip = _t("chart.bar_tip", day=day, right=a, wrong=b, waiting=c)
        # The results sit on the baseline, each at least 3.5 units tall however few; the waiting
        # are an outline over them, so the volume shows without hiding the results.
        for count, cls in ((a, "true"), (b, "false")):
            if count:
                tall = max(count * unit, 5.5)
                marks.append(
                    f"<rect class='{cls}' x='{x:.1f}' y='{floor - tall + 1:.1f}' width='{width:.1f}'"
                    f" height='{tall - 2:.1f}' rx='2'><title{tip}></title></rect>"
                )
                floor -= tall
        if c:
            tall = max((a + b + c) * unit - (h - bottom - floor), 3.0)
            marks.append(
                f"<rect class='wait' x='{x + 0.75:.1f}' y='{floor - tall + 1.75:.1f}'"
                f" width='{max(width - 1.5, 0.5):.1f}' height='{max(tall - 3.5, 0.5):.1f}' rx='2'>"
                f"<title{tip}></title></rect>"
            )
        if _labelled(i, len(bars), every):
            labels.append(
                f"<text class='tick' x='{x + width / 2:.1f}' y='{h - 8}' text-anchor='middle'>{day[5:]}</text>"
            )
    chart1 = (
        f"<svg viewBox='0 0 {w} {h}' role='img'{_t('chart.aria_made', 't-aria', kind=kind)}>"
        + grid
        + "".join(marks)
        + "".join(labels)
        + "</svg>"
    )
    legend1 = (
        f"<p class='legend'><span class='key true'></span><span{_t('chart.came_true')}></span>"
        f" <span class='key false'></span><span{_t('chart.did_not')}></span>"
        f" <span class='key wait'></span><span{_t('chart.waiting')}></span></p>"
    )
    rows1 = "".join(
        f"<tr><td>{day}</td><td>{a}</td><td>{b}</td><td>{c}</td></tr>" for day, a, b, c in bars
    )
    voided = f"<p class='meta'{_t('chart.voided', n=void)}></p>" if void else ""
    table = f"<details><summary{_t('chart.table')}></summary><div class='wide'><table><tr>"
    out = (
        head
        + f"<p class='meta'><b{_t('chart.by_made')}></b></p>"
        + legend1
        + chart1
        + voided
        + table
        + "".join(
            f"<th{_t(k)}></th>"
            for k in (
                "chart.made",
                "chart.came_true_head",
                "chart.did_not_head",
                "chart.waiting_head",
            )
        )
        + "</tr>"
        + rows1
        + "</table></div></details>"
    )
    if not scored:
        return out + "</section>"
    if not points:
        return out + f"<p class='meta'{_t('chart.known_none', 't-html')}></p></section>"
    known = points[-1][4]
    rows2 = "".join(
        f"<tr><td>{day}</td><td{_t('chart.of', right=rd, total=nd)}></td>"
        f"<td{_t('chart.of', right=r, total=n)}></td></tr>"
        for day, rd, nd, r, n in points
    )
    table2 = (
        table
        + "".join(
            f"<th{_t(k)}></th>" for k in ("chart.known", "chart.right_day", "chart.right_so_far")
        )
        + "</tr>"
        + rows2
        + "</table></div></details></section>"
    )
    if known < CHART_FLOOR:
        return out + f"<p class='meta'{_t('chart.few_table', 't-html', n=known)}></p>" + table2
    step2 = (w - left - 24) / max(len(points) - 1, 1)

    def px(i: int) -> float:
        return left + 8 + (i * step2 if len(points) > 1 else (w - left - 24) / 2)

    grid2 = "".join(
        f"<line class='grid' x1='{left}' x2='{w - 8}' y1='{y(v, 100):.1f}' y2='{y(v, 100):.1f}'/>"
        f"<text class='tick' x='{left - 6}' y='{y(v, 100) + 4:.1f}' text-anchor='end'"
        f"{_t('chart.percent', v=v)}></text>"
        for v in (0, 50, 100)
    )
    line = " ".join(
        f"{px(i):.1f},{y(100 * r / n, 100):.1f}" for i, (_, _, _, r, n) in enumerate(points)
    )
    dots, labels2 = [], []
    every2 = _label_every(len(points))
    for i, (day, rd, nd, r, n) in enumerate(points):
        tip = _t("chart.dot_tip", day=day, right=rd, decided=nd, so_far=r, total=n)
        dots.append(
            f"<circle class='day' cx='{px(i):.1f}' cy='{y(100 * rd / nd, 100):.1f}' r='4'><title{tip}></title></circle>"
        )
        if _labelled(i, len(points), every2):
            labels2.append(
                f"<text class='tick' x='{px(i):.1f}' y='{h - 8}' text-anchor='middle'>{day[5:]}</text>"
            )
    chart2 = (
        f"<svg viewBox='0 0 {w} {h}' role='img'{_t('chart.aria_known', 't-aria', kind=kind)}>"
        + grid2
        + f"<polyline class='so-far' points='{line}'/>"
        + "".join(dots)
        + "".join(labels2)
        + "</svg>"
    )
    return (
        out + f"<p class='meta'{_t('chart.by_known', 't-html')}></p>"
        f"<p class='legend'><span class='key dot'></span><span{_t('chart.share_day')}></span>"
        f" <span class='key line'></span><span{_t('chart.share_so_far')}></span></p>"
        + chart2
        + table2
    )


def day_section(
    kinds: Sequence[tuple[str, Sequence[Mapping[str, str]]]],
    unlisted: Sequence[Mapping[str, str]] = (),
) -> str:
    """The *Day by day* section: a switch between the kinds and each kind's charts; the page wires
    the switch and words every element. First comes *all together*: every kind's rows and
    ``unlisted``, those of no kind shown here, counted by the day made, with no shared score."""
    if not kinds:
        return ""
    every = [r for _, rows in kinds for r in rows] + list(unlisted)
    switch = "".join(
        f"<button type='button' data-kind='{k}'{_t('kind.' + k)}></button>"
        for k in ("all", *(k for k, _ in kinds))
    )
    return (
        f"<h2{_t('chart.head')}></h2><p{_t('chart.intro')}></p>"
        f"<div class='switch' role='group'{_t('chart.switch', 't-aria')}>{switch}</div>"
        + day_charts("all", every, scored=False)
        + "".join(day_charts(k, rows) for k, rows in kinds)
    )


def kind_rows(
    kinds: Sequence[tuple[str, Sequence[Mapping[str, str]]]],
) -> list[dict[str, object]]:
    """Step 80's Stats (docs/steps/new-page.md): each kind's predictions as [market, grade, base
    rate], the void left out, for the page to count by region; kinds are never added together."""
    return [
        {
            "kind": kind,
            "rows": [
                [r.get("market", ""), r.get("grade", ""), r.get("base_rate", "")]
                for r in rows
                if r.get("grade") != "void"
            ],
        }
        for kind, rows in kinds
    ]


def _slug(value: str) -> str:
    """A closed list's value as a catalog select's option: ``doesn't hold`` is ``doesn_t_hold``."""
    return re.sub(r"\W+", "_", value).strip("_") or "none"


def write_stats(
    path: Path,
    rows: Sequence[Mapping[str, str]],
    promoted: set[str],
    ledger: Sequence[Mapping[str, str]] = (),
    kinds: Sequence[tuple[str, Sequence[Mapping[str, str]]]] = (),
) -> None:
    """The stats page in every language: the tally, the record by kind, and every guess with its
    grade and review; English at ``path``, each other language at ``<code>/index.html`` beside
    it (step 96, row 2b). Each guess's statement and reasoning in the language from
    ``langs/<day>.json`` where its English is unchanged, else in English, marked (row 4a); the
    review likewise from ``reviews.json`` (row 4d)."""
    page = files("fortuneteller").joinpath("stats.html").read_text()
    langs = read_langs(path.parent.parent / "langs")
    found = path.parent.parent / "reviews.json"
    reviews = json.loads(found.read_text()) if found.exists() else {}
    for lang in LANGUAGES:
        out = path if lang == "en" else path.parent / lang / "index.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        body = _stats_body(lang, path, rows, promoted, ledger, langs, reviews)
        written = (
            page.replace('<html lang="en">', f'<html lang="{lang}">')
            .replace("__STATS_TITLE__", _attr(say(lang, "sub.title")))
            .replace("__STATS_DESCRIPTION__", _attr(say(lang, "sub.description")))
            .replace("__STATS_BODY__", body)
            .replace("__THEME_LABEL__", _attr(say(lang, "theme.dark")))
            .replace("__FONTS__", "../fonts/" if lang == "en" else "../../fonts/")
        )
        where = "predicts/stats/" + ("" if lang == "en" else lang + "/") + "index.html"
        out.write_text(
            with_head(
                written, where, lang, "stats", say(lang, "sub.title"), say(lang, "sub.description")
            )
        )


def _attr(text: str) -> str:
    from html import escape

    return escape(text)


def read_langs(folder: Path) -> dict[str, Any]:
    """Step 96, row 4a: every day's ``langs/<day>.json``, by day."""
    if not folder.is_dir():
        return {}
    return {p.stem: json.loads(p.read_text()) for p in sorted(folder.glob("*.json"))}


def guess_text(
    lang: str, r: Mapping[str, str], langs: Mapping[str, Any], kind: str = "ledger"
) -> tuple[str, str, bool]:
    """A ledger guess's statement and reasoning in ``lang`` from its day's ``langs`` record, when
    its English there is the ledger's; else the English, and true."""
    pair = {"statement": r.get("statement") or "", "why": r.get("reasoning") or ""}
    found = langs.get(r.get("stated", ""), {}).get(guess_key(r), {}).get(kind) or {}
    text = found.get("texts", {}).get(lang) if found.get("en_hash") == en_hash(pair) else None
    if not text:
        return pair["statement"], pair["why"], True
    return str(text["statement"]), str(text["why"]), False


def _stats_body(
    lang: str,
    path: Path,
    rows: Sequence[Mapping[str, str]],
    promoted: set[str],
    ledger: Sequence[Mapping[str, str]],
    langs: Mapping[str, Any] | None = None,
    reviews: Mapping[str, Any] | None = None,
) -> str:
    """One language's stats page body; every word a catalog key but the guesses' own texts."""
    from html import escape

    up = "../" if lang == "en" else "../../"
    ask = "" if lang == "en" else f"?lang={lang}"

    def value(key: str, v: str) -> str:
        if not v:
            return say(lang, "sub.none")
        if key == "tag":
            return say(lang, "sub.tag", tag=_slug(v))
        if key == "confidence":
            return say(lang, "sub.confidence_value", c=_slug(v))
        if key == "horizon":
            return say(lang, "sub.horizon", h=_slug(v))
        return v

    def table(key: str, title: str) -> str:
        lines = [
            f"<tr><td>{escape(value(key, '' if r[key] == '(none)' else str(r[key])))}"
            f"{say(lang, 'sub.promoted') if key == 'tag' and r[key] in promoted else ''}</td>"
            f"<td>{say(lang, 'chart.of', right=r['came_true'], total=r['guesses'])}</td>"
            f"<td>{say(lang, 'chart.of', right=r['evenings_right'], total=r['evenings'])}</td>"
            f"<td>{say(lang, 'sub.verdict', v=_slug(str(r['verdict'])))}</td></tr>"
            for r in guess_record([r for r in rows if r.get("prompt") != BY_HAND], key)
        ]
        head = (
            f"<h2>{say(lang, title)}</h2><div class='wide'><table><tr><th></th>"
            f"<th>{say(lang, 'sub.came_true_head')}</th><th>{say(lang, 'sub.evenings_head')}</th>"
            f"<th>{say(lang, 'sub.verdict_head')}</th></tr>"
        )
        return head + "".join(lines) + "</table></div>" if lines else ""

    def item(r: Mapping[str, str]) -> str:
        grade = r.get("grade") or "open"
        statement, reasoning, english = guess_text(lang, r, langs or {})
        marked = " " + escape(say(lang, "guess.in_english")) if english and lang != "en" else ""
        market = r["market"]
        named = say(lang, f"plain.{market}") if market in PLAIN_MARKETS else market
        move = ""
        if r.get("move"):
            a, _, b = r["move"].partition(" to ")
            move = " (" + escape(say(lang, "sub.move", a=float(a), b=float(b))) + ")"
        parts = [
            f"<li class='{escape(grade.replace(' ', '-'))}'><div class='meta'>"
            + escape(
                say(
                    lang,
                    "sub.meta",
                    first=r["stated"],
                    last=r["last"],
                    market=named,
                    way=r["direction"],
                    tag=say(lang, "sub.tag", tag=_slug(r.get("tag") or "")),
                    c=_slug(r.get("confidence") or ""),
                )
            )
            + f" · <b>{escape(say(lang, 'sub.grade', g=_slug(grade)))}</b>{move}</div>",
            f"<p class='statement'>{escape(statement)}{marked}</p>",
        ]
        if reasoning:
            parts.append(f"<p>{say(lang, 'sub.reasoning', text=escape(reasoning))}</p>")
        if r.get("review"):
            said, in_english = review_text(lang, r, reviews or {})
            mark = " " + escape(say(lang, "guess.in_english")) if in_english else ""
            parts.append(f"<p>{say(lang, 'sub.review', text=escape(said) + mark)}</p>")
        if r.get("source"):
            parts.append(
                f"<p><a href='{escape(r['source'])}' rel='noopener nofollow'>"
                f"{say(lang, 'sub.news')}</a></p>"
            )
        return "".join(parts) + "</li>"

    def against_base() -> str:
        records = [excess_record(ledger, g) for g in ("news", "grounded")]
        if not any(r["counted"] for r in records):
            return ""
        lines = "".join(
            f"<tr><td>{say(lang, 'sub.guesser', g=r['guesser'])}</td>"
            f"<td>{say(lang, 'chart.of', right=r['right'], total=r['counted'])}</td>"
            f"<td>{num(lang, float(str(r['expected'])), 1)}</td>"
            f"<td>{_signed_tenth(lang, float(str(r['excess'])))}</td>"
            f"<td>{say(lang, 'sub.verdict', v=_slug(str(r['verdict'])))}</td></tr>"
            for r in records
        )
        heads = "".join(
            f"<th>{say(lang, k)}</th>"
            for k in ("sub.guesser_head", "sub.base_came_true", "sub.expected", "sub.excess")
        )
        return (
            f"<h2>{say(lang, 'sub.base_head')}</h2><p>{say(lang, 'sub.base_text')}</p>"
            f"<div class='wide'><table><tr>{heads}<th>{say(lang, 'sub.verdict_head')}</th></tr>"
            + lines
            + "</table></div>"
        )

    t = forecast_tally(rows)
    newest = sorted(rows, key=lambda r: (r["stated"], r["last"]), reverse=True)
    lessons = (path.parent.parent / "lessons.md").exists()
    return (
        f"<h1>{say(lang, 'sub.title')}</h1>"
        f"<p class='lede'>{say(lang, 'sub.lede', right=t['came_true'], wrong=t['did_not'], open=t['open'])}</p>"
        f"<p><a href='{up}{ask}'>{say(lang, 'sub.back')}</a>"
        + (f" · <a href='{up}lessons.md'>{say(lang, 'sub.lessons')}</a>" if lessons else "")
        + "</p>"
        + f"<p>{say(lang, 'sub.charts', stats=f'{up}{ask}#all-stats')}</p>"
        + against_base()
        + "".join(table(k, title) for k, title in STATS_KEYS)
        + f"<h2>{say(lang, 'sub.every')}</h2><ol class='all'>"
        + "".join(item(r) for r in newest)
        + "</ol>"
    )


def _signed_tenth(lang: str, n: float) -> str:
    """``n`` to one digit with its sign, as Python's ``+.1f`` gives it: zero is plus."""
    shown = num(lang, abs(n), 1)
    return say(lang, "sub.signed", sign="minus" if n < 0 else "plus", n=shown)


def stated_forecasts(
    con: duckdb.DuckDBPyConnection, data: Mapping[str, object], today: date, kept_path: Path
) -> dict[str, object]:
    """Step 48 on the evening's page: the long runs measured, the kept forecasts graded, the new
    ones kept, and what the page states with the tally."""
    try:
        home = home_prices(_fred_key("scoreboard"))
    except sources.FredError as exc:
        print(f"scoreboard: home prices: {exc}", file=sys.stderr)
        home = []
    uk, meta = uk_food()
    canada, canada_meta = canada_food()
    germany, germany_meta = germany_food()
    swiss, swiss_meta = swiss_food()
    china, china_meta = china_food()
    us = food_prices(_fred_key("scoreboard"))
    meta |= canada_meta | germany_meta | swiss_meta | china_meta | us_food_changes(us)
    food = {**us, **uk, **canada, **germany, **swiss, **china}
    every = long_runs(con, home, food)
    runs = [r for r in every if r["market"] not in food]
    rows = _read_rows(kept_path)
    basket_path = kept_path.parent / "basket.csv"
    kept = grade_forecasts(_read_rows(basket_path), lambda m: food.get(m, []))
    lines = basket([r for r in every if r["market"] in food], kept, today, meta)
    kept = keep_forecasts(kept, [line for line in lines if "row" in line], today)
    if kept:
        _write_rows(basket_path, FORECAST_FIELDS, kept)

    def closes(market: str) -> Sequence[sources.DailyClosingPrice]:
        return home if market == HOME else study.stored_closes(market, con)

    rows = grade_forecasts(rows, closes)
    told = stated({**data, "forecasts": runs}, today, rows)
    rows = keep_forecasts(rows, told, today)
    _write_rows(kept_path, FORECAST_FIELDS, rows)
    ledger_path = kept_path.parent / "our-guesses.csv"
    approved = _read_rows(kept_path.parent / "front.csv")
    ledger = mark_shown([_ledger_row(r) for r in _read_rows(ledger_path)], approved, today)
    if ledger:
        _write_rows(ledger_path, GUESS_FIELDS, ledger)
    guesses = [g for g in ledger if g["guesser"] == "news"]
    calls = data.get("calls") or []
    assert isinstance(calls, list)
    grades = {"right": CAME_TRUE, "wrong": DID_NOT, "void": "void"}
    live = [
        {
            "stated": c["day"],
            "last": c["day"],
            "market": c.get("market") or "",
            "grade": grades.get(c.get("grade") or "", ""),
        }
        for c in calls
        if c.get("direction")
    ]
    kinds = list(
        zip(
            KINDS,
            (guesses, [g for g in ledger if g["guesser"] == "grounded"], rows, kept, live),
        )
    )
    write_stats(
        kept_path.parent / "stats" / "index.html",
        guesses,
        promoted_tags(guesses),
        ledger,
        kinds,
    )
    shown = [g for g in ledger if g.get("shown") and g.get("grade") != "void"]
    return {
        "front_tally": forecast_tally(shown),
        "guess_tally": forecast_tally([g for g in guesses if g.get("grade") != "void"]),
        "stated": [{k: v for k, v in t.items() if k != "row"} for t in told],
        "tally": forecast_tally(rows),
        "kept_since": rows[0]["stated"] if rows else None,
        "basket": [
            {k: v for k, v in line.items() if k != "row"} | {"forecast": "row" in line}
            for line in lines
        ],
        "basket_tally": forecast_tally(kept),
        "usda": usda_lines() or kept_usda(kept_path.parent / "index.html"),
        "sayings": _page_sayings(con),
        "days": write_days(ledger, kept_path.parent / "days"),
        "langs": sorted(q.stem for q in (kept_path.parent / "langs").glob("*.json")),
        "kinds": kind_rows(kinds),
        "charts": day_section(kinds, [g for g in ledger if g["guesser"] == "oil"]),
    }


DAY_FIELDS = (
    "market",
    "horizon",
    "direction",
    "first",
    "last",
    "statement",
    "reasoning",
    "guesser",
    "grade",
    "move",
    "base_rate",
)


def write_days(ledger: Sequence[Mapping[str, str]], out: Path) -> dict[str, list[list[str]]]:
    """Step 80's History (docs/steps/new-page.md): each day's ledger rows as ``out/<day>.json``,
    loaded when that day's panel opens, and the index the page heads its panels with: each day's
    markets and grades, newest day first."""
    days: dict[str, list[Mapping[str, str]]] = {}
    for row in ledger:
        days.setdefault(row["stated"], []).append(row)
    out.mkdir(parents=True, exist_ok=True)
    for day, rows in days.items():
        text = json.dumps([{k: r.get(k, "") for k in DAY_FIELDS} for r in rows], ensure_ascii=False)
        (out / f"{day}.json").write_text(text + "\n")
    return {
        day: [[r["market"], r.get("grade", "")] for r in days[day]]
        for day in sorted(days, reverse=True)
    }


def promoted_tags(guesses: Sequence[Mapping[str, str]]) -> set[str]:
    """The tags whose record of the news guesser's own guesses holds."""
    own = [g for g in guesses if g.get("prompt") != BY_HAND]
    return {str(t["tag"]) for t in guess_record(own, "tag") if t["verdict"] == "holds"}


def draft_front(folder: Path, today: date) -> list[dict[str, str]]:
    """Step 58 (docs/steps/publishing-schedule.md): the guesses found on the published front page
    marked shown, and the day's proposal of the front page's guesses, written to
    ``front-next.csv``."""
    approved = _read_rows(folder / "front.csv")
    ledger_path = folder / "our-guesses.csv"
    ledger = mark_shown([_ledger_row(r) for r in _read_rows(ledger_path)], approved, today)
    if ledger:
        _write_rows(ledger_path, GUESS_FIELDS, ledger)
    guesses = [g for g in ledger if g["guesser"] == "news"]
    # Step 76, step 2 (docs/steps/oil-expert.md): the oil guesser's guesses join the day's pool.
    pool = [g for g in ledger if g["guesser"] in FRONT_GUESSERS]
    proposal = front_proposal(approved, pool, ledger, promoted_tags(guesses), today)
    _write_rows(folder / "front-next.csv", FRONT_FIELDS, proposal)
    return proposal


def _draft(_args: argparse.Namespace) -> int:
    today = _now().astimezone(sources.NEW_YORK).date()
    folder = settings.scoreboard_dir.parent / "predicts"
    proposal = draft_front(folder, today)
    print(f"draft: {len(proposal)} guesses proposed for the front page")
    return 0


REPO = "diykorey/fortuneteller"
APPROVE_FIELDS = (
    ("market", "Market"),
    ("direction", "Direction"),
    ("last", "Last day"),
    ("statement", "Says"),
    ("why", "Why"),
    ("source", "Source"),
    ("withdrawn", "Withdrawn"),
)


def _gh(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(["gh", "-R", REPO, *args], capture_output=True, text=True, check=False)


def _gh_api(path: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["gh", "api", "-H", "Accept: application/vnd.github.raw", f"repos/{REPO}/{path}"],
        capture_output=True,
        text=True,
        check=False,
    )


def draft_cards(rows: Sequence[Mapping[str, str]]) -> str:
    """Every card of a front pull request in full, as ``approve`` prints it."""
    out = []
    for i, r in enumerate(rows, 1):
        out.append(f"Card {i}")
        out += [f"  {label}: {r[key]}" for key, label in APPROVE_FIELDS if r.get(key)]
    return "\n".join(out)


def approve(answer: Callable[[], str], show: Callable[[str], None], ask: bool, merge: bool) -> int:
    """Step 58: the open front pull request printed card by card; merged, at the commit printed
    and only with its checks passed, on ``yes`` (asked when ``ask``) or when ``merge``."""
    listed = _gh("pr", "list", "--state", "open", "--json", "number,headRefName,headRefOid")
    if listed.returncode:
        show(f"approve: gh pr list failed: {listed.stderr.strip()}")
        return 1
    fronts = [p for p in json.loads(listed.stdout or "[]") if p["headRefName"].startswith("front-")]
    if not fronts:
        show("approve: no front pull request is open")
        return 0
    pr = max(fronts, key=lambda p: p["headRefName"])
    body = _gh_api(f"contents/docs/predicts/front.csv?ref={pr['headRefOid']}")
    if body.returncode:
        show(f"approve: reading front.csv failed: {body.stderr.strip()}")
        return 1
    rows = list(csv.DictReader(body.stdout.splitlines()))
    show(f"{pr['headRefName']} (#{pr['number']}), {len(rows)} cards:\n" + draft_cards(rows))
    if not merge and not ask:
        return 0
    if ask and answer().strip().lower() not in ("y", "yes"):
        show("approve: left open")
        return 0
    if _gh("pr", "checks", str(pr["number"])).returncode:
        show("approve: its checks have not all passed; left open")
        return 1
    merged = _gh(
        "pr",
        "merge",
        str(pr["number"]),
        "--merge",
        "--delete-branch",
        "--match-head-commit",
        pr["headRefOid"],
    )
    if merged.returncode:
        show(
            f"approve: not merged, it changed since it was printed or failed: {merged.stderr.strip()}"
        )
        return 1
    show(f"approve: {pr['headRefName']} merged")
    return 0


def _approve(args: argparse.Namespace) -> int:
    return approve(
        lambda: input("Publish these cards? [y/N] "), print, not (args.print or args.yes), args.yes
    )


def _scoreboard(_args: argparse.Namespace) -> int:
    try:
        rows = study.read_calls(settings.calls_path)
    except ValueError as exc:
        print(f"scoreboard: {exc}", file=sys.stderr)
        return 1
    con = db.get_connection()
    db.init_db(con=con)
    if db.count_rows("event_instances", con=con) == 0 or db.count_rows("daily_bars", con=con) == 0:
        print(
            "scoreboard: no releases or prices stored; run `fortuneteller load-releases`, "
            "`load-prices` and `load-surprises` first",
            file=sys.stderr,
        )
        return 1
    today = _now().astimezone(sources.NEW_YORK).date()
    try:
        graded, bad = _read_guesses(con)
    except (OSError, subprocess.CalledProcessError) as exc:
        print(f"scoreboard: the guesses cannot be read: {exc}", file=sys.stderr)
        return 1
    ahead = None
    try:
        ahead = week_ahead(con, today, settings.cache_dir)
    except sources.CalendarError as exc:
        print(f"scoreboard: the week ahead: {exc}", file=sys.stderr)
    watch = None
    try:
        watch = week_watch(today, settings.cache_dir)
    except sources.CalendarError as exc:
        print(f"scoreboard: also on the calendar: {exc}", file=sys.stderr)
    try:
        data = scoreboard_data(
            rows, con, today, graded, bad, ahead, watch, lambda d: sources.fetch_earnings_day(d)
        )
    except ValueError as exc:
        print(f"scoreboard: {exc}", file=sys.stderr)
        return 1
    text = json.dumps(data, indent=1, ensure_ascii=False) + "\n"
    page = files("fortuneteller").joinpath("scoreboard.html").read_text()
    out = settings.scoreboard_dir
    out.mkdir(parents=True, exist_ok=True)
    (out / "data.json").write_text(text)
    # Inside <script>, a "<" in the data could end the element; JSON reads < as the same "<".
    embedded = text.replace("<", "\\u003c")
    (out / "index.html").write_text(
        with_head(
            page.replace(SCOREBOARD_DATA_MARK, embedded),
            "scoreboard/index.html",
            "en",
            "scoreboard",
            "FortuneTeller scoreboard",
            "A headline, answered with what followed every past event of its kind.",
        )
    )
    predicts = out.parent / "predicts"
    predicts.mkdir(parents=True, exist_ok=True)
    told = {
        "written": data.get("written"),
        **stated_forecasts(con, data, today, predicts / "forecasts.csv"),
    }
    markets, stated = data.get("markets", []), told["stated"]
    assert isinstance(markets, list) and isinstance(stated, list)
    shown_markets = [str(m) for m in markets] + [str(s["market"]) for s in stated]
    for name in ("front.csv", "our-guesses.csv"):
        if (predicts / name).exists():
            shown_markets += [r["market"] for r in _read_rows(predicts / name)]
    missing = unplaced(shown_markets)
    if missing:
        print(f"scoreboard: no region for {', '.join(missing)}; add it to REGIONS", file=sys.stderr)
        return 1
    told["regions"] = REGIONS
    told["pump_today"] = pump_today_shown(predicts, settings.seed_dir)
    write_predicts(predicts, predicts_page(told))
    write_page_files(predicts)
    write_site_files(out.parent)
    events = data["events"]
    assert isinstance(events, list)
    print(
        f"scoreboard: {len(events)} events, {len(rows)} call rows, data to {data['data_until']}; "
        f"written to {out}"
    )
    return 0


# Step 62 (docs/steps/big-moves-explained.md): each weekday's big moves in the markets we track,
# checked against our open calls, forecasts and guesses and explained from the news, and the day's
# news scanned for big moves in markets we do not track. Neither file changes a call or a guess.
BIG_MOVE_SD = 3
BIG_MOVE_BASE = 504
BIG_MOVE_BACK = 5
BIG_MOVE_KINDS = ("measured", "scheduled", "unscheduled", "nothing found")
NOTHING_FOUND = "nothing found"
BIG_MOVE_FIELDS = (
    "day",
    "market",
    "move",
    "deviations",
    "covered",
    "right",
    "kind",
    "flow",
    "reason",
    "link",
    "model",
)
NEWS_MOVE_FIELDS = ("day", "market", "symbol", "move", "link", "model")
NEWS_SCAN_MOST = 20


class BigMove(NamedTuple):
    day: date
    market: str
    move: float
    deviations: float


def big_moves(
    market: str, closes: Sequence[sources.DailyClosingPrice], unit: str, days: Iterable[date]
) -> list[BigMove]:
    """The moves on ``days`` at least ``BIG_MOVE_SD`` standard deviations (about their mean,
    dividing by their count, as step 40) of the ``BIG_MOVE_BASE`` moves before; a pair of closes
    further apart than a hole allows is no move, as in ``study.daily_moves``."""
    wanted = set(days)
    moves = [
        (after.day, study.release_move(before, after, unit))
        for before, after in zip(closes, closes[1:], strict=False)
        if (after.day - before.day).days <= study.MAX_CLOSE_GAP_DAYS
    ]
    found = []
    for i in range(BIG_MOVE_BASE, len(moves)):
        day, move = moves[i]
        if day not in wanted:
            continue
        sd = statistics.pstdev(m for _, m in moves[i - BIG_MOVE_BASE : i])
        if sd > 0 and round(abs(move) / sd, 9) >= BIG_MOVE_SD:
            found.append(BigMove(day, market, move, abs(move) / sd))
    return found


def coverage(
    move: BigMove,
    calls: Sequence[study.LoggedCall],
    forecasts: Sequence[Mapping[str, str]],
    guesses: Sequence[Mapping[str, str]],
) -> tuple[str, str]:
    """Whether an open row on the move's market, up or down, spans its close, and whether it
    pointed the move's way: ``yes``, ``no``, or ``both`` when rows point both ways."""
    ways = {
        "up" if c.direction > 0 else "down"
        for c in calls
        if c.instrument == move.market and c.day == move.day and c.direction
    }
    day = move.day.isoformat()
    ways |= {
        r["direction"]
        for r in forecasts
        if r.get("market") == move.market
        and r.get("direction") in ("up", "down")
        and r.get("first", "") <= day <= r.get("last", "")
    }
    for r in guesses:
        if r.get("market") != move.market or r.get("direction") not in ("up", "down"):
            continue
        try:
            if guess_start(r) <= move.day <= date.fromisoformat(r["last"]):
                ways.add(r["direction"])
        except (KeyError, ValueError):
            continue
    if not ways:
        return "no", ""
    if len(ways) == 2:
        return "yes", "both"
    return "yes", "yes" if ways == {"up" if move.move > 0 else "down"} else "no"


def read_reason(answer: str, flow_names: Iterable[str]) -> dict[str, str]:
    """The kind, flow, reason and link of the model's answer; a reason with no link, or a
    *measured* kind naming no flow we measure, is not taken at its word. An answer with no object
    of a known kind raises ``ValueError``."""
    found = _json_list(answer)
    item = found[0] if found and isinstance(found[0], dict) else None
    if item is None or item.get("kind") not in BIG_MOVE_KINDS:
        raise ValueError("no reason of a known kind in the answer")
    kind, flow = str(item["kind"]), str(item.get("flow") or "")
    reason, link = str(item.get("reason") or "").strip(), str(item.get("link") or "").strip()
    if kind == NOTHING_FOUND or not reason or not link.startswith(("http://", "https://")):
        return {"kind": NOTHING_FOUND, "flow": "", "reason": "", "link": ""}
    if kind == "measured" and flow not in set(flow_names):
        kind = "scheduled"
    return {
        "kind": kind,
        "flow": flow if kind == "measured" else "",
        "reason": reason,
        "link": link,
    }


def scan_names() -> dict[str, list[str]]:
    """Each tracked market's names for the news scan: its own and its plain one."""
    names = market_names()
    return {
        m: list(dict.fromkeys([names.get(m, m), PLAIN_MARKETS.get(m, names.get(m, m))]))
        for m in study.MVP_PRICE_SERIES
    }


def read_scan(answer: str, day: date, known: Mapping[str, Sequence[str]]) -> list[dict[str, str]]:
    """The news scan's rows for ``day``: each market named with a link, its symbol kept only if
    we track it, or found from a name of ours it gives exactly; one row with no market when the
    news named none. No list raises ``ValueError``."""
    found = _json_list(answer)
    if found is None:
        raise ValueError("no list in the answer")
    tracked = set(known)
    by_name = {n.lower().removeprefix("the "): m for m, names in known.items() for n in names}
    rows = []
    for item in found[:NEWS_SCAN_MOST]:
        if not isinstance(item, dict):
            continue
        market, link = str(item.get("market") or "").strip(), str(item.get("link") or "").strip()
        if not market or not link.startswith(("http://", "https://")):
            continue
        symbol = str(item.get("symbol") or "")
        if symbol not in tracked:
            symbol = by_name.get(market.lower().removeprefix("the "), "")
        rows.append(
            {
                "day": day.isoformat(),
                "market": market,
                "symbol": symbol,
                "move": str(item.get("move") or ""),
                "link": link,
                "model": GUESS_MODEL,
            }
        )
    return rows or [{"day": day.isoformat(), "model": GUESS_MODEL}]


def _recent_weekdays(last: date, count: int) -> list[date]:
    days: list[date] = []
    day = last
    while len(days) < count:
        if day.weekday() < 5:
            days.append(day)
        day -= timedelta(days=1)
    return sorted(days)


def _shown_move(move: float, unit: str) -> str:
    return f"{move:+.0f} basis points" if unit == "bps" else f"{move:+.1%}"


def _big_moves(_args: argparse.Namespace) -> int:
    con = db.get_connection()
    db.init_db(con=con)
    last = study.stored_until(con)
    if last is None:
        print("big-moves: no daily_bars stored; run `fortuneteller load-prices` first")
        return 0
    days = _recent_weekdays(last, BIG_MOVE_BACK)
    folder = settings.calls_path.parent
    moves_path, news_path = folder / "big-moves.csv", folder / "news-moves.csv"
    predicts = settings.scoreboard_dir.parent / "predicts"
    calls = study.read_calls(settings.calls_path) if settings.calls_path.exists() else []
    forecasts = _read_rows(predicts / "forecasts.csv")
    guesses = _read_rows(predicts / "our-guesses.csv")
    names = market_names()
    flow_names = [flow.cli_name for flow in flows.EVENT_FLOWS]
    rows = {(r["day"], r["market"]): r for r in _read_rows(moves_path)}
    asked = failed = 0
    for market, series in study.MVP_PRICE_SERIES.items():
        try:
            closes = study.stored_closes(market, con)
        except ValueError:
            continue
        for m in big_moves(market, closes, series.unit, days):
            key = (m.day.isoformat(), market)
            if rows.get(key, {}).get("kind"):
                continue
            covered, right = coverage(m, calls, forecasts, guesses)
            row = {
                "day": key[0],
                "market": market,
                "move": f"{m.move:.6g}",
                "deviations": f"{m.deviations:.2f}",
                "covered": covered,
                "right": right,
                "model": GUESS_MODEL,
            }
            prompt = _prompt(
                "big_move_prompt.txt",
                day=key[0],
                plain=PLAIN_MARKETS.get(market, names.get(market, market)),
                market=market,
                move=_shown_move(m.move, series.unit),
                deviations=f"{m.deviations:.1f}",
                flows=", ".join(flow_names),
            )
            asked += 1
            try:
                row |= read_reason(_run_model(prompt, web=True), flow_names)
            except (OSError, subprocess.SubprocessError, ValueError, KeyError, TypeError) as exc:
                failed += 1
                print(f"big-moves: {market} on {key[0]} not asked: {exc}", file=sys.stderr)
            rows[key] = row
    _write_rows(moves_path, BIG_MOVE_FIELDS, [rows[k] for k in sorted(rows)])
    news = _read_rows(news_path)
    scanned = {r["day"] for r in news}
    for day in days:
        if day.isoformat() in scanned:
            continue
        markets = "\n".join(f"{m}: {' / '.join(n)}" for m, n in scan_names().items())
        prompt = _prompt("news_scan_prompt.txt", day=day.isoformat(), markets=markets)
        try:
            news += read_scan(_run_model(prompt, web=True), day, scan_names())
        except (OSError, subprocess.SubprocessError, ValueError, KeyError, TypeError) as exc:
            print(f"big-moves: the news of {day} not scanned: {exc}", file=sys.stderr)
    _write_rows(news_path, NEWS_MOVE_FIELDS, sorted(news, key=lambda r: r["day"]))
    print(
        f"big-moves: {days[0]} to {days[-1]}, {asked} asked, {failed} failed; "
        f"{len(rows)} big moves and {len(news)} news rows kept"
    )
    return 0


# Step 96, row 4a (docs/steps/languages.md): a day's guesses in eight more languages, written
# natively from fact sheets, checked by code (part 1) and a fresh reader (part 2), kept in
# docs/predicts/langs/<day>.json.
LANG_NAMES = {
    "en": "English",
    "fr": "French",
    "de": "German",
    "it": "Italian",
    "es": "Spanish",
    "nl": "Dutch",
    "zh-Hans": "Simplified Chinese",
    "ja": "Japanese",
    "uk": "Ukrainian",
}
# A number followed by one of these is read as one value: "1.858 billion" and "18.58亿" agree.
SCALES: dict[str, dict[str, float]] = {
    "en": {"thousand": 1e3, "million": 1e6, "billion": 1e9, "trillion": 1e12},
    "fr": {"mille": 1e3, "millions?": 1e6, "milliards?": 1e9},
    "de": {"Tausend": 1e3, "Mio\\.": 1e6, "Millionen": 1e6, "Million": 1e6, "Mrd\\.": 1e9}
    | {"Milliarden": 1e9, "Milliarde": 1e9, "Billionen": 1e12, "Billion": 1e12},
    "it": {"mila": 1e3, "milion[ei]": 1e6, "miliard[oi]": 1e9},
    "es": {"mil millones": 1e9, "mil": 1e3, "millones": 1e6, "millón": 1e6},
    "nl": {"duizend": 1e3, "miljoen": 1e6, "miljard": 1e9},
    "uk": {"тис\\.": 1e3, "тисяч[аі]?": 1e3, "млн": 1e6, "мільйон(?:а|ів)?": 1e6}
    | {"млрд": 1e9, "мільярд(?:а|ів)?": 1e9},
    "zh-Hans": {"万亿": 1e12, "百万": 1e6, "千万": 1e7, "万": 1e4, "亿": 1e8, "千": 1e3},
    "ja": {"兆": 1e12, "百万": 1e6, "千万": 1e7, "万": 1e4, "億": 1e8, "千": 1e3},
}
DECIMAL_COMMA = {"fr", "de", "it", "es", "nl", "uk"}
# The English guessers' number words, read as numbers in the English (its "two more rate
# increases" is the 2 a German text writes); in any other language a number word fails.
EN_NUMBER_WORDS = {
    "zero": 0,
    "two": 2,
    "three": 3,
    "four": 4,
    "five": 5,
    "six": 6,
    "seven": 7,
    "eight": 8,
    "nine": 9,
    "ten": 10,
    "eleven": 11,
    "twelve": 12,
    "twenty": 20,
    "dozen": 12,
    "hundred": 100,
    "thousand": 1e3,
    "million": 1e6,
    "billion": 1e9,
}
# English words whose number may be on the sheet or not: "a fourth straight day" is noted as 4,
# "twice" as 2 times, "a quarter" as 3 months.
EN_MAY_COUNT: dict[str, float] = {
    "twice": 2,
    "second": 2,
    "both": 2,
    "third": 3,
    "quarter": 3,
    "fourth": 4,
}
EN_MAY_COUNT |= {"fifth": 5, "sixth": 6, "seventh": 7, "eighth": 8, "ninth": 9, "tenth": 10}
EN_MAY_COUNT |= {"half": 0.5}
# The number words that may be on no note once the extractor was asked twice: "over the next two
# weeks", "two things could prove us wrong".
EN_MAY_MISS = {w: n for w, n in EN_NUMBER_WORDS.items() if 2 <= n <= 12}


def guess_key(r: Mapping[str, str]) -> str:
    return "|".join((r["market"], r["direction"], r["last"], r.get("guesser") or "news"))


def guess_pairs(
    rows: Sequence[Mapping[str, str]], front: Sequence[Mapping[str, str]], day: str
) -> dict[str, dict[str, dict[str, str]]]:
    """Each of the day's ledger guesses' English: its ``ledger`` pair (History, the stats sub-page)
    and, when ``front.csv`` has a row paired with it the page's way, its ``front`` pair (Today)."""

    def key(r: Mapping[str, str]) -> tuple[str, str, str]:
        return (r["market"], r["direction"], r["last"])

    out: dict[str, dict[str, dict[str, str]]] = {}
    for r in rows:
        out[guess_key(r)] = {"ledger": {"statement": r["statement"], "why": r["reasoning"]}}
    used: set[int] = set()
    for p in (p for p in front if p.get("stated") == day and not p.get("withdrawn")):
        at = next((i for i, r in enumerate(rows) if i not in used and key(r) == key(p)), None)
        if at is not None:
            used.add(at)
            out[guess_key(rows[at])]["front"] = {"statement": p["statement"], "why": p["why"]}
    return out


def front_with_guessers(predicts: Path) -> list[dict[str, str]]:
    """``front.csv``'s rows, each with the guesser of the ledger row ``guess_pairs`` pairs it with:
    the file has no such column, and a translation is kept under its guesser's name."""

    def key(r: Mapping[str, str]) -> tuple[str, str, str, str]:
        return (r["stated"], r["market"], r["direction"], r["last"])

    def rows(name: str) -> list[dict[str, str]]:
        return _read_rows(predicts / name) if (predicts / name).exists() else []

    guessers: dict[tuple[str, str, str, str], str] = {}
    for r in rows("our-guesses.csv"):
        guessers.setdefault(key(r), r.get("guesser") or "news")
    return [{**r, "guesser": guessers.get(key(r), "news")} for r in rows("front.csv")]


def en_hash(pair: Mapping[str, str]) -> str:
    import hashlib

    return hashlib.sha256(f"{pair['statement']}\n{pair['why']}".encode()).hexdigest()


STATED_DATE = re.compile(
    r"\b(\d{4})-(\d{2})-(\d{2})\b|\b(January|February|March|April|May|June|July|August|September|"
    r"October|November|December) (\d{1,2})(?:st|nd|rd|th)?\b(?:,? (\d{4}))?"
)
MONTH_NUMBER = {m: i for i, m in enumerate(calendar.month_name) if m}


def guess_from(r: Mapping[str, str], statement: str | None = None) -> str:
    """The day whose close a guess compares with: the date its English statement names other than
    its end, on or before its first close; else the last weekday on or before the day it was
    stated, and before its first close."""

    def back(d: date) -> date:
        while d.weekday() >= 5:
            d -= timedelta(days=1)
        return d

    first = date.fromisoformat(r["first"])
    stated = date.fromisoformat(r["stated"])
    named = []
    for m in STATED_DATE.finditer(statement if statement is not None else r.get("statement", "")):
        if m.group(1):
            d = date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
        else:
            year = int(m.group(6)) if m.group(6) else stated.year
            try:
                d = date(year, MONTH_NUMBER[m.group(4)], int(m.group(5)))
            except ValueError:
                continue
            if not m.group(6) and d > first:
                d = d.replace(year=year - 1)
        if d.isoformat() != r["last"] and d <= first:
            named.append(d)
    if named:
        return max(named).isoformat()
    return min(back(stated), back(first - timedelta(days=1))).isoformat()


def guess_numbers(text: str, lang: str) -> list[float]:
    """Every number in ``text``, read in ``lang``'s way: a thousands separator joined, a scale word
    after it multiplied in, a date's month left out (an ISO date's, a CJK 12月); in English its
    number words too."""
    text = re.sub(r"\b(\d{4})-\d{2}-(\d{2})\b", r"\2 \1", text)
    if lang == "en":
        text = re.sub(
            rf"\b({'|'.join(EN_MAY_MISS)}) and a half\b",
            lambda m: f"{EN_MAY_MISS[m.group(1).lower()] + 0.5}",
            text,
            flags=re.I,
        )
    text = re.sub(r"\d+(?=(?:\s*[〜~～\-–]\s*\d+)?\s*月)", "", text)
    dec, group = (
        (",", r"[.\u00a0\u202f\u2009 ]")
        if lang in DECIMAL_COMMA
        else (".", r"[,\u00a0\u202f\u2009 ]")
    )
    if lang == "fr" or lang == "uk":
        group = r"[\u00a0\u202f\u2009 ]"
    scales = SCALES.get(lang, {})
    scale = "|".join(sorted(scales, key=len, reverse=True))
    number = (
        rf"\d{{1,3}}(?:{group}\d{{3}})+(?:{re.escape(dec)}\d+)?(?!\d)|\d+(?:{re.escape(dec)}\d+)?"
    )
    end = "" if lang in ("zh-Hans", "ja") else r"(?!\w)"
    pattern = rf"({number})" + (rf"(?:\s*({scale}){end})?" if scale else "")
    found: list[float] = []
    last_end, last_scale = -1, 0.0
    for m in re.finditer(pattern, text):
        raw = re.sub(group, "", m.group(1)).replace(dec, ".")
        value, size = float(raw), 1.0
        if scale and m.group(2):
            size = next(v for s, v in scales.items() if re.fullmatch(s, m.group(2)))
            value *= size
        if end == "" and m.start() == last_end and size < last_scale:
            found[-1] += value  # 18億5800万, one number
        else:
            found.append(value)
        last_end, last_scale = m.end(), size
    if lang == "en":
        rest = re.sub(pattern, " ", text)
        for w, v in EN_NUMBER_WORDS.items():
            found += [float(v)] * len(re.findall(rf"\b{w}s?\b", rest, re.I))
    return sorted({round(v, 6) for v in found})


def guess_part1(
    pair: Mapping[str, str], numbers: Sequence[float], lang: str, asked_twice: bool = False
) -> list[str]:
    """Part 1 on one text: its numbers, read in its language, are the sheet's, both ways; no number
    word of its language outside a number's scale; no link. ``asked_twice``: a small number the
    English only spells as a word may be missing from the sheet."""
    text = f"{pair.get('statement', '')}\n{pair.get('why', '')}"
    bad = []
    if not str(pair.get("statement", "")).strip() or not str(pair.get("why", "")).strip():
        return ["missing"]
    # Chinese prices a currency by "每1英镑", each 1 pound; that 1 is no number of the guess.
    got = guess_numbers(re.sub(r"每1(?![\d.,])", "每", text) if lang == "zh-Hans" else text, lang)
    if got != list(numbers):
        extra = [n for n in got if n not in numbers]
        lost = [n for n in numbers if n not in got]
        if lang == "en":
            may = {n for w, n in EN_MAY_COUNT.items() if re.search(rf"\b{w}\b", text, re.I)}
            lost = [n for n in lost if n not in may]
            if asked_twice:
                small = "|".join(EN_MAY_MISS)
                digits = guess_numbers(re.sub(rf"\b(?:{small})s?\b", " ", text, flags=re.I), lang)
                extra = [n for n in extra if n in digits or n not in EN_MAY_MISS.values()]
        if extra or lost:
            bad.append(f"numbers: {extra} not on the sheet, {lost} missing")
    if lang != "en":
        scale = "|".join(SCALES.get(lang, {}))
        plain = re.sub(rf"\d[\d.,\u00a0\u202f\u2009 ]*\s*(?:{scale})", " ", text) if scale else text
        plain = re.sub(r"[一二三四五六七八九十]+月|三文鱼", " ", plain)
        # 周五 is Friday, not a five; 每周三次, three times a week, still counts.
        plain = re.sub(
            r"(?<![一二两三四五六七八九十\d每])(?:周|星期|礼拜)[一二三四五六]", " ", plain
        )
        listed: Any = catalogs()[lang].get("check.number_words", [])
        words = [str(w) for w in listed]
        hits = [
            w
            for w in words
            if (
                w in plain
                if re.match(r"[　-鿿]", w)
                else re.search(rf"(?<!\w){w}(?!\w)", plain, re.I)
            )
        ]
        if hits:
            bad.append(f"number words {hits}")
    if re.search(r"https?://|www\.", text):
        bad.append("a link")
    return bad


GUESS_POINTS = """Below are texts from a web page of market guesses, each a guess's statement and its
reasoning, in English. For each id, list the points the text makes, in order, each as a neutral
note in plain English that names what the point is about and keeps every number the text gives,
in digits (write a number the text spells as a word, such as "two", in digits; leave "one" and
"a" as words), but does not say which way it goes, and its "way": "up" if the point says
something is or goes higher, "down" if lower, else "none". Give each point two more fields:
"fact", the whole of what the text says in it, in one plain English sentence with who does what,
every number, whether a rate or a price is above, below or near a level, and, for a risk, that it
would prove the guess wrong; and "effect", the way the text says or clearly means the point pushes
the price of the guessed market itself, "up", "down", or "none" where it means neither (for a guess
that oil falls, "we are wrong if attacks cut shipments" pushes oil "up"). The statement's own claim
(the market higher or lower on its end date than at a close) is not a point. Answer with one JSON
object and nothing else: {{"id": [{{"note": "...", "way": "...", "fact": "...", "effect": "..."}},
...], ...}}.

{texts}
"""

GUESS_WRITE = """You write in {name} for a free public web page of market guesses read by people
with no financial education, as a native {name} writer would, in {name}'s usual phrasing and its
markets' usual names, never sentence by sentence from English. Each guess below is a fact sheet:
the market, the guess's direction, the day whose close it compares with ("from") and its end day
("last"), its label (the makers' own guess, not a tested forecast; write it as their guess, "we
expect", "we are wrong if"), its "claim", what the guess says will happen, and its points in order,
each a note with its way, its "fact", all the point says, and its "effect", the way it pushes the
guessed market's price. For each id write two texts: "statement", one sentence saying what the claim
says, with every price in it and what that price is (a level the market will end below or above, the
close, or where it traded); "why", the points in order, each saying its fact, so that a reader sees
which way it pushes the market wherever its effect is not "none". Use every number in
"numbers" (they are in the notes and the statement's dates and close), in digits, with the same
value (a scale word such as million or billion may follow its digits); write no other number, and
never spell a number as a word ("one" and "a" may be words).
Write each date with its day and year in digits and its month as {name} usually writes it. Say
nothing the points do not say. Where "hedge" is not "none", state that confidence in your own
words, as a native writer would ("our confidence is low"); where it is "none", state no
confidence. Add no link. Answer with one JSON object
and nothing else: {{"id": {{"statement": "...", "why": "..."}}, ...}}.

The markets, by code:
{markets}

{sheets}
"""

GUESS_REWRITE = """You wrote the {name} texts below for a page of market guesses from their fact
sheets, and a check failed each for the reason given. Write each again in {name} from its sheet,
following the same rules: native {name} phrasing; every number in "numbers" in digits with the
same value, no other number, no number spelled as a word ("one" and "a" may be words); each date's
day and year in digits; the statement saying the claim with every price in it and what that price
is; each point saying its "fact" and pushing the market the way of its "effect"; nothing the points
do not say; the confidence in "hedge" stated where it is not "none", and none where it is; no link. Answer with one
JSON object and nothing else: {{"id": {{"statement": "...", "why": "..."}}, ...}}.

The markets, by code:
{markets}

{items}
"""

GUESS_FORM = """Each text below is a guess from a {language_name} web page about markets, given
with the notes of the points it should make (their directions left out). Fill a form for each id
from the text alone, in English: "market", its code from the list below; "direction", "up" if it
says the market will be higher at the end, else "down"; "from", the day whose close it compares
with, and "last", its end day, each as YYYY-MM-DD; "label", "our guess" if it is the writers' own
guess, "tested forecast" if it presents a pattern tested on past data; "hedge", the confidence it
states ("low", "medium", "high") or "none"; "language", the language it is written in, in
English; "points", for each note in order, "up", "down" or "none" as the text says it, or
"missing" if the text does not make it; "effects", for each note in order, the way the text says or
clearly means the point pushes the price of the guessed market itself, "up", "down", or "none" where
it means neither; "level", the price or index level the statement says the market will end below or
above, as a plain number, or "none" where it only compares with the close of a day (a close it gives
the price of is still "none"); "extra", true if the text claims anything not among the
notes and the statement, else false. Answer with one JSON object and nothing else:
{{"id": {{"market": "...", "direction": "...", "from": "...", "last": "...", "label": "...",
"hedge": "...", "language": "...", "points": [...], "effects": [...], "level": "none",
"extra": false}}, ...}}.

The markets, by code:
{markets}

{items}
"""


def _answer_object(text: str) -> dict[str, object]:
    """The first JSON object in ``text``; empty if there is none."""
    decoder = json.JSONDecoder()
    for at in (i for i, ch in enumerate(text) if ch == "{"):
        try:
            found, _ = decoder.raw_decode(text, at)
        except json.JSONDecodeError:
            continue
        if isinstance(found, dict):
            return found
    return {}


def guess_level(form: Mapping[str, object]) -> str:
    """The end level a reader's form names, as a number's text; "none" where it names none."""
    found = re.search(r"\d+(?:\.\d+)?", str(form.get("level", "none")).replace(",", ""))
    return f"{float(found.group()):g}" if found else "none"


def guess_form_bad(form: object, sheet: Mapping[str, Any], lang: str) -> list[str]:
    """Part 2 on one text: the reader's form against the sheet, field by field."""
    if not isinstance(form, dict):
        return ["no form"]
    bad = []
    for f in ("market", "direction", "from", "last", "label"):
        got = str(form.get(f, "")).strip()
        if f == "market" and got == str(sheet[f]).split(" / ")[0]:
            got = str(sheet[f])  # SPY for SPY / ES: each code's first part is its own
        if got != str(sheet[f]):
            bad.append(f"{f} {form.get(f)!r} not {sheet[f]!r}")
    hedge = str(form.get("hedge", "none")).strip().lower()
    # English passes none or the ledger's; the eight, the confidence their English states.
    if hedge not in (("none", str(sheet["hedge"])) if lang == "en" else (str(sheet["hedge"]),)):
        bad.append(f"hedge {hedge!r} not {sheet['hedge']!r}")
    # Row 4b, by the owner: the language or its name without a qualifier ("Chinese" for
    # Simplified Chinese); a point fails on the opposite way or missing, not on "none".
    named = str(form.get("language", "")).strip().lower()
    if named not in (LANG_NAMES[lang].lower(), LANG_NAMES[lang].split()[-1].lower()):
        bad.append(f"language {form.get('language')!r} not {LANG_NAMES[lang]!r}")
    ways = [str(p["way"]) for p in sheet["points"]]
    seen = [str(w).strip().lower() for w in form.get("points") or []]
    turned = {("up", "down"), ("down", "up")}
    # Step 96's amendments of 2026-12-23: what each point does to the market, and the end level. A
    # point whose effect both name alike passes whatever its way: a risk's way is read both ways.
    effects = [str(p.get("effect", "none")) for p in sheet["points"]]
    read = [str(w).strip().lower() for w in form.get("effects") or []]
    agreed = [r == e != "none" for r, e in zip(read, effects)] + [False] * len(ways)
    if len(seen) != len(ways) or any(
        g == "missing" or ((g, w) in turned and not same) for g, w, same in zip(seen, ways, agreed)
    ):
        bad.append(f"points {seen} not {ways}")
    if len(read) != len(effects) or any(pair in turned for pair in zip(read, effects)):
        bad.append(f"effects {read} not {effects}")
    if lang != "en" and guess_level(form) != sheet.get("level", "none"):
        bad.append(f"level {guess_level(form)} not {sheet.get('level', 'none')}")
    if form.get("extra"):
        bad.append("extra")
    return bad


# A guess's sheet as its writers see it.
SHEET_SHOWN = tuple("market direction from last label hedge claim level numbers points".split())


class LanguagesRun(NamedTuple):
    record: dict[str, dict[str, dict[str, object]]]
    held: list[str]
    held_keys: set[str]
    calls: int


def languages_day(
    rows: Sequence[Mapping[str, str]],
    front: Sequence[Mapping[str, str]],
    day: str,
    kept: Mapping[str, dict[str, dict[str, object]]] | None = None,
    run: Callable[[str], str] | None = None,
    save: Path | None = None,
) -> LanguagesRun:
    """Step 96, row 4a: the day's guesses' texts in nine languages. One extraction and one English
    reading; the eight written at once and the nine read at once; a failing text rewritten and read
    once more, then held back. A pair already in ``kept`` with its English unchanged is kept; one
    that lacks a language is written again, and the texts it has stay."""
    from concurrent.futures import ThreadPoolExecutor

    ask = run or (lambda prompt: _run_model(prompt, web=False))
    calls = 0
    log: list[dict[str, str]] = []

    def call(name: str, prompt: str) -> dict[str, object]:
        nonlocal calls
        calls += 1
        answer = ask(prompt)
        log.append({"call": name, "prompt": prompt, "answer": answer})
        return _answer_object(answer)

    def parallel(step: str, jobs: dict[str, str]) -> dict[str, dict[str, object]]:
        with ThreadPoolExecutor(max_workers=9) as pool:
            done = {k: pool.submit(call, f"{step} {k}", p) for k, p in jobs.items()}
            return {k: f.result() for k, f in done.items()}

    others = [code for code in LANGUAGES if code != "en"]
    pairs = guess_pairs(rows, front, day)
    by_key = {guess_key(r): r for r in rows}
    record: dict[str, dict[str, dict[str, object]]] = {}
    sheets: dict[str, dict[str, Any]] = {}
    shown_before: dict[str, dict[str, dict[str, str]]] = {}
    for key, kinds in pairs.items():
        r = by_key[key]
        for kind, pair in kinds.items():
            old = (kept or {}).get(key, {}).get(kind)
            ident = f"{len(sheets)}"
            if old and old.get("en_hash") == en_hash(pair):
                had: Any = old.get("texts", {})
                if set(LANGUAGES) <= set(had):
                    record.setdefault(key, {})[kind] = old
                    continue
                shown_before[ident] = had
            sheets[ident] = {
                "key": key,
                "kind": kind,
                "market": r["market"],
                "direction": r["direction"],
                "first": r["first"],
                "from": guess_from(r, pair["statement"]),
                "last": r["last"],
                "label": "our guess",
                "hedge": r.get("confidence") or "none",
                "claim": pair["statement"],
                "level": "none",
                "english": pair,
                "numbers": [],
            }
    held: list[str] = []
    held_keys: set[str] = set()
    if sheets:

        def english(ids: Sequence[str]) -> str:
            return "\n\n".join(
                f"{i}:\n{sheets[i]['english']['statement']}\n{sheets[i]['english']['why']}"
                for i in ids
            )

        def items(ids: Sequence[str], texts: Mapping[str, Any]) -> str:
            out = []
            for i in ids:
                t = texts.get(i) or {}
                notes = "\n".join(f"- {p['note']}" for p in sheets[i]["points"])
                out.append(f"{i}:\n{t.get('statement', '')}\n{t.get('why', '')}\nNotes:\n{notes}")
            return "\n\n".join(out)

        def sheet_text(ids: Sequence[str]) -> str:
            return "\n\n".join(
                f"{i}: " + json.dumps({f: sheets[i][f] for f in SHEET_SHOWN}, ensure_ascii=False)
                for i in ids
            )

        def read(lang: str, ids: Sequence[str], texts: Mapping[str, object]) -> str:
            return GUESS_FORM.format(
                language_name=LANG_NAMES[lang], markets=market_list(), items=items(ids, texts)
            )

        def judge(
            lang: str,
            ids: Sequence[str],
            texts: Mapping[str, object],
            forms: Mapping[str, object],
            asked_twice: bool = False,
        ) -> dict[str, list[str]]:
            out = {}
            for i in ids:
                t = texts.get(i)
                bad = (
                    guess_part1(t, sheets[i]["numbers"], lang, asked_twice)
                    if isinstance(t, dict)
                    else ["missing"]
                )
                bad += guess_form_bad(forms.get(i), sheets[i], lang)
                if bad:
                    out[i] = bad
            return out

        ids = list(sheets)
        failing = ids
        en_texts = {i: sheets[i]["english"] for i in ids}
        bad_en: dict[str, list[str]] = {}
        for attempt in range(2):
            missed = "".join(
                f"\nA first try at {i} failed a check: {'; '.join(bad_en[i])}."
                for i in failing
                if i in bad_en
            )
            found = call(
                f"points {attempt + 1}", GUESS_POINTS.format(texts=english(failing)) + missed
            )
            for i in failing:
                pts = found.get(i)
                sheets[i]["points"] = [
                    {
                        "note": str(p.get("note", "")),
                        "way": str(p.get("way", "none")),
                        "fact": str(p.get("fact", "")),
                        "effect": str(p.get("effect", "none")),
                    }
                    for p in (pts if isinstance(pts, list) else [])
                    if isinstance(p, dict)
                ]
                # The sheet's numbers: the statement's (its dates, its close) and the points'.
                notes = " ".join(f"{p['note']} {p['fact']}" for p in sheets[i]["points"])
                said = guess_numbers(sheets[i]["english"]["statement"], "en")
                sheets[i]["numbers"] = sorted(set(said) | set(guess_numbers(notes, "en")))
            forms = call(f"read en {attempt + 1}", read("en", failing, en_texts))
            bad_en = judge("en", failing, en_texts, forms, asked_twice=attempt == 1)
            for i in failing:
                form = forms.get(i)
                if i not in bad_en and isinstance(form, dict):
                    stated = str(form.get("hedge", "none")).strip().lower()
                    sheets[i]["hedge"] = stated if stated in ("low", "medium", "high") else "none"
                    sheets[i]["level"] = guess_level(form)
            failing = list(bad_en)
            if not failing:
                break
        for i in failing:
            s = sheets[i]
            held.append(f"held: {s['market']} {s['last']} all {'; '.join(bad_en[i])}")
            held_keys.add(str(s["key"]))
        good = [i for i in ids if i not in failing]
        texts: dict[str, dict[str, Any]] = {"en": dict(en_texts)}
        if good:
            written = parallel(
                "write",
                {
                    lang: GUESS_WRITE.format(
                        name=LANG_NAMES[lang], markets=market_list(), sheets=sheet_text(good)
                    )
                    for lang in others
                },
            )
            texts.update({lang: {i: written[lang].get(i) for i in good} for lang in others})
            forms_by = parallel("read", {lang: read(lang, good, texts[lang]) for lang in others})
            bad = {lang: judge(lang, good, texts[lang], forms_by[lang]) for lang in others}
            again = {lang: list(b) for lang, b in bad.items() if b}
            if again:
                redone = parallel(
                    "rewrite",
                    {
                        lang: GUESS_REWRITE.format(
                            name=LANG_NAMES[lang],
                            markets=market_list(),
                            items="\n\n".join(
                                f"{i}: sheet {json.dumps({f: sheets[i][f] for f in SHEET_SHOWN}, ensure_ascii=False)}\n"
                                f"wrote {json.dumps(texts[lang].get(i), ensure_ascii=False)}\nfailed: {'; '.join(bad[lang][i])}"
                                for i in failing_ids
                            ),
                        )
                        for lang, failing_ids in again.items()
                    },
                )
                for lang, failing_ids in again.items():
                    texts[lang].update({i: redone[lang].get(i) for i in failing_ids})
                forms_again = parallel(
                    "read again", {lang: read(lang, again[lang], texts[lang]) for lang in again}
                )
                for lang, failing_ids in again.items():
                    still = judge(lang, failing_ids, texts[lang], forms_again[lang])
                    for i, reasons in still.items():
                        s = sheets[i]
                        held.append(f"held: {s['market']} {s['last']} {lang} {'; '.join(reasons)}")
                        held_keys.add(str(s["key"]))
                        texts[lang].pop(i, None)
        for i in ids:
            s = sheets[i]
            english_pair = dict(s["english"])
            shown = {"en": english_pair}
            if i in good:
                shown |= {
                    lang: {
                        "statement": str(texts[lang][i]["statement"]),
                        "why": str(texts[lang][i]["why"]),
                    }
                    for lang in others
                    if isinstance(texts[lang].get(i), dict)
                }
            shown |= shown_before.get(i, {})
            record.setdefault(str(s["key"]), {})[str(s["kind"])] = {
                "en_hash": en_hash(english_pair),
                "texts": shown,
            }
    if save is not None:
        save.mkdir(parents=True, exist_ok=True)
        (save / f"{day}.calls.json").write_text(
            json.dumps({"calls": log, "sheets": sheets, "held": held}, ensure_ascii=False, indent=1)
        )
    return LanguagesRun(record, held, held_keys, calls)


REVIEW_POINTS = """Below are short reviews from a web page of market guesses, each looking back at a
guess after it was graded, in English. For each id, list the points the review makes, in order,
each as a neutral note in plain English that names what the point is about and keeps every number
the review gives, in digits (write a number the review spells as a word, such as "two", in digits;
leave "one" and "a" as words), but does not say which way it goes, and its "way": "up" if the
point says something is or goes higher, "down" if lower, else "none". Answer with one JSON object
and nothing else: {{"id": [{{"note": "...", "way": "..."}}, ...], ...}}.

{texts}
"""

REVIEW_WRITE = """You write in {name} for a free public web page of market guesses read by people
with no financial education, as a native {name} writer would, in {name}'s usual phrasing and its
markets' usual names, never sentence by sentence from English. Each item below is the fact sheet
of a short review looking back at a guess after it was graded: the market, the grade ("came true"
or "did not", as the guess fared), "reasons" (whether the guess's reasoning held: "held",
"partly" or "did not"), the numbers, and the review's points in order, each a note with its way.
For each id write one text, the review: the points in order, each saying its way, in the
writers' own voice looking back ("we", "our guess"), with its grade and its reasons clear. Use every number in
"numbers" in digits with the same value (a scale word such as million may follow its digits);
write no other number, and never spell a number as a word ("one" and "a" may be words). Say
nothing the points do not say, and add no link. At most 90 words. Answer with one JSON object and
nothing else: {{"id": "..."}}.

The markets, by code:
{markets}

{sheets}
"""

REVIEW_REWRITE = """You wrote the {name} reviews below for a page of market guesses from their fact
sheets, and a check failed each for the reason given. Write each again in {name} from its sheet,
following the same rules: native {name} phrasing; every number in "numbers" in digits with the same
value, no other number, no number spelled as a word ("one" and "a" may be words); nothing the
points do not say; the grade clear; no link. Answer with one JSON object and nothing else:
{{"id": "..."}}.

The markets, by code:
{markets}

{items}
"""

REVIEW_FORM = """Each text below is a short review from a {language_name} web page about market
guesses, looking back at a guess after it was graded, given with the notes of the points it should
make (their directions left out). Fill a form for each id from the text alone, in English:
"market", its code from the list below; "grade", "came true" if the review says the guess came
true, else "did not"; "reasons", "held" if it says the guess's reasoning held, "partly" if only in
part, "did not" if it did not, or "none" if it does not say; "language", the language it is
written in, in English; "points", for each
note in order, "up", "down" or "none" as the text says it, or "missing" if the text does not make
it; "extra", true if the text claims anything not among the notes, else false. Answer with one
JSON object and nothing else: {{"id": {{"market": "...", "grade": "...", "reasons": "...",
"language": "...", "points": [...], "extra": false}}, ...}}.

The markets, by code:
{markets}

{items}
"""


class ReviewsRun(NamedTuple):
    record: dict[str, dict[str, object]]
    held: list[str]
    held_keys: set[str]
    calls: int


def review_key(r: Mapping[str, str]) -> str:
    """Step 96, row 4d: a review's key, its guess's with the day stated in front."""
    return f"{r['stated']}|{guess_key(r)}"


def review_hash(text: str) -> str:
    import hashlib

    return hashlib.sha256(text.encode()).hexdigest()


def review_part1(text: object, numbers: Sequence[float], lang: str) -> list[str]:
    """Part 1 on a review: a guess's part 1 on the text as its only part."""
    if not isinstance(text, str) or not text.strip():
        return ["missing"]
    return guess_part1({"statement": text, "why": "-"}, numbers, lang)


def review_form_bad(form: object, sheet: Mapping[str, Any], lang: str) -> list[str]:
    """Part 2 on a review: market, grade, language, points and extra, as a guess's."""
    if not isinstance(form, dict):
        return ["no form"]
    bad = []
    got = str(form.get("market", "")).strip()
    if got == str(sheet["market"]).split(" / ")[0]:
        got = str(sheet["market"])
    if got != str(sheet["market"]):
        bad.append(f"market {form.get('market')!r} not {sheet['market']!r}")
    if str(form.get("grade", "")).strip().lower() != str(sheet["grade"]):
        bad.append(f"grade {form.get('grade')!r} not {sheet['grade']!r}")
    # The eight state the reasons their English states; English sets them (row 4d).
    reasons = str(form.get("reasons", "none")).strip().lower()
    if lang != "en" and reasons != str(sheet["reasons"]):
        bad.append(f"reasons {reasons!r} not {sheet['reasons']!r}")
    named = str(form.get("language", "")).strip().lower()
    if named not in (LANG_NAMES[lang].lower(), LANG_NAMES[lang].split()[-1].lower()):
        bad.append(f"language {form.get('language')!r} not {LANG_NAMES[lang]!r}")
    ways = [str(p["way"]) for p in sheet["points"]]
    seen = [str(w).strip().lower() for w in form.get("points") or []]
    turned = {("up", "down"), ("down", "up")}
    if len(seen) != len(ways) or any(
        g == "missing" or (g, w) in turned for g, w in zip(seen, ways)
    ):
        bad.append(f"points {seen} not {ways}")
    if form.get("extra"):
        bad.append("extra")
    return bad


def languages_reviews(
    rows: Sequence[Mapping[str, str]],
    kept: Mapping[str, dict[str, object]] | None = None,
    run: Callable[[str], str] | None = None,
    save: Path | None = None,
) -> ReviewsRun:
    """Step 96, row 4d: every review in nine languages, as a day's guesses are written; a review
    already in ``kept`` with its English unchanged is kept."""
    from concurrent.futures import ThreadPoolExecutor

    ask = run or (lambda prompt: _run_model(prompt, web=False))
    calls = 0
    log: list[dict[str, str]] = []

    def call(name: str, prompt: str) -> dict[str, object]:
        nonlocal calls
        calls += 1
        answer = ask(prompt)
        log.append({"call": name, "prompt": prompt, "answer": answer})
        return _answer_object(answer)

    def parallel(step: str, jobs: dict[str, str]) -> dict[str, dict[str, object]]:
        with ThreadPoolExecutor(max_workers=9) as pool:
            done = {k: pool.submit(call, f"{step} {k}", p) for k, p in jobs.items()}
            return {k: f.result() for k, f in done.items()}

    others = [code for code in LANGUAGES if code != "en"]
    record: dict[str, dict[str, object]] = {}
    sheets: dict[str, dict[str, Any]] = {}
    for r in rows:
        text = (r.get("review") or "").strip()
        if not text:
            continue
        key = review_key(r)
        old = (kept or {}).get(key)
        if old and old.get("en_hash") == review_hash(text):
            record[key] = old
            continue
        sheets[str(len(sheets))] = {
            "key": key,
            "market": r["market"],
            "grade": r.get("grade") or "",
            "reasons": "none",
            "english": text,
            "numbers": [],
            "points": [],
        }
    held: list[str] = []
    held_keys: set[str] = set()
    if sheets:
        shown = ("market", "grade", "reasons", "numbers", "points")

        def sheet_text(ids: Sequence[str]) -> str:
            return "\n\n".join(
                f"{i}: " + json.dumps({f: sheets[i][f] for f in shown}, ensure_ascii=False)
                for i in ids
            )

        def read(lang: str, ids: Sequence[str], texts: Mapping[str, object]) -> str:
            items = "\n\n".join(
                f"{i}:\n{texts.get(i) or ''}\nNotes:\n"
                + "\n".join(f"- {p['note']}" for p in sheets[i]["points"])
                for i in ids
            )
            return REVIEW_FORM.format(
                language_name=LANG_NAMES[lang], markets=market_list(), items=items
            )

        def judge(
            lang: str, ids: Sequence[str], texts: Mapping[str, object], forms: Mapping[str, object]
        ) -> dict[str, list[str]]:
            out = {}
            for i in ids:
                bad = review_part1(texts.get(i), sheets[i]["numbers"], lang)
                bad += review_form_bad(forms.get(i), sheets[i], lang)
                if bad:
                    out[i] = bad
            return out

        ids = list(sheets)
        en_texts = {i: sheets[i]["english"] for i in ids}
        failing = ids
        bad_en: dict[str, list[str]] = {}
        for attempt in range(2):
            missed = "".join(
                f"\nA first try at {i} failed a check: {'; '.join(bad_en[i])}."
                for i in failing
                if i in bad_en
            )
            found = call(
                f"points {attempt + 1}",
                REVIEW_POINTS.format(texts="\n\n".join(f"{i}:\n{en_texts[i]}" for i in failing))
                + missed,
            )
            for i in failing:
                pts = found.get(i)
                sheets[i]["points"] = [
                    {"note": str(p.get("note", "")), "way": str(p.get("way", "none"))}
                    for p in (pts if isinstance(pts, list) else [])
                    if isinstance(p, dict)
                ]
                notes = " ".join(p["note"] for p in sheets[i]["points"])
                sheets[i]["numbers"] = sorted(set(guess_numbers(notes, "en")))
            forms = call(f"read en {attempt + 1}", read("en", failing, en_texts))
            bad_en = judge("en", failing, en_texts, forms)
            for i in failing:
                form = forms.get(i)
                if i not in bad_en and isinstance(form, dict):
                    said = str(form.get("reasons", "none")).strip().lower()
                    sheets[i]["reasons"] = said if said in ("held", "partly", "did not") else "none"
            failing = list(bad_en)
            if not failing:
                break
        for i in failing:
            held.append(f"held: review {sheets[i]['key']} all {'; '.join(bad_en[i])}")
            held_keys.add(str(sheets[i]["key"]))
        good = [i for i in ids if i not in failing]
        texts: dict[str, dict[str, object]] = {}
        if good:
            written = parallel(
                "write",
                {
                    lang: REVIEW_WRITE.format(
                        name=LANG_NAMES[lang], markets=market_list(), sheets=sheet_text(good)
                    )
                    for lang in others
                },
            )
            texts = {lang: {i: written[lang].get(i) for i in good} for lang in others}
            forms_by = parallel("read", {lang: read(lang, good, texts[lang]) for lang in others})
            bad = {lang: judge(lang, good, texts[lang], forms_by[lang]) for lang in others}
            again = {lang: list(b) for lang, b in bad.items() if b}
            if again:
                redone = parallel(
                    "rewrite",
                    {
                        lang: REVIEW_REWRITE.format(
                            name=LANG_NAMES[lang],
                            markets=market_list(),
                            items="\n\n".join(
                                f"{i}: sheet {json.dumps({f: sheets[i][f] for f in shown}, ensure_ascii=False)}\n"
                                f"wrote {json.dumps(texts[lang].get(i), ensure_ascii=False)}\n"
                                f"failed: {'; '.join(bad[lang][i])}"
                                for i in failing_ids
                            ),
                        )
                        for lang, failing_ids in again.items()
                    },
                )
                for lang, failing_ids in again.items():
                    texts[lang].update({i: redone[lang].get(i) for i in failing_ids})
                forms_again = parallel(
                    "read again", {lang: read(lang, again[lang], texts[lang]) for lang in again}
                )
                for lang, failing_ids in again.items():
                    for i, reasons in judge(
                        lang, failing_ids, texts[lang], forms_again[lang]
                    ).items():
                        held.append(f"held: review {sheets[i]['key']} {lang} {'; '.join(reasons)}")
                        held_keys.add(str(sheets[i]["key"]))
                        texts[lang].pop(i, None)
        for i in ids:
            s = sheets[i]
            out = {"en": s["english"]}
            if i in good:
                out |= {
                    lang: str(texts[lang][i])
                    for lang in others
                    if isinstance(texts[lang].get(i), str)
                }
            record[str(s["key"])] = {"en_hash": review_hash(s["english"]), "texts": out}
    if save is not None:
        save.mkdir(parents=True, exist_ok=True)
        (save / "reviews.calls.json").write_text(
            json.dumps({"calls": log, "sheets": sheets, "held": held}, ensure_ascii=False, indent=1)
        )
    return ReviewsRun(record, held, held_keys, calls)


def review_text(lang: str, r: Mapping[str, str], reviews: Mapping[str, Any]) -> tuple[str, bool]:
    """A ledger guess's review in ``lang`` from ``reviews.json`` when its English there is the
    ledger's; else the English, and true."""
    english = r.get("review") or ""
    found = reviews.get(review_key(r)) or {}
    text = (
        found.get("texts", {}).get(lang) if found.get("en_hash") == review_hash(english) else None
    )
    if not text:
        return english, lang != "en"
    return str(text), False


# Step 103 (docs/steps/found-online.md): what search engines and AI tools read of each page, its
# plain HTML before any script runs, checked against the rule written first.
SITE = "https://diykorey.github.io/fortuneteller/"

# Step 106 (docs/steps/visibility.md): the studies with a page of their own at
# predicts/studies/<folder>/: the study's catalog name, the day it was measured and its spec.
STUDY_PAGES = {
    "football-and-stock-markets": ("sports", "2026-12-09", "sports-results.md"),
    "hosting-the-olympics-or-world-cup": ("hosting", "2026-12-13", "hosting.md"),
    "mortgage-rates-after-the-fed": ("mortgage", "2026-12-05", "mortgage-after-fed.md"),
    "us-gas-prices-after-opec": ("pump", "2026-12-06", "pump-after-opec.md"),
    "german-petrol-prices-after-opec": ("depump", "2026-12-07", "germany-pump-after-opec.md"),
    "chocolate-sugar-and-orange-juice": ("sweets", "2026-12-07", "shop-after-world.md"),
    "orange-juice-and-sugar-after-news": ("softs", "2026-12-07", "softs-after-events.md"),
    "unemployment-after-layoff-news": ("layoffs", "2026-12-08", "unemployment-after-layoffs.md"),
    "stock-market-sayings": ("sayings", "2026-12-05", "market-sayings.md"),
    "usda-food-price-forecasts": ("basket.usda", "2026-12-03", "usda-food-forecasts.md"),
}
REPOSITORY = "https://github.com/diykorey/fortuneteller"
# The studies' counts and the guesses as open data, by the address of the newest version.
DATASET = "https://doi.org/10.5281/zenodo.25869877"

# llms.txt in the owner's approved English (2026-12-15), the addresses filled in.
LLMS_TEXT = """# FortuneTeller

> A free website that guesses whether prices people see in the news will be higher or lower
> by a set date, and keeps score of every guess. Among them: shares, small pieces of a company
> that people buy and sell; oil; food; currencies, the money of each country, such as the
> dollar or the euro; and Bitcoin, a digital money. For fun, not financial advice.

FortuneTeller reads today's news and asks: the last times something like this happened, did
the price go up or down afterwards? It counts those past times and shows the answer.

It gives two kinds of answer:
- The usual way: whether a price has gone up or down more often in the past over the same
  length of time, whatever the news. Share prices and home prices, for example, go up more
  often than down.
- Our guess: a hunch from today's news, made before anyone knows how it turns out.

Each answer says only up or down by its date, not by how much. When the date comes, it is
checked against what really happened, and every result stays on the site.

## Pages

- [FortuneTeller predicts]({site}predicts/): today's answers and our guesses, with their history.
- [Our guesses: the record]({site}predicts/stats/): every guess, its reasoning, and whether it
  came true.
- [The scoreboard]({site}scoreboard/): numbers the US government publishes on dates set in
  advance, such as US inflation (how fast prices in US shops rise), each answered on the day it
  comes out, with its record so far.

## Languages

{languages}

## Data

- [Every guess, its reasoning and its grade, as CSV]({site}predicts/our-guesses.csv)
- [The front page's guesses, as CSV]({site}predicts/front.csv)
"""


def site_pages() -> list[tuple[str, str, str]]:
    """The pages people read: (path under docs/, language, kind), kind "predicts", "stats",
    "scoreboard" or, for a study's own page, its folder in ``STUDY_PAGES``. Step 103's 19 first."""
    pages = []
    for kind in ("predicts", "stats"):
        folder = page_folder(kind)
        for lang in LANGUAGES:
            pages.append((folder + ("" if lang == "en" else lang + "/") + "index.html", lang, kind))
    pages.append(("scoreboard/index.html", "en", "scoreboard"))
    for kind in STUDY_PAGES:
        for lang in LANGUAGES:
            path = page_folder(kind) + ("" if lang == "en" else lang + "/") + "index.html"
            pages.append((path, lang, kind))
    return pages


def page_folder(kind: str) -> str:
    """The folder under docs/ of a kind of page's English one, its languages beneath it."""
    return {"predicts": "predicts/", "stats": "predicts/stats/"}.get(
        kind, f"predicts/studies/{kind}/"
    )


def page_address(path: str) -> str:
    return SITE + path.removesuffix("index.html")


def _static_text(html: str) -> str:
    """The text a reader without scripts sees: every text node outside ``script`` and ``style``."""
    from html.parser import HTMLParser

    class Text(HTMLParser):
        def __init__(self) -> None:
            super().__init__(convert_charrefs=True)
            self.skip = 0
            self.parts: list[str] = []

        def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
            self.skip += tag in ("script", "style")

        def handle_endtag(self, tag: str) -> None:
            self.skip -= tag in ("script", "style") and self.skip > 0

        def handle_data(self, data: str) -> None:
            if not self.skip:
                self.parts.append(data)

    reader = Text()
    reader.feed(html)
    return " ".join(" ".join(reader.parts).split())


def found_online(docs: Path) -> list[str]:
    """Each failing check of step 103's audit, one line per page and check, e.g.
    ``predicts/de/index.html 2 no file``; an empty list when every check passes."""
    from html import unescape

    bad: list[str] = []
    sitemap_path = docs / "sitemap.xml"
    sitemap = sitemap_path.read_text() if sitemap_path.exists() else ""
    listed = set(re.findall(r"<loc>([^<]+)</loc>", sitemap))
    front = front_with_guessers(docs / "predicts")
    langs = read_langs(docs / "predicts" / "langs")
    keys = {
        "predicts": ("page.title", "page.description"),
        "stats": ("sub.title", "sub.description"),
        **{
            kind: (f"study.{name}.question", f"study.{name}.answer")
            for kind, (name, _, _) in STUDY_PAGES.items()
        },
    }
    for path, lang, kind in site_pages():
        checks = range(11) if kind == "predicts" else range(10)
        file = docs / path
        if not file.exists():
            bad += [f"{path} {n} no file" for n in checks if not (kind == "scoreboard" and n == 6)]
            continue
        html = file.read_text()
        head = html[: html.find("</head>")]

        def meta(attr: str, name: str) -> str | None:
            m = re.search(rf'<meta {attr}="{re.escape(name)}" content="([^"]*)"', head)
            return unescape(m.group(1)) if m else None

        fails: dict[int, str] = {}
        if re.search(r'<meta name="robots" content="[^"]*noindex', head):
            fails[0] = "noindex"
        m = re.search(r'<html lang="([^"]+)"', html)
        if not m or m.group(1) != lang:
            fails[1] = f"lang {m.group(1) if m else None}"
        title_m = re.search(r"<title>(.*?)</title>", head, re.S)
        title = unescape(title_m.group(1)).strip() if title_m else ""
        description = meta("name", "description") or ""
        h1s = re.findall(r"<h1[^>]*>(.*?)</h1>", html, re.S)
        if kind == "scoreboard":
            if not title:
                fails[2] = "title empty"
            if not description:
                fails[3] = "description empty"
            if len(h1s) != 1 or not h1s[0].strip():
                fails[4] = f"{len(h1s)} h1"
        else:
            title_key, description_key = keys[kind]
            if title != say(lang, title_key):
                fails[2] = f"title {title[:40]!r}"
            if description != say(lang, description_key):
                fails[3] = f"description {description[:40]!r}"
            want = say(lang, "head.h1" if kind == "predicts" else title_key)
            if len(h1s) != 1 or unescape(h1s[0]).strip() != want:
                fails[4] = f"h1 {[h[:30] for h in h1s]}"
        address = page_address(path)
        m = re.search(r'<link rel="canonical" href="([^"]+)"', head)
        canonical = m.group(1) if m else None
        if canonical != address:
            fails[5] = f"canonical {canonical}"
        if kind != "scoreboard":
            alts = dict(
                (code, href)
                for href, code in re.findall(
                    r'<link rel="alternate" href="([^"]+)" hreflang="([^"]+)"', head
                )
            )
            folder = page_folder(kind)
            want_alts = {
                code: SITE + folder + ("" if code == "en" else code + "/") for code in LANGUAGES
            }
            want_alts["x-default"] = SITE + folder
            if alts != want_alts:
                fails[6] = f"hreflang {sorted(alts)}"
        og = {k: meta("property", f"og:{k}") for k in ("title", "description", "url", "image")}
        if not all(og.values()) or og["url"] != canonical:
            fails[7] = f"og {[k for k, v in og.items() if not v]} url {og['url']}"
        m = re.search(r'<script type="application/ld\+json">(.*?)</script>', head, re.S)
        try:
            ld = json.loads(m.group(1)) if m else None
        except json.JSONDecodeError:
            ld = None
        if not isinstance(ld, dict) or ld.get("inLanguage") != lang:
            fails[8] = "json-ld"
        if address not in listed:
            fails[9] = "not in sitemap"
        if kind == "predicts":
            m = re.search(r'<ol id="predictions"[^>]*data-front-day="([^"]+)"', html)
            day = m.group(1) if m else ""
            text = _static_text(html)
            rows = [r for r in front if r["stated"] == day]
            missing = [
                r["market"]
                for r in rows
                if " ".join(
                    guess_text(lang, {**r, "reasoning": r.get("why", "")}, langs, "front")[
                        0
                    ].split()
                )
                not in text
            ]
            if not rows or missing:
                fails[10] = f"guesses of {day or 'no day'}: {len(rows)} rows, missing {missing}"
        bad += [f"{path} {n} {why}" for n, why in sorted(fails.items())]
    for name in ("sitemap.xml", "llms.txt"):
        if not (docs / name).exists():
            bad.append(f"{name} site no file")
    for name, found in (
        ("sitemap.xml", listed),
        ("llms.txt", set(re.findall(r"\((https://[^)\s]+)\)", _read_text(docs / "llms.txt")))),
    ):
        for url in sorted(found):
            rel = url.removeprefix(SITE)
            if not url.startswith(SITE) or not (
                (docs / rel).is_file() or (docs / rel / "index.html").is_file()
            ):
                bad.append(f"{name} site {url} no file")
    return bad


def _hreflang(folder: str) -> list[str]:
    links = [
        f'<link rel="alternate" href="{SITE}{folder}{"" if c == "en" else c + "/"}" hreflang="{c}">'
        for c in LANGUAGES
    ]
    return [*links, f'<link rel="alternate" href="{SITE}{folder}" hreflang="x-default">']


def with_head(html: str, path: str, lang: str, kind: str, title: str, description: str) -> str:
    """Step 103: ``html`` with its canonical, its translations (hreflang), Open Graph tags where it
    has none, and a JSON-LD block saying what it is, in one marked block before ``</head>``; a
    block written before is replaced."""
    from html import escape

    html = re.sub(r"<!-- step 103 -->.*?<!-- /step 103 -->\n?", "", html, flags=re.S)
    head = html[: html.find("</head>")]
    address = page_address(path)
    tags = []
    if '<link rel="canonical"' not in head:
        tags.append(f'<link rel="canonical" href="{address}">')
    if kind != "scoreboard":
        tags += _hreflang(page_folder(kind))
    if 'property="og:' not in head:
        tags += [
            '<meta property="og:type" content="website">',
            f'<meta property="og:title" content="{escape(title)}">',
            f'<meta property="og:description" content="{escape(description)}">',
            f'<meta property="og:url" content="{address}">',
            f'<meta property="og:image" content="{SITE}scoreboard/preview.png">',
        ]
    ld: dict[str, object] = {
        "@context": "https://schema.org",
        "@type": {"predicts": "WebSite", "stats": "Dataset"}.get(kind, "WebPage"),
        "name": "FortuneTeller" if kind == "predicts" else title,
        "description": description,
        "url": address,
        "inLanguage": lang,
    }
    if kind == "stats":
        ld["isAccessibleForFree"] = True
        ld["distribution"] = [
            {
                "@type": "DataDownload",
                "encodingFormat": "text/csv",
                "contentUrl": f"{SITE}predicts/our-guesses.csv",
            }
        ]
    shown = json.dumps(ld, ensure_ascii=False).replace("<", "\\u003c")
    tags.append(f'<script type="application/ld+json">{shown}</script>')
    block = "\n".join(["<!-- step 103 -->", *tags, "<!-- /step 103 -->"])
    return html.replace("</head>", block + "\n</head>", 1)


def predicts_lang_page(
    page: str,
    lang: str,
    front: Sequence[Mapping[str, str]] = (),
    langs: Mapping[str, Any] | None = None,
) -> str:
    """Step 103: the written predicts page in ``lang`` with what its script fills in already in
    its plain HTML: the title, the description, every catalog text without arguments of its own,
    and the newest day's front-page guesses in ``#predictions``; the eight other languages at
    ``<code>/``, reading their files from the folder above."""
    from html import escape

    stats = "stats/" if lang == "en" else f"stats/{lang}/"
    path = "predicts/" + ("" if lang == "en" else lang + "/") + "index.html"
    body_end = page.index('<script id="data"')
    top, rest = page[:body_end], page[body_end:]
    top = top.replace("<title></title>", f"<title>{escape(say(lang, 'page.title'))}</title>", 1)
    top = re.sub(
        r'content="" data-t-content="([^"]+)"',
        lambda m: f'content="{escape(say(lang, m.group(1)))}" data-t-content="{m.group(1)}"',
        top,
    )

    def fill(m: re.Match[str]) -> str:
        tag, key = m.group(1), m.group(4)
        if "-args=" in tag:
            return m.group(0)
        said = say(lang, key, stats=stats)
        return f"{tag}{said if m.group(3) else escape(said)}</{m.group(2)}>"

    top = re.sub(r'(<(\w+)[^>]*?\sdata-t(-html)?="([^"]+)"[^>]*>)</\2>', fill, top)
    day = max((r["stated"] for r in front), default="")
    items = []
    for r in front:
        if r["stated"] == day:
            said, why, _ = guess_text(
                lang, {**r, "reasoning": r.get("why", "")}, langs or {}, "front"
            )
            items.append(f"<li><p><strong>{escape(said)}</strong></p><p>{escape(why)}</p></li>")
    top = top.replace(
        '<ol id="predictions" class="cards"></ol>',
        f'<ol id="predictions" class="cards" data-front-day="{day}">{"".join(items)}</ol>',
        1,
    )
    address = page_address(path)
    top = top.replace(f'content="{SITE}predicts/"', f'content="{address}"').replace(
        f'<link rel="canonical" href="{SITE}predicts/">', f'<link rel="canonical" href="{address}">'
    )
    if lang != "en":
        for kind in STUDY_PAGES:
            top = top.replace(f'href="studies/{kind}/"', f'href="studies/{kind}/{lang}/"')
        top = top.replace('<html lang="en">', f'<html lang="{lang}" data-lang="{lang}">', 1)
        top = top.replace('<meta charset="utf-8">', '<meta charset="utf-8">\n<base href="../">', 1)
    return with_head(
        top + rest, path, lang, "predicts", say(lang, "page.title"), say(lang, "page.description")
    )


def study_page(kind: str, lang: str) -> str:
    """Step 106: one study's own page in ``lang``: its question, its answer, how it was checked and
    what was found as the Studies tab words them, its sources and its other languages."""
    from html import escape, unescape

    from babel import Locale
    from babel.dates import format_date

    name, day, spec = STUDY_PAGES[kind]
    where = Locale.parse({"en": "en_US", "zh-Hans": "zh_Hans"}.get(lang, lang))
    measured = say(
        lang, "studypage.measured", day=format_date(date.fromisoformat(day), "long", locale=where)
    )
    detail = say(lang, "studypage.detail", spec=f"{REPOSITORY}/blob/main/docs/steps/{spec}")
    up = "../../" if lang == "en" else "../../../"
    home = up + ("" if lang == "en" else lang + "/")
    question, answer = say(lang, f"study.{name}.question"), say(lang, f"study.{name}.answer")
    others = " · ".join(
        f'<a href="{page_address(page_folder(kind))}{"" if c == "en" else c + "/"}" lang="{c}" '
        f'hreflang="{c}">{escape(say(c, "lang.name"))}</a>'
        for c in LANGUAGES
        if c != lang
    )
    body = "\n".join(
        [
            f'<p class="meta"><a href="{home}">FortuneTeller</a></p>',
            f"<h1>{escape(question)}</h1>",
            f'<p class="statement">{escape(answer)}</p>',
            f'<p class="meta">{escape(measured)}</p>',
            f"<h2>{escape(say(lang, 'studypage.found'))}</h2>",
            f"<ul>{say(lang, f'study.{name}.said')}</ul>",
            f"<h2>{escape(say(lang, 'studypage.checked'))}</h2>",
            f"<p>{escape(unescape(say(lang, f'study.{name}.hint')))}</p>",
            f"<h2>{escape(say(lang, 'studypage.sources'))}</h2>",
            f"<p>{say(lang, f'study.{name}.sources')}</p>",
            f"<p>{detail} {say(lang, 'studypage.data', data=DATASET)}</p>",
            f'<p><a href="{home}#all-studies">{escape(say(lang, "studypage.more"))}</a></p>',
            f'<p class="meta">{others}</p>',
            f'<p class="meta">{escape(say(lang, "footer.fun"))} {say(lang, "footer.made_by")}</p>',
        ]
    )
    page = (
        files("fortuneteller")
        .joinpath("stats.html")
        .read_text()
        .replace('<html lang="en">', f'<html lang="{lang}">')
        .replace("__STATS_TITLE__", escape(question))
        .replace("__STATS_DESCRIPTION__", escape(answer))
        .replace("__STATS_BODY__", body)
        .replace("__THEME_LABEL__", escape(say(lang, "theme.dark")))
        .replace("__FONTS__", up + "fonts/")
    )
    path = page_folder(kind) + ("" if lang == "en" else lang + "/") + "index.html"
    return with_head(page, path, lang, kind, question, answer)


def write_predicts(predicts: Path, page: str) -> None:
    """Step 103: the predicts page, written once in English (``predicts_page``), in all nine
    languages, each with the front-page guesses of ``front.csv``'s newest day."""
    front = front_with_guessers(predicts)
    langs = read_langs(predicts / "langs")
    for lang in LANGUAGES:
        out = predicts / "index.html" if lang == "en" else predicts / lang / "index.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(predicts_lang_page(page, lang, front, langs))
        for kind in STUDY_PAGES:
            own = predicts / "studies" / kind / ("" if lang == "en" else lang) / "index.html"
            own.parent.mkdir(parents=True, exist_ok=True)
            own.write_text(study_page(kind, lang))


def write_site_files(docs: Path) -> None:
    """Step 103: ``sitemap.xml``, every page with its translations and the latest day its data
    names, and ``llms.txt``, the site in plain words for AI tools, from the catalog's English."""
    from html import escape

    predicts = docs / "predicts"
    front = _read_rows(predicts / "front.csv") if (predicts / "front.csv").exists() else []
    ledger = (
        _read_rows(predicts / "our-guesses.csv") if (predicts / "our-guesses.csv").exists() else []
    )
    board = docs / "scoreboard" / "data.json"
    written = str(json.loads(board.read_text()).get("written") or "") if board.exists() else ""
    days = {
        "predicts": max((r["stated"] for r in front), default=""),
        "stats": max((r["last"] for r in ledger if r.get("grade")), default=""),
        "scoreboard": written[:10],
        **{kind: day for kind, (_, day, _) in STUDY_PAGES.items()},
    }
    urls = []
    for path, lang, kind in site_pages():
        alts = ""
        if kind != "scoreboard":
            alts = "".join(
                f'\n  <xhtml:link rel="alternate" hreflang="{m.group(2)}" href="{m.group(1)}"/>'
                for line in _hreflang(page_folder(kind))
                if (m := re.search(r'href="([^"]+)" hreflang="([^"]+)"', line))
            )
        lastmod = f"\n  <lastmod>{days[kind]}</lastmod>" if days[kind] else ""
        urls.append(f"<url>\n  <loc>{escape(page_address(path))}</loc>{lastmod}{alts}\n</url>")
    (docs / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
        'xmlns:xhtml="http://www.w3.org/1999/xhtml">\n' + "\n".join(urls) + "\n</urlset>\n"
    )
    languages = ", ".join(
        f"[{say(c, 'lang.name')}]({SITE}predicts/{'' if c == 'en' else c + '/'})" for c in LANGUAGES
    )
    (docs / "llms.txt").write_text(LLMS_TEXT.format(site=SITE, languages=languages))


def _read_text(path: Path) -> str:
    return path.read_text() if path.exists() else ""


def _found_online(_args: argparse.Namespace) -> int:
    docs = settings.scoreboard_dir.parent
    bad = found_online(docs)
    for line in bad:
        print(line)
    pages = site_pages()
    total = sum(11 if k == "predicts" else 9 if k == "scoreboard" else 10 for _, _, k in pages)
    failing = sum(1 for line in bad if " site " not in line)
    site = sum(1 for line in bad if " site " in line)
    print(
        f"found-online: {len(pages)} pages, {failing} of {total} page checks failing, "
        f"{site} site-wide failing"
    )
    return 1 if bad else 0


def _languages(args: argparse.Namespace) -> int:
    folder = settings.scoreboard_dir.parent / "predicts"
    if args.reviews:
        path = folder / "reviews.json"
        kept = json.loads(path.read_text()) if path.exists() else None
        started = time.monotonic()
        revs = languages_reviews(_read_rows(folder / "our-guesses.csv"), kept, save=args.save)
        path.write_text(
            json.dumps(revs.record, ensure_ascii=False, indent=1, sort_keys=True) + "\n"
        )
        for line in revs.held:
            print(line)
        minutes = (time.monotonic() - started) / 60
        print(
            f"languages: reviews, {len(revs.record)} reviews, {revs.calls} calls, "
            f"{minutes:.1f} minutes, {len(revs.held_keys)} held"
        )
        return 0
    if args.day is None:
        print("languages: give --day or --reviews")
        return 1
    day = args.day.isoformat()
    rows = [r for r in _read_rows(folder / "our-guesses.csv") if r["stated"] == day]
    if not rows:
        print(f"languages: no guesses on {day}")
        return 1
    path = folder / "langs" / f"{day}.json"
    kept = json.loads(path.read_text()) if path.exists() else None
    started = time.monotonic()
    done = languages_day(rows, _read_rows(folder / "front.csv"), day, kept, save=args.save)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(done.record, ensure_ascii=False, indent=1, sort_keys=True) + "\n")
    for line in done.held:
        print(line)
    minutes = (time.monotonic() - started) / 60
    print(
        f"languages: {day}, {len(rows)} guesses, {done.calls} calls, {minutes:.1f} minutes, "
        f"{len(done.held_keys)} held"
    )
    return 0


def build_parser() -> argparse.ArgumentParser:
    # Each flow's short name on the command line, read when the parser is built.
    event_names = [flow.cli_name for flow in flows.EVENT_FLOWS]
    parser = argparse.ArgumentParser(prog="fortuneteller", description="FortuneTeller CLI")
    sub = parser.add_subparsers(dest="command", required=True)

    p_init = sub.add_parser("init", help="create the DuckDB file with all tables")
    sub.add_parser(
        "guess", help="step 49: the evening's guesses from the news, kept in guesses.csv"
    ).set_defaults(func=_guess)
    sub.add_parser(
        "big-moves",
        help="step 62: the week's big moves, checked against our rows and explained; the news scanned",
    ).set_defaults(func=_big_moves)
    sub.add_parser(
        "draft", help="step 58: the day's proposal of the front page's guesses, in front-next.csv"
    ).set_defaults(func=_draft)
    p_approve = sub.add_parser(
        "approve", help="step 58: print the open front pull request's cards and merge on a yes"
    )
    p_approve.add_argument("--print", action="store_true", help="print the cards, do not ask")
    p_approve.add_argument("--yes", action="store_true", help="merge without asking")
    p_approve.set_defaults(func=_approve)
    sub.add_parser(
        "excess", help="step 55: each guesser's guesses against their base rates"
    ).set_defaults(func=_excess_command)
    sub.add_parser(
        "forecasts", help="step 48: each market's long run, walk-forward over spans"
    ).set_defaults(func=_forecasts)
    sub.add_parser(
        "sayings", help="step 83: old market sayings, graded on the S&P 500 since 1970"
    ).set_defaults(func=_sayings)
    sub.add_parser(
        "usda-record", help="step 75: how often ERS's food forecasts a year ahead held"
    ).set_defaults(func=_usda_record)
    p_init.set_defaults(func=_init)

    p_seed = sub.add_parser("seed", help="load the seed CSVs into the store")
    p_seed.set_defaults(func=_seed)

    p_demo = sub.add_parser("query-demo", help="print a sample effect-size lookup row")
    p_demo.set_defaults(func=_query_demo)

    p_releases = sub.add_parser(
        "load-releases", help="load every event type's history (CPI, NFP, Fed)"
    )
    p_releases.set_defaults(func=_load_releases)

    p_prices = sub.add_parser(
        "load-prices", help="load daily closes from Yahoo and FRED and measure each release's move"
    )
    p_prices.add_argument(
        "--companies",
        action="store_true",
        help="load only the companies of the CEO scandals (step 20), each under its ticker",
    )
    p_prices.add_argument(
        "--seed",
        type=Path,
        help="with --companies: the companies of this seed instead (a ticker column)",
    )
    p_prices.set_defaults(func=_load_prices)

    p_second = sub.add_parser(
        "second-sources",
        help="check each market's second source against Yahoo's stored closes (step 77)",
    )
    p_second.set_defaults(func=_second_sources)

    p_surprises = sub.add_parser(
        "load-surprises", help="load each event's surprise against every expected value"
    )
    p_surprises.set_defaults(func=_load_surprises)

    p_tone = sub.add_parser(
        "load-tone", help="score each Fed statement's tone against the previous statement's"
    )
    p_tone.set_defaults(func=_load_tone)
    p_sentiment = sub.add_parser(
        "load-sentiment",
        help="score each Fed statement with the FOMC-built dictionary against the previous one",
    )
    p_sentiment.set_defaults(func=_load_sentiment)

    p_surprise = sub.add_parser(
        "surprise", help="does each instrument's release-day move follow the event's surprise?"
    )
    p_surprise.add_argument(
        "--event", choices=event_names, default="cpi", help="the event (default: cpi)"
    )
    p_surprise.set_defaults(func=_surprise)

    p_follows = sub.add_parser(
        "follows",
        help="what each market did over a day, a week and a month after each kind of event",
    )
    p_follows.add_argument(
        "--event",
        choices=[*FOLLOWS_NOUNS, "softs", "layoffs", "sports", "hosting"],
        default="fomc",
        help="the events (default: fomc); softs: step 90, Florida's orange forecasts, hurricanes "
        "and freezes and the world sugar report, against Yahoo's soft futures; layoffs: step 93, months of Item 2.05 "
        "8-Ks against the unemployment rate; sports: step 94, national teams' games against "
        "their country's index; hosting: step 95, host votes and openings against the host's index",
    )
    p_follows.add_argument(
        "--after-the-day",
        action="store_true",
        help="spans from the close of the reaction day, the ones a trigger can be graded on",
    )
    p_follows.add_argument(
        "--long",
        action="store_true",
        help="over a quarter and a year, each answer also counting each cycle once (Fed only)",
    )
    p_follows.add_argument(
        "--mortgage",
        action="store_true",
        help="step 84: the 30-year mortgage rate over the week, month, quarter and year (Fed only)",
    )
    p_follows.add_argument(
        "--each",
        action="store_true",
        help="with --mortgage, --pump or --event layoffs, a line per event: its key reading and "
        "each span's end",
    )
    p_follows.add_argument(
        "--pump",
        action="store_true",
        help="step 85: US petrol and diesel prices over the week, month and quarter (OPEC only)",
    )
    p_follows.add_argument(
        "--country",
        choices=["us", "de"],
        default="us",
        help="step 91: with --pump, de for Germany's prices from the EU's Weekly Oil Bulletin",
    )
    p_follows.add_argument(
        "--net",
        action="store_true",
        help="step 91: with --country de, the prices without taxes (not judged)",
    )
    p_follows.set_defaults(func=_follows)

    p_triggers = sub.add_parser(
        "triggers",
        help="answer each trigger in data/triggers/ from the reaction close, and log and grade it",
    )
    p_triggers.set_defaults(func=_triggers)

    p_post = sub.add_parser(
        "weekly-post",
        help="draft the week's post: its calls and grades, the record, and the page's visitors",
    )
    p_post.set_defaults(func=_weekly_post)

    p_article = sub.add_parser(
        "read-article",
        help="read a pasted text into a trigger row it reports, if a measured kind; files nothing",
    )
    p_article.add_argument("file", help="the text, as a file")
    p_article.set_defaults(func=_read_article)

    p_raw = sub.add_parser(
        "raw-move", help="compare each instrument's moves on an event's days with ordinary days"
    )
    p_raw.add_argument(
        "--event", choices=event_names, default="cpi", help="the event (default: cpi)"
    )
    p_raw.add_argument(
        "--week",
        action="store_true",
        help="compare five-day moves, from the close before each day to the fifth close from it",
    )
    p_raw.set_defaults(func=_raw_move)

    p_predict = sub.add_parser(
        "predict", help="replay every release, predicting each from the ones before it"
    )
    p_predict.add_argument(
        "--event", choices=event_names, default="cpi", help="the event (default: cpi)"
    )
    given = p_predict.add_mutually_exclusive_group()
    given.add_argument(
        "--actual",
        type=float,
        help="the next release's actual (percent for CPI, thousands for payrolls): predict its "
        "day and log each link's line to data/calls.csv",
    )
    given.add_argument(
        "--fetch",
        action="store_true",
        help="as --actual, with the actual read from TradingView's calendar once it appears",
    )
    p_predict.set_defaults(func=_predict)

    p_live = sub.add_parser(
        "live", help="predict --fetch for each event released today; the release-day job's command"
    )
    p_live.set_defaults(func=_live)

    p_score = sub.add_parser(
        "score", help="grade the calls logged in data/calls.csv, beside the replay"
    )
    p_score.set_defaults(func=_score)

    p_unlogged = sub.add_parser(
        "unlogged",
        help="each (flow, market) row of DAY in the log OURS that no log THEIRS holds; step 46",
    )
    p_unlogged.add_argument("day", type=date.fromisoformat, help="the day, YYYY-MM-DD")
    p_unlogged.add_argument("ours", type=Path, help="the data/calls.csv compared")
    p_unlogged.add_argument("theirs", type=Path, nargs="+", help="each branch's data/calls.csv")
    p_unlogged.add_argument("--rows", action="store_true", help="the rows as the log holds them")
    p_unlogged.add_argument(
        "--differs",
        action="store_true",
        help="instead, each row THEIRS holds with another value in a column but logged_at",
    )
    p_unlogged.set_defaults(func=_unlogged)

    p_unstarted = sub.add_parser(
        "unstarted",
        help="the runner's morning or evening of DAY, if no run was started for it; step 46",
    )
    asked = p_unstarted.add_mutually_exclusive_group(required=True)
    asked.add_argument("--morning", action="store_false", dest="evening")
    asked.add_argument("--evening", action="store_true", dest="evening")
    p_unstarted.add_argument("day", type=date.fromisoformat, help="the day, YYYY-MM-DD")
    p_unstarted.add_argument(
        "runs", type=Path, help="the jobs workflow's runs, as gh run list --json createdAt,event"
    )
    p_unstarted.set_defaults(func=_unstarted)

    p_ofgem = sub.add_parser(
        "ofgem",
        help="the Ofgem cap's past guesses from TTF, or our guess for the next; step 86",
    )
    p_ofgem.add_argument(
        "--next", type=date.fromisoformat, help="write our guess for Ofgem's next announcement DAY"
    )
    p_ofgem.add_argument("--reply", type=Path, help="read a saved Yahoo reply for TTF=F")
    p_ofgem.set_defaults(func=_ofgem)

    p_pump_today = sub.add_parser(
        "pump-today",
        help="today's pump prices near five German city centres, from Tankerkönig; step 92",
    )
    p_pump_today.add_argument(
        "--replies", type=Path, help="read saved replies, <place>.json, instead of asking"
    )
    p_pump_today.add_argument(
        "--save", type=Path, help="save each reply, the key removed, as <place>.json in this folder"
    )
    p_pump_today.set_defaults(func=_pump_today)

    p_shop = sub.add_parser(
        "shop-after-world",
        help="US shop prices of candy, sugar and orange juice after IMF world prices; step 88",
    )
    p_shop.add_argument(
        "--replies", type=Path, help="read saved FRED replies, <id>.json and <id>.info.json"
    )
    p_shop.set_defaults(func=_shop_after_world)

    p_found = sub.add_parser(
        "found-online",
        help="what search engines and AI tools read of each page, checked; step 103",
    )
    p_found.set_defaults(func=_found_online)

    p_languages = sub.add_parser(
        "languages",
        help="a day's guesses written in eight more languages and checked, in langs/DAY.json; step 96",
    )
    p_languages.add_argument("--day", type=date.fromisoformat, help="the day stated")
    p_languages.add_argument(
        "--reviews",
        action="store_true",
        help="every graded guess's review, in reviews.json (row 4d), instead of a day",
    )
    p_languages.add_argument(
        "--save", type=Path, help="save every prompt and answer as DAY.calls.json in this folder"
    )
    p_languages.set_defaults(func=_languages)

    p_scoreboard = sub.add_parser(
        "scoreboard",
        help="write the scoreboard page and its data: every call graded, every verdict and record",
    )
    p_scoreboard.set_defaults(func=_scoreboard)

    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    handler: Handler = args.func
    return handler(args)


if __name__ == "__main__":
    raise SystemExit(main())
