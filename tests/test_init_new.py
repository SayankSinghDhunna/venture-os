import io
import unittest
from contextlib import redirect_stderr, redirect_stdout

from helpers import TempHQTest
import cli
import vos_config as vc


def run(*args):
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        code = cli.main(list(args))
    return code, out.getvalue(), err.getvalue()


class InitNewTest(TempHQTest):
    def setUp(self):
        super().setUp()
        self.hq = self.tmp / "hq"

    def test_slugify_symbols(self):
        self.assertEqual(cli.slugify("Fig & Fern Bakery"), "fig-fern-bakery")
        self.assertEqual(cli.slugify("  Side Quest API!! "), "side-quest-api")

    def test_init_creates_files(self):
        code, _, _ = run("init", "--path", str(self.hq))
        self.assertEqual(code, 0)
        self.assertTrue((self.hq / "CLAUDE.md").exists())
        self.assertTrue((self.hq / "inbox.md").exists())
        self.assertTrue((self.hq / "projects").is_dir())
        self.assertEqual(vc.load_config()["hq"], str(self.hq))

    def test_init_keeps_existing_claude_md(self):
        self.hq.mkdir()
        (self.hq / "CLAUDE.md").write_text("# My own rules\nKeep this.\n")
        run("init", "--path", str(self.hq))
        run("init", "--path", str(self.hq))
        text = (self.hq / "CLAUDE.md").read_text()
        self.assertIn("Keep this.", text)
        self.assertEqual(text.count("<!-- venture-os:start -->"), 1)

    def test_init_twice_keeps_inbox(self):
        run("init", "--path", str(self.hq))
        (self.hq / "inbox.md").write_text("custom\n")
        run("init", "--path", str(self.hq))
        self.assertEqual((self.hq / "inbox.md").read_text(), "custom\n")

    def test_new_creates_context_and_registers(self):
        run("init", "--path", str(self.hq))
        code, _, _ = run("new", "Fig & Fern Bakery")
        self.assertEqual(code, 0)
        ctx = self.hq / "projects" / "fig-fern-bakery" / "CONTEXT.md"
        self.assertIn("# Fig & Fern Bakery", ctx.read_text())
        proj = vc.load_config()["projects"]["fig-fern-bakery"]
        self.assertEqual(proj["name"], "Fig & Fern Bakery")
        self.assertEqual(proj["root"], str(self.hq / "projects" / "fig-fern-bakery"))

    def test_new_with_root_registers_external_repo(self):
        run("init", "--path", str(self.hq))
        repo = self.tmp / "code" / "api"
        repo.mkdir(parents=True)
        run("new", "Side Quest API", "--root", str(repo))
        self.assertEqual(vc.load_config()["projects"]["side-quest-api"]["root"], str(repo))

    def test_new_duplicate_refused(self):
        run("init", "--path", str(self.hq))
        run("new", "Lumen Notes")
        code, _, err = run("new", "lumen notes")
        self.assertEqual(code, 1)
        self.assertIn("already exists", err)

    def test_new_without_init_refused(self):
        code, _, err = run("new", "Lumen Notes")
        self.assertEqual(code, 1)
        self.assertIn("/venture-os:init", err)

    def test_new_empty_name_refused(self):
        run("init", "--path", str(self.hq))
        code, _, err = run("new", "!!!")
        self.assertEqual(code, 1)


if __name__ == "__main__":
    unittest.main()
