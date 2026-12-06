# HQ

<!-- venture-os:start -->
## Venture OS: how every chat here works

This folder is an HQ for several projects. Each project has `projects/<slug>/CONTEXT.md`
(what it is, where things live, decisions, next steps, and a dated "Latest" log). `inbox.md`
gets one line per finished task. `dashboard.html` shows it all; rebuild it with `/venture-os:refresh`.

1. **One project per chat.** Say which project in the first message, or open the chat in its folder.
   Read that project's `CONTEXT.md` before starting.
2. **One chat per task.** Start a new chat for the next task instead of growing one long chat.
3. **Files are the memory.** After every task that changed files, or when stopping halfway, run
   `/venture-os:handoff`. It adds a dated line to the project's "Latest" and one line to `inbox.md`:
   `date · project · what changed · next task for you`. A Stop hook reminds you if you forget.
4. **Ask before anything public.** Never post, publish, send or spend money without the owner's OK
   for that specific item.
<!-- venture-os:end -->
