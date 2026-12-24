import unittest
from decimal import localcontext
from core.guardian import stop_reason
from core.ledger import settle, units
from core.simulator import run_simulation_internal

class GuardianV3Tests(unittest.TestCase):
    def test_distinct_limits(self):
        self.assertEqual(stop_reason(90,100,10,100,5), "capital_loss_limit")
        self.assertEqual(stop_reason(110,100,10,120,5), "peak_drawdown_limit")
        self.assertIsNone(stop_reason(100,100,10,100,0))
        with self.assertRaises(ValueError):
            stop_reason(90,100,10,95,5)
    def test_precision(self):
        with localcontext() as ctx:
            ctx.prec = 4
            self.assertEqual(str(settle("100.12345678", ".00000001", 0)), "100.12345677")
        with self.assertRaises(ValueError):
            units("0.000000001")
    def test_curves_and_caps(self):
        for seed in range(30):
            r = run_simulation_internal({"seed":seed,"bets_to_simulate":1000})
            times = [x["time"] for x in r["equity_curve"]]
            self.assertEqual(times, sorted(set(times)))
            self.assertLessEqual(float(r["worst_drawdown_vu"]),10)
            self.assertGreaterEqual(float(r["final_balance"]),90)
