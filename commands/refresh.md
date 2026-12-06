---
description: Move inbox lines to the archive and rebuild dashboard.html
---
Run: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/cli.py" refresh`

Then tell the user how many lines moved, list what is waiting on them (from the inbox lines whose last field is
not `none`), and give the dashboard path so they can open it in a browser.
