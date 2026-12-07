<p align="center"><img src=".claude-plugin/icon.png" width="96" alt="Venture OS"></p>

# Venture OS

**Run many projects through many Claude Code chats without losing track.**

A Claude Code plugin that gives you one HQ folder, a handoff after every task (enforced by a hook),
an inbox of what each chat did, and a dashboard of what is waiting on you.

![Venture OS dashboard](assets/dashboard.png)

## The problem

You split work across many Claude chats to keep each one's context small. A week later you have
twenty chats across five projects, and nobody remembers what each one decided or what you still
have to do yourself. Claude starts every new chat from zero.

## How it works

- **Every project has a `CONTEXT.md`:** what it is, where things live, decisions, next steps, and a dated "Latest" log.
- **Every chat starts where the last one stopped.** When a chat opens in a project folder, a start hook hands Claude
  that project's `CONTEXT.md` and what is waiting on you. Open a chat in the HQ and it gets an overview of every project.
- **Every finished task ends with a handoff:** one dated line in the project's "Latest" and one line in `inbox.md`:
  `2026-12-06 · lumen-notes · Login screen done · Try it on your phone`
- **A stop hook makes sure it happens.** If a chat changed files in a project and is about to stop without
  a handoff, the hook asks Claude to write one first. It fires once and never blocks a chat on an error.
- **The dashboard** (`dashboard.html`, one static file) shows what is waiting on you, every project's
  next steps, and recent handoffs. No server, no account, nothing leaves your machine.

This started as the setup I use to run 25+ projects with Claude Code: 296 handoffs in the last 14 days.

## Install

In Claude Code:

```
/plugin marketplace add SayankSinghDhunna/venture-os
/plugin install venture-os@venture-os
```

Needs Python 3.9+ (already on macOS and most Linux machines). No other dependencies.

## Use it

| Command | What it does |
|---|---|
| `/venture-os:init [path]` | Turns a folder into your HQ: rules in `CLAUDE.md` (your own rules are kept), `inbox.md`, `projects/` |
| `/venture-os:new <name> [--root path]` | Adds a project. Use `--root` when its code lives in another folder, so the hook works there too |
| `/venture-os:handoff` | Writes the handoff for this chat (Claude fills in what changed and what's next for you) |
| `/venture-os:refresh` | Moves inbox lines to `inbox-archive.md` and rebuilds `dashboard.html` |
| `/venture-os:done <words>` | Ticks off a "waiting on you" item |

A typical day: open a chat in a project folder (Claude already knows where it stands), work, and the chat ends
with a handoff. In the morning,
run `/venture-os:refresh` in your HQ and open the dashboard.

## What's in your HQ

```
my-hq/
  CLAUDE.md            rules every chat follows (one project per chat, files are the memory, handoffs)
  inbox.md             one line per finished task, cleared by refresh
  inbox-archive.md     everything refresh moved
  dashboard.html       open in your browser
  projects/
    lumen-notes/CONTEXT.md
    fig-fern-bakery/CONTEXT.md
```

Settings live in `~/.venture-os/config.json` (where your HQ is and which folders belong to which project).
See [`examples/sample-hq`](examples/sample-hq) for a filled-in HQ with made-up projects.

## Develop

```
python3 -m unittest discover -s tests      # 52 tests, standard library only
python3 examples/make_sample.py            # rebuild the sample HQ
claude --plugin-dir .                      # try your changes in Claude Code
```

## What's inside

| Part | Kind | What it does |
|---|---|---|
| `start` | hook + skill | Loads the project's context when a chat opens |
| `handoff` | skill | Writes the "what changed / next for you" line when a task ends |
| handoff check | hook | Stops Claude once if files changed and no handoff was written |
| 5 commands | commands | `init`, `new`, `handoff`, `refresh`, `done` |

## Coming next

- **0.2:** `brief` (a ready-to-paste starter for a new chat), `weekly-review` (what shipped, what's stuck), `status`.

A team version: a shared dashboard for product teams, tasks from customer feedback, and every
teammate's Claude sessions reporting progress back. Star or watch the repo to hear when it's out.

## License

MIT. Made by [Sayank Singh Dhunna](https://github.com/SayankSinghDhunna).
