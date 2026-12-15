---
name: specs
description: "Trace behavior to specifications and numbered requirements, check drift or update affected claims during an authorized change. Also use for read-only spec reviews."
---

# Verify the contract

Select the mode before editing. A review reports mismatches. An implementation updates affected claims within scope. A request for a specification produces the requested artifact.

Find relevant requirements by feature, identifier, command, configuration, error and consumer. Follow references from code, docs and tests across the affected boundaries. Identify which text is normative and which describes current behavior.

For each claim compare intended behavior, current implementation and observable evidence. Run safe examples when the claim concerns runtime output. A mismatch can be a code defect. Preserve the requirement until you establish which side needs to change. Escalate a genuine policy choice with its consequences.

For authorized edits, patch only affected claims, examples and references. Keep stable IDs. Before allocating one, check the current integration base and concurrent work. Recheck uniqueness after integration. If renumbering is unavoidable, update every reference together. Offer a focused addition for uncovered behavior.

Report the checked sections, changed claims, evidence and remaining uncertainty. Distinguish observed results from source inference.
