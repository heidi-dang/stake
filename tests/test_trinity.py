import unittest
from core.guardian import allow_event,reconcile
from core.oracle import analyze
from core.cortex import analyze as cortex

class TrinityTests(unittest.TestCase):
    def test_guardian(self):
        self.assertFalse(allow_event(100,100,10,110,5))
        self.assertTrue(allow_event(100,100,10,100,0))
        with self.assertRaises(ValueError): reconcile(100,102,True)
    def test_oracle(self):
        self.assertTrue(analyze([dict(final_balance=99,wins=0,losses=1)])["accounting_verified"])
        with self.assertRaises(ValueError): analyze([dict(final_balance=100,wins=0,losses=1)])
    def test_cortex(self):
        self.assertEqual(cortex("quant")["provider"],"deterministic_offline")
        with self.assertRaises(ValueError): cortex("unknown")
