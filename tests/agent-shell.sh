#!/bin/sh
# Agents get the .bashrc functions; other bash scripts do not. No agent is started.
set -eu
root=$(cd "$(dirname "$0")/.." && pwd)
brew_bash=/opt/homebrew/bin/bash

fail() { echo "FAIL: $*" >&2; exit 1; }
expect() { # expect <label> <wanted> <actual>
    [ "$2" = "$3" ] || fail "$1: expected '$2', got '$3'"
}

run() { # run <bash> <command> [NAME=value ...]
    bash_bin=$1 command=$2
    shift 2
    env -u CLAUDECODE -u COPILOT_CLI BASH_ENV="$root/.bashrc" "$@" "$bash_bin" -c "$command" 2>&1
}

expect "zshenv exports BASH_ENV" "$HOME/.bashrc" "$(zsh -c 'print -r -- $BASH_ENV')"
expect "\$HOME/.bashrc is the dotfiles file" "$root/.bashrc" "$(cd ~ && pwd -P)/$(readlink ~/.bashrc)"

expect "non-agent bash skips .bashrc" "file" "$(run $brew_bash 'type -t gh')"

expect "Claude Code gets gh" "function" "$(run $brew_bash 'type -t gh' CLAUDECODE=1)"
# A fake gh on PATH prints the token it receives.
fake=$(mktemp -d)
trap 'rm -rf "$fake"' EXIT
# shellcheck disable=SC2016 # the fake gh expands the variable, not this script.
printf '#!/bin/sh\necho "${GITHUB_TOKEN-unset}"\n' > "$fake/gh"
chmod +x "$fake/gh"
expect "Claude Code gh drops GITHUB_TOKEN" "unset" \
    "$(run $brew_bash gh CLAUDECODE=1 GITHUB_TOKEN=x "PATH=$fake:$PATH")"
expect "Claude Code sde loads on first call" "function" \
    "$(run $brew_bash 'sde --help >/dev/null 2>&1; type -t _sde_bin' CLAUDECODE=1)"

# Rust builds share a cache where sccache is installed. A wrapper that is already set stays.
wrapper=
[ ! -x /opt/homebrew/bin/sccache ] || wrapper=/opt/homebrew/bin/sccache
# shellcheck disable=SC2016 # the tested shells expand the variable.
for shell in "$brew_bash" "$(command -v zsh)"; do
    expect "$shell uses sccache" "$wrapper" \
        "$(env -u RUSTC_WRAPPER CLAUDECODE=1 BASH_ENV="$root/.bashrc" "$shell" -c 'echo "${RUSTC_WRAPPER-}"')"
    expect "$shell gives new repositories no sample hooks" "" \
        "$(env -u GIT_TEMPLATE_DIR CLAUDECODE=1 BASH_ENV="$root/.bashrc" "$shell" -c 'echo "${GIT_TEMPLATE_DIR-unset}"')"
    expect "$shell keeps a Rust wrapper" "mine" \
        "$(RUSTC_WRAPPER=mine CLAUDECODE=1 BASH_ENV="$root/.bashrc" "$shell" -c 'echo "$RUSTC_WRAPPER"')"
done

# Copilot CLI runs macOS /bin/bash 3.2: no errors, gh only, sde stays the binary.
expect "copilot bash 3.2 loads cleanly" "function file" \
    "$(run /bin/bash 'echo $(type -t gh) $(type -t sde)' COPILOT_CLI=1)"

# An own build in ~/.local/opt wins, see bin/sync-agents.
claude_bash=$brew_bash
[ ! -L "$root/bin/shims/bash" ] || claude_bash=$(readlink "$root/bin/shims/bash")
expect "Claude Code uses bash" "$claude_bash" "$(jq -r '.env.CLAUDE_CODE_SHELL' ~/.claude/settings.json)"
copilot config --list 2>/dev/null | grep -q '^bashEnv=true$' || fail "Copilot CLI bashEnv is not true"

echo "agent-shell: all passed"
