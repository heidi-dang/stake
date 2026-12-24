import unittest
from core.research_v3 import cumulative_failure, aggregate_benchmark, historical_net, risk_report

class ResearchV3Tests(unittest.TestCase):
    def test_failure(self):
        self.assertAlmostEqual(cumulative_failure(.95, 100), 1-.95**100)
        self.assertEqual(cumulative_failure(0, 1), 1)
        self.assertEqual(cumulative_failure(1, 100), 0)
        for p in (-1, 2, float("nan"), True):
            with self.assertRaises(ValueError):
                cumulative_failure(p, 1)
    def test_benchmark(self):
        rows = aggregate_benchmark()
        self.assertEqual(rows[-1]["outcomes"], 1_000_000_000)
        self.assertLess(rows[-1]["win_rate_standard_error"], rows[0]["win_rate_standard_error"])
    def test_accounting(self):
        self.assertEqual(historical_net("100", "99", ".25")["net"], "-0.75")
        with self.assertRaises(ValueError):
            historical_net("1", "1", "-1")
    def test_report(self):
        self.assertEqual(risk_report()["mode"], "offline_analytical")
