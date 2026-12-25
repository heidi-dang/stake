"""Local persistence for fixed offline RNG research."""
import argparse
import hashlib
import json
import os
import sqlite3
import stat
from contextlib import closing
from pathlib import Path
from .hpc_research import run

def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)

def digest(payload):
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()

class ResearchStore:
    def __init__(self, path):
        self.path = Path(path)
        # New databases are private even under a permissive operator umask.
        try:
            fd = os.open(self.path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        except FileExistsError:
            # Existing databases may predate the private-file policy. Reject symlinks
            # and nonregular targets, repair only files owned by this process user.
            if self.path.is_symlink():
                raise ValueError("Research database must not be a symlink")
            fd = os.open(self.path, os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0))
            try:
                info = os.fstat(fd)
                if not stat.S_ISREG(info.st_mode):
                    raise ValueError("Research database must be a regular file")
                if os.name == "posix":
                    if info.st_uid != os.geteuid():
                        raise PermissionError("Research database owner mismatch")
                    if info.st_mode & 0o077:
                        os.fchmod(fd, 0o600)
            finally:
                os.close(fd)
        else:
            os.close(fd)
        with closing(self.connect()) as db, db:
            db.execute("""CREATE TABLE IF NOT EXISTS rng_experiments (
                id TEXT PRIMARY KEY, payload TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )""")

    def connect(self):
        return sqlite3.connect(self.path, timeout=5)

    def record(self, events=10000, seed=0):
        result = run(events, seed)
        payload = canonical(result)
        key = digest(payload)
        with closing(self.connect()) as db, db:
            db.execute("BEGIN IMMEDIATE")
            if not db.execute("SELECT 1 FROM rng_experiments WHERE id=?", (key,)).fetchone() and db.execute("SELECT COUNT(*) FROM rng_experiments").fetchone()[0] >= 10000:
                raise ValueError("Research record limit reached")
            db.execute("INSERT OR IGNORE INTO rng_experiments(id,payload) VALUES (?,?)",
                       (key,payload))
        return key

    def get(self, key):
        with closing(self.connect()) as db:
            row = db.execute("SELECT payload FROM rng_experiments WHERE id=?", (key,)).fetchone()
        if row is None:
            raise KeyError("Experiment not found")
        if digest(row[0]) != key:
            raise ValueError("Stored payload integrity check failed")
        return json.loads(row[0])

    def recent(self, limit=20):
        if type(limit) is not int or not 1 <= limit <= 100:
            raise ValueError("Invalid history limit")
        with closing(self.connect()) as db:
            rows = db.execute("SELECT id,created_at FROM rng_experiments ORDER BY created_at DESC,id LIMIT ?",(limit,)).fetchall()
        return [{"id":key,"created_at":created} for key,created in rows]

    def compare(self, first, second):
        a,b = self.get(first),self.get(second)
        return {"first":first,"second":second,"same_model":a["model"]==b["model"],
                "first_events":a["events"],"second_events":b["events"],
                "first_z_score":a["z_score"],"second_z_score":b["z_score"],
                "note":"Descriptive comparison only; not a strategy ranking."}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", required=True)
    sub = parser.add_subparsers(dest="command", required=True)
    record = sub.add_parser("record")
    record.add_argument("--events",type=int,default=10000)
    record.add_argument("--seed",type=int,default=0)
    sub.add_parser("list")
    get = sub.add_parser("get")
    get.add_argument("id")
    compare = sub.add_parser("compare")
    compare.add_argument("first")
    compare.add_argument("second")
    args = parser.parse_args()
    store = ResearchStore(args.db)
    if args.command == "record":
        result = {"id":store.record(args.events,args.seed)}
    elif args.command == "list":
        result = store.recent()
    elif args.command == "get":
        result = store.get(args.id)
    else:
        result = store.compare(args.first,args.second)
    print(json.dumps(result,indent=2))

if __name__ == "__main__":
    main()
