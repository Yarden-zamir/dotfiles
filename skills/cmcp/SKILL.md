---
name: cmcp
description: "Use cmcp for Slack and Microsoft 365 in every harness. Call or watch Claude Code's MCP servers, connectors, resources, built-ins and Chrome browser through the cmcp CLI at zero model tokens. Use from non-Claude agents, cross-profile logins, scripts, zero-LLM watches or when keeping large MCP schemas out of context. Prefer native tools for other services when available. Keep T3 preview_* for T3 browser requests."
license: MIT
---

# cmcp

`cmcp` (alias `claude-mcp-call`) drives Claude Code's connected MCP servers, plugins, `claude.ai` connectors, resources and `--chrome` through a warm local daemon at zero Anthropic tokens.

Use `cmcp` for Slack and Microsoft 365 in every harness, including Claude Code, even when native tools are available.
When both profiles expose a service, pin work reads with `cmcp --profile work --read-only <srv> <tool> ...`.
If a work read fails, keep the work profile and read-only checks in place.

- **Discover in 1 call:** `cmcp ls` lists connected/`needs-auth` servers across `~/.claude*` profiles with short slugs. Run `cmcp tools <srv> --params` for every tool's compact signature in one call; use `cmcp help <srv> <tool>` only when an unfamiliar field's details matter.
- **Call tools:** `cmcp <srv> <tool> key=val num=10 flag:=true items:='["a"]' body=@file.txt` (or one raw JSON object, or `-` on stdin). Add `--json` for structured output, `--save-images DIR` to save binary images to disk, `--read-only` for fail-closed read-only checks, `--profile <name|dir>` to pin a login.
- **Resources & built-ins:** `cmcp resources [srv]`, `cmcp resource <srv> <uri>`, and `cmcp builtin WebFetch url=<url> prompt=raw` (local HTML-to-markdown at $0).
- **Batch & MCP proxy:** pipe JSONL into `cmcp batch` for parallel calls in one turn; run `cmcp mcp --only <srvs> [--read-only] [--chrome]` to expose selected servers as a standard MCP server.
- **Auth errors:** `cmcp` cannot log in. On `needs-auth`, report the exact `claude mcp login ...` command from `cmcp ls` and stop.
- **Keep the daemon warm:** omit `--no-daemon` unless isolating a one-shot call or debugging (~0.3 s warm vs ~2 s cold).

## Topic guides (read only when needed)

- **Logged-in Chrome (`--chrome`):** read `chrome.md` beside this file before driving browser tabs.
- **Zero-LLM watching (`cmcp watch`):** read `watch.md` beside this file before setting up waits, follows or recipes.
