import unittest
from core.research_service import execute
from core.research_contract import ResearchConfig
from core.experiment_report import report

class ReportTests(unittest.TestCase):
    def test_verified_report(self):
        e=execute(ResearchConfig(seed=42))
        r=report(e)
        self.assertTrue(r["limits_verified"])
        self.assertEqual(r["net_vu"],e["verification"]["net"])
    def test_mismatch(self):
        e=execute(ResearchConfig(seed=42))
        e["config"]["seed"]=43
        with self.assertRaises(ValueError):
            report(e)
