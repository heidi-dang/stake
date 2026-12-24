import tempfile
import unittest
from pathlib import Path
from core.experiment_store import ExperimentStore
from core.research_contract import ResearchConfig

class BackupTests(unittest.TestCase):
    def test_backup_restore(self):
        with tempfile.TemporaryDirectory() as d:
            store=ExperimentStore(Path(d)/"original.db")
            key=store.record_experiment(ResearchConfig(seed=7))
            target=Path(d)/"backup.db"
            store.backup(target)
            restored=ExperimentStore(target)
            self.assertEqual(restored.list_experiments(),[key])
            self.assertEqual(restored.get_experiment(key),store.get_experiment(key))
            self.assertEqual(restored.describe_experiment(key),store.describe_experiment(key))
            with self.assertRaises(FileExistsError):
                store.backup(target)
            with self.assertRaises(ValueError):
                store.backup(store.path)
            with self.assertRaises(ValueError):
                store.list_experiments(0)
