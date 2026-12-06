import unittest

from helpers import TempHQTest
from test_init_new import run
import context
import dashboard
import inbox


class DashboardTest(TempHQTest):
    def setUp(self):
        super().setUp()
        self.hq = self.tmp / "hq"
        run("init", "--path", str(self.hq))
        run("new", "Lumen Notes")
        run("new", "Fig & Fern Bakery")

    def handoff(self, project, what, nxt, date="2026-12-06"):
        run("handoff", "--project", project, "--what", what, "--next", nxt, "--date", date)

    def test_render_escapes_html(self):
        pc = context.ProjectContext("x", "<script>alert(1)</script> & co", next_steps=["a < b"])
        item = inbox.InboxItem("2026-12-06", "x", "<b>bold</b>", "Check & ship")
        html = dashboard.render([pc], [item], [item], "2026-12-06 10:00")
        self.assertNotIn("<script>alert", html)
        self.assertIn("&lt;script&gt;", html)
        self.assertIn("Check &amp; ship", html)

    def test_waiting_excludes_done_and_none(self):
        items = [inbox.InboxItem("2026-12-01", "a", "w", "Do it"),
                 inbox.InboxItem("2026-12-02", "a", "w", "none"),
                 inbox.InboxItem("2026-12-03", "a", "w", "Later", done=True)]
        self.assertEqual([i.next for i in dashboard.waiting(items)], ["Do it"])

    def test_refresh_archives_and_writes_dashboard(self):
        self.handoff("lumen-notes", "Shipped search", "Test on phone")
        self.handoff("fig-fern-bakery", "New menu page", "none")
        code, out, _ = run("refresh")
        self.assertEqual(code, 0)
        self.assertEqual(inbox.read(self.hq / "inbox.md"), [])
        self.assertTrue((self.hq / "inbox.md").read_text().startswith("# Inbox"))
        self.assertEqual(len(inbox.read(self.hq / "inbox-archive.md")), 2)
        html = (self.hq / "dashboard.html").read_text()
        self.assertIn("Test on phone", html)
        self.assertIn("Fig &amp; Fern Bakery", html)
        self.assertIn(str(self.hq / "dashboard.html"), out)

    def test_refresh_twice_keeps_archive(self):
        self.handoff("lumen-notes", "One", "none")
        run("refresh")
        self.handoff("lumen-notes", "Two", "none")
        run("refresh")
        self.assertEqual([i.what for i in inbox.read(self.hq / "inbox-archive.md")], ["One", "Two"])

    def test_done_marks_matching_line(self):
        self.handoff("lumen-notes", "Shipped search", "Test on phone")
        self.handoff("lumen-notes", "Fixed login", "Review the PR")
        run("refresh")
        code, out, _ = run("done", "test on PHONE")
        self.assertEqual(code, 0)
        items = inbox.read(self.hq / "inbox-archive.md")
        self.assertTrue(items[0].done)
        self.assertFalse(items[1].done)
        html = (self.hq / "dashboard.html").read_text()
        waiting_html = html.split('id="waiting"')[1].split("</section>")[0]
        self.assertNotIn("Test on phone", waiting_html)
        self.assertIn("Review the PR", waiting_html)

    def test_done_checks_unrefreshed_inbox_too(self):
        self.handoff("lumen-notes", "Shipped search", "Test on phone")
        code, _, _ = run("done", "phone")
        self.assertEqual(code, 0)

    def test_done_no_match_exit_1(self):
        code, _, err = run("done", "nothing like this")
        self.assertEqual(code, 1)
        self.assertIn("no open item matches", err)


if __name__ == "__main__":
    unittest.main()
