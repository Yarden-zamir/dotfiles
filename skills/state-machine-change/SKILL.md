---
name: state-machine-change
description: Checklist for changes to state machines - operations, running states, retries, queues, leases, status fields and the records they write. Use before you design, change or review code that moves a record from one state to another.
---

# State-machine changes

## Steps

1. List every state the records can hold. Include leftovers from failed, cancelled and partial runs, and records that older code versions wrote.
2. List every action that changes those records: user actions, background loops, retries, delete and detach paths, timeouts and restarts.
3. Make a table of state × action. For each cell, write the expected result.
4. Test each user action against each reachable state, not only the happy path.
5. Find every other reader and writer of those records (other use cases, status code, dashboards, cleanup jobs). Check that each one handles the new states.
6. Fail fast on a state that the code does not expect. Do not skip it silently.

## Review

Give the state × action table to the reviewer with the diff. In the past, a state-machine change shipped with 5 bugs that a reviewer found only after merge.
