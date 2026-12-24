import unittest
from decimal import Decimal
from stake_api.history import validate_record,PreviewError

class PrecisionTests(unittest.TestCase):
    def test_exact_net(self):
        g={"active":False,"currency":"VU","amount":Decimal("999999999999999999.000000000000000001"),"payout":Decimal("999999999999999999.000000000000000002"),"payoutMultiplier":1}
        self.assertEqual(Decimal(validate_record({"bet":{"game":g}})["net"]),Decimal("1e-18"))
        g["amount"]=Decimal("1e-19")
        with self.assertRaises(PreviewError):
            validate_record({"bet":{"game":g}})
