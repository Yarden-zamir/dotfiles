---
name: pr-workflow
description: Commit, push, open or watch a PR, review a revision, verify a merge or publish a release.
---

# PR workflow

## Commits

- Unless the repo specifies otherwise, use conventional commits. Add short references (tickets, docs) when they apply.
- In qlik-trial repos, follow the `qlik-trial-conventions` skill.
- Never credit yourself, an AI model or a harness (no AI co-author trailer).

## Open

- Keep changes together when they ship and roll back together. Split them when ownership or release requirements differ.
- Unless the repo says otherwise, push and open PRs only when the user asks. Open them as drafts.
- Write the description with the `writing` skill. For visual changes, add images with the `gh-pr-images` skill.
- Before you merge a change to CLI output or UI, show the user its real output on a real target, not a mock.

## Watch

- After a push, watch the checks until they finish. In T3, use `watch_pull_request`, not `sleep` or `gh ... --watch`.
- When a check fails, read its log and fix it or report it. Do not leave a red PR without a note.

## Reviews

- Use `agent-coordination` for ownership, independent review and the disposition of each material finding.
- Check the direction first. Compare a fixed candidate with its base. Cite evidence and the affected behavior.
- Run focused checks during development. Run the full applicable suite on the final candidate.
  Identify the exact revision and environment. Reuse evidence only if all relevant inputs match.
- Bot reviewers (CodeRabbit, Copilot and others) are advisory, not a gate. Do not wait for them after each push.
- Before merge, answer and resolve each bot thread. If the bot did not review the final commit, wait at most 10 minutes.
- When you review a PR, submit the review. Do not leave it as PENDING.

## Merge

- Merge only when the user or the repo rules allow it.
- Confirm that the host accepted the merge or queue entry. A queue entry alone does not prove integration.
- Check the actual merge result on the target. Use the host's merge record for squash, rebase and queue merges.
  Verify the integrated behavior and report any checks that still await a result.
- After a PR merges, do not push to its branch. Start follow-up work from the updated default branch.

## Release

- Publish only with authorization. Publish rolling releases only from the authorized default branch.
- Pin all artifacts to one verified source revision. Check their provenance before publication.
- Keep untrusted builds separate from privileged publication. Keep credentials out of untrusted jobs.
- Pin consumer examples in required CI. Test compatibility with changing external repositories in a separate scheduled workflow.
