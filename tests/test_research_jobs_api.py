import os
import unittest
from unittest.mock import patch
from werkzeug.security import generate_password_hash
from the_gork_v2 import create_app

class JobAPITests(unittest.TestCase):
    def test_boundaries(self):
        with patch.dict(os.environ,{"GORK_USERNAME":"test","GORK_PASSWORD_HASH":generate_password_hash("password")}):
            client=create_app().test_client()
            url="/api/v1/research-jobs"
            self.assertEqual(client.post(url,json={"action":"submit","config":{}}).status_code,401)
            login=client.post("/login",json={"username":"test","password":"password"})
            headers={"X-CSRF-Token":login.json["csrf"]}
            self.assertEqual(client.post(url,json={"action":"submit","config":{}}).status_code,403)
            self.assertEqual(client.post(url,json={"action":"submit","config":{"seed":-1}},headers=headers).status_code,400)
            self.assertEqual(client.post(url,json={"action":"status","id":"0"*32},headers=headers).status_code,404)
            response=client.post(url,json={"action":"submit","config":{"bets_to_simulate":1}},headers=headers)
            self.assertEqual(response.status_code,202)
            self.assertEqual(client.post(url,json={"action":"status","id":response.json["id"]},headers=headers).status_code,200)
