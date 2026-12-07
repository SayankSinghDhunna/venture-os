#!/usr/bin/env python3
"""SessionStart hook: when a chat opens in a project folder, give Claude that project's
CONTEXT.md and what is waiting on the user. In the HQ itself, give an overview of every
project. Anywhere else, or on any problem, say nothing."""
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import vos_config as vc  # noqa: E402
import inbox  # noqa: E402
import context  # noqa: E402

MAX_CHARS = 6000


def _waiting(hq: Path, slug: "str | None" = None) -> "list[inbox.InboxItem]":
    items = inbox.read(hq / "inbox-archive.md") + inbox.read(hq / "inbox.md")
    return sorted((i for i in items if i.waiting and (slug is None or i.project == slug)), key=lambda i: i.date)


def _lines(items) -> str:
    return "\n".join(f"- {i.date} · {i.project} · {i.next}" for i in items) or "- nothing"


def project_context(hq: Path, slug: str, name: str) -> str:
    path = hq / "projects" / slug / "CONTEXT.md"
    try:
        text = path.read_text()
    except OSError:
        text = "(CONTEXT.md is missing)"
    if len(text) > MAX_CHARS:
        text = text[:MAX_CHARS] + f"\n[... trimmed; read the full file at {path}]"
    return (f"Venture OS: this chat is in the project **{name}** (`{slug}`). Its CONTEXT.md ({path}):\n\n"
            f"{text}\n\nWaiting on the user in this project:\n{_lines(_waiting(hq, slug))}\n\n"
            "When a task here is done, write the handoff (/venture-os:handoff).")


def hq_overview(hq: Path, cfg: dict) -> str:
    rows = []
    for slug in sorted(cfg["projects"]):
        pc = context.parse_context(hq / "projects" / slug / "CONTEXT.md", slug)
        last = f"{pc.latest[0][0]}: {pc.latest[0][1]}" if pc.latest else "no updates yet"
        rows.append(f"- {pc.name} (`{slug}`, {pc.status}): {last}")
    waiting = _waiting(hq)
    return (f"Venture OS: this chat is in the HQ ({hq}). Projects:\n" + ("\n".join(rows) or "- none yet") +
            f"\n\nWaiting on the user ({len(waiting)}):\n{_lines(waiting[:15])}\n\n"
            "Do one project per chat; /venture-os:refresh rebuilds the dashboard.")


def main(data: dict) -> "dict | None":
    try:
        cfg = vc.load_config()
        hq = cfg.get("hq")
        if not hq or not isinstance(data, dict):
            return None
        hq = Path(hq)
        cwd = os.path.realpath(data.get("cwd") or os.getcwd())
        slug = vc.project_for_path(cfg, cwd)
        if slug:
            text = project_context(hq, slug, cfg["projects"][slug].get("name", slug))
        elif cwd == os.path.realpath(hq):
            text = hq_overview(hq, cfg)
        else:
            return None
    except Exception:
        return None
    return {"hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": text}}


if __name__ == "__main__":
    try:
        result = main(json.load(sys.stdin))
    except Exception:
        result = None
    if result:
        print(json.dumps(result))
    sys.exit(0)
