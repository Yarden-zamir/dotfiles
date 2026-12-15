---
name: riffle
description: Read or change the user's Riffle (formerly changelorg) feed, desk, shelf, notes, sources and profiles through the CLI. Use for work based on their Riffle items. Default to read access.
license: MIT
---

# Riffle

Use `riffle api` for the account on the server. The CLI's separate `sources` and `changes` commands use a local database. For a request based entirely on supplied data, skip sign-in.

Use the installed CLI or `uvx --from "$RIFFLE_CLI" riffle`. Set `RIFFLE_CLI` to the package spec from the project's Agent Access instructions or the local Riffle checkout path. Below, `riffle` means that command. For a different server, set `RIFFLE_SERVER` to its origin throughout.

## Decide what access the task needs

1. Run `riffle auth status`. On exit 0, check the account, origin and access. Reuse sufficient access. Keep read tasks read-only even with a write grant. Investigate connection or account errors before a new login.
2. Use read access for GET requests. Only request `--write` for required POST, PATCH or DELETE calls. This includes POST discovery and preview, even though neither saves a source. A read grant gets 403 on writes.
3. For missing, expired, revoked or insufficient access, start `riffle auth login --name "<agent> on <machine>"` in the background. Add `--write` only as above. Give the user the approval link and comparison code privately. Ask them to open it in their usual browser, check the code and scope, then approve. The CLI waits up to ten minutes. Verify success with `auth status`. On failure, report the safe error and stop.

Never ask for cookies, tokens, exports or console snippets. Leave the token in the CLI's credentials store. Never print or copy it. The user can revoke an agent from the site's GitHub account menu. For an explicit local revocation, `riffle auth logout` revokes this machine's grant for that server.

## Read the right set

Use `riffle api "<path>"`. Quote paths and URL-encode query values. Get profile names and enabled counts from `/profiles`. Keep its share tokens private. Use `/me` for identity and `/sources` for subscriptions, including disabled sources. The feed includes only enabled sources.

| Requested view | Query for an example window |
| --- | --- |
| Desk | `/changes?profile=<name>&since=10d&saved=false&limit=500` |
| Shelf | `/changes?profile=<name>&since=30d&saved=true&limit=500` |
| Entire profile, including cleared items | `/changes?profile=<name>&since=10d&include_dismissed=true&limit=500` |

Use the requested window. Omit `profile` for all profiles. Omit `saved` for both queues. Cleared items stay hidden unless `include_dismissed=true`. Match `id`, `source_name`, `source_profile`, `title`, `url` and `published_at`. Use `summary` or `content` for the story. Keep `note`, `saved` and `dismissed` private to the requested task.

The default limit is 100. Start complete reads with `limit=500`. A full page can hide more rows. `since` takes a duration like `24h` or an ISO timestamp. `until` takes an ISO timestamp. Fix both endpoints with explicit offsets before you split a window. Halve each full window and retain the filters. Both endpoints count, so deduplicate by change ID. If a single timestamp fills a page, narrow by `source_id` where possible. Report unresolved gaps and withhold exact totals or whole-set writes.

## Change only the requested data

Resolve the actual targets first. For deletions or bulk changes, verify the affected set and consequences against the authorized scope. Ask only if scope or authority remains unclear. Deleting a source also removes cached items and notes. Deleting a profile removes its sources, their items and its share.

- To shelve one item, use `riffle api -X PATCH "/changes/<id>" -d '{"saved":true}'`. Patch only intended fields. A dismissed item stays hidden until restored with `dismissed: false`. Clearing a note is a separate deletion.
- Use `POST /profiles` with `{"name":"<name>"}` to create a profile. Use `PATCH /profiles/<name>` to rename it. Use `POST /sources` for new subscriptions and `PATCH /sources/<id>` for edits. Match the plugin's configuration and target profile.
- Share only on request. Anyone with the link can view and import enabled sources. `POST /shares` with `{"profile":"<name>"}` returns a new or existing token for `<origin>/share/<token>`. To revoke, match the profile's `share_token` and use `DELETE /shares/<token>`. Disclose links only to the intended audience.

Check the resulting state through the relevant read, including dismissed items when needed. If the outcome is uncertain, read before retrying. Report partial changes separately.
