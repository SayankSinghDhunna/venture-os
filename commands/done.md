---
description: Tick off a "waiting on you" item
argument-hint: "<words from the item>"
---
Mark a "waiting on you" item as done.

1. If `$ARGUMENTS` is empty, ask which item (show the open ones from inbox.md and inbox-archive.md).
2. Run: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/cli.py" done "$ARGUMENTS"`
3. Confirm what was ticked off. If nothing matched, show the open items and ask again.
