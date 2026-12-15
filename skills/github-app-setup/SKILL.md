---
name: github-app-setup
description: "Plan or carry out authorized GitHub App registration, login and webhook setup. Use when choosing between a GitHub App, an OAuth App and an existing provider integration."
license: MIT
---

# Establish the integration before registering

Read the consuming library, existing registrations, deployment configuration and effective callback URLs. Check the owner, environments, sign-in audience, installation audience, required events and who enforces access. Reuse a suitable existing app. Resolve material gaps before creating a registration or changing visibility.

## Choose a flow

- The [manifest flow](https://docs.github.com/en/apps/sharing-github-apps/registering-a-github-app-from-a-manifest) creates a GitHub App. Confirm library support and check the [conversion contract](https://docs.github.com/en/rest/apps/apps#create-a-github-app-from-a-manifest). If an OAuth App is required, use its documented setup.
- Distinguish who can install the app, who can authenticate and which actions local policy permits. Choose visibility from the intended audience. Test a representative allowed account and the expected refusal. Public registration requires scope for that audience.
- Derive [permissions](https://docs.github.com/en/apps/creating-github-apps/registering-a-github-app/choosing-permissions-for-a-github-app) from actual calls. Verify manifest field names against the current docs. For oauth2-proxy check `emails: read` and, for organization or team checks, `members: read` and organization installation. Verify the [user authorization flow](https://docs.github.com/en/apps/creating-github-apps/authenticating-with-a-github-app/generating-a-user-access-token-for-a-github-app) and any settings outside the manifest.

## Prepare and confirm

Check name availability, account or organization, callbacks, storage ownership and rollback. Separate preview and production. For Kitshn v3 read `kitshn.recipe.ts`, the selected app, actual host, workflow, environment and consuming service. Confirm how values reach each consumer and which other apps share the deployment. A repository-wide setting can reach more than one app.

Use supported registration tooling with a bounded wait and cancellation. Preflight protected destinations and existing names. Preserve GitHub’s owner confirmation. Keep callback data and credentials out of chat, logs, arguments and tracked files. Use only the material each consumer needs. A login-only integration generally requires no app private key at runtime.

After an interruption, check whether registration, installation, storage and rollout each completed. Preserve the existing app and working sign-ins. Recover missing configuration through supported settings within scope. Deleting an app can revoke existing users and requires separate consideration. Avoid repeating a one-time exchange or issuing duplicate registrations.

## Verify the user journey

Test the intended environment through the actual client. Check redirects, the callback, identity and the requested action. For installed web apps, exclude authentication and per-user identity routes from service worker interception and caching. An HTTP client alone misses this failure. For a webhook verify the intended delivery and handler effect. Report only non-sensitive identifiers, observed results and pending owner decisions.
