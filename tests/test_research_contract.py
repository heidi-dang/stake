import unittest
from core.research_contract import ResearchConfig
from core.research_verify import verify_result
from core.simulator import run_simulation_internal
from core.oracle import analyze

class ResearchContractTests(unittest.TestCase):
    def test_config(self):
        for kwargs in ({"seed":True},{"loss_cap":101},{"bets_to_simulate":0}):
            with self.assertRaises(ValueError):
                ResearchConfig(**kwargs)
    def test_reconcile_nondefault_balance(self):
        result=run_simulation_internal(ResearchConfig(starting_balance=200).payload())
        self.assertTrue(verify_result(result)["verified"])
        self.assertTrue(analyze([result])["accounting_verified"])
        result["wins"]+=1
        with self.assertRaises(ValueError):
            verify_result(result)
