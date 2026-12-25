"""Safety regression tests: obsolete live-operation interfaces remain disabled."""
import unittest
import core.schemas as schemas
import core.utils as utils
import gork_state
from core.engine import GorkEngine


class RetiredLegacyTests(unittest.TestCase):
    def test_legacy_execution_and_contracts_fail_closed(self):
        for request in (schemas.GorkConfig, schemas.StakeDiceRoll,
                        schemas.StakeWithdrawal, schemas.StartBotRequest,
                        schemas.ManualBetRequest, schemas.DicePredictRequest,
                        GorkEngine):
            with self.subTest(request=request), self.assertRaises(RuntimeError):
                request()

    def test_legacy_prediction_and_state_fail_closed(self):
        for function in (utils.stake_derive_roll, utils.dragon_tower_derive_game,
                         utils.generate_new_seeds):
            with self.assertRaises(RuntimeError):
                function()
        for name in ("DEFAULT_CONFIG", "state", "state_lock"):
            with self.assertRaises(RuntimeError):
                getattr(gork_state, name)
        with self.assertRaises(AttributeError):
            getattr(gork_state, "unknown")

    def test_ordinary_ema_compatibility(self):
        self.assertIsNone(utils.calculate_ema([], 2))
        self.assertEqual(utils.calculate_ema([2], 2), 2)
        self.assertEqual(utils.calculate_ema([1, 2, 3], 2), 2.5)
        for value in (0, -1, True, 1.5):
            with self.assertRaises(ValueError):
                utils.calculate_ema([1], value)
