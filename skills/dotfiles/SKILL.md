---
name: dotfiles
description: "Where a file goes in Yarden's dotfiles repos and how it reaches $HOME. Use before you add or change a script, LaunchAgent, shell init file, app config or agent setting in ~/Github/dotfiles, ~/Github/dotfiles-private or ~/Github/dotfiles-qlik, or when you install a personal tool or scheduled job on this Mac."
license: MIT
---

# Dotfiles

Three repos, all in the bare + worktree layout (see the `worktree-repo` skill):

| Repo | Visibility | Holds |
|---|---|---|
| `~/Github/dotfiles/main` (`$DOTFILES`) | **Public** | Generic tools and config that anybody could use |
| `~/Github/dotfiles-qlik/main` | Private | Everything about Qlik work |
| `~/Github/dotfiles-private/main` | Private | Personal content that is not for the public |

## Choose the repo

Answer these questions in order. Use the first repo that matches.

1. Does the file name a Qlik host, domain, service, repo, colleague, email or work credential? Then use `dotfiles-qlik`. Examples: Qlik company domains, `qlik-trial/*` repos, PCM, SDE, the work Maven or GitHub Packages login.
2. Does the file hold personal data, names of other people, or private hosts? Then use `dotfiles-private`.
3. Otherwise, use the public `dotfiles`.

A generic tool that a work script calls stays public. For example, `bin/vault` is public, and `bin/pcm-leases` that calls it is in `dotfiles-qlik`.

Never put a secret value in any repo. Store secrets with the `dotfile-vault` skill.

## Where the file goes inside a repo

| Kind of file | Public `dotfiles` | Overlay (`dotfiles-qlik`, `dotfiles-private`) |
|---|---|---|
| Script | `bin/<name>` | `bin/<name>` |
| File for `$HOME` (LaunchAgent, app config, `.gradle`) | Same path as in `$HOME`, linked by Stow | `home/<path in $HOME>`, linked by Stow |
| zsh or bash init | `zshenv/`, `zshrc/`, `bashrc/` with `pre-init`, `init` or `post-init` | Same folders |
| Agent skill | `skills/<name>/SKILL.md` | `skills/<name>/SKILL.md` |
| Secrets | none | `secrets/<category>.enc.yaml` |

- A LaunchAgent calls scripts by absolute path. Point it at the repo that holds the script, for example `/Users/kcw/Github/dotfiles-qlik/main/bin/pcm-leases`.
- Name LaunchAgents `com.yarden.<name>.plist`.

## Link and load

1. To link new files into `$HOME`, run `make stow-dry-run` in `$DOTFILES` and read the output.
2. If the output shows only your new links, run `make stow`. If it shows other links, stow only your repo: `stow --no-folding --dir <repo>/main --target ~ home` for an overlay.
3. To load a new LaunchAgent, run `launchctl bootstrap gui/$(id -u) ~/Library/LaunchAgents/<file>`.
4. After a change to skills or secrets, run `make sync`.
5. Run `make check`. It fails when Qlik markers appear in the public repo.

## Commit

- Commit each change in the repo that holds it.
- Before you commit to the public repo, run `git diff --cached` and look for work or personal content.
