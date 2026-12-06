#!/usr/bin/env python3
"""Venture OS command line. Called by the plugin's slash commands:

  cli.py init [--path DIR]
  cli.py new NAME [--root DIR]
  cli.py handoff --project SLUG --what TEXT --next TEXT [--date YYYY-MM-DD]
  cli.py refresh
  cli.py done TEXT
"""
import argparse
import datetime as dt
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import vos_config as vc  # noqa: E402
import inbox  # noqa: E402
import context  # noqa: E402
import dashboard  # noqa: E402

TEMPLATES = Path(__file__).resolve().parent.parent / "templates"
START, END = "<!-- venture-os:start -->", "<!-- venture-os:end -->"


class UserError(Exception):
    pass


def today() -> str:
    return dt.date.today().isoformat()


def slugify(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def require_hq(cfg: dict) -> Path:
    hq = cfg.get("hq")
    if not hq or not Path(hq).is_dir():
        raise UserError("No Venture OS HQ yet. Run /venture-os:init in the folder you want as your HQ.")
    return Path(hq)


def cmd_init(path: Path) -> None:
    path = path.resolve()
    (path / "projects").mkdir(parents=True, exist_ok=True)
    rules = (TEMPLATES / "CLAUDE.md").read_text()
    claude_md = path / "CLAUDE.md"
    if not claude_md.exists():
        claude_md.write_text("# HQ\n\n" + rules)
    elif START not in claude_md.read_text():
        with claude_md.open("a") as f:
            f.write("\n" + rules)
    inbox = path / "inbox.md"
    if not inbox.exists():
        inbox.write_text((TEMPLATES / "inbox.md").read_text())
    cfg = vc.load_config()
    cfg["hq"] = str(path)
    vc.save_config(cfg)
    print(f"Venture OS HQ ready at {path}")
    print("Next: /venture-os:new <project name> for each project.")


def cmd_new(name: str, root: "Path | None") -> Path:
    cfg = vc.load_config()
    hq = require_hq(cfg)
    slug = slugify(name)
    if not slug:
        raise UserError("Project name needs at least one letter or number.")
    if slug in cfg["projects"] or (hq / "projects" / slug).exists():
        raise UserError(f"A project called '{slug}' already exists.")
    folder = hq / "projects" / slug
    folder.mkdir(parents=True)
    root_path = root.resolve() if root else folder
    ctx = folder / "CONTEXT.md"
    ctx.write_text((TEMPLATES / "CONTEXT.md").read_text()
                   .replace("{name}", name.strip()).replace("{root}", str(root_path))
                   .replace("{date}", today()))
    cfg["projects"][slug] = {"name": name.strip(), "root": str(root_path)}
    vc.save_config(cfg)
    print(f"Added {name.strip()} ({slug}). Context file: {ctx}")
    return ctx


def cmd_handoff(project: str, what: str, nxt: str, date: "str | None") -> None:
    cfg = vc.load_config()
    hq = require_hq(cfg)
    if project not in cfg["projects"]:
        known = ", ".join(sorted(cfg["projects"])) or "none yet"
        raise UserError(f"Unknown project '{project}'. Known projects: {known}")
    date = date or today()
    what, nxt = inbox.clean(what), inbox.clean(nxt) or "none"
    if not what:
        raise UserError("Say what changed (--what).")
    item = inbox.InboxItem(date, project, what, nxt)
    entry = what if not item.waiting else f"{what.rstrip('.')}. Next: {nxt}"
    context.add_latest(hq / "projects" / project / "CONTEXT.md", date, entry)
    inbox.append(hq, item)
    print(f"Handoff saved: {inbox.format_line(item)}")


def _split_inbox(path: Path):
    """Header lines (kept) and item lines (moved) of inbox.md."""
    head, items = [], []
    for line in path.read_text().splitlines() if path.exists() else []:
        (items if inbox.parse_line(line) else head).append(line)
    return head, items


def cmd_refresh() -> Path:
    cfg = vc.load_config()
    hq = require_hq(cfg)
    head, items = _split_inbox(hq / "inbox.md")
    if items:
        archive = hq / "inbox-archive.md"
        text = archive.read_text() if archive.exists() else "# Inbox archive\n\n"
        if not text.endswith("\n"):
            text += "\n"
        archive.write_text(text + "\n".join(items) + "\n")
        (hq / "inbox.md").write_text("\n".join(head).rstrip("\n") + "\n\n")
    out = dashboard.build(hq, cfg)
    print(f"Moved {len(items)} inbox line(s) to the archive. Dashboard: {out}")
    return out


def cmd_done(match: str) -> int:
    cfg = vc.load_config()
    hq = require_hq(cfg)
    needle, count = match.strip().lower(), 0
    for name in ("inbox-archive.md", "inbox.md"):
        path = hq / name
        if not path.exists() or not needle:
            continue
        lines = path.read_text().splitlines()
        for n, line in enumerate(lines):
            item = inbox.parse_line(line)
            if item and item.waiting and needle in line.lower():
                item.done = True
                lines[n] = inbox.format_line(item)
                count += 1
        path.write_text("\n".join(lines) + "\n")
    if not count:
        raise UserError(f"no open item matches '{match}'.")
    dashboard.build(hq, cfg)
    print(f"Marked {count} item(s) done. Dashboard updated.")
    return count


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="venture-os")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("init")
    s.add_argument("--path", default=".")
    s = sub.add_parser("new")
    s.add_argument("name")
    s.add_argument("--root")
    s = sub.add_parser("handoff")
    s.add_argument("--project", required=True)
    s.add_argument("--what", required=True)
    s.add_argument("--next", required=True)
    s.add_argument("--date")
    sub.add_parser("refresh")
    s = sub.add_parser("done")
    s.add_argument("match")
    return p


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)
    try:
        if args.cmd == "init":
            cmd_init(Path(args.path))
        elif args.cmd == "new":
            cmd_new(args.name, Path(args.root) if args.root else None)
        elif args.cmd == "handoff":
            cmd_handoff(args.project, args.what, args.next, args.date)
        elif args.cmd == "refresh":
            cmd_refresh()
        elif args.cmd == "done":
            cmd_done(args.match)
    except UserError as e:
        print(str(e), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
