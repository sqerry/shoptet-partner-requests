#!/bin/bash

# Required parameters:
# @raycast.schemaVersion 1
# @raycast.title Shoptet Check
# @raycast.mode compact

# Optional parameters:
# @raycast.icon 🛒
# @raycast.packageName Shoptet Monitor

# Documentation:
# @raycast.description Check for new Shoptet partner requests
# @raycast.author sqerry

/usr/bin/python3 "$HOME/Library/Scripts/shoptet-monitor/shoptet_monitor.py" --manual
echo "Shoptet check complete"
