---
description: Add a project to your Venture OS HQ
argument-hint: "<project name> [--root /path/to/its/code]"
---
Add a project to the Venture OS HQ.

1. Take the project name from `$ARGUMENTS`. If it is empty, ask the user for the name and, if the code lives
   in another folder, its path.
2. Run: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/cli.py" new "<name>"` (add `--root "<path>"` if given).
3. If it fails because there is no HQ yet, offer to run `/venture-os:init` first.
4. Offer to fill in the new CONTEXT.md ("What it is", "Next steps") from what the user tells you or from the
   project's README.
