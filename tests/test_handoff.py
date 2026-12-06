import unittest

from helpers import TempHQTest
from test_init_new import run
import context
import inbox


class HandoffTest(TempHQTest):
    def setUp(self):
        super().setUp()
        self.hq = self.tmp / "hq"
        run("init", "--path", str(self.hq))
        run("new", "Lumen Notes")
        self.ctx = self.hq / "projects" / "lumen-notes" / "CONTEXT.md"

    def test_clean_strips_separator_and_newlines(self):
        self.assertEqual(inbox.clean("a · b\nc\r\n d"), "a - b c d")

    def test_line_roundtrip(self):
        item = inbox.InboxItem("2026-12-06", "lumen-notes", "Shipped search", "Review the PR", False)
        self.assertEqual(inbox.parse_line(inbox.format_line(item)), item)

    def test_parse_done_marker(self):
        item = inbox.parse_line("✓ 2026-12-06 · lumen-notes · Shipped · Review")
        self.assertTrue(item.done)
        self.assertEqual(item.project, "lumen-notes")

    def test_parse_bad_line_returns_none(self):
        self.assertIsNone(inbox.parse_line("# Inbox"))
        self.assertIsNone(inbox.parse_line("2026-12-06 · only three · parts"))
        self.assertIsNone(inbox.parse_line(""))

    def test_parse_context_reads_status_next_latest(self):
        self.ctx.write_text(
            "# Lumen Notes\n\nStatus: paused\n\n## Next steps\n- Ship search\n- Fix login\n\n"
            "## Latest\n- 2026-12-05: Two\n- 2026-12-01: One\n")
        pc = context.parse_context(self.ctx, "lumen-notes")
        self.assertEqual(pc.name, "Lumen Notes")
        self.assertEqual(pc.status, "paused")
        self.assertEqual(pc.next_steps, ["Ship search", "Fix login"])
        self.assertEqual(pc.latest[0], ("2026-12-05", "Two"))

    def test_add_latest_inserts_first(self):
        context.add_latest(self.ctx, "2026-12-09", "Newest")
        pc = context.parse_context(self.ctx, "lumen-notes")
        self.assertEqual(pc.latest[0], ("2026-12-09", "Newest"))
        self.assertEqual(len(pc.latest), 2)

    def test_add_latest_creates_heading_if_missing(self):
        self.ctx.write_text("# Lumen Notes\n")
        context.add_latest(self.ctx, "2026-12-09", "Newest")
        self.assertEqual(context.parse_context(self.ctx, "x").latest, [("2026-12-09", "Newest")])

    def test_handoff_writes_both_files(self):
        code, _, _ = run("handoff", "--project", "lumen-notes", "--what", "Added search · fast",
                         "--next", "Test it on phone", "--date", "2026-12-06")
        self.assertEqual(code, 0)
        self.assertIn("- 2026-12-06: Added search - fast. Next: Test it on phone", self.ctx.read_text())
        items = inbox.read(self.hq / "inbox.md")
        self.assertEqual(items[-1], inbox.InboxItem("2026-12-06", "lumen-notes", "Added search - fast",
                                                    "Test it on phone", False))

    def test_handoff_next_none_not_in_context(self):
        run("handoff", "--project", "lumen-notes", "--what", "Tidied", "--next", "none", "--date", "2026-12-06")
        self.assertIn("- 2026-12-06: Tidied\n", self.ctx.read_text())

    def test_handoff_unknown_project_lists_known(self):
        code, _, err = run("handoff", "--project", "nope", "--what", "x", "--next", "none")
        self.assertEqual(code, 1)
        self.assertIn("lumen-notes", err)


if __name__ == "__main__":
    unittest.main()
