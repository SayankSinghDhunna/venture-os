"""Read and update a project's CONTEXT.md."""
import re
from dataclasses import dataclass, field
from pathlib import Path

LATEST = re.compile(r"^- (\d{4}-\d{2}-\d{2}):\s*(.*)$")


@dataclass
class ProjectContext:
    slug: str
    name: str
    status: str = "active"
    next_steps: "list[str]" = field(default_factory=list)
    latest: "list[tuple[str, str]]" = field(default_factory=list)


def _sections(lines):
    current = None
    out = {}
    for line in lines:
        if line.startswith("## "):
            current = line[3:].strip().lower()
            out.setdefault(current, [])
        elif current is not None:
            out[current].append(line)
    return out


def parse_context(path: Path, slug: str) -> ProjectContext:
    try:
        lines = Path(path).read_text().splitlines()
    except OSError:
        return ProjectContext(slug=slug, name=slug, status="missing CONTEXT.md")
    name = next((l[2:].strip() for l in lines if l.startswith("# ")), slug)
    status = next((l.split(":", 1)[1].strip() for l in lines if l.lower().startswith("status:")), "active")
    secs = _sections(lines)
    nxt = [l[2:].strip() for l in secs.get("next steps", []) if l.startswith("- ") and l[2:].strip()]
    latest = [(m.group(1), m.group(2).strip()) for m in (LATEST.match(l) for l in secs.get("latest", [])) if m]
    return ProjectContext(slug=slug, name=name, status=status, next_steps=nxt, latest=latest)


def add_latest(path: Path, date: str, text: str) -> None:
    path = Path(path)
    lines = path.read_text().splitlines() if path.exists() else []
    entry = f"- {date}: {text}"
    idx = next((i for i, l in enumerate(lines) if l.strip().lower() == "## latest"), None)
    if idx is None:
        if lines and lines[-1].strip():
            lines.append("")
        lines += ["## Latest", entry]
    else:
        lines.insert(idx + 1, entry)
    path.write_text("\n".join(lines) + "\n")
