"""Durable job state, atomic completion, and fail-closed restart tests."""
import tempfile
import unittest
from contextlib import closing
from pathlib import Path
from threading import Event
from unittest.mock import patch

from core.experiment_store import ExperimentStore
from core.research_contract import ResearchConfig
from core.research_jobs import ResearchJobs, JobCancelled
from core.research_service import execute


class JournalTests(unittest.TestCase):
    def setUp(self):
        directory=tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path=Path(directory.name)/"research.db"
        self.store=ExperimentStore(self.path)

    def make_jobs(self,store=None):
        jobs=ResearchJobs(journal=store or self.store)
        self.addCleanup(jobs.close)
        return jobs

    def test_v1_migration_and_restart_recovery(self):
        config=ResearchConfig(bets_to_simulate=1)
        with closing(self.store.connect()) as db, db:
            db.execute("UPDATE verified_schema SET version=1")
            db.execute("DROP TABLE verified_jobs")
        store=ExperimentStore(self.path)
        with closing(store.connect()) as db:
            self.assertEqual(db.execute("SELECT version FROM verified_schema").fetchone(),(2,))
        store.create_job("queued",config)
        store.create_job("running",config)
        store.update_job("running","running")
        self.assertEqual(store.recover_interrupted_jobs(),2)
        self.assertEqual([j["status"] for j in store.list_jobs()],["failed","failed"])
        self.assertEqual(len(store.list_jobs(1)),1)
        with self.assertRaises(ValueError):
            store.list_jobs(0)
        jobs=self.make_jobs(store)
        for key in ("queued","running"):
            result=jobs.status(key)
            self.assertEqual(result["status"],"failed")
            self.assertEqual(result["reason"],"interrupted_by_restart")
            self.assertFalse(jobs.cancel(key))
            jobs.discard(key)
            with self.assertRaises(KeyError):
                jobs.status(key)

    def test_completion_persists_and_atomic_failure_rolls_back(self):
        config=ResearchConfig(bets_to_simulate=1)
        jobs=self.make_jobs()
        key=jobs.submit(config)
        jobs._jobs[key].result(timeout=5)
        saved=jobs.status(key)
        jobs.close()
        restored=ExperimentStore(self.path)
        self.assertEqual(restored.recover_interrupted_jobs(),0)
        restarted=self.make_jobs(restored)
        self.assertEqual(restarted.status(key),saved)
        restarted.discard(key)
        self.assertEqual(len(restored.list_experiments()),1)
        other=execute(ResearchConfig(seed=10,bets_to_simulate=1))
        with self.assertRaisesRegex(ValueError,"state conflict"):
            restored.save_experiment(other,job_id="missing")
        self.assertEqual(len(restored.list_experiments()),1)

    def test_cancelled_jobs_are_persisted(self):
        jobs=self.make_jobs()
        started=Event()
        gate=Event()
        def work(config, *, checkpoint):
            started.set()
            gate.wait(2)
            checkpoint(0)
            return execute(config)
        try:
            with patch("core.research_jobs.execute",work):
                first=jobs.submit(ResearchConfig())
                self.assertTrue(started.wait(2))
                queued=jobs.submit(ResearchConfig(seed=1))
                self.assertTrue(jobs.cancel(queued))
                self.assertEqual(self.store.get_job(queued)["status"],"cancelled")
                self.assertTrue(jobs.cancel(first))
                gate.set()
                with self.assertRaises(JobCancelled):
                    jobs._jobs[first].result(timeout=5)
                self.assertEqual(self.store.get_job(first)["status"],"cancelled")
                self.assertEqual(self.store.list_experiments(),[])
                jobs.discard(first)
                with self.assertRaises(KeyError):
                    self.store.get_job(first)
        finally:
            gate.set()

    def test_journal_capacity_and_state_conflict(self):
        config=ResearchConfig()
        with patch("core.experiment_store.MAX_RECORDS",1):
            self.store.create_job("first",config)
            with self.assertRaisesRegex(ValueError,"capacity"):
                self.store.create_job("second",config)
        with self.assertRaises(RuntimeError):
            self.store.discard_job("first")
        self.store.update_job("first","cancelled")
        with self.assertRaises(ValueError):
            self.store.update_job("first","running")
