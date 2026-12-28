---
name: dotfiles
description: "Place, change or install Yarden’s dotfiles, shell tools, LaunchAgents, agent settings and skills across the public repository and private overlays."
license: MIT
---

# Trace the active file

Resolve the consumer path, link target, generating command and owner before editing. A change to a linked source can already be live. Keep review drafts outside active trees. Read relevant repository instructions and check existing changes. Use `worktree-repo` for checkout layout.

## Choose the owner

The overlays are sibling containers of the public checkout: `$DOTFILES/../../dotfiles-<name>/main`.

1. Work names, hosts, repos, identities and settings belong in the `dotfiles-qlik` overlay.
2. Other private hosts, people and personal data belong in the `dotfiles-private` overlay.
3. Reusable tools and configuration belong in `$DOTFILES`, the public checkout. Keep private inputs in the appropriate overlay. Use `dotfile-vault` for secret storage.

| Kind | Public | Private overlay |
|---|---|---|
| Executable | `bin/<name>` | `bin/<name>` |
| Home file | Relative path from home | `home/<relative path>` |
| Shell init | `zshenv`, `zshrc` or `bashrc` under the appropriate phase | Same layout |
| Skill | `skills/<name>/SKILL.md` | Same layout |
| Encrypted category | None | `secrets/<category>.enc.yaml` |

Use `pre-init`, `init` or `post-init` inside the shell folder. Name LaunchAgents `com.yarden.<name>.plist`. Use absolute script paths in the owning repo.

## Apply only the needed installation step

- Existing link — Verify the intended bytes through each consumer. For generated output, change the producer and regenerate through its supported path.
- New home link — Inspect `make stow-dry-run` in `$DOTFILES`. Apply `make stow` only if all changes are in scope. To narrow to an overlay, preview `stow -n -v --no-folding --dir <overlay>/main --target ~ home` first. Resolve collisions without replacing unrelated files.
- Changed prompt, skill or supporting file — Run `./bin/sync-agents` to refresh Antigravity’s private copies. Edit the source files. Inspect `bin/sync-agents` for profile and hook changes before using it. `make sync` also refreshes secrets. Reserve full sync for tasks covering both.
- LaunchAgent — Validate the plist and inspect the loaded job. For a new authorized job use `launchctl bootstrap gui/$(id -u) ~/Library/LaunchAgents/<file>`. Verify the job and effect. Preserve the prior job until replacement is ready.

No agent gets an MCP server of its own, and T3's list for all agents (`t3_mcp_servers_read`) stays empty. To offer a service, add it to `CMCP_SERVERS` in `bin/sync-agents` or to an overlay's `agent-settings.json`, sync, then verify a read-only call through `cmcp` in a fresh session.

Run `make check` in the public repo. Separate existing failures from regressions. Inspect staged public changes for private data. Deliver only the intended files in each owning repo.
