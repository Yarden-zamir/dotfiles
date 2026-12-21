---
name: cmcp
description: "Call or watch Slack, Microsoft 365, Claude connectors and logged-in Chrome via the cmcp CLI. Prefer native MCP for other services and preview_* for T3 browser work."
license: MIT
---

# cmcp

Use `cmcp` for Slack and Microsoft 365 in every harness, including Claude Code.
When both profiles expose a service, pin work reads with `cmcp --profile work --read-only <srv> <tool> ...` and keep both flags if a read fails.

- **Discover:** `cmcp ls` lists servers across `~/.claude*` profiles; `cmcp tools <srv> --params` prints compact signatures in one call; use `cmcp help <srv> <tool>` only for unfamiliar fields.
- **Call:** `cmcp <srv> <tool> key=val num=10 flag:=true items:='["a"]' body=@file.txt` (or JSON / `-` stdin). Useful flags: `--json`, `--save-images DIR`, `--read-only`, `--profile <name|dir>`.
- **Extras:** `cmcp resources [srv]`, `cmcp resource <srv> <uri>`, `cmcp builtin WebFetch url=<url> prompt=raw`, `cmcp batch` (JSONL), `cmcp mcp --only <srvs> [--read-only] [--chrome]`.
- **Auth & daemon:** On `needs-auth`, report the `claude mcp login ...` command from `cmcp ls` and stop. Omit `--no-daemon` unless isolating a call.

Read `chrome.md` before `--chrome` tab work and `watch.md` before `cmcp watch`.
