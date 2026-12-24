import unittest
from core.research_benchmark import measure

class BenchmarkTests(unittest.TestCase):
    def test_measure(self):
        r=measure(1000)
        self.assertEqual(r["events"],1000)
        self.assertGreater(r["events_per_second"],0)
        self.assertEqual(len(r["fingerprint"]),64)
    def test_limit(self):
        with self.assertRaises(ValueError):
            measure(1000001)
