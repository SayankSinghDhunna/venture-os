---
name: handoff
description: Use when a task in a Venture OS project is finished, when stopping halfway, or when the Venture OS Stop hook says a handoff is missing. Writes a dated "Latest" entry in the project's CONTEXT.md and one line in the HQ inbox so the next chat, and the user, can pick up where this one left off.
---

# Venture OS handoff

Files are the memory: the next chat knows only what is written down. A handoff is short and factual.

1. **Project.** The one this chat worked in. `~/.venture-os/config.json` maps project folders to slugs.
   If the chat touched two projects, write one handoff for each.
2. **What changed.** One line, 20 words or fewer, plain words, facts only ("Login page done, tests pass").
3. **Next.** The single thing the user must do or decide now ("Approve the pricing"), or `none`.
   Never list your own next steps here; those go under "Next steps" in CONTEXT.md.
4. **Run:**
   `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/cli.py" handoff --project <slug> --what "<what>" --next "<next>"`
5. **Context.** If the chat made a decision or learned where something lives, add it under "Decisions" or
   "Where things live" in `projects/<slug>/CONTEXT.md`. Update "Next steps" if they changed.
6. Tell the user the saved line in one sentence.

If the edits were trivial (a typo, a formatting fix), skip the handoff and say so in one line.
