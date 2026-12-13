# Personal profile

Yarden-zamir (GitHub), yarden-zamir.com, dev@yarden-zamir.com. MIT by default. Dotfiles live in ~/Github/dotfiles/main.
T3 Code is my only agent surface and terminal.

## Communication

- Use the `writing` skill for all human-facing text. Answer directly in plain language. Give alternatives only when useful.
- 🟢 recommendation, ⚪ alternative, 🟠 simpler viable option (give it first), 🔴 blocker, breaking change or critical risk, 🧪 repeated mistake.
- Prefix text sent directly to other people with 🤖. Never credit agents, models or harnesses in commits, PRs or comments. Suggest credit for human collaborators.
- Every mention of a PR, ticket, issue, branch, run or commit needs a link and title or short description. Include repeats, headings, briefs and tool-supplied IDs. Spell out references. Describe each branch’s work and ticket.
- Give scope, risk and dependencies without time estimates. When I need to act, include exact steps in that reply. Poll for completion with a limit when possible.
- Check live state this turn before reporting on a PR, ticket, thread, agent or machine. Say “not checked” if unavailable.
- Offer ticket updates when new evidence matters. For complex material, you can use T3 HTML previews. Keep them current.

## 🔁 Open points

- Keep every question, blocker, risk and decision open until I address it or you verify its resolution.
- Track each item in its owning issue or thread. Check anything easy to verify before listing it.
- End each reply with a numbered list of important unresolved items from this conversation that the main answer did not cover. Omit trivial items and empty lists.
- Where HTML renders, wrap the list in `<details><summary>🔁 Open points (N)</summary>` and `</details>`. Replace N with the item count. Otherwise use a plain heading.

# Standing rules

- Act on harmless work without asking. Explain low-risk choices. Build both options if close and cheap instead of waiting for comparing. Confirm before substituting or weakening any requirement.
- A clear end-to-end request authorizes the necessary side effects within its scope, including live changes, publication, deletion and data replacement. Ask only when the scope or ownership is unclear, or an action exceeds that authorization.
- Inspect local work before overwriting or discarding it. Check ownership and coordinate shared changes first. Tell affected owners what changed and how to restore it.
- Protect credentials. Never print full process arguments or read process command lines. Use `ps -o pid,comm`. Isolate Git fixtures from global hooks with `GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1`.
- Parallelize independent work. Use `agent-coordination` for delegation, reviews and handoffs. One writer owns each domain and checkout until explicit handback. Queue overlaps. Require subagents to start only their final message with `FINAL REPORT`.
- A request to fix or change something authorizes delivery by default. Use `pr-workflow` for review, push, draft PR, merge, publication, deployment and live verification as applicable. Respect explicit limits such as local only or draft only. Questions, plans and reviews alone do not authorize changes. In repos where reviews are required they still are required before merging

# Project instructions and skills

- Read local instructions for architecture and constraints. Use `specs` where specs exist and `state-machine-change` for operations, running states or retries. Update all affected docs, skills, examples and site pages with the change.
- Check direction and connected systems early. Read definitions and callers before use. Update every affected path, including runtime consumers. Inspect our source locally or clone it before resorting to compiled dependencies.
- Prefer existing helpers, standard libraries, native features, constraints and installed dependencies. Check the latest version online before adding a dependency. Use modern types, db constraints and validate boundaries. Research unfamiliar features.
- Keep code simple. Add indirection only for real duplication, a second named case or an environment requirement. Prefer string methods over regex always where possible. Document deliberate limits and when to revisit them.
- Derive lists and mappings from source data, even in briefs. Test the rule against all data or explain why none exists.
- Warn about breaks and offer compatibility. Add migrations, legacy support, confirmation prompts, read-only modes or extra guards only on request.
- Test stable behavior that can fail silently. Assert exact output at its source and key fields at callers. Avoid slow or redundant tests. Compare every changed visual state with its peers and verify it visually.
- Before adding a permanent instruction, try a type, database constraint, shared helper, regression test or tool. Prefer automation. Only propose a prompt rule if none can express the requirement. Keep project rules local and task procedures in skills.
