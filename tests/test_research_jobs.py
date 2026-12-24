import unittest
from threading import Event
from unittest.mock import patch
from core.research_jobs import ResearchJobs
from core.research_contract import ResearchConfig

class JobTests(unittest.TestCase):
    def test_capacity_and_cancel(self):
        gate=Event()
        started=Event()
        def work(config):
            started.set()
            gate.wait(5)
            return {"offline":True}
        jobs=ResearchJobs()
        try:
            with patch("core.research_jobs.execute",work):
                first=jobs.submit(ResearchConfig())
                self.assertTrue(started.wait(2))
                queued=[jobs.submit(ResearchConfig()) for _ in range(15)]
                with self.assertRaises(RuntimeError):
                    jobs.submit(ResearchConfig())
                self.assertTrue(jobs.cancel(queued[0]))
                self.assertEqual(jobs.status(queued[0])["status"],"cancelled")
                jobs.discard(queued[0])
                self.assertFalse(jobs.cancel(first))
                gate.set()
                jobs.close()
                self.assertEqual(jobs.status(first)["status"],"complete")
        finally:
            gate.set()
            jobs.close()
