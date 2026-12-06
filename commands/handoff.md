---
description: Write the handoff for this chat (a dated Latest entry plus one inbox line)
argument-hint: "[project slug, optional]"
---
Write the Venture OS handoff for the work done in this chat. Follow the `handoff` skill:

1. Work out the project: `$ARGUMENTS` if given, else the project whose folder this chat is in
   (`~/.venture-os/config.json` maps folders to project slugs). If unclear, ask.
2. Write **what** changed: one plain line, 20 words or fewer, facts only.
3. Write **next**: the one thing the user has to do or decide now, or `none`.
4. Run: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/cli.py" handoff --project <slug> --what "<what>" --next "<next>"`
5. Show the saved line to the user. If you also learned something future chats need (a decision, where a file
   lives), add it under the right heading in that project's CONTEXT.md.
