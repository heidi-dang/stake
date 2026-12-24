import unittest
from decimal import Decimal
from core.execution_lab import exercise
from stake_api.gateway import Gateway
from unittest.mock import patch

class ExecutionLabTests(unittest.TestCase):
    def test_reconciliation(self):
        r=exercise()
        self.assertEqual(r,exercise())
        self.assertFalse(r["real_money"])
        self.assertEqual(len(r["transactions"]),10)
        self.assertEqual(Decimal(r["closing"]),Decimal(98))
        for row in r["transactions"]:
            self.assertEqual(Decimal(row["opening"])-Decimal(row["debit"])+Decimal(row["gross_credit"]),Decimal(row["closing"]))
    def test_diagnostics_redacted(self):
        with patch.dict("os.environ",{"GORK_HISTORY_API_TOKEN":"secret-test-token","GORK_HISTORY_ENABLED":"1"}):
            r=Gateway().diagnostics()
            self.assertTrue(r["credential_configured"])
            self.assertNotIn("secret-test-token",str(r))
            self.assertFalse(r["live_verified"])
