#!/usr/bin/env python3
"""Stop hook: if this chat changed files in a Venture OS project and hasn't written a
handoff since, ask Claude to write one before stopping. Fires once per stop and never
breaks the session: any problem means "let it stop"."""
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import vos_config as vc  # noqa: E402

EDIT_TOOLS = ("Edit", "Write", "NotebookEdit", "MultiEdit")


def _is_handoff(name: str, inp: dict) -> bool:
    text = json.dumps(inp)
    return ("cli.py handoff" in text and name == "Bash") or "inbox.md" in text


def needs_handoff(transcript_path: str) -> bool:
    pending = False
    with open(transcript_path) as f:
        for line in f:
            try:
                msg = json.loads(line).get("message") or {}
            except (ValueError, AttributeError):
                continue
            content = msg.get("content")
            if msg.get("role") != "assistant" or not isinstance(content, list):
                continue
            for block in content:
                if not isinstance(block, dict) or block.get("type") != "tool_use":
                    continue
                name, inp = block.get("name"), block.get("input") or {}
                if _is_handoff(name, inp):
                    pending = False
                elif name in EDIT_TOOLS:
                    pending = True
    return pending


def main(data: dict) -> "dict | None":
    try:
        if not isinstance(data, dict) or data.get("stop_hook_active"):
            return None
        cfg = vc.load_config()
        slug = vc.project_for_path(cfg, data.get("cwd") or os.getcwd())
        if not slug or not needs_handoff(data["transcript_path"]):
            return None
        name = cfg["projects"][slug].get("name", slug)
    except Exception:
        return None
    return {
        "decision": "block",
        "reason": (
            f"Venture OS: you changed files in {name} but haven't written a handoff. "
            "Run /venture-os:handoff (one line on what changed and what's next for the user). "
            "If the edits were trivial, say so in one line and stop."
        ),
    }


if __name__ == "__main__":
    try:
        result = main(json.load(sys.stdin))
    except Exception:
        result = None
    if result:
        print(json.dumps(result))
    sys.exit(0)
