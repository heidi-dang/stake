"""Bounded local background jobs for offline research only."""
from concurrent.futures import ThreadPoolExecutor
from threading import Lock
from uuid import uuid4
from .research_contract import ResearchConfig
from .research_service import execute

class ResearchJobs:
    def __init__(self,store=None):
        self._store=store
        self._pool=ThreadPoolExecutor(max_workers=1)
        self._lock=Lock()
        self._jobs={}
        self._closed=False

    def submit(self,config):
        if not isinstance(config,ResearchConfig):
            raise ValueError("Invalid configuration")
        with self._lock:
            if self._closed or len(self._jobs)>=16:
                raise RuntimeError("Job capacity exhausted")
            key=uuid4().hex
            self._jobs[key]=self._pool.submit(self._execute,config)
            return key

    def _execute(self,config):
        result=execute(config)
        if self._store is not None:
            key=self._store.save_experiment(result)
            return dict(result,experiment_id=key)
        return result

    def status(self,key):
        with self._lock:
            f=self._jobs[key]
            if f.cancelled():
                return {"status":"cancelled"}
            if not f.done():
                return {"status":"running" if f.running() else "queued"}
            if f.exception() is not None:
                return {"status":"failed"}
            return {"status":"complete","result":f.result()}

    def cancel(self,key):
        with self._lock:
            return self._jobs[key].cancel()

    def discard(self,key):
        with self._lock:
            if not self._jobs[key].done():
                raise RuntimeError("Job still active")
            del self._jobs[key]

    def close(self):
        with self._lock:
            self._closed=True
        self._pool.shutdown(wait=True,cancel_futures=True)
