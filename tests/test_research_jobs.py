import unittest
from threading import Event
from unittest.mock import patch
from core.research_jobs import JobCancelled, ResearchJobs
from core.research_contract import ResearchConfig


class JobTests(unittest.TestCase):
    def test_capacity_and_cancel(self):
        gate = Event()
        started = Event()

        def work(config, *, checkpoint):
            started.set()
            gate.wait(5)
            checkpoint(1)
            return {"offline": True}

        jobs = ResearchJobs()
        try:
            with patch("core.research_jobs.execute", work):
                first = jobs.submit(ResearchConfig())
                self.assertTrue(started.wait(2))
                self.assertEqual(jobs.submit(ResearchConfig()), first)
                self.assertEqual(jobs.status(first)["status"], "running")
                queued = [jobs.submit(ResearchConfig(seed=i)) for i in range(1, 16)]
                with self.assertRaises(RuntimeError):
                    jobs.submit(ResearchConfig(seed=16))
                with self.assertRaises(RuntimeError):
                    jobs.discard(first)
                self.assertTrue(jobs.cancel(queued[0]))
                self.assertEqual(jobs.status(queued[0])["status"], "cancelled")
                jobs.discard(queued[0])
                self.assertTrue(jobs.cancel(first))
                gate.set()
                with self.assertRaises(JobCancelled):
                    jobs._jobs[first].result(timeout=5)
                self.assertEqual(jobs.status(first)["status"], "cancelled")
                jobs.close()
                with self.assertRaises(RuntimeError):
                    jobs.submit(ResearchConfig())
        finally:
            gate.set()
            jobs.close()

    def test_running_persistence_commit_cannot_be_cancelled(self):
        started = Event()
        gate = Event()

        class Store:
            def save_experiment(self, result):
                started.set()
                gate.wait(5)
                return "saved"

        jobs = ResearchJobs(Store())
        try:
            key = jobs.submit(ResearchConfig(bets_to_simulate=1))
            self.assertTrue(started.wait(2))
            self.assertFalse(jobs.cancel(key))
            gate.set()
            jobs._jobs[key].result(timeout=5)
            status = jobs.status(key)
            self.assertEqual(status["status"], "complete")
            self.assertEqual(status["events_processed"], 1)
            self.assertEqual(status["result"]["experiment_id"], "saved")
            self.assertFalse(jobs.cancel(key))
        finally:
            gate.set()
            jobs.close()

    def test_deadline_and_failure_diagnostics(self):
        jobs = ResearchJobs()
        try:
            with patch("core.research_jobs.monotonic", side_effect=[0, 16]):
                key = jobs.submit(ResearchConfig())
                with self.assertRaises(TimeoutError):
                    jobs._jobs[key].result(timeout=5)
            self.assertEqual(jobs.status(key)["reason"], "execution_timeout")
            with patch("core.research_jobs.execute", side_effect=ValueError("private detail")):
                key = jobs.submit(ResearchConfig())
                with self.assertRaises(ValueError):
                    jobs._jobs[key].result(timeout=5)
            self.assertEqual(jobs.status(key)["reason"], "execution_failed")
            self.assertNotIn("private detail", str(jobs.status(key)))
        finally:
            jobs.close()

    def test_invalid_config(self):
        jobs = ResearchJobs()
        try:
            with self.assertRaises(ValueError):
                jobs.submit({})
        finally:
            jobs.close()
