# dotfiles

Zsh, [Ghostty](https://ghostty.org) and [herdr](https://herdr.dev)
configuration for daily work on macOS, with the same shell on a Linux VPS.
Terminal, editor keys, AI agent tooling and the git worktree layout all live
here.

## How it fits together

```
Ghostty  runs herdr as its command; relays a few keys, owns the global toggle
  └─ herdr  workspaces (spaces), tabs, panes, agents; config.toml + plugins
       └─ zsh  phase-loaded config; ZLE editor with VS Code-like keys
            └─ claude / codex / copilot / navgator / sessiongator in panes
```

- [`.config/ghostty/config`](.config/ghostty/config): runs `~/.local/bin/herdr`,
  releases the keys herdr binds, relays `cmd+1-9` and `cmd+alt+1-9` as CSI-u,
  pseudo fullscreen with a padded notch, F17 and § show or hide the window.
- [`.config/herdr/config.toml`](.config/herdr/config.toml): `cmd` manages tabs
  and panes, `cmd+alt` manages spaces, `ctrl` stays with the shell, `cmd+b` is
  the prefix for rare actions. Space names come from the repo (` dotfiles`)
  with one sidebar row per checkout in the space.
- [`.config/herdr/plugins/`](.config/herdr/plugins): local herdr plugins,
  linked with `herdr plugin link` (see the
  [herdr plugin docs](https://herdr.dev/docs/plugins/)).

| plugin | what it does | key |
| --- | --- | --- |
| [archive](.config/herdr/plugins/archive) | move a pane to an archive space instead of closing it; quits an idle agent and resumes it on restore; reaper after 14 days | `cmd+w`, `cmd+shift+t` |
| [spaces](.config/herdr/plugins/spaces) | name spaces by repo, one row per checkout, sync on `cd`, on start and on pane events | |
| [palette](.config/herdr/plugins/palette) | fuzzy palette over every plugin action and [socket API](https://herdr.dev/docs/socket-api/) method, with key hints and a schema preview | `cmd+shift+p` |
| [worktree](.config/herdr/plugins/worktree) | new worktree through [`bin/wt-new`](bin/wt-new), opened as a space | `cmd+alt+n` |
| [gators](.config/herdr/plugins/gators) | [navgator](https://github.com/Yarden-zamir/navgator) projects, [sessiongator](https://github.com/Yarden-zamir/sessiongator) sessions and sibling checkouts as popups | |
| [links](.config/herdr/plugins/links) | open URLs, files and folders from pane text | `cmd+shift+o` |
| [transcripts](.config/herdr/plugins/transcripts) | copy agent transcripts to `_shared` so a reboot cannot lose them | |

herdr itself is a fork build:
[Yarden-zamir/herdr](https://github.com/Yarden-zamir/herdr), branch `main`,
[upstream](https://github.com/herdrdev/herdr) plus a few generic features
(clickable toasts, `pane.seen.set`, path links, scrollback search keys).
[Collie](https://github.com/AltanS/collie) mirrors the panes to a phone.

## Shell

[`.zshenv`](.zshenv), [`.zprofile`](.zprofile) and [`.zshrc`](.zshrc) each
source three phase directories in order: `pre-init` (PATH, completion
prerequisites), `init` (aliases, functions, tools) and `post-init` (widgets,
keybindings, hooks). Add behavior as one focused file in the right phase
directory: [`zshenv/`](zshenv), [`zprofile/`](zprofile), [`zshrc/`](zshrc).

- [`zshrc/post-init/zle-editor.zsh`](zshrc/post-init/zle-editor.zsh): VS
  Code-like line editing (word and line movement, selection, undo, cut).
- [`zshrc/post-init/zle-kitty-protocol.zsh`](zshrc/post-init/zle-kitty-protocol.zsh):
  the ZLE pushes the
  [kitty keyboard protocol](https://sw.kovidgoyal.net/kitty/keyboard-protocol/)
  while it edits and pops it before a command runs, so modified keys arrive as
  CSI-u sequences in Ghostty and in herdr panes, local or over ssh.
- [`zshrc/post-init/bindings.zsh`](zshrc/post-init/bindings.zsh):
  `ctrl+space` navgator, `ctrl+n` new project, `ctrl+s` AI sessions, and the
  rest.
- [`zshrc/post-init/herdr.zsh`](zshrc/post-init/herdr.zsh): tells the spaces
  plugin about every `cd`.
- Plugins load with [gh_source](https://github.com/yarden-zamir/gh-source),
  which bootstraps itself from
  [`zshenv/pre-init/_gh_source.zsh`](zshenv/pre-init/_gh_source.zsh). In use:
  [fzf](https://github.com/junegunn/fzf),
  [fzf-tab](https://github.com/Aloxaf/fzf-tab) with
  [fzf-tab-source](https://github.com/yarden-zamir/fzf-tab-source),
  [zsh-autosuggestions](https://github.com/zsh-users/zsh-autosuggestions),
  [zsh-syntax-highlighting](https://github.com/zsh-users/zsh-syntax-highlighting),
  [zsh-history-substring-search](https://github.com/zsh-users/zsh-history-substring-search),
  [zsh-autopair](https://github.com/hlissner/zsh-autopair),
  [evalcache](https://github.com/mroth/evalcache),
  [jq-zsh-plugin](https://github.com/reegnz/jq-zsh-plugin),
  [shell-completions](https://github.com/perlpunk/shell-completions); also
  [atuin](https://atuin.sh) and [starship](https://starship.rs).

## Repos: bare + container layout

Every repo is a container directory:

```
~/Github/<project>/
├── .bare/     the git directory
├── _shared/   local-only files (secrets, env), symlinked into each checkout
├── main/      one checkout per branch, named after the branch's last segment
└── <branch>/
```

- [`bin/wt-migrate <dir>`](bin/wt-migrate) converts a clone (dry run by
  default, `--yes` to apply).
- [`bin/wt-new <branch> [base]`](bin/wt-new) adds a checkout; in herdr,
  `cmd+alt+n` runs it and opens the checkout as a space.
- [`bin/wt-fix [--all]`](bin/wt-fix) renames checkouts whose folder no longer
  matches their branch (dry run by default, `--yes` to apply); the
  post-checkout hook warns when a branch switch causes that drift.
- [`bin/git-shared-link`](bin/git-shared-link) links `_shared/` files into a
  checkout; the global
  [`post-checkout`](.config/git/hooks/post-checkout) hook runs it on every
  checkout, clone and `worktree add`.
- [`bin/herdr-open-path <path> [command]`](bin/herdr-open-path) focuses the
  space that holds a path, or opens one; navgator and Raycast use it.

`bin/` is not on `PATH`; call these by path. The
[worktree-repo skill](skills/worktree-repo/SKILL.md) describes the
layout for agents.

## Bootstrap

Needs `zsh`, `git`, [GNU Stow](https://www.gnu.org/software/stow/) and a
[Nerd Font](https://www.nerdfonts.com) (JetBrains Mono).

```sh
git clone https://github.com/Yarden-zamir/dotfiles ~/Github/dotfiles
cd ~/Github/dotfiles && bin/wt-migrate --yes .
cd main && make stow-dry-run && make stow
```

`$DOTFILES` is `~/Github/dotfiles/main`. [Stow](Makefile) links individual files into `$HOME`. It leaves app directories writable and stops on conflicts.
Use `make stow-adopt-dry-run` and `make stow-adopt` only to import reviewed home files into the checkout.
Register Git maintenance with `git maintenance register --config-file ~/.config/git/maintenance.inc` after you create `~/.config/git`.
Keep that file local.

[`.stow-local-ignore`](.stow-local-ignore) keeps repo-internal paths out of
`$HOME`, and [`.gitignore`](.gitignore) keeps runtime state (agent caches,
herdr sockets and logs) out of git. Private overlays (`~/Github/dotfiles-*/main`)
are auto-sourced by the shell loaders, and `make stow` also links each
overlay's `home/` folder into `$HOME`. The `dotfiles` skill says which repo a
file belongs in; run `make sync` to decrypt
`sops`+`age` secrets (needs `sops >= 3.12` and `age >= 1.3.0`) into
`~/.config/secrets/*.zsh` (`0600`) and wire shared skills, global agent
prompts, and AI-SDLC Copilot hooks across harnesses. Run `make check` to verify
the Stow preview and agent configuration. Run `tests/fresh-home.sh` to check setup in an empty home.
Sync preserves external skill links and local secret files. Resolve name conflicts before you retry.

## Windows

Use PowerShell 7 and Git for Windows. Keep the same `.bare/`, `_shared/`, and `main/` layout.

```powershell
pwsh -NoProfile -File "$HOME\Github\dotfiles\main\windows\install.ps1"
```

The installer applies Claude, Codex, Antigravity, and Copilot instructions, portable skills (pruning removed managed skills), and Claude keybindings without replacing credentials or runtime directories.
Codex uses the native Windows `$HOME\.codex` directory and preserves existing `config.toml` and plugins.
The installer skips external skill links that depend on other Mac repositories.
Git receives portable settings, the shared ignore file, and a Windows checkout hook in `$HOME/.config/git/hooks`.
The hook reuses the shared linker and converts Git drive paths for Git Bash.
The PowerShell profile adds `g`, `github`, a Git branch prompt, and the Claude Git Bash path.
Developer Mode enables symlinks. Otherwise, the installer copies files and preserves replaced files with timestamped `.backup-*` names.
Run the installer again after dotfiles updates. Existing credentials, unrelated skills, and local settings remain in place.
The installer does not install tools, change security settings, or port zsh.
Run `pwsh -NoProfile -File windows/test-install.ps1` to check settings preservation, repeat installs, and the profile in temporary directories.

## Shared agent workflow

Keep the personal profile and standing rules in [the shared prompt](.claude/CLAUDE.md).
Keep project constraints in each repository and task procedures in [skills](skills).
Before adding a permanent rule, check whether a type, constraint, helper, test or tool can prevent the mistake.

- [Agent coordination](skills/agent-coordination/SKILL.md) covers the brief, one writer per domain and checkout, independent review and explicit handback.
- [PR workflow](skills/pr-workflow/SKILL.md) carries requested fixes and changes through review, integration, release and live verification where applicable. Explicit limits such as local-only work take precedence.
- [Writing](skills/writing/SKILL.md) guides replies, documents and messages for people.
- [Writing for agents](skills/writing-for-agents/SKILL.md) guides prompts, skills and automation instructions. Test what an agent does with them.

For a mixed document, choose by section. A README can explain a feature to a person and include a prompt an agent will follow.

Run `./bin/sync-agents` after adding skills. Existing links pick up edits directly.
On this Mac, `make check` verifies the prompt links and checks both shared skill directories against the portable skills in this checkout.

`./bin/sync-agents` creates or updates Claude, Copilot, Pi and Codex settings.
It disables Copilot’s GitHub MCP and eight extra skills, filters the same ten
synced skills in Claude and Pi, and disables selected document skills in Codex.
Google Drive tools stay connected. To check for drift, run
`./bin/sync-agents --check-settings`. Start fresh sessions after syncing.

An overlay can supply `agent-settings.json` beside its README. Use
`claudeWork` to initialize a work profile, `claudeDeniedServers` and
`claudeDisabledPlugins` for additional names, and `mcp` for a map from server
names to executable paths inside the overlay. Pi loads a generated extension.
T3 registration uses its environment tool separately. Run
`./bin/sync-agents --t3-mcp` to see the expected registrations.
Keep credentials in the machine's credential helper.

The sync also sets two global defaults
in `~/.codex/config.toml`. It sets `model_context_window` to 500,000 tokens and
`tool_output_token_limit` to a budget of 5,000 tokens per result in conversation history.
Codex can add room for formatting and cap the window at the model maximum. The sync preserves other
settings, including profile overrides, unrelated plugins and compaction settings. Start a
fresh session to pick up the defaults.

## Also here

- [`.claude/`](.claude) and [`skills/`](skills): shared base instructions
  ([`CLAUDE.md`](.claude/CLAUDE.md), linked into Codex,
  Copilot CLI and Pi), shared base skills, and Claude Code keybindings.
- Antigravity rejects native reads of links into dotfiles. After changing a skill,
  its assets or the shared instructions, run `./bin/sync-agents` to refresh
  its private copy in `~/.local/share/antigravity-prompts/current`. Edit the
  sources. Sync refuses to overwrite local changes in the generated tree.
- [`.pi/agent/mcp.json`](.pi/agent/mcp.json): Pi's MCP servers (no tokens).
  `make sync` links the base prompt into `~/.pi/agent/AGENTS.md` and adds the
  claude.ai synced skills to Pi's `skills` setting. Pi reads `~/.agents/skills`
  itself. Each machine signs in once with `pi /login` and `pi mcp login <server>`.
- [`bin/install-agent-clis`](bin/install-agent-clis): installs Codex and Pi from npm,
  because their Homebrew packages lag behind. `make check` fails if the Homebrew
  `codex` cask comes back.
- [`.config/navgator`](.config/navgator),
  [`.config/sessiongator`](.config/sessiongator): tool configs.
- [`raycast/`](raycast): [Raycast script commands](https://github.com/raycast/script-commands)
  (Dock slots, navgator, GatorPad); point Raycast's script directory at
  `$DOTFILES/raycast`.
- [`Library/Application Support/Code/User/`](Library/Application%20Support/Code/User):
  VS Code settings and keys.
- [`tests/`](tests): [`zle-editor.zsh`](tests/zle-editor.zsh) drives the ZLE
  widgets under `zsh/zpty`;
  [`herdr-archive-fake.py`](tests/herdr-archive-fake.py) and
  [`herdr-links.sh`](tests/herdr-links.sh) test plugins against a fake herdr
  socket; [`wt-migrate.sh`](tests/wt-migrate.sh) tests the layout conversion.
  No test sends keystrokes to a real terminal.
