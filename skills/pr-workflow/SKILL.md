---
name: pr-workflow
description: "Plan and carry out authorized Git delivery, pull request review, check recovery, merge and release verification. Distinguish a review request from permission to publish."
---

# Deliver the requested revision

Determine the requested endpoint first. A local review produces findings. A request to submit a review includes publication of that review. A draft stays a draft when requested. A change follows the repository’s normal delivery process within scope.

## Prepare

1. Check repository rules, ownership, base, dirty paths and target. Use `agent-coordination` for shared work or independent review. Keep unrelated edits out. Split changes with separate delivery or rollback requirements.
2. Use conventional commits unless the repository specifies otherwise. Use `qlik-trial-conventions` where applicable. Use `writing` for descriptions. Include useful ticket links. Omit machine credit.
3. Reproduce the failure, check the proposed direction and run focused tests. Review the fixed diff against its base. Record the tested revision, tree, environment and gaps. Run the full applicable suite on the integration candidate. Reuse evidence only for matching inputs.

## Publish and observe

- Use the repository’s delivery path. Where pull requests are standard, push the reviewed candidate and open a draft. In T3 use the available host tools, follow their linking contract and avoid duplicate requests. For visual changes use `gh-pr-images`. Show actual CLI or UI output on a real target before merge.
- When authorized to proceed, mark ready after checks. Keep a requested draft private or in draft status as specified. Read unresolved feedback before waiting. Resolve each material objection with evidence. Submit authorized reviews so they do not remain pending.
- For pending checks or reviews in T3, use `watch_pull_request` and follow the event instructions. On wake re-read the current head, base, checks and feedback. Do not restart an existing watch. End the watch at handback.
- Investigate failed checks from logs. Distinguish a code defect, a baseline failure and a transient failure. Fix or report with evidence. Get fresh checks for changed inputs.
- A test that fails without a cause in the change is a flake. In a repository Yarden controls, start an Opus subagent for it at once, in its own worktree and pull request, unless one already works on it. Give it the test, the run, the UTC time and the log. It reproduces the failure, fixes the cause and looks for other tests with the same cause. A retry, a longer timeout or a skipped test is not a fix. Do not rerun until it is green. Elsewhere, follow the repository’s rule or report the flake with that evidence.
- Treat optional bots as advisory. Answer and resolve their threads before merge. Allow at most ten minutes for an optional final review where applicable. Required checks and required reviews still apply.

## Integrate and verify

Merge only the reviewed head using an expected revision when supported. Read its full SHA in a call before the merge (`git rev-parse`, `headRefOid`), and never complete a short one. Check the host’s actual result after queueing, squash or rebase. Compare integrated content with the tested candidate. Recheck differences. Start follow-up work from the updated base after merge.

For releases, pin artifacts to the verified source. Separate untrusted builds from privileged publication. Publish rolling releases only from the authorized default branch. Pin required consumer checks and exercise changing external inputs separately.

Check the published artifact, deployed version, running consumer and original user action separately. If a step stalls, identify the first missing observation. A lost response calls for a status check before repeating the action.
