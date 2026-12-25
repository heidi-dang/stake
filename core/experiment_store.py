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
                db.execute("INSERT INTO verified_schema VALUES (2)")
            elif versions not in ([(1,)], [(2,)]):
                raise ValueError("Unsupported verified experiment schema")
            db.execute("CREATE TABLE IF NOT EXISTS verified_experiments (id TEXT PRIMARY KEY,payload TEXT NOT NULL)")
            db.execute("""CREATE TABLE IF NOT EXISTS verified_jobs (
                id TEXT PRIMARY KEY, config TEXT NOT NULL, status TEXT NOT NULL,
                events INTEGER NOT NULL DEFAULT 0, experiment_id TEXT,
                reason TEXT, updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )""")
            if versions == [(1,)]:
                db.execute("UPDATE verified_schema SET version=2")
    def record_experiment(self,config):
        return self.save_experiment(execute(config))
    def save_experiment(self,experiment, *, job_id=None):
        from .experiment_report import report
        verified = report(experiment)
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
            if job_id is not None:
                changed = db.execute("UPDATE verified_jobs SET status='complete',events=?,experiment_id=?,reason=NULL,updated_at=CURRENT_TIMESTAMP WHERE id=? AND status='running' AND config=?", (verified["events"],key,job_id,canonical(experiment["config"]))).rowcount
                if changed != 1:
                    raise ValueError("Job persistence state conflict")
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

    def create_job(self, key, config):
        with closing(self.connect()) as db, db:
            db.execute("BEGIN IMMEDIATE")
            if db.execute("SELECT COUNT(*) FROM verified_jobs").fetchone()[0] >= MAX_RECORDS:
                raise ValueError("Job journal capacity reached")
            db.execute("INSERT INTO verified_jobs(id,config,status) VALUES (?,?,?)",
                       (key, canonical(config.payload()), "queued"))

    def update_job(self, key, status, events=0, reason=None):
        with closing(self.connect()) as db, db:
            changed = db.execute("""UPDATE verified_jobs SET status=?,events=?,reason=?,
                updated_at=CURRENT_TIMESTAMP WHERE id=? AND status IN ('queued','running')""",
                (status, events, reason, key)).rowcount
            if changed != 1:
                raise ValueError("Job journal state conflict")

    def recover_interrupted_jobs(self):
        # Never automatically rerun work after an unclean shutdown.
        with closing(self.connect()) as db, db:
            return db.execute("""UPDATE verified_jobs SET status='failed',
                reason='interrupted_by_restart',updated_at=CURRENT_TIMESTAMP
                WHERE status IN ('queued','running')""").rowcount

    def list_jobs(self, limit=20):
        if type(limit) is not int or not 1<=limit<=100:
            raise ValueError("Invalid job history limit")
        with closing(self.connect()) as db:
            rows = db.execute("SELECT id,status,events,reason,updated_at FROM verified_jobs ORDER BY rowid DESC LIMIT ?",(limit,)).fetchall()
        return [{"id":row[0],"status":row[1],"events_processed":row[2],"reason":row[3],"updated_at":row[4]} for row in rows]

    def get_job(self, key):
        with closing(self.connect()) as db:
            row = db.execute("SELECT config,status,events,experiment_id,reason FROM verified_jobs WHERE id=?", (key,)).fetchone()
        if row is None:
            raise KeyError("Job not found")
        config = ResearchConfig(**json.loads(row[0]))
        result = {"status": row[1], "events_processed": row[2], "event_budget": config.bets_to_simulate}
        if row[4] is not None:
            result["reason"] = row[4]
        if row[1] == "complete":
            result["result"] = dict(self.get_experiment(row[3]), experiment_id=row[3])
        return result

    def discard_job(self, key):
        with closing(self.connect()) as db, db:
            changed = db.execute("DELETE FROM verified_jobs WHERE id=? AND status IN ('complete','failed','cancelled')", (key,)).rowcount
            if changed != 1:
                raise RuntimeError("Job still active or missing")

    def backup(self,destination):
        from pathlib import Path
        target=Path(destination)
        if target.resolve()==self.path.resolve():
            raise ValueError("Backup must use a separate path")
        import os
        fd = os.open(target, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        os.close(fd)
        try:
            with closing(self.connect()) as source, closing(sqlite3.connect(target)) as dest:
                source.backup(dest)
                if dest.execute("PRAGMA integrity_check").fetchone()[0]!="ok":
                    raise ValueError("Backup integrity failure")
        except BaseException:
            target.unlink(missing_ok=True)
            raise
