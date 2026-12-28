---
name: cmcp
description: "Call or watch Slack, Microsoft 365, mail, calendars, files, Atlassian, Grafana, Cloudflare, Atuin thread history and logged-in Chrome through the cmcp CLI. Use it for every MCP service except T3 Code's own tools, because no harness lists those services itself. Use preview_* for T3 browser work."
license: MIT
---

# cmcp

No agent, including Codex and Pi, has MCP servers except T3 Code's own. A missing tool does not mean missing access: run `cmcp ls` before you say that a service is unavailable.
Prefer a service's own CLI where one is installed, such as `gh` or `acli`.

- **Discover:** `cmcp ls` lists the offered servers; `cmcp tools <srv> --params` prints compact signatures in one call; use `cmcp help <srv> <tool>` only for unfamiliar fields.
- **Call:** `cmcp <srv> <tool> key=val num=10 flag:=true items:='["a"]' body=@file.txt` (or JSON / `-` stdin). Useful flags: `--json`, `--save-images DIR`, `--read-only`.
- **Earlier threads:** `cmcp atuin atuin_threads_search terms:='["word","other"]'` finds past agent sessions. Add `roles:='["user"]'` to skip agent replies. That still returns messages that agents sent to each other: only one that does not start with 🤖 or `[T3 Code:` can be Yarden's own words. `cmcp atuin atuin_threads_read` reads one.
- **Extras:** `cmcp resources [srv]`, `cmcp resource <srv> <uri>`, `cmcp builtin WebFetch url=<url> prompt=raw`, `cmcp batch` (JSONL), `cmcp mcp --only <srvs> [--read-only] [--chrome]`.
- **Refusals:** some servers are read-only on purpose. Report the refusal and never work around it. A server outside the list is not offered on this machine; the lists are in `bin/sync-agents` and each overlay's `agent-settings.json`.
- **Sign-in & daemon:** on `needs-auth`, run `script -q /dev/null "$DOTFILES/bin/cmcp-login" <srv>` on Yarden's Mac (it needs a terminal, which `script` gives it): it opens the approval page in Yarden's Chrome, so tell Yarden to approve there. The `claude mcp login` command that `cmcp` prints finds no server, because Claude's settings hide it. For a `claude.ai` connector, Yarden reconnects it on claude.ai. Check `cmcp ls` until it is connected, then continue. Omit `--no-daemon` unless isolating a call.

Read `chrome.md` before `--chrome` tab work and `watch.md` before `cmcp watch`.
