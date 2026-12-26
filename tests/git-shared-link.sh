#!/bin/sh

set -eu

script_dir=$(cd -- "$(dirname -- "$0")" && pwd -P)
repo_root=$(dirname "$script_dir")
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT INT HUP TERM

repo="$tmp/repo"
git init -q -b main "$repo"
git -C "$repo" -c user.name=test -c user.email=test@example.com commit -q --allow-empty -m init
"$repo_root/bin/wt-migrate" --yes "$repo" >/dev/null 2>&1

mkdir -p "$repo/_shared/tools" "$repo/_shared/backup/App (Nightly) [2].app"
printf 'secret\n' >"$repo/_shared/tools/token.env"
printf 'x\n' >"$repo/_shared/backup/App (Nightly) [2].app/file"

printf 'shared\n' >"$repo/_shared/tools/own.txt"
printf 'x\n' >"$repo/_shared/tools/-dash [1]* name"
printf 'x\n' >"$repo/_shared/tools/.hidden"
printf 'x\n' >"$repo/_shared/root.txt"
ln -s nowhere "$repo/_shared/tools/broken"
ln -s ../backup "$repo/_shared/tools/folder-link"
mkdir -p "$repo/_shared/empty" "$repo/_shared/blocked" "$repo/main/tools"
printf 'x\n' >"$repo/_shared/blocked/file"
printf 'in the way\n' >"$repo/main/blocked"
printf 'own\n' >"$repo/main/tools/own.txt"

# Count the processes that link and make folders.
mkdir "$tmp/count"
for tool in ln mkdir; do
  printf '#!/bin/sh\necho %s >>"%s/calls"\nexec /bin/%s "$@"\n' "$tool" "$tmp" "$tool" >"$tmp/count/$tool"
  chmod +x "$tmp/count/$tool"
done

for run in 1 2; do
  : >"$tmp/calls"
  if PATH="$tmp/count:$PATH" "$repo_root/bin/git-shared-link" "$repo/main" 2>"$tmp/log"; then
    printf 'expected a failure for the blocked folder in run %s\n' "$run" >&2
    exit 1
  fi
  grep -q 'could not create parent directory for blocked/file' "$tmp/log"
  grep -q 'tools/own.txt already exists' "$tmp/log"
  links=$(grep -c '^ln' "$tmp/calls" || true)
  # Three folders get links: the root, tools and the app folder.
  [ "$links" = "$((run == 1 ? 3 : 0))" ] || {
    printf 'run %s started ln %s times\n' "$run" "$links" >&2
    exit 1
  }
done

[ "$(cat "$repo/main/tools/own.txt")" = own ] && [ ! -L "$repo/main/tools/own.txt" ]
[ "$(cat "$repo/main/blocked")" = 'in the way' ]
[ ! -e "$repo/main/empty" ]
for name in tools/.hidden 'tools/-dash [1]* name' root.txt; do
  [ -L "$repo/main/$name" ] && [ "$repo/main/$name" -ef "$repo/_shared/$name" ]
done
[ "$(readlink "$repo/main/tools/broken")" = ../../_shared/tools/broken ]
[ "$(readlink "$repo/main/tools/folder-link")" = ../../_shared/tools/folder-link ]

[ -L "$repo/main/tools/token.env" ]
[ -L "$repo/main/backup/App (Nightly) [2].app/file" ]

# These two are the files of the worktree itself.
rm "$repo/main/tools/own.txt" "$repo/main/blocked"

status=$(git -C "$repo/main" status --porcelain --untracked-files=all)
[ -z "$status" ] || {
  printf 'expected linked files to stay out of git status, got:\n%s\n' "$status" >&2
  exit 1
}

git -C "$repo/main" add -A
staged=$(git -C "$repo/main" diff --cached --name-only)
[ -z "$staged" ] || {
  printf 'expected git add -A to stage nothing, got:\n%s\n' "$staged" >&2
  exit 1
}

exclude="$repo/.bare/info/exclude"
[ "$(grep -cxF '/tools/token.env' "$exclude")" = 1 ] || {
  printf 'expected one exclude line per link after two runs\n' >&2
  exit 1
}

printf 'git-shared-link exclude test passed\n'
