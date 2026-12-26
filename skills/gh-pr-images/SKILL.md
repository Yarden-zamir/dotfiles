---
name: gh-pr-images
description: "Prepare, attach or verify visual evidence for GitHub pull requests, issues and comments. Use for UI, chart, diagram and terminal changes, including private drafts."
---

# Show the changed state

Identify the intended audience, repository, revision and destination. Prepare images privately for drafts. Upload only within authorized publication. Include images in the description of a visual pull request.

1. Capture the changed behavior with representative synthetic data. Use light mode. Add dark mode when the change affects it, including shared styles. Check at relevant viewport sizes and preserve enough context to identify the state. Use genuine CLI output for terminal changes.
2. Follow the host’s capture rules. In T3 use preview tools for requested browser work, starting with `preview_status`. For other verification use available project tests or approved local fixtures. Separate missing browser dependencies from application failures. Keep machine setup, login and elevated changes within their own authority.
3. Inspect the actual images and alt text. Exclude personal data, work titles, private URLs, logs with sensitive values and unrelated tabs. Keep captures outside tracked paths unless the repo explicitly stores them.
4. Use T3’s pull request tools when supplied. Check attachment support and current body first. If the available path cannot attach, retain the private files and report the exact gap. Where GitHub CLI is the authorized interface, check the specific command’s `--help` for `--attach` support. Use a matching local Markdown path and meaningful alt text.

```md
![Settings with the saved preference](./settings.png)
```

For a supported CLI command run in the image directory, the matching argument is `--attach './settings.png#Settings with the saved preference'` alongside `--body-file body.md`.

After success, failure or timeout, re-read the destination. A partial upload can still publish a body. Confirm each attachment resolves for the intended audience and that other edits survived. Repair only missing evidence. Avoid duplicate posts.
