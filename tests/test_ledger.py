import unittest
from decimal import Decimal
from core.ledger import settle
from core.simulator import run_simulation_internal

class LedgerTests(unittest.TestCase):
    def test_win(self):
        self.assertEqual(settle(100, 1, 2), Decimal(101))
    def test_loss(self):
        self.assertEqual(settle(100, 1, 0), Decimal(99))
    def test_invalid(self):
        for stake in (0, -1, 101, float("nan"), float("inf"), True):
            with self.assertRaises(ValueError):
                settle(100, stake, 0)
    def test_reproducible_and_bounded(self):
        for seed in range(20):
            data = {"seed": seed, "loss_cap": 2, "bets_to_simulate": 1000}
            result = run_simulation_internal(data)
            self.assertEqual(result, run_simulation_internal(data))
            self.assertGreaterEqual(Decimal(result["final_balance"]), 98)
            self.assertEqual(Decimal(result["final_balance"]), 100 + result["wins"] - result["losses"])
    def test_unknown_fields(self):
        with self.assertRaises(ValueError):
            run_simulation_internal({"strategy": "unknown"})
