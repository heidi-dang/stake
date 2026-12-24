import unittest
from the_gork_v2 import app
from stake_api.main import Stake
from strategy_terminal import StrategyTerminal

class SafetyGateTests(unittest.TestCase):
    def test_health(self):
        with app.test_client() as c:
            self.assertFalse(c.get("/health").get_json()["real_money"])
    def test_legacy_routes(self):
        with app.test_client() as c:
            for path in ("/start","/simulate","/api/manual_bet","/terminal/exec","/ai/chat","/status","/socket.io/","/api/dice/predict","/static/js/auth.js"):
                for method in ("GET","POST"):
                    self.assertEqual(c.open(path,method=method).status_code,410)
    def test_auth_required(self):
        with app.test_client() as c:
            self.assertEqual(c.post("/api/v1/risk").status_code,401)
            self.assertEqual(c.post("/api/v1/history/verify").status_code,401)
    def test_disabled_integrations(self):
        for cls in (Stake,StrategyTerminal):
            with self.assertRaises(RuntimeError):
                cls("unused")
