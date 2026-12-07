---
name: start
description: Use at the start of work in a Venture OS project, or when the user asks "where were we", "what's next" or "what's waiting on me". Loads the project's CONTEXT.md and open "waiting on you" items so the chat picks up where the last one stopped.
---

# Venture OS start

Usually the SessionStart hook has already put the project's CONTEXT.md and its open items into this chat.
If it hasn't (the chat opened outside the project folder, or the user names another project):

1. Find the project: the one the user names, or the one whose folder this chat is in
   (`~/.venture-os/config.json` maps folders to slugs). If unclear, list the projects and ask.
2. Read `<hq>/projects/<slug>/CONTEXT.md`.
3. Read open items: lines in `<hq>/inbox.md` and `<hq>/inbox-archive.md` for this project whose last field
   is not `none` and that don't start with `✓`.
4. Tell the user in 3 lines: where the project stands (latest entry), what is waiting on them, and what you
   suggest doing in this chat (from "Next steps").

One project per chat. When the task is done, write the handoff (`handoff` skill).
