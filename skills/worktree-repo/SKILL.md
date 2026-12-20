---
name: worktree-repo
description: "Create, convert, inspect or retire a checkout in Yarden’s bare repository layout. Use for branch placement, base selection and shared local files."
---

# Choose the checkout

A container holds `.bare/`, `_shared/` and one sibling per checked-out branch. Preserve the complete final component, including case and ticket text. For example `feat/api/1234-auth` maps to `1234-auth/`. Invoke helpers by path. For a T3 child or new thread, let T3 prepare and bind its checkout using the appropriate isolation and base settings.

## Inspect first

Check `git worktree list --porcelain`, local and remote refs, existing paths, owner and dirty state. Resolve the requested base to a revision. When unspecified, use the project’s integration base. Include unpublished work only when intended. A worktree starts from a commit and excludes uncommitted edits.

- New or cloned project — Start with a normal checkout with a commit at `~/Github/<owner>/<project>`, or `~/Github/<project>` on a machine that keeps the flat layout. Inspect `$DOTFILES/bin/wt-migrate <path>` before applying `--yes`. It refuses dirty, detached, bare and already linked cases. Review ignored files before migration. Ignored root files move to `_shared/` and can appear in other checkouts. Nested ignored files stay put. Preserve stashes.
- New branch — From a checkout in the container run `$DOTFILES/bin/wt-new <branch> <base-ref>`. Omitting the base uses the current HEAD. Check the resulting branch, path and revision.
- Existing branch — The helper checks out its existing tip and ignores the base argument. Check for prior ownership and divergence. Reuse a suitable released checkout. Resolve collisions between equal suffixes explicitly. Never reset an existing branch to make it fit.

## Local files and removal

Put only intentionally shared, ignored local paths in `_shared/`, mirroring the checkout layout. Use `$DOTFILES/bin/git-shared-link <worktree>`. Check the expected links, targets and ignore status without displaying private data. The post-checkout hook can return success despite failed linking. Preserve real files at conflicting paths.

Before removal verify release, branch history and `git status --ignored --short` in that worktree. Preserve unique work and local-only files privately. Share only what every checkout should inherit. Remove a clean, unneeded checkout with `git worktree remove <path>` and verify the remaining list. Resolve refusal before considering forced deletion.
