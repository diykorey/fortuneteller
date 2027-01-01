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
# Everything goes to $out, the issue's body if the run fails; the journal gets it at the end,
# and so does the laptop's log, data/logs/<step>-<day>.log in the main checkout, one block a run
# (step 101, docs/steps/free-links.md): this laptop keeps no user journal.
exec 3>&1 >>"$out" 2>&1
printf 'run %s %s\n' "$step" "$(date -u +%FT%TZ)"
trap 'mkdir -p "$main_checkout/data/logs" && cat "$out" >>"$main_checkout/data/logs/$step-$day.log"
cat "$out" >&3; rm -f "$out"' EXIT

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
# The draft goes on without GitHub (docs/steps/outage-guesses.md): it makes the guesses from the
# tree as it stands and keeps them on the laptop; every other step reports as before.
offline=
if [ -z "$fetched" ]; then
    [ "$step" = draft ] || report "git fetch"
    offline=1
    echo "draft: GitHub cannot be reached; going on from the last main fetched"
fi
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
# FRED's key, for the Fed's group and home prices (docs/steps/stated-forecasts.md), and EIA's, for the
# oil guesser's brief (docs/steps/oil-expert.md); the rest of .env stays out of the job's environment.
FT_FRED_API_KEY=$(sed -n 's/^FT_FRED_API_KEY=//p' "$main_checkout/.env" 2>/dev/null | head -1)
export FT_FRED_API_KEY
FT_EIA_API_KEY=$(sed -n 's/^FT_EIA_API_KEY=//p' "$main_checkout/.env" 2>/dev/null | head -1)
export FT_EIA_API_KEY

# Step 100 (docs/steps/outage-guesses.md): the hour in New York (FT_NY_HOUR stands in for it in
# the tests), and a note of what an outage already notified, and of a day missed.
hour=${FT_NY_HOUR:-$(TZ=America/New_York date +%H)}
note="$job_tree.outage"
notify_once() {
    grep -qx "$day $1" "$note" 2>/dev/null && return 0
    echo "$day $1" >>"$note"
    popup "$2" "$3"
}
# An outage's exit: 75, so the unit tries again in 15 minutes; from 23:00, 0, the day's miss noted
# for the next run that reaches GitHub to report.
outage_exit() {
    if [ "$hour" -ge 23 ]; then
        echo "$day missed: $1" >>"$note"
        popup "The guesses of $day: $1" "The draft stops trying for today; an issue follows once GitHub is back."
        exit 0
    fi
    exit 75
}
# Kept guesses (step 100): each local kept-<day> branch goes onto a fresh main as guesses-<day>:
# the ledger rows it added are appended to main's ledger, which the evening may have rewritten
# since, and its proposal taken as it is; pushed, its pull request opened and merged on passing
# checks; the kept branch deleted once its pull request is open. A day missed is reported. Any
# failure leaves it for the next run; the tree goes back to main either way.
ledger=docs/predicts/our-guesses.csv
published_today=
kept_proposal=$(mktemp)
publish_kept() {
    local b d
    if grep -q ' missed: ' "$note" 2>/dev/null; then
        timeout 120 gh issue create -R "$repo" --title "The guesses' draft missed a day" \
            --body "$(grep ' missed: ' "$note")" && sed -i '/ missed: /d' "$note"
    fi
    for b in $(git -C "$job_tree" for-each-ref --format='%(refname:short)' 'refs/heads/kept-*'); do
        d=${b#kept-}
        timeout 120 git -C "$main_checkout" fetch -q origin || break
        git -C "$job_tree" switch -q --discard-changes -C "guesses-$d" origin/main || break
        # New rows are only ever added at the end; an older one the kept run graded is main's to grade.
        git -C "$job_tree" show "$b:$ledger" |
            tail -n "+$(($(git -C "$job_tree" show "$b^:$ledger" | wc -l) + 1))" >>"$job_tree/$ledger"
        # An earlier day's proposal is past; main's stands.
        [ "$d" != "$day" ] ||
            git -C "$job_tree" show "$b:docs/predicts/front-next.csv" >"$kept_proposal"
        [ "$d" != "$day" ] || cp "$kept_proposal" "$job_tree/docs/predicts/front-next.csv"
        git -C "$job_tree" commit -q -m "The guesses of $d" -- docs/predicts || break
        timeout 120 git -C "$job_tree" -c credential.helper= -c credential.helper='!gh auth git-credential' \
            push -q -f "https://github.com/$repo.git" "guesses-$d" &&
            timeout 120 gh pr create -R "$repo" --base main --head "guesses-$d" --title "The guesses of $d" \
                --body "Kept on the laptop through an outage and published at $(date -u +%H:%M:%SZ); their made times are when they were made." ||
            break
        git -C "$job_tree" branch -q -D "$b"
        [ "$d" != "$day" ] || published_today=1
        if checks_pass "guesses-$d"; then
            merge_pr "guesses-$d"
        else
            notice "the checks of guesses-$d did not pass"
        fi
    done
    git -C "$job_tree" switch -q --discard-changes --detach origin/main
}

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
    [ -n "$(git -C "$job_tree" status --porcelain -- docs/predicts docs/scoreboard docs/sitemap.xml docs/llms.txt)" ] || return 0
    # An earlier day's pump pull request, left open, holds only the job's commit: today's replaces it.
    for old in $(gh pr list -R "$repo" --state open --json headRefName \
        --jq '.[].headRefName | select(startswith("pump-"))'); do
        gh pr close -R "$repo" --delete-branch "$old" || true
    done
    if git -C "$job_tree" switch -q -C "$pump" &&
        git -C "$job_tree" add -- docs/predicts docs/scoreboard docs/sitemap.xml docs/llms.txt &&
        git -C "$job_tree" commit -q -m "German pump prices on $day" -- docs/predicts docs/scoreboard docs/sitemap.xml docs/llms.txt &&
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

# From 08:45 New York, and ten minutes after they were made if the number came late, so the runner
# has had time to log the same, the laptop's rows, in $ours, are compared with main's and the day's calls
# branches' (docs/steps/move-to-runner.md): one held with another value opens an issue and changes
# nothing; those nobody logged go in the laptop's own pull request. The job's lock is held through
# the wait; the next step that wants it is the draft, at 14:00.
check_runner() {
    local at wait ref theirs=() folder differs missing
    at=$(TZ=America/New_York date -d "$day 08:45" +%s)
    [ "$at" -ge $((made + 600)) ] || at=$((made + 600))
    wait=$((at - $(date +%s)))
    [ "$wait" -le 0 ] || sleep "$wait"
    git -C "$main_checkout" fetch -q --prune origin '+refs/heads/calls-*:refs/remotes/origin/calls-*' &&
        git -C "$main_checkout" fetch -q origin &&
        git -C "$job_tree" switch -q --discard-changes --detach origin/main ||
        report "fetching the runner's calls"
    folder=$(mktemp -d)
    for ref in origin/main $(git -C "$main_checkout" for-each-ref --format='%(refname:short)' \
        "refs/remotes/origin/calls-*-$day"); do
        git -C "$main_checkout" show "$ref:$file" >"$folder/${#theirs[@]}.csv" ||
            report "reading $file on $ref"
        theirs+=("$folder/${#theirs[@]}.csv")
    done
    differs=$(uv run --directory "$job_tree" fortuneteller unlogged --differs "$day" "$ours" "${theirs[@]}") &&
        missing=$(uv run --directory "$job_tree" fortuneteller unlogged --rows "$day" "$ours" "${theirs[@]}") ||
        report "comparing the calls with the runner's"
    rm -rf "$folder"
    if [ -n "$differs" ]; then
        printf '%s\n' "$differs"
        popup "The runner's calls of $day differ" "$differs"
        gh issue create -R "$repo" --title "The runner's calls of $day differ from the laptop's" \
            --body "$differs" || echo "the issue could not be opened"
    fi
    if [ -z "$missing" ]; then
        echo "live: every row of $day is logged"
        return 0
    fi
    printf '%s\n' "$missing" >>"$job_tree/$file"
    open_pr "Log the laptop's calls of $day" "calls-laptop-$day" \
        "The runner had not logged these rows by 08:45 New York; \`logged_at\` is when the laptop made them."
    # Rows that are all silent claim nothing, so their pull request is merged here (decided
    # 2026-10-28, docs/steps/jobless-claims.md); a call, or a run that failed, waits for a person.
    if [ "$live" -eq 0 ] && [ "$(cut -d, -f6 <<<"$missing" | sort -u)" = silent ]; then
        merge_pr "calls-laptop-$day"
        missing="merged: every row silent"
    else
        missing="open for review"
    fi
    popup "The runner did not log $day's calls" "The laptop's are in calls-laptop-$day, $missing."
    gh issue create -R "$repo" --title "The runner did not log $day's calls" \
        --body "The laptop's are in calls-laptop-$day, $missing." || echo "the issue could not be opened"
}

if [ "$step" = live ]; then
    file=data/calls.csv
    files=$file
    # The runner leads the morning (docs/steps/move-to-runner.md): the laptop makes the day's calls
    # on a copy of the log without today's rows, pops them up, and commits none here.
    ours=$(mktemp)
    awk -F, -v day="$day" 'NR == 1 || $3 != day' "$job_tree/$file" >"$ours"
    FT_CALLS_PATH="$ours" uv run --directory "$job_tree" fortuneteller live
    live=$?
    made=$(date +%s)
    if grep -q ",$day," "$ours"; then
        popup "The calls of $day" \
            "$(grep -E ': actual |^.{12} (up|down|—) |^no prediction: |^trigger: ' "$out")
The runner logs them; compared from 08:45 New York."
    fi
    # A statement later today pops up on its own, also on a day with no call (scheduled-statements.md).
    previews=$(grep '^preview: ' "$out" | sed 's/^preview: //')
    [ -z "$previews" ] || popup "A statement today, $day" "$previews"
    pump_today
    # Before the kept guesses, whose failed merge would end the run; they have later runs to go in.
    ! grep -q ",$day," "$ours" || check_runner
    publish_kept
    rm -f "$ours"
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
    # Kept guesses first (step 100): today's, once published, are not made again; kept and still
    # offline, the run waits for the next try.
    [ -n "$offline" ] || publish_kept
    if git -C "$job_tree" rev-parse -q --verify "refs/heads/kept-$day" >/dev/null; then
        echo "draft: the guesses of $day are kept on the laptop; GitHub still cannot be reached"
        outage_exit "kept on the laptop, not published"
    fi
    # The day's guesses already merged, from an earlier run of the day (a catch-up, a retry, kept
    # guesses another job published): not made again (step 100, amended 2026-12-19). Offline, or
    # the asking failing, the run goes on as before.
    if [ -z "$offline" ] && [ -z "$published_today" ] &&
        [ -n "$(timeout 120 gh pr list -R "$repo" --state merged --head "guesses-$day" --json number --jq '.[].number' 2>/dev/null)" ]; then
        echo "draft: the guesses of $day are already merged; not made again"
        published_today=main
    fi
    if [ -z "$published_today" ]; then
        uv run --directory "$job_tree" fortuneteller guess
        status=$?
        if [ "$status" -ne 0 ]; then
            [ -n "$offline" ] || report "fortuneteller guess exited $status"
            notify_once nothing "No guesses on $day yet" "GitHub and the guesses cannot be reached; the draft tries again in 15 minutes."
            outage_exit "no guesses made"
        fi
        # Offline the model fails too, and `guess` then exits 0 having only graded older rows
        # (2026-12-31): no row added is nothing made, so nothing is kept and the next run guesses.
        if [ -n "$offline" ] && [ "$(wc -l <"$job_tree/$ledger")" -le \
            "$(git -C "$job_tree" show "HEAD:$ledger" | wc -l)" ]; then
            notify_once nothing "No guesses on $day yet" "GitHub and the guesses cannot be reached; the draft tries again in 15 minutes."
            outage_exit "no guesses made"
        fi
        uv run --directory "$job_tree" fortuneteller draft || report "fortuneteller draft exited $?"
    fi
    proposal=$(mktemp)
    if [ "$published_today" = 1 ]; then
        cp "$kept_proposal" "$proposal"
    else
        cp "$job_tree/docs/predicts/front-next.csv" "$proposal"
    fi
    if [ -z "$published_today" ] && [ -n "$(git -C "$job_tree" status --porcelain -- docs/predicts)" ]; then
        files=docs/predicts
        # shellcheck disable=SC2086
        git -C "$job_tree" switch -q -C "guesses-$day" && git -C "$job_tree" add -- $files &&
            git -C "$job_tree" commit -q -m "The guesses of $day" -- $files ||
            report "committing the guesses of $day"
        # GitHub unreachable, before or now (step 100): the commit is kept on the laptop.
        if [ -n "$offline" ] ||
            ! timeout 120 git -C "$job_tree" -c credential.helper= -c credential.helper='!gh auth git-credential' \
                push -q "https://github.com/$repo.git" "guesses-$day"; then
            git -C "$job_tree" branch -q -f "kept-$day" HEAD
            notify_once kept "The guesses of $day are kept on the laptop" \
                "GitHub cannot be reached; they are published by the next run that reaches it."
            outage_exit "kept on the laptop, not published"
        fi
        gh pr create -R "$repo" --base main --head "guesses-$day" --title "The guesses of $day" \
            --body "Made by the draft at $(date -u +%H:%M:%SZ), before their spans start." ||
            report "opening the pull request for guesses-$day"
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
    # Every prompt and answer kept beside the log, so an evening's rewrite rounds can be counted
    # (step 96, the confidence evening's follow-up).
    saved="$main_checkout/data/logs/languages-$day"
    mkdir -p "$saved"
    uv run --directory "$job_tree" fortuneteller languages --day "$day" --save "$saved" ||
        { notice "fortuneteller languages exited $?"; git -C "$job_tree" checkout -q -- "$langs" 2>/dev/null; langs=; }
    # The reviews written at grading, in nine languages, with the day's file (row 4d).
    reviews=docs/predicts/reviews.json
    if uv run --directory "$job_tree" fortuneteller languages --reviews --save "$saved"; then
        [ ! -e "$job_tree/$reviews" ] || langs="${langs:+$langs }$reviews"
    else
        notice "fortuneteller languages --reviews exited $?"
        git -C "$job_tree" checkout -q -- "$reviews" 2>/dev/null || rm -f "$job_tree/$reviews"
    fi
    # With no front pull request today, the file goes in its own, merged on passing checks.
    langs_alone() {
        # shellcheck disable=SC2086 # the day's folder and the reviews' file, two paths
        [ -n "$langs" ] && [ -n "$(git -C "$job_tree" status --porcelain -- $langs)" ] || return 0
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

# The evening this run is of: New York's yesterday before 18:00, when the timer catches up as the
# laptop wakes. FT_EVENING stands in for it in the tests.
evening=$day
[ "$(TZ=America/New_York date +%H)" -ge 18 ] || evening=$(date -d "$day -1 day" +%F)
evening=${FT_EVENING:-$evening}

publish_kept
file=data/score.txt
# A triggers' pull request left open for a person does not hold the evening (docs/steps/trigger-file.md,
# amended 2026-11-26): the next one is cut from main and fills the open one's rows again.
held() {
    waiting=$(gh pr list -R "$repo" --state open --json headRefName \
        --jq '.[].headRefName | select(startswith("calls-") or startswith("score-") or startswith("scoreboard-"))') ||
        report "gh pr list"
}
# The runner's grades against the laptop's own, from its own store (docs/steps/move-to-runner.md): a
# line that differs opens an issue and changes nothing. A caught-up evening compares nothing, as a
# later day's closes or calls may be in by then.
compare_grades() {
    if [ "$evening" != "${FT_EVENING:-$day}" ]; then
        echo "score: caught up late; the runner's grades are not compared"
        return 0
    fi
    git -C "$main_checkout" fetch -q origin &&
        git -C "$job_tree" switch -q --discard-changes --detach origin/main ||
        report "fetching the runner's grades"
    local ours differs
    ours=$(mktemp)
    FT_CALLS_PATH=data/calls.csv uv run --directory "$job_tree" fortuneteller score >"$ours" ||
        report "fortuneteller score exited $?"
    differs=$(diff "$job_tree/$file" "$ours")
    rm -f "$ours"
    if [ -z "$differs" ]; then
        echo "score: the runner's grades are the laptop's"
        return 0
    fi
    printf '%s\n' "$differs"
    popup "The runner's grades of $evening differ" "The lines are in an issue on GitHub."
    gh issue create -R "$repo" --title "The runner's grades of $evening differ from the laptop's" \
        --body "Lines of data/score.txt, the runner's (<) and the laptop's (>):

$differs" || echo "the issue could not be opened"
}
held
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
# their files go in a pull request of their own. A failure never fails the evening: the next one asks
# again.
uv run --directory "$job_tree" fortuneteller big-moves || echo "big-moves exited $?; asked again tomorrow"
moves=
for f in data/big-moves.csv data/news-moves.csv; do
    [ -n "$(git -C "$job_tree" status --porcelain -- "$f")" ] && moves="$moves $f"
done
publish_front
watch_morning
if [ -n "$moves" ]; then
    files=$moves
    open_pr "The big moves on $evening" "moves-$evening" \
        "Checked and explained by the laptop's evening at $(date -u +%H:%M:%SZ)."
    if checks_pass "moves-$evening"; then
        merge_pr "moves-$evening"
    else
        notice "the checks of moves-$evening did not pass"
    fi
fi
# On a weekday the runner grades and writes the page (docs/steps/move-to-runner.md); the laptop does
# only when the runner has merged neither by 20:00 New York, and an open pull request holds it as at
# the start. The minute's steps follow the clock through a suspend.
if [ "$(date -d "$evening" +%u)" -le 5 ]; then
    until=$(TZ=America/New_York date -d "$evening 20:00" +%s)
    for _ in $(seq 120); do
        [ "$(date +%s)" -lt "$until" ] || break
        sleep 60
    done
    for branch in "score-$evening" "scoreboard-$evening"; do
        merged=$(gh pr list -R "$repo" --state merged --head "$branch" --json number --jq '.[].number') ||
            report "gh pr list"
        if [ -n "$merged" ]; then
            echo "score: the runner merged $branch"
            compare_grades
            exit 0
        fi
    done
    held
    if [ -n "$waiting" ]; then
        printf 'score: waiting for %s to be merged\n' "$waiting"
        exit 0
    fi
    popup "The runner did not grade $evening" "The laptop grades it and writes the page now."
fi
git -C "$main_checkout" fetch -q origin &&
    git -C "$job_tree" switch -q --discard-changes --detach origin/main ||
    report "fetching main before the score"
# --directory runs it in $job_tree, so the relative calls path names no home directory.
FT_CALLS_PATH=data/calls.csv uv run --directory "$job_tree" fortuneteller score >"$job_tree/$file" ||
    report "fortuneteller score exited $?"
cat "$job_tree/$file"
if grep -q '^pending: ' "$job_tree/$file"; then
    echo "score: rows pending; nothing committed"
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
    files="$file docs/scoreboard docs/predicts docs/sitemap.xml docs/llms.txt"
    [ -z "$log_changed" ] || files="$files $log"
    open_pr "Score the calls on $evening" "score-$evening" \
        "Graded by the evening score at $(date -u +%H:%M:%SZ), after the closes."
    # Every row is graded (a pending row stops above), so the pull request is merged once its
    # checks pass (the owner, 2026-11-20, docs/decisions.md). A check that fails leaves it for a
    # person.
    if checks_pass "score-$evening"; then
        merge_pr "score-$evening"
    else
        echo "score: checks did not pass; score-$evening left open for review"
    fi
else
    # With nothing to score the page is still written (docs/steps/readers.md), so the Dow's
    # reports ahead on it stay current; it goes with the triggers' log when that changed.
    FT_CALLS_PATH=data/calls.csv uv run --directory "$job_tree" fortuneteller scoreboard ||
        report "fortuneteller scoreboard exited $?"
    page_changed=$(git -C "$job_tree" status --porcelain -- docs/scoreboard docs/predicts docs/sitemap.xml docs/llms.txt)
    # The pages, the guess ledger among them, go in a pull request merged on passing checks; the
    # triggers' log in one of its own that waits for a person, so the evening's guesses never wait
    # with it (step 57, R11, docs/steps/technical-fixes.md; #433 held them on 2026-11-23).
    if [ -n "$page_changed" ]; then
        files="docs/scoreboard docs/predicts docs/sitemap.xml docs/llms.txt"
        open_pr "Write the page on $evening" "scoreboard-$evening" \
            "Written by the evening score at $(date -u +%H:%M:%SZ), with nothing to score."
        if checks_pass "scoreboard-$evening"; then
            merge_pr "scoreboard-$evening"
        else
            echo "score: checks did not pass; scoreboard-$evening left open for review"
        fi
    fi
    if [ -n "$log_changed" ]; then
        git -C "$job_tree" switch -q --detach origin/main || report "git switch for the triggers"
        files=$log
        open_pr "Grade the triggers on $evening" "triggers-$evening" \
            "Answered and graded by the evening score at $(date -u +%H:%M:%SZ), after the closes."
    fi
fi
