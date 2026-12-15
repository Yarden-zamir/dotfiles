---
name: dotfile-vault
description: "Use the dotfiles vault for authorized storage, rotation or scoped use of personal and work credentials. Distinguish encrypted storage from local synchronization."
license: MIT
---

# Keep the value out of the conversation

Use `$DOTFILES/bin/vault`. Choose the intended private overlay and category. Inspect key names with `vault list` or `vault list <category>` through that executable. Work and personal scopes stay separate. Noninteractive shells need explicit loading. Interactive zsh normally loads personal. A missing cache can make even a read trigger a broader sync. Check whether that effect is in scope before loading it.

- For a trusted consumer, prefer `"$DOTFILES/bin/vault" run <category> -- <command>` if the process may receive that category. For a single input, use `vault get` only in a direct pipe to an approved stdin consumer. Never emit values, shell dumps, generated files or raw responses.
- For an authorized update, verify the destination, expected identity and suitability without displaying the value. Use a scoped key name that other CLIs will not pick up automatically. Use the approved secret input mechanism and stdin for `vault set <category> <NAME>`. Use clipboard input only when explicitly designated for that value. Keep plaintext out of arguments, history, logs, Git and chat.
- The encrypted source is `secrets/<category>.enc.yaml` in the private overlay. Local generation writes `~/.config/secrets/<category>.zsh` with mode `0600`. A failed sync can follow a successful encrypted write. Compare file state before and after, then check the intended consumer without revealing the value. Changed ciphertext alone cannot confirm a working rotation.
- If local generation failed, identify its scope and repair only the authorized step. Preserve working access until replacement is verified. If delivery includes a commit, inspect existing edits and stage only the intended encrypted file in its owning overlay. Never include unrelated rotations.

Report the verified stage and any unresolved consumer or sync failure.
