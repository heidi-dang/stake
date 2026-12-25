"""Database capacity, schema, integrity and concurrent persistence regression tests."""
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from pathlib import Path
from unittest.mock import patch

from core.experiment_store import ExperimentStore
from core.research_contract import ResearchConfig
from core.research_service import execute
from core.research_store import canonical, digest


class StorageLimitTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.path = Path(self.directory.name) / "experiments.db"
        self.store = ExperimentStore(self.path)

    def test_duplicate_and_capacity(self):
        first = execute(ResearchConfig(seed=1, bets_to_simulate=3))
        second = execute(ResearchConfig(seed=2, bets_to_simulate=3))
        with patch("core.experiment_store.MAX_RECORDS", 1):
            key = self.store.save_experiment(first)
            self.assertEqual(key, self.store.save_experiment(first))
            with self.assertRaisesRegex(ValueError, "capacity"):
                self.store.save_experiment(second)
        with patch("core.experiment_store.MAX_TOTAL_PAYLOAD_BYTES", 1):
            with self.assertRaisesRegex(ValueError, "capacity"):
                self.store.save_experiment(second)
        with patch("core.experiment_store.MAX_PAYLOAD_BYTES", 1):
            with self.assertRaisesRegex(ValueError, "too large"):
                self.store.save_experiment(second)
        self.assertEqual(self.store.list_experiments(), [key])

    def test_pagination_and_concurrent_insert(self):
        configs = [ResearchConfig(seed=i, bets_to_simulate=3) for i in range(4)]
        with ThreadPoolExecutor(max_workers=4) as pool:
            ids = list(pool.map(self.store.record_experiment, configs + configs))
        self.assertEqual(ids[:4], ids[4:])
        all_ids = self.store.list_experiments()
        self.assertEqual(set(all_ids), set(ids))
        self.assertEqual(self.store.list_experiments(2, 0) + self.store.list_experiments(2, 2), all_ids)
        self.assertEqual(self.store.list_experiments(2, 4), [])
        for limit, offset in ((True, 0), (1, True), (101, 0), (1, -1), (1, 10001)):
            with self.subTest(limit=limit, offset=offset), self.assertRaises(ValueError):
                self.store.list_experiments(limit, offset)

    def test_version_mismatch_fails_closed(self):
        with closing(self.store.connect()) as db, db:
            db.execute("UPDATE verified_schema SET version=999")
        with self.assertRaisesRegex(ValueError, "schema"):
            ExperimentStore(self.path)
        with closing(self.store.connect()) as db:
            self.assertEqual(db.execute("SELECT version FROM verified_schema").fetchone(), (999,))

    def test_malformed_but_matching_digest_rejected(self):
        for record in ({}, {"config": []}):
            payload = canonical(record)
            key = digest(payload)
            with closing(self.store.connect()) as db, db:
                db.execute("INSERT INTO verified_experiments VALUES (?,?)", (key, payload))
            with self.assertRaises(ValueError):
                self.store.get_experiment(key)
