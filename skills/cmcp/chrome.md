# cmcp --chrome

Drives the user's logged-in Chrome browser via Claude Code's `claude-in-chrome` extension. Use only when targeting the user's real Chrome (for T3's shared browser panel, use `preview_*`).

- **Keep session affinity:** always pass `--chrome` and never `--no-daemon`. The warm daemon pins `--chrome` to one worker with auto-`/clear` disabled so the MCP tab group stays attached across calls and screenshots.
- **Tab hygiene:** start with `cmcp --chrome chrome tabs_context_mcp createIfEmpty:=true`, open your own tab with `tabs_create_mcp`, never touch pre-existing tabs, and close only tabs you created with `tabs_close_mcp tabId:=<id>`.
- **Discover once:** `cmcp --chrome tools chrome --params` returns every tool's parameter signature in one call.
- **Fast workflow:** prefer `browser_batch` (`'{"actions":[...]}'`) to combine clicks, typing, keys and waits into one round-trip. Use `read_page` / `find` refs for clicks, falling back to screenshot coordinates if a ref click silently misses on a React/SPA page.
- **Screenshots:** `cmcp --chrome --save-images <dir> chrome computer '{"action":"screenshot","tabId":<id>}'` writes a `.jpg`. Look at it before you act on it.
- **Gotchas:** `read_network_requests` starts recording on its first call (call early or reload once before reading); virtualized code viewers (e.g. GitHub blobs) truncate `get_page_text`—use read-only `javascript_tool` when full text is needed.
- **Extension disconnected:** if `tabs_context_mcp` says the extension is not connected, ask the user to reconnect the Claude extension in Chrome, check again until it is connected, then continue.
