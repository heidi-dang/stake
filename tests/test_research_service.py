import unittest
from core.research_contract import ResearchConfig
from core.research_service import execute, describe

class ResearchServiceTests(unittest.TestCase):
    def test_reproducible(self):
        config=ResearchConfig(starting_balance=200,seed=42)
        a=execute(config)
        self.assertEqual(a,execute(config))
        self.assertEqual(describe(a)["net_vu"],a["verification"]["net"])
    def test_invalid(self):
        with self.assertRaises(ValueError):
            execute({})
    def test_caps(self):
        for seed in range(30):
            r=execute(ResearchConfig(seed=seed,loss_cap=5))
            self.assertLessEqual(float(r["result"]["worst_drawdown_vu"]),5)
            self.assertTrue(r["verification"]["verified"])
