---
name: agent-coordination
description: "Assign independent work in T3, review a fixed change, coordinate ownership or resume after handback. Use when multiple agents or checkouts need coordination."
---

# Coordinate ownership and evidence

Decide whether parallel work reduces uncertainty or elapsed work. For one small edit, keep one owner. Split independent investigations from implementation. Use one writer per domain and per checkout. Queue overlapping writes, including generated outputs and shared external resources.

## Assign

- Check the owner, target, path, current changes and intended base. Use separate prepared checkouts for independent code writers. In T3 use `delegate_task` with worktree isolation for those writers. Let T3 prepare the checkout. Use its capability discovery and model selection rules. Respect requested models and limits.
- A child loads the same global instructions, repository instructions and skills as you, whatever its provider. It sees nothing of this conversation. So a brief holds only what those files cannot know: the goal and its reason, the source of truth, decisions already made, findings with their paths, who edits nearby files, limits of this task, and the evidence you expect. Never include secrets.
- Leave out every standing rule, such as tool choice, test habits, commit style or the report format. If two briefs need the same sentence, move it into the file where agents already load it.
- Keep reviewers read-only. For review, identify the immutable candidate and base. Ask for observed behavior or source evidence, severity and the smallest reproduction. For a blind evaluation, supply the task and fixtures without the expected answer.
- Keep the task handle. Follow the returned continuation instructions. Respect reductions in scope and cancel unneeded work through the supported task control.

## Integrate

A progress update, timeout or unanswered question leaves ownership with the writer. Wait for explicit release. If interrupted, reconcile task state and files before reassigning.

At handback, include outcome, checkout, verified revision or draft paths, changes, checks, remaining risks and explicit release. Identify uncommitted work. The coordinator checks actual status and diff against the assignment before taking over.

Use independent review for changes to authority, distributed effects, irreversible work or release integrity or established invariants. Track each material objection with evidence, disposition and owner. Recheck changed inputs. Combine compatible changes, verify the integrated result and complete the remaining authorized delivery. Read-only review confers no publication authority.
