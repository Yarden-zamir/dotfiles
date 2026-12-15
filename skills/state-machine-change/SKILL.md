---
name: state-machine-change
description: "Design, change or review stateful operations, retries, leases, queues and recovery. Use for transitions with persistent or externally visible effects."
---

# Reason about transitions

Name the operation, record owner and effect. Identify which facts come from durable state, the target and an in-flight request. Separate consent, accepted work, committed effects and observed success when they can diverge.

1. Inventory states from schemas, readers, writers and older records. Include partial writes, lost replies, expiry, cancellation and interrupted cleanup where reachable.
2. List actions from users, workers, timers, retries, restarts and deletion paths. Map each relevant state × action to preconditions, resulting state, external effects, response and recovery. Group equivalent cells only when the same invariant covers them. Explain unreachable combinations.
3. For concurrent writers, identify who wins, what prevents stale writes and what evidence identifies the same operation. Check a retry before and after each external effect. If a reply is lost, reconcile with the target or receipt before repeating it.
4. For unknown states, preserve the record, expose a diagnostic and stop unsafe effects. Follow existing compatibility policy. Keep independent records usable when isolation is possible.
5. Test the reported transition, every reachable user action, prevented actions, races, stale events and recovery. Use a controlled clock and local fixtures for interruption. Check persisted data, response and effect count at the caller. Inspect dashboards, status readers, cleanup and older consumers.

Give reviewers the transition table, evidence, uncovered cases and any unresolved invariant. In a review, return findings without changing the system.
