---
name: specs
description: Keep a repo's specs true when code changes. Use when a repo has specs (a docs/specs or spec folder, or numbered requirements) and you change behavior that they describe, or when you write, review or update a spec.
---

# Specs

A change is not done until every spec that covers what you touched is verified true.

## Steps

1. Find the specs that cover the files and behavior you changed. Search by feature name, command name and requirement ids.
2. Read each claim in those sections against the new code. Run the behavior when a claim is about runtime output.
3. Patch stale claims in place. Do not rewrite the document.
4. Keep requirement numbers. If you must renumber, update every reference to the old numbers in the same change.
5. If the change adds behavior that no spec covers, offer to write a spec for it.
6. In your report, list the specs that you checked and the specs that you changed.

## Parallel agents

Two agents that add requirements at the same time can pick the same number. Before you add a requirement, read the latest number on the main branch, not in your checkout.
