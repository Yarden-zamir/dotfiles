#!/bin/bash
# Exercise the real Stow packages without access to user configuration or secrets.
set -euo pipefail
cd "$(dirname "$0")/.."
export GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1
export UV_CACHE_DIR="${UV_CACHE_DIR:-$HOME/.cache/uv}"
fixture=$(mktemp -d)
trap 'rm -rf "$fixture"' EXIT
export HOME="$fixture"
# An owner folder, unlike a flat ~/Github/dotfiles: nothing may assume the checkout's depth.
repo="$HOME/Github/owner/dotfiles/main"
overlay="$HOME/Github/owner/dotfiles-example/main"
mkdir -p "$repo" "$overlay/home/.config/example" "$HOME/.agents/skills" "$HOME/.config/secrets"
git ls-files -z | tar -cf - --null -T - | tar -xf - -C "$repo"
touch "$overlay/home/.config/example/config"
mkdir "$HOME/external"
echo external > "$HOME/external/SKILL.md"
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
mkdir -p "$overlay/skills/example" "$HOME/.t3/userdata/providers/antigravity/test/config"
echo example > "$overlay/skills/example/SKILL.md"
touch "$overlay/skills/example/.private"
chmod +x "$overlay/skills/example/SKILL.md"
agy="$HOME/.gemini/config/skills"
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
  test "$agy" -ef "$HOME/.local/share/antigravity-prompts/current/skills"
  test "$agy" -ef "$HOME/.t3/userdata/providers/antigravity/test/config/skills"
  test ! -L "$agy/dotfiles"
  cmp "$agy/dotfiles/SKILL.md" skills/dotfiles/SKILL.md
  cmp "$HOME/.gemini/config/GEMINI.md" .claude/CLAUDE.md
  test -x "$agy/example/SKILL.md"
  test ! -e "$agy/example/.private"
  test ! -e "$HOME/skills"
  test -L "$HOME/.agents/skills/external"
  test ! -L "$HOME/.agents/skills/removed"
  grep -qx local "$HOME/.config/secrets/local.zsh"
done
grep -qx external "$agy/external/SKILL.md"
./bin/sync-agents --check-antigravity
echo helper > "$overlay/skills/example/helper.js"
if ./bin/sync-agents --check-antigravity 2> "$HOME/error"; then exit 1; fi
grep -q 'Stale Antigravity' "$HOME/error"
echo updated > "$overlay/skills/example/SKILL.md"
./bin/sync-agents
grep -qx updated "$agy/example/SKILL.md"
rm -r "$overlay/skills/example"
./bin/sync-agents
test ! -e "$agy/example"
echo local > "$agy/local"
if ./bin/sync-agents 2> "$HOME/error"; then exit 1; fi
grep -q 'unmanaged or edited' "$HOME/error"
grep -qx local "$agy/local"
rm "$agy/local"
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
uv run --offline --no-project tests/agent-settings.py "$overlay"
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
