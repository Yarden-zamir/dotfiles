---
name: agent-coordination
description: Coordinate T3 agents, delegate implementation, review a fixed revision, or hand a checkout back to its owner.
---

# Coordinate work

Check the current owner, checkout path, base revision and local changes before assigning work.
Give each domain one writer and one queue. A checkout also has only one writer.
Queue changes that touch the same files, even across domains.
Run independent investigations in parallel. Give independent writers separate checkouts.
Use the user's chosen models. Keep model assignments out of project rules.

## Brief

Give the writer the outcome, observed problem, hypotheses, checkout and exact write scope.
List required invariants, acceptance evidence, forbidden effects and delivery authorization.
Carry the user’s delivery scope into the brief. Name the owner of each delivery step and any explicit stopping point.
If a delegate hands back local work, the coordinator owns the remaining delivery and live verification.
Include the previous session ID, relevant user preferences and tools in use.
Tell each delegate to start only its final message with `FINAL REPORT`. Treat other output as interim.

## Review

Give reviewers a fixed revision and base, the expected behavior and the evidence to challenge.
Use independent adversarial review for authorization, distributed execution, irreversible changes, release integrity and established invariants.
Keep reviewers read-only. Ask for a reproducible failure or evidence tied to the affected code.
Record each material finding in its owning thread or issue. Report the fix and check, the reason to reject it,
or the remaining risk and owner. Recheck affected results after edits.

## Handback

As a delegate, start the final message with `FINAL REPORT`. Include the outcome, verified revision, changed surfaces,
checks, observations, environment, unverified boundaries and remaining risks.
State explicitly when you release ownership. Identify any uncommitted work.

The coordinator waits for release, then inspects the returned checkout, revision, status and diff before taking ownership.
A timeout or progress update does not transfer ownership. Resolve unexpected changes with the writer.
