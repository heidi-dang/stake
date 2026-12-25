import unittest
import tempfile
from pathlib import Path
from core.experiment_store import ExperimentStore
from core.research_contract import ResearchConfig

class ExperimentStoreTests(unittest.TestCase):
    def test_roundtrip(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/"research.sqlite"
            store=ExperimentStore(path)
            config=ResearchConfig(seed=42)
            key=store.record_experiment(config)
            self.assertEqual(key,store.record_experiment(config))
            self.assertEqual(ExperimentStore(path).get_experiment(key)["config"],config.payload())
            with self.assertRaises(KeyError):
                store.get_experiment("missing")
            with store.connect() as db:
                db.execute("UPDATE verified_experiments SET payload='{}' WHERE id=?",(key,))
            with self.assertRaises(ValueError):
                store.get_experiment(key)
