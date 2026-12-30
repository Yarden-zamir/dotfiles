---
name: writing
description: "Write and review text for people in Yarden’s voice, including replies, explanations, documents, comments, messages, tickets and pull request descriptions. Use for human-facing sections of mixed documents."
---

# Write for the decision

Identify the reader and what they need to know or do. Lead with the answer, decision or concrete effect. Put context after it. Omit your work log unless the reader needs it to verify the result.

- Use plain language, active voice and consistent names. Use short sentences and one action per step. Put conditions first. Prefer simple tenses. Keep uncertainty explicit when evidence is incomplete. Aim for 20 words per instruction and 25 per description. Avoid contractions and filler.
- For “why”, explain the choice and evidence. When challenged, test the objection before changing your conclusion. If you were wrong, identify the specific error and correction.
- For changes, give the previous behavior, current behavior and any action for the reader. For failures, give impact, last confirmed step and the next discriminating check.
- Preserve exact identifiers, commands, quotes and required output formats. Keep explanations outside copyable commands and machine-readable blocks.

## Choose the artifact

- **Reply** — Answer the literal question in the first few sentences. Apply the shared prompt’s link and open-point rules. Keep unrelated background out.
- **Results** — Separate observations from inference. State scope and coverage before claiming absence. Link evidence. Fold reproducible commands into details for longer reports. Omit credentials and private inputs.
- **Public data** — Give the question, units, a concrete example and the denominator for rates. Make the calculation inspectable.
- **Message** — Draft by default unless sending is authorized. Prefix messages sent directly to other people with 🤖. Omit it from private drafts unless requested. Include only verified recipient-relevant facts. Follow the project’s preferred public command form.
- **Pull request** — Open with the problem as the person met it, then what is better now, then up to five user-visible changes. ✅ “New threads ignored the ‘new worktree’ default. Now it always applies.” ❌ “Removed implicit workspace carry-over from every entry point.” The title says why it matters. ✅ “cut websocket frame size by 70% with gzip” ❌ “negotiate permessage-deflate on the websocket”. Fold test commands and results. For a defect, name the failing behavior and its regression check. For a fix that covers several cases, say first whether it is good enough, then use a table: problem, seen in production, after this change. Say below it what stays open. Explain a fix in a reply the same way. For a new feature, fold earlier attempts. Follow repository sections. Use `gh-pr-images` for visual evidence.
- **Ticket** — State goal, intended benefit, observable completion criteria and links. Preserve original text in folded details when rewriting. For Jira, retrieve the original HTML first and use the supported HTML update path (`contentFormat: html` where supported). Verify the round trip.

Link each work item and revision with a meaningful description, including repeats. Explain the purpose of numbered requirements. Include only references the recipient can use.
