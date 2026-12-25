"""Authenticated offline API and failure-path regression tests; no live network."""
import os
import tempfile
import time
import unittest
from pathlib import Path
from unittest.mock import patch
from werkzeug.security import generate_password_hash

from the_gork_v2 import create_app


class SecurityAPITests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.env=patch.dict(os.environ, {
            "GORK_USERNAME":"test", "GORK_PASSWORD_HASH":generate_password_hash("password"),
            "GORK_RESEARCH_DB":str(Path(self.temp.name)/"research.db"),
            "GORK_HISTORY_ENABLED":"0", "GORK_HISTORY_API_TOKEN":"",
        })
        self.env.start()
        self.addCleanup(self.env.stop)
        self.app=create_app()
        self.addCleanup(self.app.extensions["research_jobs"].close)
        self.client=self.app.test_client()

    def login(self, client=None):
        client=client or self.client
        response=client.post("/login",json={"username":"test","password":"password"})
        self.assertEqual(response.status_code,200)
        cookie=response.headers["Set-Cookie"]
        for attribute in ("Secure","HttpOnly","SameSite=Strict"):
            self.assertIn(attribute,cookie)
        return {"X-CSRF-Token":response.json["csrf"]}

    def test_session_replacement_expiry_and_logout(self):
        self.assertFalse(self.client.get("/api/v1/session").json["authenticated"])
        h=self.login()
        self.assertTrue(self.client.get("/api/v1/session").json["authenticated"])
        other=self.app.test_client()
        other_h=self.login(other)
        self.assertEqual(self.client.post("/api/v1/verified-history",json={"action":"list"},headers=h).status_code,401)
        self.assertEqual(other.post("/logout",json={},headers=other_h).status_code,200)
        h=self.login()
        with patch("time.monotonic", return_value=time.monotonic()+901):
            self.assertFalse(self.client.get("/api/v1/session").json["authenticated"])

    def test_login_validation_rate_and_disabled_configuration(self):
        for payload in ([], {"username":1,"password":"password"},
                        {"username":"wrong","password":"wrong"}, {"username":"test","password":"x"*257},
                        {"username":"test","password":"wrong"}):
            self.assertEqual(self.client.post("/login",json=payload).status_code,401)
        self.assertEqual(self.client.post("/login",json={}).status_code,429)
        with patch.dict(os.environ,{"GORK_USERNAME":""}):
            app=create_app()
            try:
                self.assertEqual(app.test_client().post("/login",json={}).status_code,503)
            finally:
                app.extensions["research_jobs"].close()

    def test_headers_and_strict_json(self):
        h=self.login()
        uri="/api/v1/research-jobs"
        for text in ('{"action":"submit","config":{"seed":1,"seed":2}}',
                     '{"action":"submit","config":{"seed":NaN}}'):
            r=self.client.post(uri,data=text,content_type="application/json",headers=h)
            self.assertEqual(r.status_code,400)
        r=self.client.post(uri,data=" "*8193,content_type="application/json",headers=h)
        self.assertEqual(r.status_code,413)
        r=self.client.get("/health")
        self.assertFalse(r.json["real_money"])
        self.assertIn("frame-ancestors 'none'",r.headers["Content-Security-Policy"])
        self.assertEqual(r.headers["Cache-Control"],"no-store")
        self.assertEqual(self.client.post(uri,json={"action":"submit","config":{}},headers={**h,"Sec-Fetch-Site":"cross-site"}).status_code,403)

    def test_malformed_endpoint_requests_and_disabled_history(self):
        h=self.login()
        for path, body in (
            ("/api/v1/history/verify",{}), ("/api/v1/history/preview",{}),
            ("/api/v1/execution-lab",{"extra":1}), ("/api/v1/research-v3",{}),
            ("/api/v1/research-v3",{"action":"get","id":"bad"}),
            ("/api/v1/research-jobs",{"action":"submit","config":[]}),
            ("/api/v1/research-jobs",{"action":"unknown","id":"bad"}),
            ("/api/v1/research-jobs",{"action":"status","id":"bad"}),
            ("/api/v1/verified-history",[]), ("/api/v1/analysts",{"mode":123}),
            ("/api/v1/analysts",{"mode":"unknown"}), ("/api/v1/risk",{"extra":1}),
        ):
            with self.subTest(path=path,body=body):
                self.assertEqual(self.client.post(path,json=body,headers=h).status_code,400)
        p=self.client.post("/api/v1/history/preview",json={"id":"0"*8+"-"+"0"*4+"-"+"0"*4+"-"+"0"*4+"-"+"0"*12},headers=h)
        self.assertEqual(p.status_code,503)
        self.assertFalse(self.client.get("/api/v1/history/diagnostics").json["enabled"])
        with patch.dict(os.environ,{"GORK_RESEARCH_DB":""}):
            for path in ("/api/v1/research-v3","/api/v1/verified-history"):
                self.assertEqual(self.client.post(path,json={"action":"list"},headers=h).status_code,503)
        with patch.dict(os.environ,{"GORK_RESEARCH_DB":str(Path(self.temp.name)/"missing"/"invalid.db")}):
            self.assertEqual(self.client.post("/api/v1/verified-history",json={"action":"list"},headers=h).status_code,503)

    def test_verified_job_lifecycle_via_api(self):
        h=self.login()
        path="/api/v1/research-jobs"
        submitted=self.client.post(path,json={"action":"submit","config":{"bets_to_simulate":1}},headers=h)
        self.assertEqual(submitted.status_code,202)
        key=submitted.json["id"]
        for _ in range(100):
            status=self.client.post(path,json={"action":"status","id":key},headers=h).json
            if status["status"]=="complete":
                break
            time.sleep(0.01)
        self.assertEqual(status["status"],"complete")
        self.assertEqual(status["events_processed"],1)
        record=status["result"]["experiment_id"]
        listed=self.client.post(path,json={"action":"list"},headers=h).json["jobs"]
        self.assertTrue(any(j["id"]==key and j["status"]=="complete" for j in listed))
        self.assertFalse(self.client.post(path,json={"action":"cancel","id":key},headers=h).json["cancelled"])
        self.assertTrue(self.client.post(path,json={"action":"discard","id":key},headers=h).json["discarded"])
        history=self.client.post("/api/v1/verified-history",json={"action":"get","id":record},headers=h)
        self.assertEqual(history.status_code,200)
        self.assertTrue(history.json["result"]["verification"]["verified"])
