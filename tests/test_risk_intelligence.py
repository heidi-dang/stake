import unittest
from core.risk_intelligence import depletion_probability, diagnostics
from core.legendary import report

class RiskIntelligenceTests(unittest.TestCase):
    def test_absorption(self):
        self.assertEqual(depletion_probability(99), 0)
        self.assertAlmostEqual(depletion_probability(100), .505**100, delta=1e-40)
        self.assertGreater(depletion_probability(1000), depletion_probability(100))
        self.assertLess(depletion_probability(1000), 1)
    def test_bounds(self):
        for value in (-1,1001,True,1.5):
            with self.assertRaises(ValueError):
                depletion_probability(value)
    def test_report(self):
        r=report()
        d=r["risk_intelligence"]
        self.assertFalse(d["live_execution"])
        self.assertLessEqual(d["loss_p95_vu"],10)
        self.assertAlmostEqual(d["mean_exposure_vu"]*.01,r["mean_nominal_expected_loss"])
        self.assertEqual(r["loss_cap_violations"],0)
