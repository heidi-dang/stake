import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from werkzeug.security import generate_password_hash
from the_gork_v2 import create_app
from core.experiment_store import ExperimentStore
from core.research_contract import ResearchConfig

class VerifiedHistoryTests(unittest.TestCase):
    def test_auth_and_history(self):
        with tempfile.TemporaryDirectory() as d:
            path=str(Path(d)/"research.db")
            key=ExperimentStore(path).record_experiment(ResearchConfig(seed=42))
            with patch.dict(os.environ,{"GORK_RESEARCH_DB":path,"GORK_USERNAME":"test",
                    "GORK_PASSWORD_HASH":generate_password_hash("password")}):
                client=create_app().test_client()
                url="/api/v1/verified-history"
                self.assertEqual(client.post(url,json={"action":"list"}).status_code,401)
                login=client.post("/login",json={"username":"test","password":"password"})
                headers={"X-CSRF-Token":login.json["csrf"]}
                self.assertEqual(client.post(url,json={"action":"list"}).status_code,403)
                self.assertEqual(client.post(url,json={"action":"list"},headers=headers).json["records"],[key])
                self.assertTrue(client.post(url,json={"action":"report","id":key},headers=headers).json["accounting_verified"])
                self.assertEqual(client.post(url,json={"action":"get","id":"bad"},headers=headers).status_code,400)
                self.assertEqual(client.post(url,json={"action":"get","id":"0"*64},headers=headers).status_code,404)
                self.assertEqual(client.post(url,json={"action":"list","limit":1,"offset":0},headers=headers).json["records"],[key])
                self.assertEqual(client.post(url,json={"action":"list","limit":1,"offset":1},headers=headers).json["records"],[])
                for data in ({"action":"list","limit":0}, {"action":"list","offset":True},
                             {"action":"list","unknown":1}, {"action":"get","id":key,"extra":1}):
                    self.assertEqual(client.post(url,json=data,headers=headers).status_code,400)
                self.assertEqual(client.post(url,json={"action":"get","id":key},headers=headers).json["result"]["config"]["seed"],42)
