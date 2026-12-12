---
name: writing
description: How to write text for people - answers, explanations, PR descriptions, commit bodies, tickets, Slack and email drafts, reports, docs and code comments. Use before you write or edit any text that a person reads.
---

# Writing

## Style (rough ASD-STE100)

- Use at most about 20 words for each instruction sentence, and about 25 for each description sentence.
- Write steps as commands, one instruction for each sentence. Put the condition before the command.
- Use simple tenses only: no present perfect, no -ing verbs, no should, would, may or might.
- Use active voice. Use one word for one meaning. Do not use contractions.
- Keep articles and "that". Do not use filler words (simply, robust, seamlessly, leverage).
- Keep code and identifiers exact.
- Use plain words. Use technical terms only when the reader uses them too.

## Shapes

**Answer.** Answer the literal question first, in at most 3 sentences. Put detail after it.
Keep unresolved decisions in their owning thread or issue. Include relevant decisions and new blockers in the answer.
For other important unresolved items in scope, end with a numbered list under `<details><summary>🔁 Open points (N)</summary>`.
Use the actual count, close the details element and omit empty lists. Use a plain heading where HTML does not render.

**Explain a change.** Write the behavior before, the behavior after, and what the reader does differently. Put the mechanism last.

**PR description.**
- Frame new functionality as a new feature, even when it replaces an unreleased or rejected attempt. Put earlier attempts and differences in one folded `<details>` section.
- Why: at most 2 sentences.
- What changes: at most 5 one-fact bullets, in the user's words.
- How I tested: commands and results, folded in `<details>`.
- Fold long or rarely needed details (rule order, edge cases). Prune stale text and obvious caveats on each update.
- For a visual change, add images (see the `gh-pr-images` skill).

**Ticket.**
- State the goal and its "so that" reason directly. Do not open with "As a <persona>, I want".
- Frame new functionality as a new feature. Fold earlier attempts and long details in `<details>`.
- Keep it short: Goal, Done when, Links. Use the team's labels and fields.
- When you rewrite an existing ticket, keep the original text unchanged in a folded `<details>` section at the bottom (on Jira, fetch the original HTML first and update with `contentFormat: html`).

**Message to a person (Slack, email, PR comment).**
- Prepend 🤖 when the text does not go through the user.
- Write the shortest version that still works. The reader asks for more if needed.
- Do not include a claim that you did not verify.
- In shared commands, use the short `sde` CLI form, not raw kubectl or scripts.

**Report of results.**
- Mark each claim as verified (give the command or link) or inferred.
- Before a negative claim ("nothing failed"), confirm that the query finished. Say how many items you checked.
- Add a folded "How to reproduce" section with the exact commands.

**Public data pages.**
- Start with the question, the unit and a concrete example. For a rate or percentage, explain the denominator.
- Put the calculation in an expandable section.

## References

Link every mention of a PR, ticket, issue, branch, run or commit. Include a title or short description each time.
For a branch, describe its work and link its ticket if one exists.
When you link a numbered decision or requirement, explain what it means beside the link.
