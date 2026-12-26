#!/bin/bash

# Required parameters:
# @raycast.schemaVersion 1
# @raycast.title Open Navgator
# @raycast.mode silent
# @raycast.packageName Navigation
#
# Documentation:
# @raycast.description Show the navgator panel
# @raycast.author Yarden
# @raycast.authorURL https://github.com/yarden-zamir

set -euo pipefail

# A second start of the app shows the panel of the one that runs.
exec /usr/bin/open /Applications/Navgator.app
