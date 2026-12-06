import os
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))


class TempHQTest(unittest.TestCase):
    """Gives each test its own temp dir and config file."""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp = Path(os.path.realpath(self._tmp.name))
        self.cfg_file = self.tmp / "cfg" / "config.json"
        self._old = os.environ.get("VENTURE_OS_CONFIG")
        os.environ["VENTURE_OS_CONFIG"] = str(self.cfg_file)

    def tearDown(self):
        if self._old is None:
            os.environ.pop("VENTURE_OS_CONFIG", None)
        else:
            os.environ["VENTURE_OS_CONFIG"] = self._old
        self._tmp.cleanup()
