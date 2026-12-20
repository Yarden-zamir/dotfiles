# cmcp watch

Generic zero-LLM watcher for any MCP tool, resource or pure-JSON recipe. Polls through the warm daemon with short-TTL read coalescing.

- **Recipes first:** run `cmcp watch --list` to see installed `@<recipe>` targets (examples ship in Homebrew's `share/claude-mcp-call/recipes` and `~/.config/claude-mcp-call/recipes/`). Run `cmcp watch @<recipe> param=val ...`.
- **Ad-hoc any server:** `cmcp watch <srv> <tool> [args...] --format json|ndjson|blocks|text [--items path] --id <field> [--fp <fields>] [--where expr]`.
- **Modes & exit codes:**
  - default (wait): blocks until first matching batch, prints JSON array, exits `0` (`--timeout 2h` exits `3`; `--max-failures` exits `1`).
  - `--follow`: streams NDJSON `{event_id, watch, count, events}` forever with atomic state under `$XDG_STATE_HOME/claude-mcp-call/watches/`.
  - `--once`: single poll + state diff (`--exit-nonzero-on-changes` for cron/scripts).
- **Actions & safety:** `--contains TEXT`, `--regex PAT`, `--exec CMD` (JSON on stdin), `--webhook URL` (`--webhook-secret` expands `${ENV_VAR}`). Watches refuse mutating tools; if a server's read tool fails the read-only classifier, add it under `read_only.allow` in `~/.config/claude-mcp-call/config.json`.
