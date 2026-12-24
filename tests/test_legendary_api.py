import os
import unittest
from unittest.mock import patch
from werkzeug.security import generate_password_hash
from the_gork_v2 import create_app

class LegendaryAPI(unittest.TestCase):
    def setUp(self):
        with patch.dict(os.environ, {"GORK_USERNAME":"test-user", "GORK_PASSWORD_HASH":generate_password_hash("test-pass")}):
            self.app = create_app()
        self.client = self.app.test_client()
    def login(self, client=None):
        return (client or self.client).post("/login", json={"username":"test-user","password":"test-pass"}).get_json()["csrf"]
    def test_auth_and_csrf(self):
        c=self.client
        self.assertEqual(c.post("/api/v1/legendary",json={}).status_code,401)
        csrf=self.login()
        self.assertEqual(c.post("/api/v1/legendary",json={}).status_code,403)
        headers={"X-CSRF-Token":csrf}
        self.assertEqual(c.post("/api/v1/legendary",json={"seed":1},headers=headers).status_code,400)
        report=c.post("/api/v1/legendary",json={},headers=headers).get_json()
        self.assertEqual(report["mode"],"synthetic_offline")
        self.assertEqual(len(report["drawdown_samples"]),100)
        self.assertEqual(report["loss_cap_violations"],0)
        self.assertEqual(c.get("/api/v1/session").get_json()["csrf"],csrf)
    def test_revocation(self):
        c=self.client
        csrf=self.login()
        cookie=c.get_cookie("session").value
        self.assertEqual(c.post("/logout",json={},headers={"X-CSRF-Token":csrf}).status_code,200)
        c.set_cookie("session",cookie)
        self.assertEqual(c.post("/api/v1/legendary",json={},headers={"X-CSRF-Token":csrf}).status_code,401)
    def test_replacement_login_revokes_previous(self):
        csrf=self.login()
        self.login(self.app.test_client())
        self.assertEqual(self.client.post("/api/v1/legendary",json={},headers={"X-CSRF-Token":csrf}).status_code,401)
    def test_cross_site_rejected_and_assets(self):
        c=self.client
        self.assertEqual(c.post("/login",json={},headers={"Sec-Fetch-Site":"cross-site"}).status_code,403)
        for path in ("/","/offline.css","/offline.js"):
            response=c.get(path)
            self.assertEqual(response.status_code,200)
            self.assertIn("connect-src 'self'",response.headers["Content-Security-Policy"])
            self.assertNotIn("unsafe-inline",response.headers["Content-Security-Policy"])
            self.assertEqual(response.headers["Cache-Control"],"no-store")
            response.close()
    def test_invalid_baseline_payload(self):
        csrf=self.login()
        self.assertEqual(self.client.post("/api/v1/risk",json={"seed":1},headers={"X-CSRF-Token":csrf}).status_code,400)
