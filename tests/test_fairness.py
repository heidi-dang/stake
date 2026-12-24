import unittest
import hashlib
from core.fairness import verify
from core.risk import report

class HistoricalTests(unittest.TestCase):
    def test_commitment_mismatch(self):
        record = dict(revealed_seed="test", commitment="0"*64, client_seed="client", nonce=0, recorded_cents=0)
        self.assertEqual(verify(record)["status"], "commitment_mismatch")
    def test_missing_record(self):
        with self.assertRaises(ValueError):
            verify({})
    def test_risk(self):
        r = report()
        self.assertEqual(r["replications"], 100)
        self.assertEqual(r, report())
        self.assertTrue(0 <= r["stop_fraction"] <= 1)
