import unittest
from unittest.mock import patch
from the_gork_v2 import app

class LegendaryAPI(unittest.TestCase):
    def test_auth_and_csrf(self):
        with app.test_client() as c:
            self.assertEqual(c.post("/api/v1/legendary",json={}).status_code,401)
            with c.session_transaction() as s:
                s["authenticated"]=True
                s["csrf"]="test"
            self.assertEqual(c.post("/api/v1/legendary",json={}).status_code,403)
            headers={"X-CSRF-Token":"test"}
            self.assertEqual(c.post("/api/v1/legendary",json={"seed":1},headers=headers).status_code,400)
            with patch("the_gork_v2.legendary_report",return_value={"mode":"synthetic_offline"}):
                self.assertEqual(c.post("/api/v1/legendary",json={},headers=headers).get_json()["mode"],"synthetic_offline")
