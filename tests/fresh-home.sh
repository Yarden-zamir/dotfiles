#!/bin/bash
# Exercise the real Stow packages without access to user configuration or secrets.
set -euo pipefail
cd "$(dirname "$0")/.."
export GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1
export UV_CACHE_DIR="${UV_CACHE_DIR:-$HOME/.cache/uv}"
fixture=$(mktemp -d)
trap 'rm -rf "$fixture"' EXIT
export HOME="$fixture"
repo="$HOME/Github/dotfiles/main"
overlay="$HOME/Github/dotfiles-example/main"
mkdir -p "$repo" "$overlay/home/.config/example" "$HOME/.agents/skills" "$HOME/.config/secrets"
git ls-files -z | tar -cf - --null -T - | tar -xf - -C "$repo"
touch "$overlay/home/.config/example/config"
ln -s "$HOME/external" "$HOME/.agents/skills/external"
ln -s "$repo/skills/removed" "$HOME/.agents/skills/removed"
echo local > "$HOME/.config/secrets/local.zsh"
cd "$repo"
for pass in 1 2; do
  make stow sync
  for dir in .claude .config .pi .gemini .gradle .config/example; do
    test -d "$HOME/$dir" && test ! -L "$HOME/$dir" || exit 1
  done
  test -L "$HOME/.config/example/config"
  test "$HOME/.gemini/config/skills" -ef "$HOME/.agents/skills"
  test ! -e "$HOME/skills"
  test -L "$HOME/.agents/skills/external"
  test ! -L "$HOME/.agents/skills/removed"
  grep -qx local "$HOME/.config/secrets/local.zsh"
done
rm "$HOME/.agents/skills/dotfiles"
ln -s "$HOME/external" "$HOME/.agents/skills/dotfiles"
if ./bin/sync-agents 2> "$HOME/error"; then exit 1; fi
grep -q "Refusing to replace unrelated link" "$HOME/error"
test "$(readlink "$HOME/.agents/skills/dotfiles")" = "$HOME/external"
mkdir -p "$overlay/secrets" "$HOME/bin"
touch "$overlay/secrets/local.enc.yaml"
printf '%s\n' '#!/bin/sh' 'echo "{}"' > "$HOME/bin/sops"
chmod +x "$HOME/bin/sops"
if PATH="$HOME/bin:$PATH" ./bin/sync-secrets 2> "$HOME/error"; then exit 1; fi
grep -q "Refusing to overwrite unmanaged file" "$HOME/error"
grep -qx local "$HOME/.config/secrets/local.zsh"
