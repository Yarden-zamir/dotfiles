---
name: pr-workflow
description: How to commit, open, watch, review and merge pull requests - commit messages, draft PRs, CI watching, bot reviewers, review submission and merge queues. Use before you commit, push, open or update a PR, review one, or merge one.
---

# PR workflow

## Commits

- Unless the repo specifies otherwise, use conventional commits. Add short references (tickets, docs) when they apply.
- In qlik-trial repos, follow the `qlik-trial-conventions` skill.
- Never credit yourself, an AI model or a harness (no AI co-author trailer).

## Open

- Unless the repo says otherwise, push and open PRs only when the user asks. Open them as drafts.
- Write the description with the `writing` skill. For visual changes, add images with the `gh-pr-images` skill.
- Before you merge a change to CLI output or UI, show the user its real output on a real target, not a mock.

## Watch

- After a push, watch the checks until they finish. In T3, use `watch_pull_request`, not `sleep` or `gh ... --watch`.
- When a check fails, read its log and fix it or report it. Do not leave a red PR without a note.

## Reviews

- Bot reviewers (CodeRabbit, Copilot and others) are advisory, not a gate. Do not wait for them after each push.
- Before merge, answer and resolve each bot thread. If the bot did not review the final commit, wait at most 10 minutes.
- When you review a PR, submit the review. Do not leave it as PENDING.

## Merge

- Merge only when the user or the repo rules allow it.
- In a repo with a merge queue, `gh pr merge --squash` only adds the PR to the queue; the queue picks the merge method. Check the result on the PR.
- After a PR merges, do not push to its branch. Start a new branch from main for follow-up work.
