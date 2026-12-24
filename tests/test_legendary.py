import unittest
from core.legendary import report

class LegendaryTests(unittest.TestCase):
    def test_fixed_study(self):
        r = report()
        self.assertEqual(r, report())
        self.assertEqual(r["replications"],100)
        self.assertEqual(r["loss_cap_violations"],0)
        self.assertEqual(r["observed_depletion_fraction"],0)
        self.assertEqual(sum(r["stop_reasons"].values()),100)
        self.assertLessEqual(r["stop_interval_wilson_95"][0],r["loss_limit_stop_fraction"])
        self.assertGreaterEqual(r["stop_interval_wilson_95"][1],r["loss_limit_stop_fraction"])
