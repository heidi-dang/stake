"""Private application restart and backup/restore exercise using isolated fixtures."""
import os
import tempfile
import time
import unittest
from pathlib import Path
from unittest.mock import patch
from werkzeug.security import generate_password_hash
from core.experiment_store import ExperimentStore
from the_gork_v2 import create_app


class OperationalRecoveryTests(unittest.TestCase):
    def test_restart_backup_restore_and_session_revocation(self):
        with tempfile.TemporaryDirectory() as directory, patch.dict(os.environ,{
                "GORK_USERNAME":"test","GORK_PASSWORD_HASH":generate_password_hash("fixture"),
                "GORK_SESSION_SECRET":"temporary-test-secret-not-for-production",
                "GORK_HISTORY_ENABLED":"0","GORK_RESEARCH_DB":str(Path(directory)/"original.db")}):
            def create():
                app=create_app()
                self.addCleanup(app.extensions["research_jobs"].close)
                return app
            def auth(client):
                r=client.post("/login",json={"username":"test","password":"fixture"})
                self.assertEqual(r.status_code,200)
                return {"X-CSRF-Token":r.json["csrf"]}

            app=create()
            client=app.test_client()
            h=auth(client)
            key=client.post("/api/v1/research-jobs",json={"action":"submit","config":{"bets_to_simulate":2}},headers=h).json["id"]
            for _ in range(100):
                status=client.post("/api/v1/research-jobs",json={"action":"status","id":key},headers=h).json
                if status["status"]=="complete":
                    break
                time.sleep(0.01)
            self.assertEqual(status["status"],"complete")
            cookie=client.get_cookie("session").value
            record=status["result"]["experiment_id"]
            app.extensions["research_jobs"].close()
            store=ExperimentStore(os.environ["GORK_RESEARCH_DB"])
            backup=Path(directory)/"backup.db"
            store.backup(backup)
            if os.name=="posix":
                self.assertEqual(backup.stat().st_mode & 0o777,0o600)
                self.assertEqual(store.path.stat().st_mode & 0o777,0o600)
            with patch.dict(os.environ,{"GORK_RESEARCH_DB":str(backup)}):
                restored=create()
                replacement=restored.test_client()
                replacement.set_cookie("session",cookie)
                self.assertFalse(replacement.get("/api/v1/session").json["authenticated"])
                h2=auth(replacement)
                self.assertFalse(replacement.get("/health").json["real_money"])
                recovered=replacement.post("/api/v1/research-jobs",json={"action":"status","id":key},headers=h2)
                self.assertEqual(recovered.json,status)
                result=replacement.post("/api/v1/verified-history",json={"action":"get","id":record},headers=h2)
                self.assertEqual(result.status_code,200)
                self.assertTrue(result.json["result"]["verification"]["verified"])
                restored.extensions["research_jobs"].close()
