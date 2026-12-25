"""Regression coverage for legacy database permission repair and path rejection."""
import os
import sqlite3
import tempfile
import unittest
from pathlib import Path

from core.research_store import ResearchStore


class DatabasePermissionTests(unittest.TestCase):
    @unittest.skipUnless(os.name == "posix", "POSIX permission semantics")
    def test_existing_file_is_restricted_and_symlink_rejected(self):
        with tempfile.TemporaryDirectory() as root:
            path = Path(root) / "legacy.sqlite"
            with sqlite3.connect(path) as db:
                db.execute("CREATE TABLE fixture (value INTEGER)")
            path.chmod(0o644)
            self.assertEqual(ResearchStore(path).path.stat().st_mode & 0o777, 0o600)
            link = Path(root) / "alias.sqlite"
            link.symlink_to(path)
            with self.assertRaises(ValueError):
                ResearchStore(link)
            with self.assertRaises((ValueError, OSError)):
                ResearchStore(Path(root))
            self.assertEqual(path.stat().st_mode & 0o777, 0o600)


if __name__ == "__main__":
    unittest.main()
