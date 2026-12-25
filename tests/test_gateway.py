import unittest
from unittest.mock import patch
import subprocess
from stake_api.gateway import Gateway
from stake_api.history import PreviewError

ID="00000000-0000-0000-0000-000000000000"
class GatewayTests(unittest.TestCase):
    def test_disabled(self):
        with patch.dict("os.environ",{},clear=True):
            with self.assertRaises(PreviewError): Gateway().preview(ID)
    def test_deadline(self):
        with patch.dict("os.environ",{"GORK_HISTORY_ENABLED":"1","GORK_HISTORY_API_TOKEN":"mock","GORK_SESSION_SECRET":"private"}):
            with patch("stake_api.gateway.PROVIDER_CONTRACT_VERIFIED",True), patch("stake_api.gateway.subprocess.run",side_effect=subprocess.TimeoutExpired("worker",12)) as run:
                g=Gateway()
                with self.assertRaises(PreviewError): g.preview(ID)
                self.assertEqual(run.call_args.kwargs["timeout"],12)
                self.assertNotIn("GORK_SESSION_SECRET",run.call_args.kwargs["env"])
                with self.assertRaises(PreviewError): g.preview(ID)

    def test_unverified_contract_cannot_be_enabled_by_environment(self):
        with patch.dict("os.environ",{"GORK_HISTORY_ENABLED":"1","GORK_HISTORY_API_TOKEN":"fixture"}):
            with patch("stake_api.gateway.subprocess.run") as run:
                gateway=Gateway()
                self.assertFalse(gateway.diagnostics()["enabled"])
                with self.assertRaisesRegex(PreviewError,"historical_access_disabled"):
                    gateway.preview(ID)
                run.assert_not_called()
