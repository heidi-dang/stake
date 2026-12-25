"""Disposable loopback WSGI process, measured API lifecycle, and previous-version restore."""
import argparse
import http.client
import json
import math
import os
import secrets
import socket
import sqlite3
import statistics
import subprocess
import sys
import tempfile
import time
from contextlib import contextmanager, closing
from http.cookies import SimpleCookie
from pathlib import Path

from werkzeug.security import generate_password_hash
from core.experiment_store import ExperimentStore


class Probe:
    def __init__(self, port, samples):
        self.port = port
        self.samples = samples
        self.cookie = ""
        self.csrf = ""

    def request(self, path, body=None, expected=200, category=None):
        headers = {"Content-Type": "application/json"}
        if self.cookie:
            headers["Cookie"] = self.cookie
        if self.csrf:
            headers["X-CSRF-Token"] = self.csrf
        start = time.perf_counter()
        with closing(http.client.HTTPConnection("127.0.0.1", self.port, timeout=5)) as conn:
            conn.request("GET" if body is None else "POST", path,
                         None if body is None else json.dumps(body), headers)
            response = conn.getresponse()
            payload = json.loads(response.read())
            elapsed = (time.perf_counter() - start) * 1000
            if response.status != expected:
                raise RuntimeError(f"{path}: expected {expected}, got {response.status}")
            if category:
                self.samples.setdefault(category, []).append(elapsed)
            if path == "/login":
                cookie = SimpleCookie(response.getheader("Set-Cookie"))
                assert cookie["session"]["secure"] and cookie["session"]["httponly"]
                assert cookie["session"]["samesite"].lower() == "strict"
                self.cookie = "session=" + cookie["session"].value
                self.csrf = payload["csrf"]
            return payload

    def login(self, password):
        self.request("/login", {"username": "probe", "password": password}, category="login")

    def job(self, action, expected=200, category=None, **fields):
        return self.request("/api/v1/research-jobs", {"action": action, **fields},
                            expected, category)

    def terminal(self, key):
        deadline = time.monotonic() + 15
        while time.monotonic() < deadline:
            status = self.job("status", id=key, category="status")
            if status["status"] in ("complete", "cancelled", "failed"):
                return status
            time.sleep(.01)
        raise RuntimeError("Job did not terminate within the probe deadline")


@contextmanager
def service(root, db, password_hash, samples):
    with closing(socket.socket()) as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    env = dict(os.environ, GORK_USERNAME="probe", GORK_PASSWORD_HASH=password_hash,
               GORK_SESSION_SECRET=secrets.token_hex(32), GORK_RESEARCH_DB=str(db),
               GORK_HISTORY_ENABLED="0")
    env.pop("GORK_HISTORY_API_TOKEN", None)
    # Password is not passed on the command line. The test is local HTTP, not a TLS certification.
    proc = subprocess.Popen([sys.executable, "-m", "waitress", "--listen=127.0.0.1:"+str(port),
                             "--threads=4", "the_gork_v2:app"], cwd=root, env=env,
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        client = Probe(port, samples)
        deadline = time.monotonic()+10
        while True:
            if proc.poll() is not None or time.monotonic() > deadline:
                raise RuntimeError("Private WSGI process failed to start")
            try:
                health = client.request("/health", category="health")
                assert health == {"mode": "offline", "real_money": False}
                break
            except (OSError, http.client.HTTPException):
                time.sleep(.05)
        yield client
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=10)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait(timeout=5)
            raise RuntimeError("WSGI process did not stop within deadline")


def summarize(samples):
    return {name: {"count": len(values), "median_ms": statistics.median(values),
                   "p95_ms": sorted(values)[math.ceil(.95*len(values))-1],
                   "max_ms": max(values)} for name, values in samples.items()}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--previous", type=Path, required=True)
    args = parser.parse_args()
    root, previous = Path.cwd(), args.previous.resolve()
    output = Path("operational-evidence")
    output.mkdir(exist_ok=True)
    samples, cancellations = {}, []
    password = secrets.token_urlsafe(32)
    hash_value = generate_password_hash(password)
    with tempfile.TemporaryDirectory() as directory:
        db = Path(directory) / "candidate.db"
        backup = Path(directory) / "rollback.db"
        with service(root, db, hash_value, samples) as client:
            client.request("/api/v1/research-jobs", {"action":"list"}, expected=401)
            client.login(password)
            key = client.job("submit", 202, "submit", config={"bets_to_simulate":1000})["id"]
            completed = client.terminal(key)
            assert completed["status"] == "complete"
            record = completed["result"]["experiment_id"]
            payload = client.request("/api/v1/verified-history", {"action":"get","id":record}, category="history")
            assert payload["result"]["verification"]["verified"]
            for _ in range(10):
                client.request("/api/v1/research-jobs", {"action":"list"}, category="journal")
            # Race a cancellation against genuine bounded execution; never force an artificial delay.
            for seed in range(5):
                job = client.job("submit", 202, "submit",
                    config={"bets_to_simulate":10000,"starting_balance":100000,"loss_cap":100000,"seed":seed})["id"]
                start = time.perf_counter()
                accepted = client.job("cancel", category="cancel", id=job)["cancelled"]
                state = client.terminal(job)
                elapsed = (time.perf_counter()-start)*1000
                cancellations.append({"accepted": accepted, "terminal": state["status"], "elapsed_ms": elapsed})
                if accepted:
                    assert state["status"] == "cancelled" and "result" not in state
                else:
                    assert state["status"] == "complete"
                client.job("discard", id=job)
        ExperimentStore(db).backup(backup)
        with closing(sqlite3.connect(backup)) as connection:
            assert connection.execute("PRAGMA integrity_check").fetchone() == ("ok",)
        with service(previous, backup, hash_value, samples) as rollback:
            rollback.login(password)
            restored = rollback.request("/api/v1/verified-history", {"action":"get","id":record}, category="rollback_history")
            assert restored == payload
            recovered = rollback.job("status", id=key, category="rollback_status")
            assert recovered["status"] == "complete" and recovered["result"]["experiment_id"] == record
        summary = summarize(samples)
        evidence = {"scope":"isolated loopback WSGI process; no production TLS/host load",
                    "candidate": subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip(),
                    "rollback": subprocess.check_output(["git","rev-parse","HEAD"],cwd=previous,text=True).strip(),
                    "api":summary,"cancellation":cancellations,"rollback_verified":True}
        (output/"probe.json").write_text(json.dumps(evidence,indent=2))
        print(json.dumps(evidence,indent=2))
        assert any(item["accepted"] for item in cancellations), "Cancellation race was not exercised"
        assert all(item["elapsed_ms"] <= 5000 for item in cancellations if item["accepted"])
        assert all(item["max_ms"] <= 5000 for item in summary.values())


if __name__ == "__main__":
    main()
