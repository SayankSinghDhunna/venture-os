import unittest

from helpers import TempHQTest
import vos_config as vc


class ConfigTest(TempHQTest):
    def test_missing_config_returns_empty(self):
        self.assertEqual(vc.load_config(), {"hq": None, "projects": {}})

    def test_malformed_config_returns_empty(self):
        self.cfg_file.parent.mkdir(parents=True)
        self.cfg_file.write_text("{not json")
        self.assertEqual(vc.load_config(), {"hq": None, "projects": {}})

    def test_save_then_load_roundtrip(self):
        cfg = {"hq": "/x/hq", "projects": {"a": {"name": "A", "root": "/x/a"}}}
        vc.save_config(cfg)
        self.assertEqual(vc.load_config(), cfg)

    def test_project_for_path_matches_nested_dir(self):
        root = self.tmp / "repo"
        (root / "src").mkdir(parents=True)
        cfg = {"hq": str(self.tmp / "hq"), "projects": {"repo": {"name": "Repo", "root": str(root)}}}
        self.assertEqual(vc.project_for_path(cfg, str(root / "src")), "repo")

    def test_project_for_path_matches_hq_project_folder(self):
        hq = self.tmp / "hq"
        (hq / "projects" / "lumen").mkdir(parents=True)
        cfg = {"hq": str(hq), "projects": {"lumen": {"name": "Lumen", "root": str(self.tmp / "elsewhere")}}}
        self.assertEqual(vc.project_for_path(cfg, str(hq / "projects" / "lumen")), "lumen")

    def test_project_for_path_longest_root_wins(self):
        outer = self.tmp / "work"
        inner = outer / "api"
        inner.mkdir(parents=True)
        cfg = {"hq": None, "projects": {
            "work": {"name": "Work", "root": str(outer)},
            "api": {"name": "API", "root": str(inner)},
        }}
        self.assertEqual(vc.project_for_path(cfg, str(inner)), "api")

    def test_project_for_path_outside_returns_none(self):
        cfg = {"hq": None, "projects": {"a": {"name": "A", "root": str(self.tmp / "a")}}}
        self.assertIsNone(vc.project_for_path(cfg, str(self.tmp / "b")))

    def test_prefix_sibling_does_not_match(self):
        cfg = {"hq": None, "projects": {"app": {"name": "App", "root": str(self.tmp / "app")}}}
        self.assertIsNone(vc.project_for_path(cfg, str(self.tmp / "app2")))


if __name__ == "__main__":
    unittest.main()
