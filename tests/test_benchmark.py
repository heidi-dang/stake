import unittest
from unittest.mock import patch
from decimal import Decimal, localcontext
from core.ledger import settle, units
from core.simulator import run_simulation_internal
from core.benchmark import benchmark
from core.legendary import report

class BenchmarkTests(unittest.TestCase):
    def test_precision(self):
        with self.assertRaises(ValueError): units("0.000000001")
        with self.assertRaises(ValueError): settle(1000000000,1,2)
        with localcontext() as ctx:
            ctx.prec=3
            self.assertEqual(settle("100.12345678",1,2),Decimal("101.12345678"))
    def test_extreme_losses(self):
        with patch("core.simulator.random.Random") as rng:
            rng.return_value.randrange.return_value=999
            r=run_simulation_internal({"bets_to_simulate":100})
            self.assertEqual(r["losses"],10)
            self.assertEqual(r["stop_reason"],"capital_loss_limit")
    def test_peak_drawdown(self):
        with patch("core.simulator.random.Random") as rng:
            rng.return_value.randrange.side_effect=[0]*20+[999]*10
            r=run_simulation_internal({"bets_to_simulate":100})
            self.assertEqual(r["stop_reason"],"peak_drawdown_limit")
            self.assertEqual(Decimal(r["worst_drawdown_vu"]),10)
    def test_model(self):
        b=benchmark()
        self.assertAlmostEqual(b["probability_mass"],1,places=9)
        self.assertAlmostEqual(b["expected_loss_vu"],.01*b["expected_events"],places=8)
        r=report()
        self.assertEqual(r["research_fingerprint"],report()["research_fingerprint"])
        self.assertEqual(len(r["mathematical_validation"]["convergence"]),4)
