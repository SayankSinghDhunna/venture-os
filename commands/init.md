---
description: Set up a Venture OS HQ (rules file, inbox, projects folder) in this folder or a path you give
argument-hint: "[path, default: current folder]"
---
Set up a Venture OS HQ.

1. If `$ARGUMENTS` is empty, use the current working folder. Otherwise use that path.
2. Run: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/cli.py" init --path "<folder>"`
3. Tell the user, in two or three short lines: the HQ is ready, existing files were kept, and the next step is
   `/venture-os:new <project name>` for each project they run (add `--root <path>` when the project's code lives in
   another folder, so the handoff reminder works there too).
