import os
import tempfile
import unittest
from unittest.mock import patch
from werkzeug.security import generate_password_hash
from the_gork_v2 import create_app

class V3WebTests(unittest.TestCase):
    def test_authenticated_storage(self):
        with tempfile.TemporaryDirectory() as folder, patch.dict(os.environ, {
            "GORK_USERNAME":"researcher","GORK_PASSWORD_HASH":generate_password_hash("test-password"),
            "GORK_RESEARCH_DB":folder+"/research.sqlite"}):
            app=create_app()
            client=app.test_client()
            url="/api/v1/research-v3"
            self.assertEqual(client.post(url,json={"action":"list"}).status_code,401)
            login=client.post("/login",json={"username":"researcher","password":"test-password"})
            headers={"X-CSRF-Token":login.json["csrf"]}
            self.assertEqual(client.post(url,json={"action":"list"}).status_code,403)
            self.assertEqual(client.post(url,json={"action":"record","events":1000000000},headers=headers).status_code,400)
            result=client.post(url,json={"action":"record"},headers=headers)
            self.assertEqual(result.status_code,200)
            key=result.json["id"]
            self.assertEqual(client.post(url,json={"action":"get","id":key},headers=headers).json["result"]["events"],10000)
            self.assertEqual(len(client.post(url,json={"action":"list"},headers=headers).json["records"]),1)
