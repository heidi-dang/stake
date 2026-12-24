import unittest
from the_gork_v2 import app
from stake_api.main import Stake
from strategy_terminal import StrategyTerminal

class SafetyGateTests(unittest.TestCase):
    def test_health(self):
        with app.test_client() as client:
            self.assertFalse(client.get("/health").get_json()["real_money"])

    def test_legacy_routes(self):
        with app.test_client() as client:
            for path in ("/login", "/start", "/simulate", "/api/manual_bet",
                         "/terminal/exec", "/ai/chat", "/status", "/socket.io/",
                         "/api/dice/predict", "/static/js/auth.js"):
                for method in ("GET", "POST"):
                    self.assertEqual(client.open(path, method=method).status_code, 410)

    def test_disabled_integrations(self):
        for cls in (Stake, StrategyTerminal):
            with self.assertRaises(RuntimeError):
                cls("unused")

if __name__ == "__main__":
    unittest.main()
