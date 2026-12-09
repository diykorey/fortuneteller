import importlib.util
from datetime import date, timedelta
from pathlib import Path
from types import ModuleType

from fortuneteller import study
from fortuneteller.sources import DailyClosingPrice


def _weekdays(start: date, n: int) -> list[date]:
    days, day = [], start
    while len(days) < n:
        if day.weekday() < 5:
            days.append(day)
        day += timedelta(days=1)
    return days


def _closes(
    days: list[date], monday: float = 0.01, other: float = -0.005
) -> list[DailyClosingPrice]:
    """Closes moving ``monday`` on Mondays and ``other`` on other days, each times 1, 2 or 3 by
    the week, so moves differ in size."""
    price, out = 100.0, []
    for day in days:
        size = 1 + day.isocalendar().week % 3
        price *= 1 + (monday if day.weekday() == 0 else other) * size
        out.append(DailyClosingPrice(day, price))
    return out


def _event(day: date, team: str, kind: str, against: str = "Nowhere", name: str = "soccer"):
    return study.SportEvent(day, name, team, against, kind)


def test_a_saturday_game_is_keyed_on_monday_against_mondays() -> None:
    # given two years and more of closes rising on Mondays and falling on other days
    days = _weekdays(date(2001, 1, 1), 700)
    closes = {"^GDAXI": _closes(days)}

    # when a Saturday game is kept
    kept, *_ = study.sport_keys([_event(date(2003, 8, 2), "Germany", "loss")], closes)

    # then its key close is the Monday after, its move up, and its base Mondays alone: none down
    assert len(kept) == 1
    assert kept[0].closes[kept[0].k].day == date(2003, 8, 4)
    assert kept[0].span.move > 0
    assert kept[0].base.rates[study.DOWN] == 0
    assert kept[0].base.rates[study.UP] > 0


def test_a_game_between_two_teams_of_one_index_is_left_out() -> None:
    # given England against Great Britain's index and Germany against a team with none
    closes = {
        "^FTSE": _closes(_weekdays(date(2001, 1, 1), 700)),
        "^GDAXI": _closes(_weekdays(date(2001, 1, 1), 700)),
    }
    games = [
        _event(date(2003, 8, 2), "England", "win", against="Great Britain"),
        _event(date(2003, 8, 2), "Scotland", "loss", against="England"),
        _event(date(2003, 8, 2), "Germany", "win", against="Scotland"),
    ]

    # when they are keyed
    kept, overlapped, holes, no_index, one_index, before = study.sport_keys(games, closes)

    # then England's is left out as one index, Scotland's has no index, Germany's is kept
    assert (len(kept), one_index, no_index, before) == (1, 1, 1, 0)


def test_a_game_before_its_index_s_history_is_left_out_and_counted() -> None:
    # given an index whose first close is 2001-01-01
    closes = {"^GDAXI": _closes(_weekdays(date(2001, 1, 1), 700))}

    # when a game of 1999 and one of 2003 are keyed
    kept, _, _, _, _, before = study.sport_keys(
        [_event(date(1999, 6, 1), "Germany", "loss"), _event(date(2003, 8, 2), "Germany", "loss")],
        closes,
    )

    # then the 1999 game is counted before the history, the 2003 one kept
    assert (len(kept), before) == (1, 1)


def test_a_weekday_pattern_alone_gives_no_answer_and_the_placebo_keeps_the_weekday() -> None:
    # given Mondays that always rise and other days that always fall, and 40 Saturday losses
    days = _weekdays(date(2001, 1, 1), 1200)
    closes = {"^GDAXI": _closes(days)}
    games = [
        _event(date(2003, 1, 4) + timedelta(weeks=2 * i), "Germany", "loss") for i in range(40)
    ]

    # when the cell is followed
    kept, overlapped, holes, *_ = study.sport_keys(games, closes)
    f = study.follow_kept(kept, overlapped, holes, study.SPORTS_PLACEBO_SHIFT, weekday=True)

    # then every key rose, as Mondays do, so against Mondays there is no answer; and each key's
    # placebo, 5 closes either way, is a Monday too
    assert len(kept) == 40
    assert f.counts[study.DOWN] == 0
    assert f.answer == study.CANT_SAY
    for s in kept:
        assert s.closes[s.k - 5].day.weekday() == s.closes[s.k + 5].day.weekday() == 0


def test_a_game_between_two_indexed_teams_enters_the_win_and_loss_cells_once_each() -> None:
    # given Germany beating France on a Saturday
    days = _weekdays(date(2001, 1, 1), 700)
    closes = {ticker: _closes(days) for ticker in set(study.SPORT_INDEXES.values())}
    games = [
        _event(date(2003, 8, 2), "Germany", "win", against="France"),
        _event(date(2003, 8, 2), "France", "loss", against="Germany"),
    ]

    # when the sets are followed
    cells = {(name, kind): cell for name, kind, cell in study.follow_sports(games, closes)}

    # then the soccer win cell has Germany's one game and the loss cell France's one
    assert sum(cells["soccer", study.WIN].follow.counts.values()) == 1
    assert sum(cells["soccer", study.LOSS].follow.counts.values()) == 1
    assert sum(cells["soccer", study.DRAW].follow.counts.values()) == 0


SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "sports_results.py"


def _script() -> ModuleType:
    spec = importlib.util.spec_from_file_location("sports_results", SCRIPT)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_a_shootout_is_a_win_and_a_loss_and_a_level_match_a_draw(tmp_path: Path) -> None:
    # given a won match, a level one and one level but decided on penalties
    (tmp_path / "soccer").mkdir()
    (tmp_path / "soccer" / "results.csv").write_text(
        "date,home_team,away_team,home_score,away_score,tournament,city,country,neutral\n"
        "2018-06-27,South Korea,Germany,2,0,FIFA World Cup,Kazan,Russia,TRUE\n"
        "2018-06-26,France,Denmark,0,0,FIFA World Cup,Moscow,Russia,TRUE\n"
        "2018-07-01,Spain,Russia,1,1,FIFA World Cup,Moscow,Russia,FALSE\n"
        "2018-06-01,Spain,Germany,3,0,Friendly,Madrid,Spain,FALSE\n"
    )
    (tmp_path / "soccer" / "shootouts.csv").write_text(
        "date,home_team,away_team,winner,first_shooter\n2018-07-01,Spain,Russia,Russia,\n"
    )

    # when the soccer rows are read
    rows = {(r[2], r[0]): r[4] for r in _script().soccer(tmp_path).rows}

    # then the shootout is Russia's win and Spain's loss, the level match two draws, and the
    # friendly left out
    assert rows == {
        ("South Korea", "2018-06-27"): "win",
        ("Germany", "2018-06-27"): "loss",
        ("France", "2018-06-26"): "draw",
        ("Denmark", "2018-06-26"): "draw",
        ("Spain", "2018-07-01"): "loss",
        ("Russia", "2018-07-01"): "win",
    }
