import unittest
from core.guardian import allow_event
from core.simulator import run_simulation_internal
from core.legendary import report

class ResearchIntegrityTests(unittest.TestCase):
    def test_impossible_peak(self):
        with self.assertRaises(ValueError):
            allow_event(90,100,10,95,10)
    def test_unique_curve_points(self):
        for seed in range(20):
            r=run_simulation_internal(dict(seed=seed,bets_to_simulate=100,starting_balance=100,loss_cap=10))
            times=[p["time"] for p in r["equity_curve"]]
            self.assertEqual(times,sorted(set(times)))
            self.assertEqual(times[-1],r["wins"]+r["losses"])
    def test_report_uncertainty_and_caps(self):
        r=report()
        lo,hi=r["mean_loss_interval_approx95_vu"]
        self.assertLessEqual(lo,r["mean_loss"])
        self.assertGreaterEqual(hi,r["mean_loss"])
        self.assertEqual(r["peak_drawdown_cap_violations"],0)
