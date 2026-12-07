import json
import os
import subprocess
import sys
import unittest

from helpers import ROOT, TempHQTest
from test_init_new import run
import session_start as ss

SCRIPT = ROOT / "scripts" / "session_start.py"


class StartTest(TempHQTest):
    def setUp(self):
        super().setUp()
        self.hq = self.tmp / "hq"
        self.repo = self.tmp / "code" / "api"
        self.repo.mkdir(parents=True)
        run("init", "--path", str(self.hq))
        run("new", "Lumen Notes")
        run("new", "Side Quest API", "--root", str(self.repo))
        run("handoff", "--project", "side-quest-api", "--what", "Docs live", "--next", "Approve pricing",
            "--date", "2026-12-05")
        run("handoff", "--project", "lumen-notes", "--what", "Upload works", "--next", "Test on phone",
            "--date", "2026-12-06")

    def ctx(self, cwd):
        out = ss.main({"cwd": str(cwd), "source": "startup"})
        return out["hookSpecificOutput"]["additionalContext"] if out else None

    def test_project_folder_gets_its_context_and_waiting(self):
        text = self.ctx(self.repo / ".")
        self.assertIn("Side Quest API", text)
        self.assertIn("Docs live", text)
        self.assertIn("Approve pricing", text)
        self.assertNotIn("Test on phone", text)

    def test_output_shape(self):
        out = ss.main({"cwd": str(self.repo), "source": "startup"})
        self.assertEqual(out["hookSpecificOutput"]["hookEventName"], "SessionStart")

    def test_hq_folder_gets_overview(self):
        text = self.ctx(self.hq)
        self.assertIn("Lumen Notes", text)
        self.assertIn("Side Quest API", text)
        self.assertIn("Approve pricing", text)
        self.assertIn("Test on phone", text)

    def test_outside_returns_none(self):
        self.assertIsNone(self.ctx(self.tmp))

    def test_long_context_is_trimmed(self):
        ctx_file = self.hq / "projects" / "lumen-notes" / "CONTEXT.md"
        ctx_file.write_text("# Lumen Notes\n" + "x" * 50000)
        text = self.ctx(self.hq / "projects" / "lumen-notes")
        self.assertLess(len(text), ss.MAX_CHARS + 2000)
        self.assertIn("trimmed", text)

    def test_missing_config_returns_none(self):
        os.environ["VENTURE_OS_CONFIG"] = str(self.tmp / "nope.json")
        self.assertIsNone(self.ctx(self.repo))

    def test_malformed_stdin_exits_zero(self):
        r = subprocess.run([sys.executable, str(SCRIPT)], input="{{", capture_output=True, text=True)
        self.assertEqual((r.returncode, r.stdout), (0, ""))

    def test_script_prints_json(self):
        r = subprocess.run([sys.executable, str(SCRIPT)], input=json.dumps({"cwd": str(self.repo)}),
                           capture_output=True, text=True, env=os.environ.copy())
        self.assertIn("Side Quest API", json.loads(r.stdout)["hookSpecificOutput"]["additionalContext"])


if __name__ == "__main__":
    unittest.main()
