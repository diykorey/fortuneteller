"""Step 57, R11 (docs/steps/technical-fixes.md): the evening's pages and the triggers' log go in
pull requests of their own, the pages' merged, so the evening's guesses never wait with the log.
Step 58 (docs/steps/publishing-schedule.md): the draft at 14:00 New York, the reminder at 16:00,
and the evening publishing the day's front pull request. Step 92 (docs/steps/germany-pump-today.md):
the release-day job reading German pump prices after the day's call. Step 100 (docs/steps/
outage-guesses.md): the draft through a network outage. The real script runs against a local
origin, with gh, uv, git push and notify-send stood in for."""

import json
import os
import shutil
import subprocess
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import NamedTuple
from zoneinfo import ZoneInfo

import pytest

from fortuneteller import study

SCRIPT = Path(__file__).parents[1] / "scripts" / "release-day.sh"
GIT = shutil.which("git") or "git"

# What the stand-in for `scoreboard` writes, and an evening's page pull request must hold.
PAGES = ["docs/llms.txt", "docs/scoreboard/data.json", "docs/sitemap.xml"]

GH = """#!/usr/bin/env bash
echo "gh $*" >> "$CALLS"
case "$1 $2" in
    "run list") echo "[]" ;;
    "pr list")
        [ -z "${PR_LIST_FAILS:-}" ] || exit 1
        case "$*" in
            *'startswith("calls-")'*) printf '%s' "${OPEN:-[]}" | jq -r "${@: -1}" ;;
            *createdAt*) printf '%s' "${FRONT_LIST:-}" ;;
            *"--state merged"*) [[ "$*" != *"--head ${MERGED:-none} "* ]] || echo 700 ;;
            *"--head front-"*) printf '%s' "${REMIND:-}" ;;
            *'startswith("pump-")'*) printf '%s' "${PUMP_OPEN:-}" ;;
            *front-*) printf '%s' "${FRONT_OPEN:-}" ;;
        esac ;;
    "pr view") echo "${OTHERS:-0}" ;;
    "pr checks") exit 0 ;;
esac
exit 0
"""

# Tonight's commands: the triggers' log and the pages both change, nothing is scored.
UV = """#!/usr/bin/env bash
dir=$3
echo "uv $5 key=${FT_TANKERKOENIG_API_KEY:-none}" >> "$CALLS"
case "$5" in
    live)
        printf '%b' "${LIVE-}" >> "$FT_CALLS_PATH"
        echo "live: rows logged today"
        exit "${LIVE_EXIT:-0}" ;;
    unlogged)
        [ -z "${UNLOGGED_FAILS:-}" ] || exit 1
        exec "$PY" -m fortuneteller "${@:5}" ;;
    pump-today)
        [ -z "${PUMP_FAILS:-}" ] || exit 1
        echo "Berlin,e5,1.779" > "$dir/docs/predicts/pump-today.csv" ;;
    triggers) echo "2026-11-23,a trigger,graded" >> "$dir/data/trigger-log.csv" ;;
    scoreboard)
        echo '{"written": "tonight"}' > "$dir/docs/scoreboard/data.json"
        echo tonight | tee "$dir/docs/sitemap.xml" > "$dir/docs/llms.txt" ;;
    score) echo "${SCORED:-nothing to score}" ;;
    big-moves) [ -z "${BIG:-}" ] || echo "day,market" > "$dir/data/big-moves.csv" ;;
    guess)
        [ -z "${GUESS_FAILS:-}" ] || exit 1
        [ -z "${GRADES:-}" ] || sed -i 's/old guess$/old guess,right/' "$dir/docs/predicts/our-guesses.csv"
        [ -z "${MODEL_FAILS:-}" ] || exit 0
        echo "BTC,a guess${MADE:+,$MADE}" >> "$dir/docs/predicts/our-guesses.csv"
        echo "guess: news: dropped BRN to 2027-01-15: a paywalled source" >&2
        echo "guess: news: 1 kept, 1 dropped" ;;
    draft)
        if [ -n "${NO_FRONT:-}" ]; then printf 'stated,market\n'; else printf 'stated,market\ntoday,BTC\n'; fi \
            > "$dir/docs/predicts/front-next.csv" ;;
    languages)
        [ -z "${LANGS_FAILS:-}" ] || exit 3
        for a in "$@"; do [ "$prev" = --save ] && echo "$a" >> "$dir/../saved"; prev=$a; done
        if [ "$6" = --reviews ]; then
            echo '{}' > "$dir/docs/predicts/reviews.json"; exit 0
        fi
        mkdir -p "$dir/docs/predicts/langs"
        echo "{\"front\": \"$(tail -1 "$dir/docs/predicts/front.csv")\"}" > "$dir/docs/predicts/langs/$7.json" ;;
esac
exit 0
"""

GIT_STUB = f"""#!/usr/bin/env bash
for a in "$@"; do
    if [ "$a" = fetch ] && [ -n "${{FETCH_FAILS:-}}" ]; then exit 128; fi
    if [ "$a" = push ]; then
        [ -z "${{PUSH_FAILS:-}}" ] || exit 128
        echo "git $*" >> "$CALLS"; exit 0
    fi
done
exec {GIT} "$@"
"""


CALLS_HEADER = ",".join(study.LOG_COLUMNS) + "\n"


def _row(
    market: str = "XLU", actual: float = 195.0, outcome: str = "silent", at: str = "13:30:13"
) -> str:
    """A claims row of today's log, as ``live`` writes it."""
    day = _today()
    direction = "" if outcome == "silent" else "up"
    return f"{day}T{at}+00:00,claims,{day},{actual},{market},{outcome},{direction},,,\n"


def _git(cwd: Path, *args: str) -> str:
    return subprocess.run(
        [GIT, "-C", str(cwd), *args], check=True, capture_output=True, text=True
    ).stdout


def _stub(folder: Path, name: str, body: str) -> None:
    path = folder / name
    path.write_text(body)
    path.chmod(0o755)


class Job(NamedTuple):
    origin: Path
    job: Path
    calls: Path
    env: dict[str, str]


def _job(tmp_path: Path) -> Job:
    """An origin with the pages, the log, the ledger and an unchanged score, a checkout of it,
    and gh, uv, git push, sleep and notify-send stood in for."""
    seed = tmp_path / "seed"
    for path, text in {
        "data/trigger-log.csv": "day,trigger,grade\n",
        "data/score.txt": "nothing to score\n",
        "data/calls.csv": CALLS_HEADER,
        "docs/scoreboard/data.json": '{"written": "yesterday"}\n',
        "docs/sitemap.xml": "yesterday\n",
        "docs/llms.txt": "yesterday\n",
        "docs/predicts/front.csv": "stated,market\n",
        "docs/predicts/front-next.csv": "stated,market\n",
        "docs/predicts/our-guesses.csv": "market,statement\n",
    }.items():
        (seed / path).parent.mkdir(parents=True, exist_ok=True)
        (seed / path).write_text(text)
    env = {
        **os.environ,
        "GIT_AUTHOR_NAME": "job",
        "GIT_AUTHOR_EMAIL": "job@example.com",
        "GIT_COMMITTER_NAME": "job",
        "GIT_COMMITTER_EMAIL": "job@example.com",
    }
    subprocess.run([GIT, "init", "-q", "-b", "main", str(seed)], check=True)
    _git(seed, "add", ".")
    subprocess.run([GIT, "-C", str(seed), "commit", "-q", "-m", "seed"], check=True, env=env)
    origin = tmp_path / "origin.git"
    subprocess.run([GIT, "clone", "-q", "--bare", str(seed), str(origin)], check=True)
    checkout = tmp_path / "checkout"
    subprocess.run([GIT, "clone", "-q", str(origin), str(checkout)], check=True)
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    _stub(bin_dir, "gh", GH)
    _stub(bin_dir, "uv", UV)
    _stub(bin_dir, "git", GIT_STUB)
    _stub(bin_dir, "sleep", "#!/usr/bin/env bash\nexit 0\n")
    _stub(bin_dir, "notify-send", '#!/usr/bin/env bash\necho "notify $*" >> "$CALLS"\n')
    calls = tmp_path / "calls.txt"
    calls.touch()
    job = tmp_path / "job"
    env |= {
        "PATH": f"{bin_dir}:{env['PATH']}",
        "CALLS": str(calls),
        "PY": sys.executable,
        "FT_MAIN_CHECKOUT": str(checkout),
        "FT_JOB_TREE": str(job),
        "FT_NY_HOUR": "14",
        # A Saturday: the laptop's own evening, with no runner to wait for.
        "FT_EVENING": "2026-12-12",
    }
    return Job(origin, job, calls, env)


def _run(job: Job, step: str, **extra: str) -> str:
    run = subprocess.run(
        ["bash", str(SCRIPT), step],
        env=job.env | extra,
        capture_output=True,
        text=True,
        timeout=120,
    )
    log = job.calls.read_text()
    assert run.returncode == 0, run.stdout + log
    return run.stdout + log


def _run_code(job: Job, step: str, **extra: str) -> tuple[int, str]:
    run = subprocess.run(
        ["bash", str(SCRIPT), step],
        env=job.env | extra,
        capture_output=True,
        text=True,
        timeout=120,
    )
    return run.returncode, run.stdout + job.calls.read_text()


def _today() -> str:
    return datetime.now(ZoneInfo("America/New_York")).date().isoformat()


def _branches(job: Job, pattern: str) -> list[str]:
    checkout = Path(job.env["FT_MAIN_CHECKOUT"])
    refs = _git(checkout, "for-each-ref", "--format=%(refname:short)", f"refs/heads/{pattern}")
    return refs.split()


def _main_moves(job: Job, tmp_path: Path, ledger: str, other: bool = False) -> None:
    """Origin's main gets a new ledger (and another file), as an evening or another job does."""
    owner = tmp_path / "owner"
    if not owner.exists():
        subprocess.run([GIT, "clone", "-q", str(job.origin), str(owner)], check=True)
    _git(owner, "pull", "-q")
    (owner / "docs/predicts/our-guesses.csv").write_text(ledger)
    if other:
        (owner / "docs/other.txt").write_text("another job's file\n")
    _git(owner, "add", ".")
    subprocess.run([GIT, "-C", str(owner), "commit", "-qm", "main moves"], check=True, env=job.env)
    _git(owner, "push", "-q", "origin", "main")


def _ago(hours: float) -> str:
    return (datetime.now(UTC) - timedelta(hours=hours)).strftime("%Y-%m-%dT%H:%M:%SZ")


def test_the_pages_are_merged_apart_from_the_triggers_log_and_no_front_is_proposed(
    tmp_path: Path,
) -> None:
    # given the job's origin and stand-ins, with no front pull request open
    job = _job(tmp_path)

    # when the evening runs
    log = _run(job, "score")

    # then the pages' pull request holds the pages alone and is merged, the triggers' holds the
    # log alone and is left for a person, and no guess is made or front pull request opened
    day = next(w for w in log.split() if w.startswith("scoreboard-")).removeprefix("scoreboard-")
    assert "--head scoreboard-" + day in log
    assert "--head triggers-" + day in log
    assert "--merge scoreboard-" + day in log
    assert "--merge triggers-" not in log
    pages = _git(job.job, "show", "--name-only", "--format=", "scoreboard-" + day).split()
    trigger = _git(job.job, "show", "--name-only", "--format=", "triggers-" + day).split()
    assert pages == PAGES
    assert trigger == ["data/trigger-log.csv"]
    assert "--head front-" not in log and "notify" not in log


@pytest.mark.parametrize(
    ("open_head", "held"), [("triggers-2026-11-24", False), ("score-2026-11-24", True)]
)
def test_only_an_open_score_or_pages_pull_request_holds_the_evening(
    tmp_path: Path, open_head: str, held: bool
) -> None:
    # given the job's origin and stand-ins, with one of the evening's pull requests left open
    job = _job(tmp_path)

    # when the evening runs
    log = _run(job, "score", OPEN=f'[{{"headRefName": "{open_head}"}}]')

    # then an open score holds it, and an open triggers' log, left for a person, does not
    assert ("waiting for " + open_head in log) is held
    assert ("--merge scoreboard-" in log) is not held


def test_the_big_moves_go_in_a_pull_request_of_their_own(tmp_path: Path) -> None:
    # given the job's origin and stand-ins, and big-moves writing its file
    job = _job(tmp_path)

    # when the evening runs
    log = _run(job, "score", BIG="1")

    # then the file is merged in its own pull request, and the pages' holds the pages alone
    moves = _git(job.job, "show", "--name-only", "--format=", "moves-2026-12-12").split()
    pages = _git(job.job, "show", "--name-only", "--format=", "scoreboard-2026-12-12").split()
    assert moves == ["data/big-moves.csv"]
    assert pages == PAGES
    assert "--merge moves-2026-12-12" in log and "--merge scoreboard-2026-12-12" in log


@pytest.mark.parametrize("branch", ["score-2026-12-15", "scoreboard-2026-12-15"])
def test_the_laptop_grades_nothing_the_runner_merged(tmp_path: Path, branch: str) -> None:
    # given a weekday evening the runner has merged, and a front pull request old enough
    job = _job(tmp_path)

    # when the laptop's evening runs
    log = _run(
        job,
        "score",
        FT_EVENING="2026-12-15",
        MERGED=branch,
        BIG="1",
        FRONT_LIST=f"470 front-2026-12-15 {_ago(5)}\n",
    )

    # then it loads its store, publishes the front page's guesses and the big moves, finds its own
    # grades the runner's, and writes nothing of its own
    assert "uv load-prices" in log
    assert "--merge front-2026-12-15" in log and "--merge moves-2026-12-15" in log
    assert "the runner's grades are the laptop's" in log
    assert "uv scoreboard" not in log and "issue create" not in log
    assert log.count("pr create") == 1


def test_grades_that_differ_from_the_runner_s_open_an_issue_and_change_nothing(
    tmp_path: Path,
) -> None:
    # given a weekday evening the runner has merged
    job = _job(tmp_path)

    # when the laptop's own store grades a line otherwise
    log = _run(
        job, "score", FT_EVENING="2026-12-15", MERGED="score-2026-12-15", SCORED="XLU: wrong"
    )

    # then the issue holds both lines, and nothing is committed
    assert "--title The runner's grades of 2026-12-15 differ from the laptop's" in log
    assert "< nothing to score" in log and "> XLU: wrong" in log
    assert "pr create" not in log


def test_the_laptop_grades_a_weekday_the_runner_missed(tmp_path: Path) -> None:
    # given a weekday evening past 20:00 New York with nothing of the runner's merged or open
    job = _job(tmp_path)

    # when the laptop's evening runs
    log = _run(job, "score", FT_EVENING="2026-12-15")

    # then it says so and grades the day itself, under the evening's date
    assert "The runner did not grade 2026-12-15" in log
    assert "--merge scoreboard-2026-12-15" in log


def test_the_laptop_leaves_a_pull_request_the_runner_left_open(tmp_path: Path) -> None:
    # given the runner's score pull request opened after the laptop's evening started
    job = _job(tmp_path)
    gh = tmp_path / "bin" / "gh"
    opened = GH.replace(
        "printf '%s' \"${OPEN:-[]}\"",
        'grep -q \'uv load-prices\' "$CALLS" && OPEN=\'[{"headRefName": "score-2026-12-15"}]\'\n'
        "            printf '%s' \"${OPEN:-[]}\"",
    )
    assert opened != GH
    gh.write_text(opened)

    # when the laptop's evening runs
    log = _run(job, "score", FT_EVENING="2026-12-15")

    # then it is left for a person, and the laptop grades nothing over it
    assert "waiting for score-2026-12-15" in log
    assert "uv score " not in log and "pr create" not in log


def test_the_draft_keeps_the_guesses_then_proposes_the_front_and_says_so(tmp_path: Path) -> None:
    # given the job's origin and stand-ins, with no front pull request open
    job = _job(tmp_path)

    # when the draft runs at 14:00
    log = _run(job, "draft")

    # then the ledger goes in a pull request merged on passing checks, the proposal in the day's
    # front pull request, never merged, and one notification is sent
    day = next(w for w in log.split() if w.startswith("guesses-")).removeprefix("guesses-")
    assert "--merge guesses-" + day in log
    guesses = _git(job.job, "show", "--name-only", "--format=", "guesses-" + day).split()
    assert guesses == ["docs/predicts/front-next.csv", "docs/predicts/our-guesses.csv"]
    front = _git(job.job, "show", f"front-{day}:docs/predicts/front.csv")
    assert front == "stated,market\ntoday,BTC\n"
    assert "--merge front-" not in log
    assert log.count("notify ") == 1


def test_each_draft_run_is_kept_in_the_laptop_s_log_one_block_a_run(tmp_path: Path) -> None:
    # given the job's origin and stand-ins, the guess command printing what it kept and dropped
    job = _job(tmp_path)

    # when the draft runs twice on one New York date (step 101: the laptop keeps no journal)
    _run(job, "draft")
    _run_code(job, "draft")

    # then the main checkout's log for the day holds two blocks, each opening with its run line,
    # the guess command's dropped and kept lines in the first
    log_file = Path(job.env["FT_MAIN_CHECKOUT"]) / "data" / "logs" / f"draft-{_today()}.log"
    lines = log_file.read_text().splitlines()
    assert [line.split()[:2] for line in lines if line.startswith("run ")] == [["run", "draft"]] * 2
    assert lines[0].startswith("run draft ")
    assert "guess: news: dropped BRN to 2027-01-15: a paywalled source" in lines
    assert "guess: news: 1 kept, 1 dropped" in lines


def test_the_draft_proposes_nothing_while_an_earlier_front_the_owner_changed_is_open(
    tmp_path: Path,
) -> None:
    # given an earlier front pull request on origin holding the job's commit and the owner's
    job = _job(tmp_path)
    owner = tmp_path / "owner"
    subprocess.run([GIT, "clone", "-q", str(job.origin), str(owner)], check=True)
    _git(owner, "switch", "-q", "-c", "front-2026-11-24")
    for words in ("job", "owner"):
        (owner / "docs/predicts/front.csv").write_text(f"stated,market\n{words},BRN\n")
        subprocess.run([GIT, "-C", str(owner), "commit", "-qam", words], check=True, env=job.env)
    _git(owner, "push", "-q", "origin", "front-2026-11-24")

    # when the draft runs
    log = _run(job, "draft", FRONT_OPEN="front-2026-11-24\n")

    # then it is left open and nothing new is proposed or announced
    assert "today proposes nothing" in log
    assert "pr close" not in log and "--head front-" not in log and "notify " not in log


@pytest.mark.parametrize(
    ("hours", "others", "published"),
    [(3.1, "0", True), (2.0, "0", False), (5.0, "1", False)],
)
def test_the_evening_publishes_a_front_three_hours_old_with_only_the_owner_s_commits(
    tmp_path: Path, hours: float, others: str, published: bool
) -> None:
    # given the day's front pull request opened some hours ago, with or without another account's
    # commit on it
    job = _job(tmp_path)
    listed = f"470 front-2026-11-25 {_ago(hours)}\n"

    # when the evening runs
    log = _run(job, "score", FRONT_LIST=listed, OTHERS=others)

    # then it is merged only when 3 hours old and with no other account's commit
    assert ("--merge front-2026-11-25" in log) is published


@pytest.mark.parametrize(("open_pr", "notified"), [("470\n", True), ("", False)])
def test_the_reminder_shows_only_an_open_front(
    tmp_path: Path, open_pr: str, notified: bool
) -> None:
    # given the day's front pull request open or not
    job = _job(tmp_path)

    # when the reminder runs at 16:00
    log = _run(job, "remind", REMIND=open_pr)

    # then a notification only while it is open, and no store or tree touched
    assert ("notify " in log) is notified
    assert not job.job.exists()


def test_the_job_runs_its_own_tree_s_script_at_origin_main(tmp_path: Path) -> None:
    # given an origin whose release-day script only says where it ran, and the job's worktree of
    # it left on an older commit
    seed = tmp_path / "seed"
    (seed / "scripts").mkdir(parents=True)
    script = seed / "scripts" / "release-day.sh"
    script.write_text('echo "old $*"\n')
    env = {**os.environ, "GIT_AUTHOR_NAME": "job", "GIT_AUTHOR_EMAIL": "job@example.com"}
    env |= {"GIT_COMMITTER_NAME": "job", "GIT_COMMITTER_EMAIL": "job@example.com"}
    subprocess.run([GIT, "init", "-q", "-b", "main", str(seed)], check=True)
    _git(seed, "add", ".")
    subprocess.run([GIT, "-C", str(seed), "commit", "-q", "-m", "old"], check=True, env=env)
    origin = tmp_path / "origin.git"
    subprocess.run([GIT, "clone", "-q", "--bare", str(seed), str(origin)], check=True)
    job = tmp_path / "job"
    subprocess.run([GIT, "clone", "-q", str(origin), str(job)], check=True)
    script.write_text('echo "tree $*"\n')
    subprocess.run([GIT, "-C", str(seed), "commit", "-qam", "new"], check=True, env=env)
    _git(seed, "push", "-q", str(origin), "main")

    # when the job starts
    run = subprocess.run(
        ["bash", str(SCRIPT.with_name("job-start.sh")), "score"],
        env=env | {"FT_JOB_TREE": str(job)},
        capture_output=True,
        text=True,
        timeout=60,
    )

    # then origin/main's script ran, from the job's tree, not the checkout's beside the starter
    assert run.stdout == "tree score\n", run.stderr


def _keyed(job: Job) -> Job:
    """The job with a key in the main checkout's .env, as the owner's laptop has it."""
    (Path(job.env["FT_MAIN_CHECKOUT"]) / ".env").write_text(
        "FT_FRED_API_KEY=fred\nFT_TANKERKOENIG_API_KEY=tk-test\n"
    )
    env = {k: v for k, v in job.env.items() if k != "FT_TANKERKOENIG_API_KEY"}
    return job._replace(env=env)


def test_the_morning_reads_pump_prices_after_the_call_and_merges_their_page(
    tmp_path: Path,
) -> None:
    # given the job's origin and stand-ins, and the key in .env
    job = _keyed(_job(tmp_path))

    # when the release-day job runs
    log = _run(job, "live")

    # then the call is logged first, without the key; the prices after it, with the key; and the
    # page goes in a pump pull request of its own, merged, the call's left for a person
    lines = log.splitlines()
    live = lines.index("uv live key=none")
    pump = lines.index("uv pump-today key=tk-test")
    assert live < pump
    assert "uv scoreboard key=none" in lines[pump + 1 :]
    day = next(w for w in log.split() if w.startswith("pump-")).removeprefix("pump-")
    shown = _git(job.job, "show", "--name-only", "--format=", "pump-" + day).split()
    assert shown == sorted(["docs/predicts/pump-today.csv", *PAGES])
    assert "--merge pump-" + day in log
    assert "--merge calls-" not in log


def test_a_failed_read_pops_up_and_leaves_the_call_s_run_passing(tmp_path: Path) -> None:
    # given the job's origin and stand-ins, the key in .env, and Tankerkönig failing
    job = _keyed(_job(tmp_path))

    # when the release-day job runs (_run asserts it exits 0)
    log = _run(job, "live", PUMP_FAILS="1")

    # then no pump pull request is opened and the failure pops up
    assert "--head pump-" not in log
    assert "notify -u critical -a FortuneTeller German pump prices not read" in log


def _runner_logged(job: Job, tmp_path: Path, rows: str, branch: str = "main") -> None:
    """The runner's rows of the day on ``branch`` of origin."""
    runner = tmp_path / "runner"
    subprocess.run([GIT, "clone", "-q", str(job.origin), str(runner)], check=True)
    with (runner / "data/calls.csv").open("a") as log:
        log.write(rows)
    subprocess.run([GIT, "-C", str(runner), "commit", "-qam", "calls"], check=True, env=job.env)
    _git(runner, "push", "-q", "origin", f"HEAD:refs/heads/{branch}")


@pytest.mark.parametrize("branch", ["main", "calls-claims-DAY"])
def test_the_laptop_logs_nothing_the_runner_logged_and_still_reads_pump_prices(
    tmp_path: Path, branch: str
) -> None:
    # given the runner's row of the day on main, or on its open pull request's branch
    job = _keyed(_job(tmp_path))
    _runner_logged(job, tmp_path, _row(), branch.replace("DAY", _today()))

    # when the release-day job makes the same row four seconds later
    log = _run(job, "live", LIVE=_row(at="13:30:17"))

    # then it pops the call up and reads the prices, and opens no pull request of calls or issue
    assert f"every row of {_today()} is logged" in log
    assert f"notify -u critical -a FortuneTeller The calls of {_today()}" in log
    assert "uv pump-today key=tk-test" in log
    assert "--head calls-" not in log and "issue create" not in log


def test_the_laptop_waits_for_the_runner_s_rows_when_the_number_comes_late(tmp_path: Path) -> None:
    # given a number so late that the runner's rows reach main only while the laptop waits
    job = _job(tmp_path)
    runner = tmp_path / "runner"
    subprocess.run([GIT, "clone", "-q", str(job.origin), str(runner)], check=True)
    with (runner / "data/calls.csv").open("a") as log_file:
        log_file.write(_row())
    subprocess.run([GIT, "-C", str(runner), "commit", "-qam", "calls"], check=True, env=job.env)
    push = f'"{GIT}" -C "{runner}" push -q origin HEAD:refs/heads/main'
    _stub(tmp_path / "bin", "sleep", f'#!/usr/bin/env bash\necho "sleep $1" >> "$CALLS"\n{push}\n')

    # when the release-day job makes the same row, at any hour
    log = _run(job, "live", LIVE=_row())

    # then it waits ten minutes or more before it compares, and adds nothing
    waited = [int(line.split()[1]) for line in log.splitlines() if line.startswith("sleep ")]
    assert waited and waited[0] >= 590
    assert f"every row of {_today()} is logged" in log
    assert "--head calls-" not in log and "issue create" not in log


@pytest.mark.parametrize(("outcome", "merged"), [("silent", True), ("call", False)])
def test_the_laptop_logs_the_rows_the_runner_lacks(
    tmp_path: Path, outcome: str, merged: bool
) -> None:
    # given the runner's row of one market on main
    job = _job(tmp_path)
    _runner_logged(job, tmp_path, _row("DXY"))

    # when the release-day job makes that row and another market's
    ours = _row("XLU", outcome=outcome)
    log = _run(job, "live", LIVE=_row("DXY") + ours)

    # then its own pull request adds the missing row alone, merged when silent and else left for a
    # person, and an issue says the runner missed it
    branch = f"calls-laptop-{_today()}"
    diff = _git(job.job, "show", "-U0", "--format=", branch).splitlines()
    added = [line for line in diff if line.startswith("+") and not line.startswith("+++")]
    assert added == ["+" + ours.strip()]
    assert (f"--merge {branch}" in log) is merged
    assert f"--title The runner did not log {_today()}'s calls" in log


def test_a_failed_live_leaves_even_silent_rows_for_a_person(tmp_path: Path) -> None:
    # given no row of the runner's
    job = _job(tmp_path)

    # when live logs a silent row and fails
    code, log = _run_code(job, "live", LIVE=_row(), LIVE_EXIT="1")

    # then the row's pull request is left open and the run fails
    assert code == 1
    assert f"--head calls-laptop-{_today()}" in log and "--merge calls-" not in log


def test_a_row_the_runner_logged_otherwise_opens_an_issue_and_changes_nothing(
    tmp_path: Path,
) -> None:
    # given the runner's row with another actual
    job = _job(tmp_path)
    _runner_logged(job, tmp_path, _row(actual=205.0))

    # when the release-day job makes its own
    log = _run(job, "live", LIVE=_row())

    # then the issue names the column and both values, and no pull request of calls is opened
    assert f"--title The runner's calls of {_today()} differ from the laptop's" in log
    assert f"{_today()} claims: XLU: actual 195.0, theirs 205.0" in log
    assert "--head calls-" not in log


def test_a_comparison_that_fails_fails_the_morning(tmp_path: Path) -> None:
    # given a comparison that cannot run
    job = _job(tmp_path)

    # when the release-day job runs
    code, log = _run_code(job, "live", LIVE=_row(), UNLOGGED_FAILS="1")

    # then it is reported, not passed over
    assert code == 1
    assert "comparing the calls with the runner's" in log


def test_no_key_reads_nothing_and_says_so(tmp_path: Path) -> None:
    # given the job's origin and stand-ins, and no key in .env
    job = _job(tmp_path)

    # when the release-day job runs
    log = _run(job, "live")

    # then nothing is asked of Tankerkönig, and the popup names the missing key
    assert "uv pump-today" not in log
    assert "No FT_TANKERKOENIG_API_KEY in .env." in log


def test_an_earlier_day_s_open_pump_pull_request_is_closed(tmp_path: Path) -> None:
    # given the job's origin and stand-ins, the key in .env, and yesterday's pump pull request open
    job = _keyed(_job(tmp_path))

    # when the release-day job runs
    log = _run(job, "live", PUMP_OPEN="pump-2026-12-07")

    # then yesterday's is closed and today's opened
    assert "gh pr close -R diykorey/fortuneteller --delete-branch pump-2026-12-07" in log
    assert "--head pump-" in log


def test_guesses_made_while_github_cannot_be_reached_are_kept_on_the_laptop(tmp_path: Path) -> None:
    # given the job's origin and stand-ins, GitHub unreachable and the guess working
    job = _job(tmp_path)

    # when the draft runs
    code, log = _run_code(job, "draft", FETCH_FAILS="1")

    # then the ledger is committed on a local kept branch, nothing is pushed, one notification
    # names the kept guesses, and the exit asks for another try
    day = _today()
    assert code == 75, log
    assert _branches(job, "kept-*") == [f"kept-{day}"]
    kept = _git(
        Path(job.env["FT_MAIN_CHECKOUT"]), "show", f"kept-{day}:docs/predicts/our-guesses.csv"
    )
    assert kept == "market,statement\nBTC,a guess\n"
    assert "git " not in log.replace("git fetch", "")
    assert log.count("notify ") == 1 and "kept on the laptop" in log


def test_the_next_run_publishes_the_kept_guesses_on_a_main_that_moved_without_guessing_again(
    tmp_path: Path,
) -> None:
    # given guesses kept on a main holding an older row, then main rewriting that row and adding a
    # file while the laptop was offline
    job = _job(tmp_path)
    _main_moves(job, tmp_path, "market,statement\nETH,old guess\n")
    _git(Path(job.env["FT_MAIN_CHECKOUT"]), "fetch", "-q")
    code, _ = _run_code(job, "draft", FETCH_FAILS="1", MADE="2026-12-12T19:00:00Z")
    assert code == 75
    _main_moves(job, tmp_path, "market,statement\nETH,old guess,right\n", other=True)
    job.calls.write_text("")

    # when the next run reaches GitHub
    log = _run(job, "draft", MADE="2026-12-12T21:00:00Z")

    # then guess is not run again; the day's branch holds main's new content and the kept row as
    # kept, its pull request is opened and merged, the kept branch is gone, and the front proposed
    day = _today()
    assert "uv guess" not in log
    checkout = Path(job.env["FT_MAIN_CHECKOUT"])
    ledger = _git(checkout, "show", f"guesses-{day}:docs/predicts/our-guesses.csv")
    assert ledger == "market,statement\nETH,old guess,right\nBTC,a guess,2026-12-12T19:00:00Z\n"
    assert _git(checkout, "show", f"guesses-{day}:docs/other.txt") == "another job's file\n"
    assert f"--head guesses-{day}" in log and f"--merge guesses-{day}" in log
    assert _branches(job, "kept-*") == []
    assert (
        _git(checkout, "show", f"front-{day}:docs/predicts/front.csv")
        == "stated,market\ntoday,BTC\n"
    )


def test_a_draft_run_after_the_day_s_guesses_are_merged_does_not_guess_again(
    tmp_path: Path,
) -> None:
    # given the day's guesses pull request merged, as an earlier run of the day leaves it (stood in)
    job = _job(tmp_path)
    day = _today()

    # when the draft runs again
    log = _run(job, "draft", MERGED=f"guesses-{day}")

    # then guess is not run, no second guesses pull request opens, and the front's proposal, main's
    # as the earlier run left it, is still read (here the page as it stands)
    assert "uv guess" not in log
    assert f"--head guesses-{day} --title" not in log
    assert "front: the proposal is the page as it stands" in log


def test_with_github_s_list_failing_the_draft_guesses_as_before(tmp_path: Path) -> None:
    # given the day's guesses merged but GitHub's list of pull requests failing
    job = _job(tmp_path)
    day = _today()

    # when the draft runs
    log = _run(job, "draft", MERGED=f"guesses-{day}", PR_LIST_FAILS="1")

    # then it cannot tell, and guesses as before
    assert "uv guess" in log


def test_a_merged_day_s_branch_left_on_the_laptop_is_not_pushed_again(tmp_path: Path) -> None:
    # given an earlier day's guesses branch left in the job's repository, as every merged day leaves
    job = _job(tmp_path)
    checkout = Path(job.env["FT_MAIN_CHECKOUT"])
    _git(checkout, "branch", "guesses-2026-01-02")

    # when the draft runs
    log = _run(job, "draft")

    # then that branch is not pushed or proposed again
    assert "guesses-2026-01-02" not in log


def test_with_the_network_down_altogether_nothing_is_kept_and_it_is_said_once(
    tmp_path: Path,
) -> None:
    # given GitHub unreachable and the guess failing
    job = _job(tmp_path)

    # when the draft runs twice
    first, log = _run_code(job, "draft", FETCH_FAILS="1", GUESS_FAILS="1")
    second, log = _run_code(job, "draft", FETCH_FAILS="1", GUESS_FAILS="1")

    # then nothing is committed, each exit asks for another try, one notification in all
    assert (first, second) == (75, 75)
    assert _branches(job, "kept-*") == []
    assert log.count("notify ") == 1 and "No guesses" in log


def test_an_offline_run_that_only_grades_an_older_guess_keeps_nothing_and_the_next_one_guesses(
    tmp_path: Path,
) -> None:
    # given GitHub unreachable, the model failing and an older guess whose day has come (2026-12-31)
    job = _job(tmp_path)
    _main_moves(job, tmp_path, "market,statement\nETH,old guess\n")
    _git(Path(job.env["FT_MAIN_CHECKOUT"]), "fetch", "-q")

    # when the draft runs, then runs again with both back
    code, log = _run_code(job, "draft", FETCH_FAILS="1", GRADES="1", MODEL_FAILS="1")
    kept = _branches(job, "kept-*")
    after = _run(job, "draft")

    # then nothing is kept, another try is asked for, and that one makes the day's guesses
    assert code == 75, log
    assert kept == [] and "No guesses" in log
    assert "uv guess" in after and f"--merge guesses-{_today()}" in after


def test_a_kept_run_s_grade_of_an_older_guess_is_not_added_as_a_second_row(tmp_path: Path) -> None:
    # given guesses kept offline by a run that also graded an older one
    job = _job(tmp_path)
    _main_moves(job, tmp_path, "market,statement\nETH,old guess\n")
    _git(Path(job.env["FT_MAIN_CHECKOUT"]), "fetch", "-q")
    code, _ = _run_code(job, "draft", FETCH_FAILS="1", GRADES="1")
    assert code == 75

    # when the next run publishes them
    _run(job, "draft")

    # then main's row stands once, beside the new guess
    checkout = Path(job.env["FT_MAIN_CHECKOUT"])
    ledger = _git(checkout, "show", f"guesses-{_today()}:docs/predicts/our-guesses.csv")
    assert ledger == "market,statement\nETH,old guess\nBTC,a guess\n"


def test_from_23_00_the_draft_stops_trying_and_the_next_run_online_reports_the_miss(
    tmp_path: Path,
) -> None:
    # given the network down at 23:00 New York
    job = _job(tmp_path)

    # when the draft runs, then a run reaches GitHub
    code, log = _run_code(job, "draft", FETCH_FAILS="1", GUESS_FAILS="1", FT_NY_HOUR="23")
    note = Path(job.env["FT_JOB_TREE"] + ".outage")
    missed = note.read_text()
    after = _run(job, "draft", FT_NY_HOUR="23")

    # then the draft exits without another try, noting the miss; the next run opens one issue and
    # clears it
    assert code == 0, log
    assert " missed: no guesses made" in missed
    assert after.count("issue create") == 1 and "missed a day" in after
    assert " missed: " not in note.read_text()


@pytest.mark.parametrize(("step", "first"), [("score", True), ("live", False)])
def test_the_evening_publishes_kept_guesses_before_scoring_and_the_morning_after_its_call(
    tmp_path: Path, step: str, first: bool
) -> None:
    # given guesses kept on the laptop
    job = _job(tmp_path)
    code, _ = _run_code(job, "draft", FETCH_FAILS="1")
    assert code == 75
    job.calls.write_text("")

    # when the evening or the morning reaches GitHub
    log = _run(job, step)

    # then the kept guesses are published, before the evening's scoring, after the morning's call
    day = _today()
    published = log.index(f"--head guesses-{day}")
    own = log.index("uv score" if step == "score" else "uv live")
    assert (published < own) == first
    assert _branches(job, "kept-*") == []


def test_the_draft_puts_the_days_languages_in_the_front_pull_requests_one_commit(
    tmp_path: Path,
) -> None:
    # given the job's origin and stand-ins, with no front pull request open
    job = _job(tmp_path)

    # when the draft runs at 14:00
    log = _run(job, "draft")

    # then the day's langs/ file, written from the proposal, and the reviews' file are in the
    # front pull request's one commit with front.csv, and no langs- pull request is opened
    day = next(w for w in log.split() if w.startswith("guesses-")).removeprefix("guesses-")
    assert "uv languages" in log
    files = _git(job.job, "show", "--name-only", "--format=", f"front-{day}").split()
    assert files == [
        "docs/predicts/front.csv",
        f"docs/predicts/langs/{day}.json",
        "docs/predicts/reviews.json",
    ]
    written = _git(job.job, "show", f"front-{day}:docs/predicts/langs/{day}.json")
    assert "today,BTC" in written
    assert _git(job.job, "rev-list", "--count", f"origin/main..front-{day}").strip() == "1"
    assert "--head langs-" not in log


def test_a_failing_languages_run_is_reported_and_the_front_opens_without_it(
    tmp_path: Path,
) -> None:
    # given the job's origin and stand-ins, and a languages run that fails
    job = _job(tmp_path)

    # when the draft runs
    log = _run(job, "draft", LANGS_FAILS="1")

    # then an issue is opened, and the front pull request still opens with front.csv alone
    day = next(w for w in log.split() if w.startswith("guesses-")).removeprefix("guesses-")
    assert "fortuneteller languages exited 3" in log and "gh issue create" in log
    files = _git(job.job, "show", "--name-only", "--format=", f"front-{day}").split()
    assert files == ["docs/predicts/front.csv"]
    assert f"--head front-{day}" in log


def test_with_no_front_proposed_the_languages_go_in_their_own_merged_pull_request(
    tmp_path: Path,
) -> None:
    # given a proposal that is the page as it stands
    job = _job(tmp_path)

    # when the draft runs
    log = _run(job, "draft", NO_FRONT="1")

    # then the langs/ file and the reviews' file go in a langs- pull request, merged on passing checks
    day = next(w for w in log.split() if w.startswith("guesses-")).removeprefix("guesses-")
    assert "nothing to approve" in log
    files = _git(job.job, "show", "--name-only", "--format=", f"langs-{day}").split()
    assert files == [f"docs/predicts/langs/{day}.json", "docs/predicts/reviews.json"]
    assert f"--merge langs-{day}" in log and "--head front-" not in log


def test_the_draft_keeps_the_languages_calls_beside_its_log(tmp_path: Path) -> None:
    # given the job's origin and stand-ins
    job = _job(tmp_path)

    # when the draft runs
    log = _run(job, "draft")

    # then both languages runs save their calls in one folder of the main checkout's logs
    day = next(w for w in log.split() if w.startswith("guesses-")).removeprefix("guesses-")
    saved = (job.job.parent / "saved").read_text().split()
    folder = Path(job.env["FT_MAIN_CHECKOUT"]) / "data" / "logs" / f"languages-{day}"
    assert saved == [str(folder), str(folder)] and folder.is_dir()


def _step(name: str) -> str:
    """The script of one step of .github/workflows/jobs.yml."""
    jobs = (SCRIPT.parents[1] / ".github" / "workflows" / "jobs.yml").read_text()
    step = jobs.split(f"- name: {name}\n", 1)[1].split("run: |\n", 1)[1]
    lines = []
    for line in step.splitlines():
        if line and not line.startswith(" " * 10):
            break
        lines.append(line[10:])
    return "\n".join(lines)


def _runner_evening(
    tmp_path: Path, waiting: str, score: str = "graded", fails: str = "none"
) -> tuple[list[str], str, str]:
    """The runner's evening step with gh, git and uv stood in for: the commands it ran, what it
    told the next step, and its ``score.txt``."""
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    stubs = {
        "gh": f'echo "{waiting}"',
        "git": 'echo "git-$1" >> "$CALLS"',
        "uv": f'echo "$3" >> "$CALLS"; [ "$3" != score ] || echo "{score}"; [ "$3" != {fails} ]',
    }
    for name, body in stubs.items():
        _stub(bin_dir, name, f"#!/usr/bin/env bash\n{body}\n")
    (tmp_path / "out").mkdir()
    (tmp_path / "data").mkdir()
    (tmp_path / "data" / "trigger-log.csv").write_text("")
    env = {
        **os.environ,
        "PATH": f"{bin_dir}:{os.environ['PATH']}",
        "CALLS": str(tmp_path / "calls"),
        "GITHUB_OUTPUT": str(tmp_path / "output"),
        "REPO": "a/b",
    }
    step = _step("The evening loads and grading")
    subprocess.run(["bash", "-e", "-c", step], cwd=tmp_path, env=env, check=True, timeout=60)
    return (
        (tmp_path / "calls").read_text().split(),
        (tmp_path / "output").read_text(),
        (tmp_path / "out" / "score.txt").read_text(),
    )


def _runner_morning(job: Job, tmp_path: Path, **extra: str) -> tuple[int, str]:
    """The runner's morning step (.github/workflows/jobs.yml) in a clone of origin, with real
    pushes to it; gh, uv and sleep stood in for. Its exit and what it printed and asked."""
    step = _step("The morning call")
    clone = tmp_path / "clone"
    subprocess.run([GIT, "clone", "-q", str(job.origin), str(clone)], check=True)
    (clone / "out").mkdir()
    bin_dir = tmp_path / "runner-bin"
    bin_dir.mkdir()
    _stub(bin_dir, "git", f'#!/usr/bin/env bash\nexec {GIT} "$@"\n')
    _stub(
        bin_dir,
        "uv",
        "#!/usr/bin/env bash\n"
        """case "$3" in
            live) printf '%b' "$LIVE" >>"$FT_CALLS_PATH"; exit "${LIVE_EXIT:-0}" ;;
            unlogged) exec "$PY" -m fortuneteller "${@:3}" ;;
        esac\n""",
    )
    temp = tmp_path / "runner-temp"
    temp.mkdir()
    env = {
        **job.env,
        "PATH": f"{bin_dir}:{job.env['PATH']}",
        "REPO": "a/b",
        "RUNNER_TEMP": str(temp),
        **extra,
    }
    run = subprocess.run(
        ["bash", "-e", "-c", step], cwd=clone, env=env, capture_output=True, text=True, timeout=60
    )
    return run.returncode, run.stdout + run.stderr + job.calls.read_text()


@pytest.mark.parametrize(("outcome", "merged"), [("silent", True), ("call", False)])
def test_the_runner_logs_the_day_in_its_own_pull_request(
    tmp_path: Path, outcome: str, merged: bool
) -> None:
    # given nothing logged yet
    job = _job(tmp_path)

    # when the runner's morning makes a row
    code, log = _runner_morning(job, tmp_path, LIVE=_row(outcome=outcome))

    # then its branch adds the row, merged when silent (its branch then deleted), else left open
    branch = f"calls-claims-{_today()}"
    assert code == 0, log
    assert f"--head {branch}" in log
    assert (f"--merge {branch}" in log) is merged
    heads = _git(job.origin, "for-each-ref", "--format=%(refname:short)", "refs/heads").split()
    assert (branch in heads) is not merged
    if not merged:
        text = _git(job.origin, "show", f"{branch}:data/calls.csv")
        assert text == CALLS_HEADER + _row(outcome=outcome)


def test_the_runner_s_failed_live_is_left_open_with_an_issue(tmp_path: Path) -> None:
    # given nothing logged yet
    job = _job(tmp_path)

    # when the runner's live logs a silent row and fails
    code, log = _runner_morning(job, tmp_path, LIVE=_row(), LIVE_EXIT="1")

    # then the pull request stays open and the issue names the failure
    assert code == 1
    assert "--head calls-claims-" in log and "--merge calls-" not in log
    assert f"--title The runner's morning failed on {_today()}" in log


def test_the_runner_adds_nothing_the_laptop_already_logged(tmp_path: Path) -> None:
    # given the laptop's row of the day on its own branch
    job = _job(tmp_path)
    _runner_logged(job, tmp_path, _row(), f"calls-laptop-{_today()}")

    # when a late runner makes the same row
    code, log = _runner_morning(job, tmp_path, LIVE=_row(at="14:20:00"))

    # then it opens no pull request
    assert code == 0, log
    assert "pr create" not in log


LOADS = ["load-releases", "load-prices", "load-surprises"]


def test_the_runner_loads_but_does_not_grade_with_a_pull_request_open(tmp_path: Path) -> None:
    # given a calls pull request open

    # when the runner's evening runs
    ran, told, score = _runner_evening(tmp_path, waiting="calls-nfp-2026-12-04")

    # then the store is loaded and uploaded, and nothing is graded
    assert ran == LOADS
    assert told == "loaded=1\n"
    assert "waiting for calls-nfp-2026-12-04 to be merged" in score


@pytest.mark.parametrize(("score", "graded"), [("graded", True), ("pending: CPI", False)])
def test_the_runner_loads_and_grades_on_main_as_it_is_then(
    tmp_path: Path, score: str, graded: bool
) -> None:
    # when nothing is open
    ran, told, _score = _runner_evening(tmp_path, waiting="", score=score)

    # then it loads, takes main again and grades; a pending row stops it before the page
    assert ran == [*LOADS, "git-fetch", "git-checkout", "score", *(["triggers"] if graded else [])]
    assert told == "loaded=1\n" + ("graded=1\n" if graded else "")


def test_a_failed_grading_of_the_triggers_stops_the_runner_s_evening(tmp_path: Path) -> None:
    # when the triggers' command fails / then the step fails before the page is called for
    with pytest.raises(subprocess.CalledProcessError):
        _runner_evening(tmp_path, waiting="", fails="triggers")
    assert (tmp_path / "output").read_text() == "loaded=1\n"


# The runner's gh: CI's answers are $RUNS, one line an ask for CI, each on the branch's last commit
# unless it says "older"; merging is recorded, and pushes are real.
RUNNER_GH = f"""#!/usr/bin/env bash
echo "gh $*" >> "$CALLS"
case "$1 $2" in
    "run list")
        branch=$(sed 's/.* -b \\([^ ]*\\) .*/\\1/' <<<"$*")
        head=$({GIT} rev-parse "origin/$branch")
        asked=$(grep -c 'gh workflow run' "$CALLS")
        head -n "$asked" <<<"$RUNS" | while read -r which conclusion; do
            [ "$which" = last ] || head=0000000
            jq -nc --arg h "$head" --arg c "$conclusion" \
                '{{headSha: $h, status: (if $c == "" then "queued" else "completed" end), conclusion: $c}}'
        done | jq -s . | jq -r "${{@: -1}}" ;;
esac
exit 0
"""


def _runner_publishes(
    job: Job, tmp_path: Path, runs: str, score: str = "graded\n", trigger: str = ""
) -> tuple[int, str]:
    """The runner's last evening step in a clone of origin holding the evening's score and log,
    with real pushes; its exit, and what it printed and asked."""
    clone = tmp_path / "clone"
    subprocess.run([GIT, "clone", "-q", str(job.origin), str(clone)], check=True)
    (clone / "out").mkdir()
    (clone / "data/score.txt").write_text(score)
    with (clone / "data/trigger-log.csv").open("a") as log:
        log.write(trigger)
    bin_dir = tmp_path / "runner-bin"
    bin_dir.mkdir()
    _stub(bin_dir, "git", f'#!/usr/bin/env bash\nexec {GIT} "$@"\n')
    _stub(bin_dir, "gh", RUNNER_GH)
    _stub(
        bin_dir,
        "uv",
        "#!/usr/bin/env bash\necho tonight | tee docs/{scoreboard/data.json,sitemap.xml,llms.txt}\n",
    )
    temp = tmp_path / "runner-temp"
    temp.mkdir()
    env = job.env | {
        "PATH": f"{bin_dir}:{job.env['PATH']}",
        "REPO": "a/b",
        "RUNNER_TEMP": str(temp),
        "RUNS": runs,
    }
    run = subprocess.run(
        ["bash", "-e", "-c", _step("The score and the page, merged")],
        cwd=clone,
        env=env,
        capture_output=True,
        text=True,
        timeout=100,
    )
    return run.returncode, run.stdout + run.stderr + job.calls.read_text()


def _files(clone: Path, branch: str) -> list[str]:
    return _git(clone, "show", "--name-only", "--format=", branch).split()


def test_the_runner_merges_the_score_on_passing_checks_and_asks_for_the_page(
    tmp_path: Path,
) -> None:
    # given a new score and an answered trigger
    job = _job(tmp_path)

    # when the checks of the branch's commit pass
    code, log = _runner_publishes(job, tmp_path, "last success", trigger="a trigger\n")

    # then one pull request holds the score, the page and the log, that commit is merged, and
    # GitHub is asked to build the page
    branch = f"score-{_today()}"
    clone = tmp_path / "clone"
    assert code == 0, log
    assert _files(clone, branch) == [
        "data/score.txt",
        "data/trigger-log.csv",
        *PAGES,
    ]
    head = _git(clone, "rev-parse", branch).strip()
    assert f"gh workflow run ci.yml -R a/b --ref {branch}" in log
    assert f"gh pr merge -R a/b --merge --match-head-commit {head} {branch}" in log
    assert log.index("pr merge") < log.index("gh api -X POST repos/a/b/pages/builds")
    assert "--head triggers-" not in log


def test_the_runner_with_nothing_to_score_leaves_the_triggers_for_a_person(tmp_path: Path) -> None:
    # given the score as it was and an answered trigger
    job = _job(tmp_path)

    # when the checks pass
    code, log = _runner_publishes(
        job, tmp_path, "last success", score="nothing to score\n", trigger="a trigger\n"
    )

    # then the page is merged alone, and the log waits in its own pull request
    clone = tmp_path / "clone"
    assert code == 0, log
    assert _files(clone, f"scoreboard-{_today()}") == PAGES
    assert _files(clone, f"triggers-{_today()}") == ["data/trigger-log.csv"]
    assert f"scoreboard-{_today()}\n" in log[log.index("pr merge") :]
    assert "pr merge" not in log[log.index("pages/builds") :]


@pytest.mark.parametrize(
    ("runs", "asked", "merged"),
    [
        ("last failure\nlast success", 2, True),
        ("last failure\nlast failure", 2, False),
        ("older success", 1, False),
        ("last", 1, False),
    ],
    ids=["a failed run asked again", "failed twice", "an older commit's", "never ended"],
)
def test_the_runner_merges_only_on_a_passing_run_of_its_last_commit(
    tmp_path: Path, runs: str, asked: int, merged: bool
) -> None:
    # given a new score
    job = _job(tmp_path)

    # when CI answers so
    code, log = _runner_publishes(job, tmp_path, runs)

    # then it is merged only on a passing run of the branch's last commit, else left open
    assert log.count("gh workflow run ci.yml") == asked
    assert ("gh pr merge" in log) is merged
    assert (code == 0) is merged
    assert f"--head score-{_today()}" in log


@pytest.mark.parametrize(
    ("backup", "runs", "step"),
    [
        ("false", [(5, "live", 0)], "live"),
        ("true", [(5, "live", 0)], ""),
        ("true", [(5, "score", 0)], "live"),
        ("true", [(5, "live", 20)], "live"),
        ("true", [(9, "live", 0)], "live"),
        ("true", None, "live"),
    ],
)
def test_the_timer_s_second_ask_does_nothing_when_the_first_one_started(
    tmp_path: Path, backup: str, runs: list[tuple[int, str, int]] | None, step: str
) -> None:
    # given run 9 of the morning, the list of runs (id, step, hours ago) or its reading failing
    now = datetime.now(UTC)
    listed = [
        {
            "databaseId": number,
            "displayTitle": f"Jobs: {asked}",
            "createdAt": f"{now - timedelta(hours=ago):%Y-%m-%dT%H:%M:%SZ}",
        }
        for number, asked, ago in runs or []
    ]
    (tmp_path / "runs.json").write_text(json.dumps(listed))
    answer = 'jq -r "${@: -1}" "$RUNS"' if runs is not None else "exit 1"
    _stub(tmp_path, "gh", f"#!/usr/bin/env bash\n{answer}\n")
    env = {
        **os.environ,
        "PATH": f"{tmp_path}:{os.environ['PATH']}",
        "RUNS": str(tmp_path / "runs.json"),
        "GITHUB_OUTPUT": str(tmp_path / "output"),
        "GITHUB_RUN_ID": "9",
        "REPO": "a/b",
        "ASKED": "live",
        "BACKUP": backup,
    }

    # when its first step decides
    subprocess.run(["bash", "-e", "-c", _step("Which step")], env=env, check=True, timeout=30)

    # then a second ask stands down only for an earlier run of its own step in the last hours
    assert (tmp_path / "output").read_text() == f"step={step}\n"


def test_the_evening_tells_search_engines_only_of_listed_pages_that_changed(tmp_path: Path) -> None:
    # given a site whose sitemap lists two pages, one and an unlisted page changed today
    site = "https://diykorey.github.io/fortuneteller/"
    repo = tmp_path / "repo"
    subprocess.run([GIT, "init", "-q", "-b", "main", str(repo)], check=True)
    _git(repo, "config", "user.name", "job")
    _git(repo, "config", "user.email", "job@example.com")
    for name, day in (("old", "2020-01-01T00:00:00Z"), ("new", None), ("unlisted", None)):
        page = repo / "docs" / name / "index.html"
        page.parent.mkdir(parents=True)
        page.write_text(name)
        listed = f"<url><loc>{site}old/</loc></url>\n<url><loc>{site}new/</loc></url>\n"
        (repo / "docs" / "sitemap.xml").write_text(listed)
        _git(repo, "add", ".")
        when = {} if day is None else {"GIT_AUTHOR_DATE": day, "GIT_COMMITTER_DATE": day}
        subprocess.run(
            [GIT, "-C", str(repo), "commit", "-q", "-m", name],
            check=True,
            env={**os.environ, **when},
        )
    _git(repo, "remote", "add", "origin", str(repo))
    _stub(tmp_path, "curl", '#!/usr/bin/env bash\nprintf "%s\\n" "$@" >"$ASKED_WITH"; printf 202\n')
    env = {
        **os.environ,
        "PATH": f"{tmp_path}:{os.environ['PATH']}",
        "ASKED_WITH": str(tmp_path / "asked"),
    }

    # when the evening's step runs
    step = _step("The changed pages, told to search engines")
    run = subprocess.run(
        ["bash", "-e", "-c", step], cwd=repo, env=env, capture_output=True, text=True, check=True
    )

    # then it tells of the changed, listed page, and its key is a file on the site
    told = json.loads((repo / "told.json").read_text())
    assert told["urlList"] == [f"{site}new/"]
    assert told["host"] == "diykorey.github.io"
    assert told["keyLocation"] == f"{site}{told['key']}.txt"
    assert (SCRIPT.parents[1] / "docs" / f"{told['key']}.txt").read_text() == told["key"]
    assert "indexnow: 1 pages, answered 202" in run.stdout


def test_the_runner_keeps_the_python_nasdaq_answers() -> None:
    # given the runner's jobs
    jobs = (SCRIPT.parents[1] / ".github" / "workflows" / "jobs.yml").read_text()

    # when its machine and Python are read
    lines = {line.strip() for line in jobs.splitlines()}

    # then it runs Ubuntu 24.04's own Python, which Nasdaq's calendar answers (#734)
    assert "runs-on: ubuntu-24.04" in lines
    assert "UV_PYTHON_PREFERENCE: only-system" in lines
