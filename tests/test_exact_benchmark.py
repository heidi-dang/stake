import unittest
from fractions import Fraction
from core.research_contract import ResearchConfig
from core.research_benchmark_exact import benchmark

class ExactBenchmarkTests(unittest.TestCase):
    def test_single_event(self):
        r=benchmark(ResearchConfig(bets_to_simulate=1))
        self.assertEqual(Fraction(r["expected_net"]),Fraction(-1,100))
        self.assertEqual(r["distribution"],{"-1":"101/200","1":"99/200"})
    def test_mass(self):
        r=benchmark(ResearchConfig(bets_to_simulate=30,loss_cap=5))
        self.assertEqual(sum(map(Fraction,r["distribution"].values())),1)
    def test_bound(self):
        with self.assertRaises(ValueError):
            benchmark(ResearchConfig())
