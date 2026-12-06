"""inbox.md lines: `YYYY-MM-DD · project · what changed · next task for you`.

A line starting with "✓ " is done. `none` in the last field means nothing is waiting.
"""
import re
from dataclasses import dataclass
from pathlib import Path

SEP = " · "
DONE = "✓ "
DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


@dataclass
class InboxItem:
    date: str
    project: str
    what: str
    next: str
    done: bool = False

    @property
    def waiting(self) -> bool:
        return not self.done and self.next.strip().lower() not in ("", "none", "nothing", "-")


def clean(text: str) -> str:
    text = text.replace("·", "-")
    return " ".join(text.split())


def format_line(item: InboxItem) -> str:
    line = SEP.join([item.date, clean(item.project), clean(item.what), clean(item.next)])
    return (DONE + line) if item.done else line


def parse_line(line: str) -> "InboxItem | None":
    line = line.strip()
    done = line.startswith(DONE)
    if done:
        line = line[len(DONE):]
    if line.startswith("- "):
        line = line[2:]
    parts = line.split(SEP)
    if len(parts) != 4 or not DATE.match(parts[0].strip()):
        return None
    return InboxItem(*(p.strip() for p in parts), done=done)


def read(path: Path) -> "list[InboxItem]":
    try:
        lines = path.read_text().splitlines()
    except OSError:
        return []
    return [i for i in (parse_line(l) for l in lines) if i]


def append(hq: Path, item: InboxItem) -> None:
    path = Path(hq) / "inbox.md"
    text = path.read_text() if path.exists() else ""
    if text and not text.endswith("\n"):
        text += "\n"
    path.write_text(text + format_line(item) + "\n")
