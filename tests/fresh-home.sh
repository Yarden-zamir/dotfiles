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
mkdir -p "$HOME/.codex"
config="$HOME/.codex/config.toml"
cat > "$config" <<'TOML'
# Keep local preferences.
model_context_window = 272000 # previous default
[plugins.example]
enabled = true
[profiles.small]
tool_output_token_limit = 1000
TOML
for pass in 1 2; do
  make stow sync
  grep -qx '# Keep local preferences.' "$config"
  grep -qx 'model_context_window = 500000 # previous default' "$config"
  grep -qx 'tool_output_token_limit = 5000' "$config"
  grep -qx 'enabled = true' "$config"
  grep -qx 'tool_output_token_limit = 1000' "$config"
  if [ "$pass" = 1 ]; then cp "$config" "$HOME/first.toml"; else cmp "$config" "$HOME/first.toml"; fi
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
rm "$config"
./bin/sync-agents
grep -qx 'model_context_window = 500000' "$config"
grep -qx 'tool_output_token_limit = 5000' "$config"
mv "$config" "$HOME/original.toml"
ln -s "$HOME/original.toml" "$config"
if ./bin/sync-agents 2> "$HOME/error"; then exit 1; fi
grep -q 'Refusing to replace linked config' "$HOME/error"
test -L "$config"
rm "$config"
printf '[invalid\n' > "$config"
if ./bin/sync-agents 2> "$HOME/error"; then exit 1; fi
grep -Fxq '[invalid' "$config"
mv "$HOME/original.toml" "$config"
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
