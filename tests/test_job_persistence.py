import tempfile
import unittest
from pathlib import Path
from core.experiment_store import ExperimentStore
from core.research_jobs import ResearchJobs
from core.research_contract import ResearchConfig

class PersistenceTests(unittest.TestCase):
    def test_completed_job_saved(self):
        with tempfile.TemporaryDirectory() as d:
            store=ExperimentStore(Path(d)/"study.db")
            jobs=ResearchJobs(store)
            key=jobs.submit(ResearchConfig(seed=42))
            try:
                jobs._jobs[key].result(timeout=5)
                result=jobs.status(key)
            finally:
                jobs.close()
            self.assertEqual(result["status"],"complete")
            payload=result["result"]
            saved=store.get_experiment(payload.pop("experiment_id"))
            self.assertEqual(saved,payload)
