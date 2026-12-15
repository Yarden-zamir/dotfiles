---
name: writing-for-agents
description: "Write or review instructions an AI agent will follow, including prompts, skills, AGENTS.md, automation instructions and delegation briefs. Use for the agent-directed parts of mixed documents. Exclude explanations about AI written for people."
---

# Write for the decision an agent must make

Start with the task the agent will receive. What would a competent agent do with the context it already has? Identify the decision that could go wrong and the information that would change it. Cut advice that changes no decision.

## Put the rule where it works

- Keep judgment that transfers across tasks in the base prompt. Keep repository constraints beside the code and reusable procedures in skills. Put facts specific to one assignment in its brief.
- Trace generated instructions to their source and check every consumer. Preserve shared contracts. Enforce deterministic constraints in code, schemas or tests when in scope.
- Make the trigger easy to recognize from the request. Name a nearby exclusion if confusion is likely. Keep essential choices in the main text. Link occasional detail only when the reader can access it.

## Write the decision

- State the outcome, constraints and evidence of success. Specify a method when the user requires it or correctness depends on it. Leave routine choices to the executing agent.
- Put conditions next to the actions they govern. When rules overlap, say which applies and why. Preserve explicit limits and distinguish defaults from requirements. Do not turn a single incident into a universal gate.
- Carry the authorized scope forward. A tool or example shows what is possible. The request determines what the agent may do. Distinguish advice, drafts and execution when their effects differ.
- For uncertain outcomes, identify what to inspect, when to retry and when to stop. Distinguish missing evidence from a confirmed failure. Make the next step possible with the recipient’s actual tools and context.
- Preserve literal identifiers, placeholders and output contracts. Keep human commentary outside machine-readable output. In mixed documents, separate the explanation for people from the instructions the agent follows.

## Test the decision

Choose a realistic request and the nearest case where the correct action changes. For example, a reviewer asked for private feedback leaves a pending comment unpublished. A reviewer asked to submit that comment checks whether it already posted before retrying a timed-out submission.

For consequential or reusable instructions, try the cases with a fresh reader when feasible. Give the request and fixtures without the expected verdict. Use synthetic inputs and simulated side effects. Compare actions, omissions and evidence against the intended result. When evaluating a rewrite, hold the task and context constant. Report ties and untested cases. Revise the rule that caused a failure.
