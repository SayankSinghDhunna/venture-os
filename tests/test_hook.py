import json
import os
import subprocess
import sys
import unittest

from helpers import ROOT, TempHQTest
import handoff_check as hc
import vos_config as vc

SCRIPT = ROOT / "scripts" / "handoff_check.py"


def tool(name, inp):
    return {"message": {"role": "assistant", "content": [{"type": "tool_use", "name": name, "input": inp}]}}


class HookTest(TempHQTest):
    def setUp(self):
        super().setUp()
        self.repo = self.tmp / "repo"
        self.repo.mkdir()
        vc.save_config({"hq": str(self.tmp / "hq"),
                        "projects": {"lumen-notes": {"name": "Lumen Notes", "root": str(self.repo)}}})

    def transcript(self, *entries):
        path = self.tmp / "t.jsonl"
        path.write_text("\n".join(json.dumps(e) for e in entries) + "\n")
        return str(path)

    def stdin(self, transcript, cwd=None, active=False):
        return {"transcript_path": transcript, "cwd": str(cwd or self.repo), "stop_hook_active": active}

    def test_edit_without_handoff_blocks(self):
        t = self.transcript(tool("Edit", {"file_path": "a.py"}))
        out = hc.main(self.stdin(t))
        self.assertEqual(out["decision"], "block")
        self.assertIn("Lumen Notes", out["reason"])
        self.assertIn("/venture-os:handoff", out["reason"])

    def test_edit_then_handoff_passes(self):
        t = self.transcript(tool("Write", {"file_path": "a.py"}),
                            tool("Bash", {"command": "python3 /x/scripts/cli.py handoff --project lumen-notes"}))
        self.assertIsNone(hc.main(self.stdin(t)))

    def test_handoff_then_more_edits_blocks(self):
        t = self.transcript(tool("Bash", {"command": "python3 cli.py handoff --project a"}),
                            tool("Edit", {"file_path": "b.py"}))
        self.assertIsNotNone(hc.main(self.stdin(t)))

    def test_no_edits_passes(self):
        t = self.transcript(tool("Read", {"file_path": "a.py"}))
        self.assertIsNone(hc.main(self.stdin(t)))

    def test_stop_hook_active_passes(self):
        t = self.transcript(tool("Edit", {"file_path": "a.py"}))
        self.assertIsNone(hc.main(self.stdin(t, active=True)))

    def test_cwd_outside_projects_passes(self):
        t = self.transcript(tool("Edit", {"file_path": "a.py"}))
        self.assertIsNone(hc.main(self.stdin(t, cwd=self.tmp)))

    def test_missing_config_passes(self):
        os.environ["VENTURE_OS_CONFIG"] = str(self.tmp / "nope.json")
        t = self.transcript(tool("Edit", {"file_path": "a.py"}))
        self.assertIsNone(hc.main(self.stdin(t)))

    def test_missing_transcript_passes(self):
        self.assertIsNone(hc.main(self.stdin(str(self.tmp / "missing.jsonl"))))

    def test_malformed_stdin_exits_zero(self):
        r = subprocess.run([sys.executable, str(SCRIPT)], input="not json", capture_output=True, text=True)
        self.assertEqual(r.returncode, 0)
        self.assertEqual(r.stdout, "")

    def test_script_prints_block_json(self):
        t = self.transcript(tool("Edit", {"file_path": "a.py"}))
        r = subprocess.run([sys.executable, str(SCRIPT)], input=json.dumps(self.stdin(t)),
                           capture_output=True, text=True, env=os.environ.copy())
        self.assertEqual(r.returncode, 0)
        self.assertEqual(json.loads(r.stdout)["decision"], "block")


if __name__ == "__main__":
    unittest.main()
