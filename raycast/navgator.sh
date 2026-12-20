#!/bin/bash

# Required parameters:
# @raycast.schemaVersion 1
# @raycast.title Open Navgator
# @raycast.mode silent
# @raycast.packageName Navigation
#
# Documentation:
# @raycast.description Open the project action launcher in Ghostty
# @raycast.author Yarden
# @raycast.authorURL https://github.com/yarden-zamir

set -euo pipefail

# Raycast runs this file in place: $DOTFILES/raycast. Repos sit next to the dotfiles container.
repos=$(cd "$(dirname "$0")/../../.." && pwd -P)
NAVGATOR_BIN="$repos/navgator/main/target/release/navgator"

if [[ ! -x "$NAVGATOR_BIN" ]]; then
    echo "Navgator release binary not found: $NAVGATOR_BIN" >&2
    exit 1
fi

/usr/bin/open -na "/Applications/Ghostty.app" --args \
    --config-default-files=false \
    --font-size=28 \
    --maximize=true \
    --background-opacity=0.9 \
    --background-blur=true \
    --window-save-state=never \
    --macos-titlebar-style=hidden \
    --confirm-close-surface=false \
    -e "$NAVGATOR_BIN" \
    --config-entry 'ui.theme="dark"' \
    --config-entry 'actions.picker=["open-t3","open-vs-code","open-intellij","open-rider","open-github-desktop","open-repo-online","open-finder"]' \
    --config-entry 'keybindings.navigator.enter="actions"'
