import sqlite3
import tempfile
import unittest
from pathlib import Path
from core.research_store import ResearchStore

class ResearchStoreTests(unittest.TestCase):
    def test_persistence_and_integrity(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)/"research.sqlite"
            store = ResearchStore(path)
            first = store.record(100,42)
            self.assertEqual(first,store.record(100,42))
            second = store.record(200,42)
            reopened = ResearchStore(path)
            self.assertEqual(len(reopened.recent()),2)
            self.assertEqual(reopened.get(first)["events"],100)
            self.assertEqual(reopened.compare(first,second)["second_events"],200)
            with self.assertRaises(KeyError):
                reopened.get("missing")
            with sqlite3.connect(path) as db:
                db.execute("UPDATE rng_experiments SET payload='{}' WHERE id=?",(first,))
            with self.assertRaises(ValueError):
                reopened.get(first)
    def test_limits(self):
        with tempfile.TemporaryDirectory() as folder:
            store = ResearchStore(Path(folder)/"research.sqlite")
            with self.assertRaises(ValueError):
                store.recent(101)
