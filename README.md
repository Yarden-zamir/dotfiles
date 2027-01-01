# dotfiles

Zsh and AI agent configuration for daily work on macOS, with the same shell on
a Linux VPS. The shell, editor keys, agent tooling and the git worktree layout
all live here. [T3 Code](https://github.com/Yarden-zamir/t3code) is the
terminal and the agent surface.

## How it fits together

```
T3 Code  terminals (Ghostty engine) and agent threads
  └─ zsh  phase-loaded config; ZLE editor with VS Code-like keys
       └─ claude / codex / copilot / pi / navgator / sessiongator
```

- [`.config/ghostty/config`](.config/ghostty/config): standalone Ghostty
  windows. Pseudo fullscreen with a padded notch; editor keys go to ZLE.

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
  CSI-u sequences in Ghostty and T3 Code terminals, local or over ssh.
- [`zshrc/post-init/bindings.zsh`](zshrc/post-init/bindings.zsh):
  `ctrl+space` navgator, `ctrl+n` create in navgator, `ctrl+s` AI sessions, and the
  rest.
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

Every repo is a container directory in an owner folder:

```
~/Github/<owner>/<project>/
├── .bare/     the git directory
├── _shared/   local-only files (secrets, env), symlinked into each checkout
├── main/      one checkout per branch, named after the branch's last segment
└── <branch>/
```

- [`bin/wt-migrate <dir>`](bin/wt-migrate) converts a clone (dry run by
  default, `--yes` to apply).
- [`bin/wt-new <branch> [base]`](bin/wt-new) adds a checkout.
- [`bin/wt-fix [--all]`](bin/wt-fix) renames checkouts whose folder no longer
  matches their branch (dry run by default, `--yes` to apply); the
  post-checkout hook warns when a branch switch causes that drift.
- [`bin/git-shared-link`](bin/git-shared-link) links `_shared/` files into a
  checkout; the global
  [`post-checkout`](.config/git/hooks/post-checkout) hook runs it on every
  checkout, clone and `worktree add`.

`bin/` is not on `PATH`; call these by path. The
[worktree-repo skill](skills/worktree-repo/SKILL.md) describes the
layout for agents.

## Bootstrap

Needs `zsh`, `git`, [GNU Stow](https://www.gnu.org/software/stow/) and a
[Nerd Font](https://www.nerdfonts.com) (JetBrains Mono).

```sh
git clone https://github.com/Yarden-zamir/dotfiles ~/Github/Yarden-zamir/dotfiles
cd ~/Github/Yarden-zamir/dotfiles && bin/wt-migrate --yes .
cd main && make stow-dry-run && make stow
```

`$DOTFILES` is the checkout that `~/.zshenv` links to. The shell, Make and the
`bin/` tools derive it from their own location, so the checkout can live at
any depth; a flat `~/Github/dotfiles` works too. [Stow](Makefile) links individual files into `$HOME`. It leaves app directories writable and stops on conflicts.
Use `make stow-adopt-dry-run` and `make stow-adopt` only to import reviewed home files into the checkout.
Register Git maintenance with `git maintenance register --config-file ~/.config/git/maintenance.inc`.
`make stow` creates that file empty if it is missing. Keep it local.

kitshn updates every machine by itself: it starts [`bin/dotfiles-update`](bin/dotfiles-update) hourly and when a
machine connects again, and [`windows/update.ps1`](windows/update.ps1) at sign-in and at night. An update that
fails its check goes back to the version before. Local edits are never touched; kitshn reports a machine that
stays behind for a day. Run the script by hand to update now. The Actions are in the recipe of the private overlay.
Test both with `tests/dotfiles-update.sh` and `windows/test-update.ps1`.

New repositories get no sample hooks (`init.templateDir` in [`.gitconfig`](.gitconfig)), because security
tools scan each of them many times. `git init --template=<folder>` still works.

A machine can prefer its own build of `bash`, `git`, `jq`, `node` or `rg` to Homebrew's: put it in
`~/.local/opt/<name>-<version>/bin/<name>` and run `./bin/sync-agents`. That links the newest one in
`bin/shims`, first in `PATH`, and makes that Bash the shell of Claude Code. Remove the folder to go back.
[`bin/own-builds`](bin/own-builds) updates them daily (LaunchAgent `com.yarden.own-builds`): when Homebrew has a
newer version, it builds that from Homebrew's checked source, tests it and only then switches. The sync and
`make check` fail when an update failed, when none ran for a week, or when a folder there has no recipe.

Where `sccache` is installed, zsh and the agents' Bash use it for Rust, so checkouts share compiled crates.
Set `RUSTC_WRAPPER=` before a command to build without it.

[`.stow-local-ignore`](.stow-local-ignore) keeps repo-internal paths out of
`$HOME`, and [`.gitignore`](.gitignore) keeps runtime state (agent caches and
tokens) out of git. Private overlays are sibling containers of this one
(`dotfiles-*/main` next to `dotfiles/`). They are auto-sourced by the shell loaders, and `make stow` also links each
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
The installer installs and upgrades `cmcp` with `uv`, and runs `bin/sync-agents --settings`, so Claude and Codex reach services
only through `cmcp`, as on the other machines. It installs no other tools, changes no security settings and does not port zsh.
Run `pwsh -NoProfile -File windows/test-install.ps1` to check settings preservation, repeat installs, and the profile in temporary directories.

## Shared agent workflow

Keep the personal profile and standing rules in [the shared prompt](.claude/CLAUDE.md).
Keep project constraints in each repository and task procedures in [skills](skills).
Before adding a permanent rule, check whether a type, constraint, helper, test or tool can prevent the mistake.

- [Agent coordination](skills/agent-coordination/SKILL.md) covers the brief, one writer per domain and checkout, independent review and explicit handback.
- [PR workflow](skills/pr-workflow/SKILL.md) carries requested fixes and changes through review, integration, release and live verification where applicable. Explicit limits such as local-only work take precedence.
- [Catch up](skills/catch-up/SKILL.md) brings an old thread or pull request to a decision: close it with evidence, or rebase and push it.
- [Merge thread](skills/merge-thread/SKILL.md) hands everything one thread owns to another, which merges both works and reports. Type `/merge-thread <thread>` in either one.
- [Writing](skills/writing/SKILL.md) guides replies, documents and messages for people.
- [Writing for agents](skills/writing-for-agents/SKILL.md) guides prompts, skills and automation instructions. Test what an agent does with them.

For a mixed document, choose by section. A README can explain a feature to a person and include a prompt an agent will follow.

Run `./bin/sync-agents` after adding skills. Existing links pick up edits directly.
On this Mac, `make check` verifies the prompt links and checks both shared skill directories against the portable skills in this checkout.

`./bin/sync-agents` creates or updates Claude, Copilot, Pi and Codex settings.
It disables Copilot’s GitHub MCP and eight extra skills, filters the same ten
synced skills in Claude and Pi, and disables selected document skills in Codex.
To check for drift, run
`./bin/sync-agents --check-settings`. Start fresh sessions after syncing.

An overlay can supply `agent-settings.json` beside its README. Use
`claudeWork` to initialize a work profile, `claudeDisabledPlugins` for additional
names, `cmcp` for the servers it adds to `cmcp`, and `mcp` for a map from server
names to executable paths inside the overlay, which `cmcp` starts.
Keep credentials in the machine's credential helper.

The sync also sets two global defaults
in `~/.codex/config.toml`. It sets `model_context_window` to 500,000 tokens and
`tool_output_token_limit` to a budget of 5,000 tokens per result in conversation history.
Codex can add room for formatting and cap the window at the model maximum. The sync preserves other
settings, including profile overrides, unrelated plugins and compaction settings. Start a
fresh session to pick up the defaults.

No agent has MCP servers except the ones that T3 Code itself provides. Claude, Codex and Pi reach every
other service through `cmcp`, with one set of logins and rules. For Claude, the sync turns off
the claude.ai connectors, denies the servers in `~/.claude.json`, and writes
`~/.config/claude-mcp-call/config.json`, so that [`cmcp`](https://github.com/Yarden-zamir/claude-mcp-call)
still reaches them with the login of `~/.claude`. It also registers Atuin, Cloudflare and the overlays' `mcp`
servers there. `cmcp` offers only the listed servers: the ones in
`bin/sync-agents` and the `cmcp` entries of each overlay, such as
`{"cmcp": {"mail": {"readOnly": true, "readTools": ["mail_search"]}}}`. `readOnly` refuses every
tool that changes something, and `readTools` names read tools that `cmcp` does not recognise as such.
It needs `cmcp` 1.2.0. With an older one, the sync stops before it hides anything.

For Codex, the sync turns off the apps of the ChatGPT account, such as GitHub and Gmail, except OpenAI's own
sound and video tools (`CODEX_APPS`). The sync and `make check` fail, and name the file, when Codex, a Pi
extension, Pi's `mcp.json` or T3's list for all agents has an MCP server. Remove it there and offer the
service through `cmcp`. To sign in to one, run `./bin/cmcp-login <server>`, because `claude mcp login` cannot see hidden servers.

Every Claude profile gets `autoCompactWindow` set to 950,000 tokens, for all models. Claude Code
compacts 33,000 tokens before that, at about 917,000. The sync removes sizes that
`/autocompact` saved for single models, because they would win. Change the size in
`CLAUDE_COMPACT_WINDOW` in `bin/sync-agents`.

## Also here

- [`.claude/`](.claude) and [`skills/`](skills): shared base instructions
  ([`CLAUDE.md`](.claude/CLAUDE.md), linked into Codex,
  Copilot CLI and Pi), shared base skills, and Claude Code keybindings.
- Antigravity rejects native reads of links into dotfiles. After changing a skill,
  its assets or the shared instructions, run `./bin/sync-agents` to refresh
  its private copy in `~/.local/share/antigravity-prompts/current`. Edit the
  sources. Sync refuses to overwrite local changes in the generated tree.
- Pi: `make sync` links the base prompt into `~/.pi/agent/AGENTS.md` and adds the
  claude.ai synced skills to Pi's `skills` setting. Pi reads `~/.agents/skills`
  itself. Each machine signs in once with `pi /login`.
- [`bin/install-agent-clis`](bin/install-agent-clis): installs Codex and Pi from npm,
  because their Homebrew packages lag behind. `make check` fails if the Homebrew
  `codex` cask comes back.
- [`.config/navgator`](.config/navgator),
  [`.config/sessiongator`](.config/sessiongator): tool configs.
- [`raycast/`](raycast): [Raycast script commands](https://github.com/raycast/script-commands)
  (Dock slots, navgator, GatorPad); point Raycast's script directory at
  `$DOTFILES/raycast`.
- [`Library/Application Support/Code/User/`](Library/Application%20Support/Code/User):
  VS Code settings and keys. Run `bin/sync-vscode` to install the
  extensions in [`.config/vscode/extensions.txt`](.config/vscode/extensions.txt), and
  `bin/sync-vscode --save` after you add or remove one.
- [`tests/`](tests): [`zle-editor.zsh`](tests/zle-editor.zsh) drives the ZLE
  widgets under `zsh/zpty`; [`wt-migrate.sh`](tests/wt-migrate.sh) tests the
  layout conversion; [`t3-open-path.mjs`](tests/t3-open-path.mjs) checks which
  T3 Code project a path opens in.
  No test sends keystrokes to a real terminal.
