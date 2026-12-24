import unittest
from fractions import Fraction
from core.hpc_research import exact_moments, run

class HPCResearchTests(unittest.TestCase):
    def test_exact(self):
        self.assertEqual(exact_moments(200), (Fraction(99), Fraction(9999,200)))
    def test_reproducibility(self):
        a = run(10000,42)
        self.assertEqual(a,run(10000,42))
        self.assertEqual(a["wins"]+a["losses"],10000)
        self.assertEqual(a["checkpoints"][-1]["wins"],a["wins"])
        self.assertLess(abs(a["z_score"]),5)
    def test_invalid(self):
        for n in (0,True,1000000001):
            with self.assertRaises(ValueError):
                run(n)
    def test_small(self):
        self.assertEqual(run(1)["checkpoints"][0]["events"],1)
