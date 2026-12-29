"""v0.93: the page of the corpora says what the manifests say."""
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class Page(unittest.TestCase):
    def test_the_table_is_the_one_of_the_manifests(self):
        done = subprocess.run([sys.executable, "-X", "utf8", str(ROOT / "scripts" / "corpora_table.py"), "--check"], capture_output=True, text=True, encoding="utf-8")
        self.assertEqual((done.returncode, done.stdout.strip()), (0, "ok"))


if __name__ == "__main__":
    unittest.main()
