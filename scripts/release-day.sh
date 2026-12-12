#!/usr/bin/env bash
# The release-day job (docs/steps/release-day-job.md) and the evening score (docs/steps/
# evening-score.md), in a worktree of their own from origin/main: `live` logs the day's calls,
# `score` loads the day, grades them and publishes the day's front page; `draft` writes the day's
# guesses and proposes the front page's, `remind` reminds of a proposal still open (docs/steps/
# publishing-schedule.md); a change goes to a pull request, a failure to an issue.
set -uo pipefail

repo=diykorey/fortuneteller
step=${1:-live}
main_checkout=${FT_MAIN_CHECKOUT:?the checkout whose database and cache the job reads}
job_tree=${FT_JOB_TREE:?the worktree the job works in}
day=$(TZ=America/New_York date +%F)
out=$(mktemp)
# Everything goes to $out, the issue's body if the run fails; the journal gets it at the end.
exec 3>&1 >>"$out" 2>&1
trap 'cat "$out" >&3; rm -f "$out"' EXIT

case $step in
    live) title="Release-day job failed on $day" ;;
    score) title="Evening score failed on $day" ;;
    draft) title="The guesses' draft failed on $day" ;;
    remind) title="The front page's reminder failed on $day" ;;
    *) printf 'unknown step: %s\n' "$step"; exit 2 ;;
esac

# A desktop popup (docs/steps/rung-6-delivery.md); one that fails never fails the run.
popup() {
    notify-send -u critical -a FortuneTeller "$1" "$2" || true
}

report() {
    printf '%s: %s\n' "$title" "$1"
    popup "$title" "$1"
    gh issue create -R "$repo" --title "$title" --body-file "$out"
    exit 1
}

# As report, but the script goes on: a step whose failure must not hold the rest (step 96, row 4b:
# English never waits on the languages).
notice() {
    printf '%s: %s\n' "$title" "$1"
    popup "$title" "$1"
    gh issue create -R "$repo" --title "$title" --body-file "$out" || true
}

# The front page's proposal of the day, still open at 16:00 New York, is shown again; it needs
# neither the store nor the job's tree, so it takes no lock.
if [ "$step" = remind ]; then
    open=$(gh pr list -R "$repo" --state open --head "front-$day" --json number --jq '.[].number') ||
        report "gh pr list"
    [ -z "$open" ] || popup "The front page's guesses, $day, wait for you" \
        "Run fortuneteller approve, or they are published as they stand at 18:00 New York."
    exit 0
fi

# One lock for every step: the morning, the draft and the evening never hold the database at once.
exec 4>"$job_tree.lock"
flock 4 || report "flock $job_tree.lock"

# A run the timer catches up as the laptop wakes can start before the network is back (#190, and a
# 2026-10-30 run that could not even open its issue), so the fetch is tried for three minutes.
fetched=
for _ in $(seq 12); do
    if git -C "$main_checkout" fetch -q origin; then
        fetched=1
        break
    fi
    sleep 15
done
[ -n "$fetched" ] || report "git fetch"
if [ ! -d "$job_tree" ]; then
    git -C "$main_checkout" worktree add -q --detach "$job_tree" origin/main ||
        report "git worktree add"
fi
git -C "$job_tree" switch -q --discard-changes --detach origin/main ||
    report "git switch in $job_tree"

export FT_DB_PATH="$main_checkout/data/fortuneteller.duckdb"
export FT_CACHE_DIR="$main_checkout/data/cache"
# A session holding the store makes each command wait up to 30 minutes, not fail.
export FT_DB_WAIT=1800
# FRED's key alone, for the Fed's group and home prices (docs/steps/stated-forecasts.md); the
# rest of .env stays out of the job's environment.
FT_FRED_API_KEY=$(sed -n 's/^FT_FRED_API_KEY=//p' "$main_checkout/.env" 2>/dev/null | head -1)
export FT_FRED_API_KEY

# Commits $files as $1 on branch $2 and opens its pull request with body $3. A run repeated on
# the same day, after a failed push or a morning catch-up, finds the branch the first run made:
# -C resets it rather than refusing it (the 2026-10-22 evening failed so, issue #172).
open_pr() {
    # shellcheck disable=SC2086
    git -C "$job_tree" switch -q -C "$2" &&
        git -C "$job_tree" add -- $files &&
        git -C "$job_tree" commit -q -m "$1" -- $files &&
        git -C "$job_tree" -c credential.helper= -c credential.helper='!gh auth git-credential' \
            push -q "https://github.com/$repo.git" "$2" &&
        gh pr create -R "$repo" --base main --head "$2" --title "$1" --body "$3" ||
        report "committing, pushing or opening the pull request for $2"
}

# Merges the pull request of branch $1 as a merge commit and deletes the branch. GitHub may still
# be working out whether a pull request opened seconds ago can be merged, so it is asked three times.
merge_pr() {
    merged=
    for _ in 1 2 3; do
        if gh pr merge -R "$repo" --merge "$1"; then
            merged=1
            break
        fi
        sleep 20
    done
    [ -n "$merged" ] || report "merging the pull request for $1"
    git -C "$job_tree" -c credential.helper= -c credential.helper='!gh auth git-credential' \
        push -q "https://github.com/$repo.git" --delete "$1" || echo "the branch $1 stays on GitHub"
}

# Waits for the checks on the pull request of branch $1; true when they all pass. Checks may not be
# reported yet on a pull request opened seconds ago, so it is asked three times.
checks_pass() {
    for _ in 1 2 3; do
        sleep 30
        if timeout 1200 gh pr checks -R "$repo" "$1" --watch --fail-fast --interval 30 >/dev/null; then
            return 0
        fi
    done
    return 1
}

# Today's German pump prices (docs/steps/germany-pump-today.md), read once the day's call is
# logged so the call never waits on them: Tankerkönig asked for five places a minute apart, the
# page rewritten and merged in a pull request of its own once its checks pass. A failure pops up
# and never fails the call's run; the key is given to that one command alone.
pump_today() {
    local key pump="pump-$day" old merged=
    key=$(sed -n 's/^FT_TANKERKOENIG_API_KEY=//p' "$main_checkout/.env" 2>/dev/null | head -1)
    if [ -z "$key" ]; then
        popup "German pump prices not read, $day" "No FT_TANKERKOENIG_API_KEY in .env."
        return 0
    fi
    if ! { git -C "$main_checkout" fetch -q origin &&
        git -C "$job_tree" switch -q --discard-changes --detach origin/main; } ||
        ! FT_TANKERKOENIG_API_KEY=$key uv run --directory "$job_tree" fortuneteller pump-today ||
        ! FT_CALLS_PATH=data/calls.csv uv run --directory "$job_tree" fortuneteller scoreboard; then
        popup "German pump prices not read, $day" "The page stays as it was."
        git -C "$job_tree" switch -q --discard-changes --detach origin/main
        return 0
    fi
    [ -n "$(git -C "$job_tree" status --porcelain -- docs/predicts docs/scoreboard)" ] || return 0
    # An earlier day's pump pull request, left open, holds only the job's commit: today's replaces it.
    for old in $(gh pr list -R "$repo" --state open --json headRefName \
        --jq '.[].headRefName | select(startswith("pump-"))'); do
        gh pr close -R "$repo" --delete-branch "$old" || true
    done
    if git -C "$job_tree" switch -q -C "$pump" &&
        git -C "$job_tree" add -- docs/predicts docs/scoreboard &&
        git -C "$job_tree" commit -q -m "German pump prices on $day" -- docs/predicts docs/scoreboard &&
        git -C "$job_tree" -c credential.helper= -c credential.helper='!gh auth git-credential' \
            push -q "https://github.com/$repo.git" "$pump" &&
        gh pr create -R "$repo" --base main --head "$pump" --title "German pump prices on $day" \
            --body "Read from Tankerkönig by the release-day job at $(date -u +%H:%M:%SZ)." &&
        checks_pass "$pump"; then
        for _ in 1 2 3; do
            if gh pr merge -R "$repo" --merge "$pump"; then
                merged=1
                break
            fi
            sleep 20
        done
    fi
    if [ -n "$merged" ]; then
        echo "pump: $pump merged"
        git -C "$job_tree" -c credential.helper= -c credential.helper='!gh auth git-credential' \
            push -q "https://github.com/$repo.git" --delete "$pump" || echo "the branch $pump stays on GitHub"
    else
        popup "German pump prices of $day not published" "$pump is left open for a person."
    fi
}

if [ "$step" = live ]; then
    file=data/calls.csv
    files=$file
    # The runner's fallback (docs/steps/loop-off-the-laptop.md, amended 2026-11-30): a day it
    # logged in its own pull request, open or merged, is not logged again by a late laptop.
    runner=$(gh pr list -R "$repo" --state all --head "calls-runner-$day" --json state,url \
        --jq '.[] | select(.state != "CLOSED") | .url')
    if [ -n "$runner" ]; then
        echo "live: the runner logged $day's calls: $runner"
        popup "The runner logged $day's calls" "$runner"
        pump_today
        exit 0
    fi
    FT_CALLS_PATH="$job_tree/$file" uv run --directory "$job_tree" fortuneteller live
    live=$?
    if ! git -C "$job_tree" diff --quiet -- "$file"; then
        flows=$(git -C "$job_tree" diff -U0 -- "$file" | grep '^+[0-9]' | cut -d, -f2 |
            sort -u | paste -sd-)
        at=$(date -u +%H:%M:%SZ)
        open_pr "Log the live $flows call of $day" "calls-$flows-$day" \
            "Logged by the release-day job at $at; graded by \`score\` after the closes."
        # Rows that are all silent claim nothing, so their pull request is merged here (decided
        # 2026-10-28, docs/steps/jobless-claims.md); a call, or a run that failed, waits for a person.
        if [ "$live" -eq 0 ] && grep -Eq 'rows? logged today, all silent$' "$out"; then
            merge_pr "calls-$flows-$day"
            kept="merged: every row silent"
        else
            kept="open for review"
        fi
        popup "Log the live $flows call of $day" \
            "$(grep -E ': actual |^.{12} (up|down|—) |^no prediction: |^trigger: ' "$out")
$kept"
    fi
    # A statement later today pops up on its own, also on a day with no call (scheduled-statements.md).
    previews=$(grep '^preview: ' "$out" | sed 's/^preview: //')
    [ -z "$previews" ] || popup "A statement today, $day" "$previews"
    pump_today
    [ "$live" -eq 0 ] || report "fortuneteller live exited $live"
    exit 0
fi

# The day's guesses and the front page's proposal, at 14:00 New York (docs/steps/
# publishing-schedule.md). The ledger goes in a pull request merged on passing checks, so every
# guess is kept before its span starts; the proposal from a fresh main into the day's front pull
# request, published at 18:00 as it stands unless the owner approves it first. An earlier one is
# closed when it holds only the job's commit; one the owner or anyone else has added to is left
# open and today proposes nothing.
if [ "$step" = draft ]; then
    uv run --directory "$job_tree" fortuneteller guess || report "fortuneteller guess exited $?"
    uv run --directory "$job_tree" fortuneteller draft || report "fortuneteller draft exited $?"
    proposal=$(mktemp)
    cp "$job_tree/docs/predicts/front-next.csv" "$proposal"
    if [ -n "$(git -C "$job_tree" status --porcelain -- docs/predicts)" ]; then
        files=docs/predicts
        open_pr "The guesses of $day" "guesses-$day" \
            "Made by the draft at $(date -u +%H:%M:%SZ), before their spans start."
        if checks_pass "guesses-$day"; then
            merge_pr "guesses-$day"
        else
            report "the checks of guesses-$day did not pass"
        fi
    fi
    git -C "$job_tree" fetch -q origin && git -C "$job_tree" switch -q --detach origin/main ||
        report "fetching main for the front page's guesses"
    cp "$proposal" "$job_tree/docs/predicts/front.csv"
    rm -f "$proposal"
    # The day's guesses in nine languages, their front pairs the proposal's (step 96, row 4b); a run
    # that fails is reported and the front page's proposal opens without its file.
    langs=docs/predicts/langs
    uv run --directory "$job_tree" fortuneteller languages --day "$day" ||
        { notice "fortuneteller languages exited $?"; git -C "$job_tree" checkout -q -- "$langs" 2>/dev/null; langs=; }
    # With no front pull request today, the file goes in its own, merged on passing checks.
    langs_alone() {
        [ -n "$langs" ] && [ -n "$(git -C "$job_tree" status --porcelain -- "$langs")" ] || return 0
        git -C "$job_tree" checkout -q -- docs/predicts/front.csv
        files=$langs
        open_pr "The guesses of $day in nine languages" "langs-$day" \
            "Written by the draft's \`fortuneteller languages\` at $(date -u +%H:%M:%SZ)."
        if checks_pass "langs-$day"; then
            merge_pr "langs-$day"
        else
            notice "the checks of langs-$day did not pass"
        fi
    }
    if git -C "$job_tree" diff --quiet -- docs/predicts/front.csv; then
        echo "front: the proposal is the page as it stands; nothing to approve"
        langs_alone
        exit 0
    fi
    busy=
    for old in $(gh pr list -R "$repo" --state open --json headRefName \
        --jq '.[].headRefName | select(startswith("front-"))'); do
        if [ "$(git -C "$job_tree" rev-list --count "origin/main..origin/$old" 2>/dev/null)" = 1 ]; then
            gh pr close -R "$repo" --delete-branch "$old" || busy=1
        else
            busy=1
        fi
    done
    if [ -n "$busy" ]; then
        git -C "$job_tree" checkout -q -- docs/predicts/front.csv
        echo "front: an earlier front pull request was added to; today proposes nothing"
        langs_alone
        exit 0
    fi
    files="docs/predicts/front.csv $langs"
    open_pr "The front page's guesses, $day" "front-$day" \
        "Today's proposal for the front page's guesses. Reword \`statement\` or \`why\`, or delete a row; the other columns are locked. Merge it, or run \`fortuneteller approve\`; at 18:00 New York the evening publishes it as it stands, once it is 3 hours old."
    popup "The front page's guesses, $day" \
        "Run fortuneteller approve to read and publish them; at 18:00 New York they are published as they stand."
    exit 0
fi

# The day's front pull request, published as it stands (docs/steps/publishing-schedule.md): one at
# least 3 hours old, whose commits after the job's first are all the repository owner's, with its
# checks passed. A younger one waits for the next evening, so a late wake never publishes unseen.
publish_front() {
    local n head created age others
    gh pr list -R "$repo" --state open --json number,headRefName,createdAt \
        --jq '.[] | select(.headRefName | startswith("front-")) | "\(.number) \(.headRefName) \(.createdAt)"' \
        >"$out.front" || { echo "front: gh pr list failed; nothing published"; return; }
    while read -r n head created; do
        age=$(($(date +%s) - $(date -d "$created" +%s)))
        if [ "$age" -lt 10800 ]; then
            echo "front: $head is under 3 hours old; left for the next evening"
        elif others=$(gh pr view -R "$repo" "$n" --json commits \
            --jq "[.commits[1:][].authors[] | select(.login != \"${repo%%/*}\")] | length") &&
            [ "$others" != 0 ]; then
            echo "front: $head holds a commit by another account; left open"
        elif checks_pass "$head"; then
            merge_pr "$head"
            echo "front: $head published"
        else
            echo "front: the checks of $head did not pass; left open"
        fi
    done <"$out.front"
    rm -f "$out.front"
}

# The laptop's evening watches the runner's morning (docs/steps/loop-nets.md): no run started on
# demand from 11:00 to 17:00 UTC today opens an issue. Only an evening run on its own weekday,
# past 13:00 New York when that window has closed, checks; a catch-up after midnight carries the
# next day, whose morning may be ahead, and skips it. It never fails the evening.
watch_morning() {
    [ "$(TZ=America/New_York date +%u)" -le 5 ] && [ "$(TZ=America/New_York date +%H)" -ge 13 ] &&
        [ "$(TZ=America/New_York date +%F)" = "$day" ] || return 0
    local runs missing
    runs=$(mktemp)
    if gh run list -R "$repo" -w jobs.yml --json createdAt,event -L 50 >"$runs"; then
        missing=$(uv run --directory "$job_tree" fortuneteller unstarted --morning "$day" "$runs")
        if [ -n "$missing" ]; then
            printf '%s\n' "$missing"
            gh issue create -R "$repo" --title "The runner's morning was not started on $day" \
                --body "$missing" || echo "the issue could not be opened"
        fi
    else
        echo "gh run list failed; the runner's morning is not checked"
    fi
    rm -f "$runs"
}

file=data/score.txt
# A triggers' pull request left open for a person does not hold the evening (docs/steps/trigger-file.md,
# amended 2026-11-26): the next one is cut from main and fills the open one's rows again.
waiting=$(gh pr list -R "$repo" --state open --json headRefName \
    --jq '.[].headRefName | select(startswith("calls-") or startswith("score-") or startswith("scoreboard-"))') ||
    report "gh pr list"
if [ -n "$waiting" ]; then
    printf 'score: waiting for %s to be merged\n' "$waiting"
    publish_front
    watch_morning
    exit 0
fi
for command in load-releases load-prices load-surprises; do
    uv run --directory "$job_tree" fortuneteller "$command" ||
        report "fortuneteller $command exited $?"
done
# The week's big moves, checked and explained, and the news scanned (docs/steps/big-moves-explained.md);
# their files go with the pages. A failure never fails the evening: the next one asks again.
uv run --directory "$job_tree" fortuneteller big-moves || echo "big-moves exited $?; asked again tomorrow"
moves=
for f in data/big-moves.csv data/news-moves.csv; do
    [ -e "$job_tree/$f" ] && moves="$moves $f"
done
# --directory runs it in $job_tree, so the relative calls path names no home directory.
FT_CALLS_PATH=data/calls.csv uv run --directory "$job_tree" fortuneteller score >"$job_tree/$file" ||
    report "fortuneteller score exited $?"
cat "$job_tree/$file"
if grep -q '^pending: ' "$job_tree/$file"; then
    echo "score: rows pending; nothing committed"
    publish_front
    watch_morning
    exit 0
fi
# The owner's triggers (docs/steps/trigger-file.md) are answered and graded; their log goes into
# the score's pull request, or a pull request of its own when the score did not change.
uv run --directory "$job_tree" fortuneteller triggers || report "fortuneteller triggers exited $?"
log=data/trigger-log.csv
log_changed=$(git -C "$job_tree" status --porcelain -- "$log")
if ! git -C "$job_tree" diff --quiet -- "$file"; then
    # The scoreboard (docs/steps/scoreboard.md) is rewritten into the same pull request.
    FT_CALLS_PATH=data/calls.csv uv run --directory "$job_tree" fortuneteller scoreboard ||
        report "fortuneteller scoreboard exited $?"
    files="$file docs/scoreboard docs/predicts$moves"
    [ -z "$log_changed" ] || files="$files $log"
    open_pr "Score the calls on $day" "score-$day" \
        "Graded by the evening score at $(date -u +%H:%M:%SZ), after the closes."
    # Every row is graded (a pending row stops above), so the pull request is merged once its
    # checks pass (the owner, 2026-11-20, docs/decisions.md): the runner's evening then finds
    # nothing to wait on. A check that fails leaves it for a person.
    if checks_pass "score-$day"; then
        merge_pr "score-$day"
    else
        echo "score: checks did not pass; score-$day left open for review"
    fi
else
    # With nothing to score the page is still written (docs/steps/readers.md), so the Dow's
    # reports ahead on it stay current; it goes with the triggers' log when that changed.
    FT_CALLS_PATH=data/calls.csv uv run --directory "$job_tree" fortuneteller scoreboard ||
        report "fortuneteller scoreboard exited $?"
    # shellcheck disable=SC2086
    page_changed=$(git -C "$job_tree" status --porcelain -- docs/scoreboard docs/predicts $moves)
    # The pages, the guess ledger among them, go in a pull request merged on passing checks; the
    # triggers' log in one of its own that waits for a person, so the evening's guesses never wait
    # with it (step 57, R11, docs/steps/technical-fixes.md; #433 held them on 2026-11-23).
    if [ -n "$page_changed" ]; then
        files="docs/scoreboard docs/predicts$moves"
        open_pr "Write the page on $day" "scoreboard-$day" \
            "Written by the evening score at $(date -u +%H:%M:%SZ), with nothing to score."
        if checks_pass "scoreboard-$day"; then
            merge_pr "scoreboard-$day"
        else
            echo "score: checks did not pass; scoreboard-$day left open for review"
        fi
    fi
    if [ -n "$log_changed" ]; then
        git -C "$job_tree" switch -q --detach origin/main || report "git switch for the triggers"
        files=$log
        open_pr "Grade the triggers on $day" "triggers-$day" \
            "Answered and graded by the evening score at $(date -u +%H:%M:%SZ), after the closes."
    fi
fi

publish_front
watch_morning
