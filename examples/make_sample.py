#!/usr/bin/env python3
"""Rebuilds examples/sample-hq with made-up projects. Run from the repo root:
    python3 examples/make_sample.py
Uses its own config file, so your real Venture OS setup is untouched."""
import os
import shutil
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HQ = ROOT / "examples" / "sample-hq"
os.environ["VENTURE_OS_CONFIG"] = str(Path(tempfile.mkdtemp()) / "config.json")
sys.path.insert(0, str(ROOT / "scripts"))
import cli  # noqa: E402

PROJECTS = {
    "Lumen Notes": ("A note-taking app for students that turns lecture audio into flashcards.",
                    ["Fix sync bug on Android", "Ship flashcard export", "Write App Store screenshots copy"]),
    "Fig & Fern Bakery": ("Website and ordering for a neighbourhood bakery (client project).",
                          ["Add Sunday pre-orders", "Send invoice for December"]),
    "Side Quest API": ("A small paid API that returns trivia questions for game devs.",
                       ["Add rate limits", "Post launch thread"]),
}

HANDOFFS = [
    ("2026-12-01", "lumen-notes", "Set up Expo project and auth screens", "none"),
    ("2026-12-02", "fig-fern-bakery", "Built the menu page from the owner's photos", "Ask owner for Sunday hours"),
    ("2026-12-02", "side-quest-api", "First endpoint live on staging", "none"),
    ("2026-12-03", "lumen-notes", "Audio upload works, transcripts 2x faster", "Try it with a real lecture recording"),
    ("2026-12-04", "side-quest-api", "Wrote pricing page: free 1k calls, then $9/month", "Approve the pricing"),
    ("2026-12-05", "fig-fern-bakery", "Checkout with cash on pickup", "none"),
    ("2026-12-05", "lumen-notes", "Flashcards generated from transcripts", "Pick the card design (3 options in /designs)"),
    ("2026-12-06", "side-quest-api", "Docs site published", "Share the docs link in two Discords"),
]


def main():
    if HQ.exists():
        shutil.rmtree(HQ)
    cli.main(["init", "--path", str(HQ)])
    for name, (what, steps) in PROJECTS.items():
        cli.main(["new", name])
        ctx = HQ / "projects" / cli.slugify(name) / "CONTEXT.md"
        text = ctx.read_text()
        text = text.replace("One or two lines: what this project is and who it's for.", what)
        text = text.replace("## Next steps\n", "## Next steps\n" + "".join(f"- {s}\n" for s in steps))
        text = text.replace(str(HQ) + "/", "")
        text = "\n".join(l for l in text.splitlines() if "Project added to Venture OS" not in l) + "\n"
        ctx.write_text(text)
    for date, slug, what, nxt in HANDOFFS:
        cli.main(["handoff", "--project", slug, "--what", what, "--next", nxt, "--date", date])
    cli.main(["refresh"])
    cli.main(["done", "Sunday hours"])
    cli.main(["handoff", "--project", "fig-fern-bakery", "--what", "Sunday pre-orders added",
              "--next", "none", "--date", "2026-12-06"])
    cli.main(["refresh"])


if __name__ == "__main__":
    main()
