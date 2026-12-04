---
name: dotfile-vault
description: "Store, list, or load secrets across sops+age dotfiles overlay categories with $DOTFILES/bin/vault. Use when the user asks to save or rotate a secret, puts a token in the clipboard, or when a command needs a stored work or personal credential."
license: MIT
---

# Dotfile vault

Use `~/Github/dotfiles/main/bin/vault` (`$DOTFILES/bin/vault`) for all secret operations. Categories come from `~/Github/dotfiles-*/main/secrets/<category>.enc.yaml` and sync to `~/.config/secrets/<category>.zsh` (`0600`).

Agent and non-interactive shells do not auto-load secrets. Interactive `zsh` loads `personal` only.

## Commands

```sh
# Discover categories and key names (does not decrypt)
$DOTFILES/bin/vault list
$DOTFILES/bin/vault list <category>

# Run a command with one category loaded into that process only (preferred)
$DOTFILES/bin/vault run <category> -- <command> [args...]

# Pipe one secret value into a tool's stdin
$DOTFILES/bin/vault get <category> <NAME> | <command>

# Store or rotate a secret from stdin (never argv), then re-sync
pbpaste | $DOTFILES/bin/vault set <category> <NAME>
```

## Rules

- Never print a secret value or read `~/.config/secrets/*.zsh` into chat or logs.
- Prefer `vault run` so secret values stay out of agent output. Use `vault get` only when piping straight into a command.
- Pass new secret values on stdin only, never in command arguments.
- In `personal`, avoid names that CLIs read automatically (such as `ANTHROPIC_API_KEY`); use a scoped name like `T3CODE_EVAL_ANTHROPIC_API_KEY`.
- Before storing a value, verify what it is without printing it (for example with a read-only API call).
- Commit the updated `.enc.yaml` inside its private overlay only. Push only when the user asks.
