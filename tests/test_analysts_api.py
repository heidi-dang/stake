"""Analysts always requires a valid local session and stays read-only."""
import os
import unittest
from unittest.mock import patch
from werkzeug.security import generate_password_hash
from the_gork_v2 import create_app

class AnalystsAPITests(unittest.TestCase):
    def setUp(self):
        with patch.dict(os.environ, {"GORK_USERNAME":"analyst-user","GORK_PASSWORD_HASH":generate_password_hash("analyst-pass")}):
            self.app=create_app()
        self.client=self.app.test_client()

    def login(self):
        response=self.client.post("/login",json={"username":"analyst-user","password":"analyst-pass"})
        self.assertEqual(response.status_code,200)
        return {"X-CSRF-Token":response.get_json()["csrf"]}

    def test_auth_csrf_and_input_rejection(self):
        self.assertEqual(self.client.post("/api/v1/analysts",json={"mode":"risk"}).status_code,401)
        headers=self.login()
        self.assertEqual(self.client.post("/api/v1/analysts",json={"mode":"risk"}).status_code,403)
        for payload in ([],{},{"mode":"unknown"},{"mode":"risk","command":"run"},{"mode":True},{"mode":1}):
            self.assertEqual(self.client.post("/api/v1/analysts",json=payload,headers=headers).status_code,400)
        self.assertEqual(self.client.post("/api/v1/analysts",json={"mode":"risk"},headers=headers|{"Sec-Fetch-Site":"cross-site"}).status_code,403)

    def test_read_only_analysis_and_revocation(self):
        headers=self.login()
        with patch("the_gork_v2.cortex_analyze",return_value={"mode":"quant","provider":"deterministic_offline","text":"Read-only research"} ) as analyst:
            response=self.client.post("/api/v1/analysts",json={"mode":"quant"},headers=headers)
            self.assertEqual(response.status_code,200)
            self.assertEqual(response.get_json()["text"],"Read-only research")
            analyst.assert_called_once_with("quant")
        self.assertEqual(self.client.post("/logout",json={},headers=headers).status_code,200)
        self.assertEqual(self.client.post("/api/v1/analysts",json={"mode":"quant"},headers=headers).status_code,401)

    def test_response_hardening(self):
        response=self.client.get("/offline.js")
        self.assertEqual(response.headers["Cross-Origin-Resource-Policy"],"same-origin")
        self.assertEqual(response.headers["X-Permitted-Cross-Domain-Policies"],"none")
        self.assertEqual(response.headers["Cache-Control"],"no-store")
        self.assertEqual(self.client.get("/api/manual_bet").status_code,410)
