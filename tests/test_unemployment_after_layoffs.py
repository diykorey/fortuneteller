"""Step 93, the unemployment rate after layoff filings (docs/steps/unemployment-after-layoffs.md)."""

import json
from datetime import date
from pathlib import Path

import pytest

import fortuneteller.__main__ as cli
from fortuneteller import sources, study
from fortuneteller.config import settings


def _hit(
    adsh: str, form: str = "8-K", items: tuple[str, ...] = ("2.05", "9.01")
) -> dict[str, object]:
    return {
        "adsh": adsh,
        "form": form,
        "items": list(items),
        "file_date": "2008-11-05",
        "ciks": ["0000104599"],
    }


def _months(first: date, n: int) -> list[date]:
    months = [first]
    while len(months) < n:
        months.append(study._next_month(months[-1]))
    return months


def _readings(
    values: list[float | None], first: date = date(2005, 1, 1)
) -> list[sources.DailyClosingPrice]:
    return [
        sources.DailyClosingPrice(m, v)
        for m, v in zip(_months(first, len(values)), values, strict=True)
        if v is not None
    ]


def test_a_filing_counts_once_and_only_an_8_k_listing_item_2_05() -> None:
    # given two documents of one filing, a filing naming the item only in its text, and an 8-K/A
    hits = [
        _hit("0000104599-08-000083"),
        _hit("0000104599-08-000083"),
        _hit("0000000001-08-000001", items=("8.01",)),
        _hit("0000000002-08-000002", form="8-K/A"),
    ]

    # when the filings are read from the hits
    rows = study.layoff_filings(hits)

    # then one row is left, its filer number without leading zeros
    assert rows == [
        {"accession": "0000104599-08-000083", "file_date": "2008-11-05", "cik": "104599"}
    ]


def test_a_month_against_a_year_earlier_is_more_as_many_or_fewer() -> None:
    # given counts against 100 a year earlier, and one against none
    # when each month's kind is read
    # then 1.25 times is more, 0.8 times fewer, between as many, and against none no kind
    assert study.layoff_kind(125, 100) == study.MORE
    assert study.layoff_kind(124, 100) == study.AS_MANY
    assert study.layoff_kind(81, 100) == study.AS_MANY
    assert study.layoff_kind(80, 100) == study.FEWER
    assert study.layoff_kind(5, 0) is None


def test_the_seed_counts_every_month_and_kinds_start_a_year_in(tmp_path: Path) -> None:
    # given filings in September 2004, none in October, and two in September 2005
    (tmp_path / study.LAYOFF_FILINGS).write_text(
        "accession,file_date,cik\na,2004-09-02,1\nb,2005-09-30,2\nc,2005-09-01,3\n"
    )

    # when the months are counted and given kinds
    counts = study.layoff_counts(tmp_path)
    kinds = study.layoff_kinds(counts)

    # then October 2004 counts 0, and the first kind is September 2005's, twice a year earlier
    assert counts[date(2004, 10, 1)] == 0
    assert len(counts) == 13
    assert kinds == [(date(2005, 9, 1), study.MORE)]


def test_a_run_of_one_kind_is_one_cycle() -> None:
    # given months more, more, fewer, more
    # when the cycles are numbered
    # then the first two share one
    assert study.kind_runs([study.MORE, study.MORE, study.FEWER, study.MORE]) == [0, 0, 1, 2]


def test_spans_run_from_the_month_before_and_a_missing_reading_is_a_hole() -> None:
    # given a rate rising a tenth a month from January 2005, its October 2006 missing
    values: list[float | None] = [5.0 + i / 10 for i in range(40)]
    values[21] = None
    readings = _readings(values)
    months = _months(date(2005, 2, 1), 30)
    kinds: list[tuple[date, str | None]] = [(m, study.MORE) for m in months]

    # when each month's spans are listed
    lines = cli.layoffs_each(kinds, dict.fromkeys(_months(date(2004, 2, 1), 50), 10), readings)

    # then February 2005 runs from January's 5.0 to February's, April's and next January's
    assert lines[0].startswith("2005-02   10 against   10 more")
    assert "from 2005-01 5.0" in lines[0]
    assert "month 2005-02 5.1 +0.1" in lines[0]
    assert "quarter 2005-04 5.3 +0.3" in lines[0]
    assert "year 2006-01 6.2 +1.2" in lines[0]
    # and October and November 2006 have a hole over the month, as has the quarter from August
    by_month = {line[:7]: line for line in lines}
    assert "month hole" in by_month["2006-10"]
    assert by_month["2006-11"].endswith("no key reading")
    assert "quarter hole" in by_month["2006-08"]


def test_a_month_s_span_runs_from_the_rate_for_the_month_before() -> None:
    # given a flat rate that jumps a point from May to June 2006, and June a more month
    values: list[float | None] = [5.0] * 17 + [6.0] * 20
    readings = _readings(values)

    # when the record is read for June alone, then for July alone
    june = study.follow_layoffs([(date(2006, 6, 1), study.MORE)], readings)
    july = study.follow_layoffs([(date(2006, 7, 1), study.MORE)], readings)

    # then June's month holds the jump, from May's rate to June's, and July's does not
    assert june[0][1] == "month" and june[0][3].counts[study.UP] == 1
    assert july[0][3].counts[study.UP] == 0


def test_every_month_an_event_still_has_a_placebo() -> None:
    # given a rate rising three months by tenths and three by 0.5, 0.6 and 0.5, then falling the
    # same way, and every month a kind: more on the rises of 0.6, as many on the other rises,
    # fewer on the falls
    steps = [0.1, 0.1, 0.1, 0.5, 0.6, 0.5, -0.1, -0.1, -0.1, -0.5, -0.6, -0.5]
    values = [5.0]
    for i in range(131):
        values.append(round(values[-1] + steps[i % 12], 1))
    readings = _readings(values)
    kinds: list[tuple[date, str | None]] = [
        (m, study.MORE if s == 0.6 else study.AS_MANY if s > 0 else study.FEWER)
        for m, s in zip(_months(date(2005, 2, 1), 131), steps * 11, strict=False)
    ]

    # when the record is read
    cells = {(kind, span): f for kind, span, _, f in study.follow_layoffs(kinds, readings)}

    # then more months answer up over the month, and the placebo, moved a month onto the
    # neighbouring rises of 0.5, which are events too, marks it the period
    f = cells[(study.MORE, "month")]
    assert f.counts[study.UP] == 11
    assert f.answer == study.UP
    assert f.period


def test_follows_prints_the_table_and_a_line_a_month(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    # given a seed of filings over three years and a FRED reply with October 2006 as "."
    rows = ["accession,file_date,cik"]
    for i, month in enumerate(_months(date(2004, 9, 1), 36)):
        for j in range(10 + (i % 4) * 3):
            rows.append(f"{i}-{j},{month:%Y-%m}-15,1")
    (tmp_path / study.LAYOFF_FILINGS).write_text("\n".join(rows) + "\n")
    observations = [
        {"date": f"{m:%Y-%m-%d}", "value": "." if m == date(2006, 10, 1) else f"{5 + i / 20:.1f}"}
        for i, m in enumerate(_months(date(2004, 1, 1), 48))
    ]
    monkeypatch.setattr(settings, "seed_dir", tmp_path)
    monkeypatch.setattr(cli, "_fred_key", lambda _: "k")
    monkeypatch.setattr(
        sources,
        "fetch_series",
        lambda key, series: json.dumps({"observations": observations}).encode(),
    )

    # when follows is asked for layoffs, a line a month
    code = cli.main(["follows", "--event", "layoffs", "--each"])

    # then it prints the months by kind, nine rows, and September 2005's line
    out = capsys.readouterr().out
    assert code == 0
    assert out.startswith("follows: 24 months 2005-09 … 2007-08:")
    assert sum(line.startswith(("more ", "as many", "fewer ")) for line in out.splitlines()) >= 9
    assert "2005-09   10 against   10 as many from 2005-08" in out


def test_layoffs_refuse_the_other_markets(capsys: pytest.CaptureFixture[str]) -> None:
    # given --mortgage asked with layoffs
    # when follows runs
    code = cli.main(["follows", "--event", "layoffs", "--mortgage"])

    # then it is refused, saying why
    assert code == 1
    assert "unemployment rate alone" in capsys.readouterr().err
