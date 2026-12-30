#!/bin/bash
# bin/dotfiles-update with small repositories in a temporary home. Nothing outside it changes.
set -euo pipefail
script=$(cd "$(dirname "$0")/.." && pwd)/bin/dotfiles-update
export GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1
export GIT_AUTHOR_NAME=t GIT_AUTHOR_EMAIL=t@example.invalid GIT_COMMITTER_NAME=t GIT_COMMITTER_EMAIL=t@example.invalid
home=$(mktemp -d)
trap 'rm -rf "${home:?}"' EXIT
export HOME="$home"
src="$home/src" pub="$home/Github/dotfiles/main" over="$home/Github/dotfiles-x/main" state="$home/.local/state/dotfiles-update"
fail() { echo "FAIL: $*" >&2; echo "$out" >&2; exit 1; }
run() { # run <wanted exit> <wanted text>
  local code=0
  out=$("$pub/bin/dotfiles-update" 2>&1) || code=$?
  [ "$code" = "$1" ] || fail "exit $code, wanted $1"
  [[ $out == *"$2"* ]] || fail "wanted '$2'"
  [ ! -e "$state/lock" ] || fail "the lock stays"
}
push() { # push <repo> <file> <text>
  echo "$3" > "$src/$1/$2"
  git -C "$src/$1" add -A
  git -C "$src/$1" commit -qm "$3"
}
at() { [ "$(git -C "$1" rev-parse HEAD)" = "$(git -C "$2" rev-parse "$3")" ] || fail "$1 is not at $3"; }

for r in dotfiles dotfiles-x; do git init -q -b main "$src/$r"; done
mkdir "$src/dotfiles/bin"
cp "$script" "$src/dotfiles/bin/"
# The check of this fixture fails for the text "broken". It also logs what is in use.
# shellcheck disable=SC2016 # the fixture expands it.
printf '#!/bin/sh\ncat value >> "$HOME/applied"\n! grep -q broken value\n' > "$src/dotfiles/bin/sync-agents"
chmod +x "$src/dotfiles/bin/sync-agents"
touch "$src/dotfiles/.bashrc"
push dotfiles value one
push dotfiles-x value one
git clone -q "$src/dotfiles" "$pub"
git clone -q "$src/dotfiles-x" "$over"

run 0 "dotfiles: current"
[ ! -e "$home/applied" ] || fail "nothing new, but it was applied"
push dotfiles value two; push dotfiles-x value two
run 0 "dotfiles: updated"
at "$pub" "$src/dotfiles" HEAD; at "$over" "$src/dotfiles-x" HEAD
[ "$(tail -1 "$home/applied")" = two ] || fail "the new version is not in use"

# A broken version goes back in every repository, and is not tried again.
push dotfiles value broken; push dotfiles-x value three
run 1 "went back to the version before"
at "$pub" "$src/dotfiles" HEAD~1; at "$over" "$src/dotfiles-x" HEAD~1
[ "$(tail -1 "$home/applied")" = two ] || fail "the old version is not in use again"
before=$(wc -l < "$home/applied")
run 1 "still on the version before"
[ "$(wc -l < "$home/applied")" = "$before" ] || fail "the broken version was tried again"
push dotfiles value fixed
run 0 "dotfiles: updated"
at "$pub" "$src/dotfiles" HEAD; at "$over" "$src/dotfiles-x" HEAD

# Local edits stay. That is fine for a day.
echo mine > "$pub/value"
push dotfiles other four
run 0 "has local edits, so it stays 1 commit(s) behind"
[ "$(cat "$pub/value")" = mine ] || fail "a local edit is gone"
GIT_COMMITTER_DATE="$(($(date +%s) - 90000)) +0000" git -C "$src/dotfiles" commit -q --amend --no-edit
run 1 "has local edits"
git -C "$pub" checkout -q -- value
run 0 "dotfiles: updated"

# A file that Git does not know does not block an update. A commit that is not on GitHub does.
touch "$pub/unknown"
push dotfiles other five
run 0 "dotfiles: updated"
git -C "$pub" commit -q --allow-empty -m local
run 0 "dotfiles: current"
push dotfiles other six
run 0 "has commits that are not on GitHub"
git -C "$pub" reset -q --hard origin/main 2>/dev/null; git -C "$pub" fetch -q; git -C "$pub" reset -q --hard origin/main

# A machine whose check failed before still gets the update, which may be the repair.
echo broken > "$pub/value"; git -C "$pub" -c core.hooksPath=/dev/null update-index --assume-unchanged value
push dotfiles other seven
run 1 "as it did before the update"
at "$pub" "$src/dotfiles" HEAD
git -C "$pub" update-index --no-assume-unchanged value; git -C "$pub" checkout -q -- value

# GitHub does not answer: fine for a day.
mv "$src/dotfiles" "$src/away"
run 0 "GitHub does not answer now"
touch -t 202001010000 "$state/dotfiles.fetched"
run 1 "did not answer for a day"
mv "$src/away" "$src/dotfiles"
mkdir "$state/lock"
out=$("$pub/bin/dotfiles-update"); [[ $out == "another update runs" ]] || fail "two runs at once"
rmdir "$state/lock"
echo "dotfiles-update: all passed"
