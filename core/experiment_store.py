"""Persistent verified offline experiment records."""
import json
import sqlite3
from contextlib import closing
from .research_store import ResearchStore,canonical,digest
from .research_contract import ResearchConfig
from .research_service import execute

MAX_RECORDS = 10000
MAX_PAYLOAD_BYTES = 1_000_000
MAX_TOTAL_PAYLOAD_BYTES = 64 * 1024 * 1024

class ExperimentStore(ResearchStore):
    def __init__(self,path):
        super().__init__(path)
        with closing(self.connect()) as db, db:
            db.execute("BEGIN IMMEDIATE")
            db.execute("CREATE TABLE IF NOT EXISTS verified_schema (version INTEGER NOT NULL)")
            versions = db.execute("SELECT version FROM verified_schema").fetchall()
            if not versions:
                db.execute("INSERT INTO verified_schema VALUES (1)")
            elif versions != [(1,)]:
                raise ValueError("Unsupported verified experiment schema")
            db.execute("CREATE TABLE IF NOT EXISTS verified_experiments (id TEXT PRIMARY KEY,payload TEXT NOT NULL)")
    def record_experiment(self,config):
        return self.save_experiment(execute(config))
    def save_experiment(self,experiment):
        from .experiment_report import report
        report(experiment)
        payload=canonical(experiment)
        size = len(payload.encode("utf-8"))
        if size > MAX_PAYLOAD_BYTES:
            raise ValueError("Experiment payload too large")
        key=digest(payload)
        with closing(self.connect()) as db, db:
            db.execute("BEGIN IMMEDIATE")
            if not db.execute("SELECT 1 FROM verified_experiments WHERE id=?",(key,)).fetchone():
                count, total = db.execute(
                    "SELECT COUNT(*), COALESCE(SUM(length(CAST(payload AS BLOB))), 0) FROM verified_experiments"
                ).fetchone()
                if count >= MAX_RECORDS or total + size > MAX_TOTAL_PAYLOAD_BYTES:
                    raise ValueError("Experiment storage capacity reached")
            db.execute("INSERT OR IGNORE INTO verified_experiments VALUES (?,?)",(key,payload))
        return key
    def get_experiment(self,key):
        with closing(self.connect()) as db:
            row=db.execute("SELECT payload FROM verified_experiments WHERE id=?",(key,)).fetchone()
        if row is None:
            raise KeyError("Experiment not found")
        if not isinstance(row[0], str) or len(row[0].encode("utf-8")) > MAX_PAYLOAD_BYTES or digest(row[0])!=key:
            raise ValueError("Experiment integrity failure")
        try:
            experiment = json.loads(row[0])
            from .experiment_report import report
            report(experiment)
        except (TypeError, KeyError, ArithmeticError, RecursionError) as exc:
            raise ValueError("Malformed experiment record") from exc
        return experiment

    def list_experiments(self,limit=20,offset=0):
        if type(limit) is not int or not 1<=limit<=100 or type(offset) is not int or not 0<=offset<=MAX_RECORDS:
            raise ValueError("Invalid history limit")
        with closing(self.connect()) as db:
            rows=db.execute("SELECT id FROM verified_experiments ORDER BY rowid DESC LIMIT ? OFFSET ?",(limit,offset)).fetchall()
        return [row[0] for row in rows]

    def describe_experiment(self,key):
        from .experiment_report import report
        return report(self.get_experiment(key))

    def backup(self,destination):
        from pathlib import Path
        target=Path(destination)
        if target.resolve()==self.path.resolve():
            raise ValueError("Backup must use a separate path")
        with target.open("xb"):
            pass
        try:
            with closing(self.connect()) as source, closing(sqlite3.connect(target)) as dest:
                source.backup(dest)
                if dest.execute("PRAGMA integrity_check").fetchone()[0]!="ok":
                    raise ValueError("Backup integrity failure")
        except BaseException:
            target.unlink(missing_ok=True)
            raise
