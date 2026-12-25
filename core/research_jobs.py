"""Bounded local background jobs for offline research only."""
from concurrent.futures import ThreadPoolExecutor
from threading import Event, Lock
from time import monotonic
from uuid import uuid4
from .research_contract import ResearchConfig
from .research_service import execute


class JobCancelled(Exception):
    pass


class ResearchJobs:
    def __init__(self, store=None, journal=None):
        self._store = store
        self._journal = journal
        self._pool = ThreadPoolExecutor(max_workers=1)
        self._lock = Lock()
        self._jobs = {}
        self._configs = {}
        self._cancel = {}
        self._progress = {}
        self._committing = set()
        self._closed = False

    def submit(self, config):
        if not isinstance(config, ResearchConfig):
            raise ValueError("Invalid configuration")
        with self._lock:
            if self._closed:
                raise RuntimeError("Worker closed")
            for key, previous in self._configs.items():
                if previous == config and not self._jobs[key].done() and not self._cancel[key].is_set():
                    return key
            if len(self._jobs) >= 16:
                raise RuntimeError("Job capacity exhausted")
            key = uuid4().hex
            if self._journal is not None:
                self._journal.create_job(key,config)
            self._configs[key] = config
            self._cancel[key] = Event()
            self._progress[key] = 0
            self._jobs[key] = self._pool.submit(self._execute, key, config)
            return key

    def _execute(self, key, config):
        deadline = monotonic() + 15.0

        def checkpoint(events):
            with self._lock:
                if self._cancel[key].is_set():
                    raise JobCancelled()
                if monotonic() >= deadline:
                    raise TimeoutError("Research execution deadline exceeded")
                self._progress[key] = events

        try:
            if self._journal is not None:
                self._journal.update_job(key,"running")
            checkpoint(0)
            result = execute(config, checkpoint=checkpoint)
            with self._lock:
                if self._cancel[key].is_set():
                    raise JobCancelled()
                if monotonic() >= deadline:
                    raise TimeoutError("Research execution deadline exceeded")
                self._committing.add(key)
            if self._journal is not None:
                record = self._journal.save_experiment(result,job_id=key)
                return dict(result, experiment_id=record)
            if self._store is not None:
                record = self._store.save_experiment(result)
                return dict(result, experiment_id=record)
            return result
        except Exception as error:
            if self._journal is not None:
                status = "cancelled" if isinstance(error,JobCancelled) else "failed"
                reason = "execution_timeout" if isinstance(error,TimeoutError) else "execution_failed" if status=="failed" else None
                self._journal.update_job(key,status,self._progress[key],reason)
            raise

    def status(self, key):
        with self._lock:
            if key not in self._jobs and self._journal is not None:
                return self._journal.get_job(key)
            future = self._jobs[key]
            progress = {"events_processed": self._progress[key],
                        "event_budget": self._configs[key].bets_to_simulate}
            if future.cancelled():
                return dict(progress, status="cancelled")
            if not future.done():
                state = "running" if future.running() else "queued"
                if self._cancel[key].is_set():
                    state = "cancelling"
                return dict(progress, status=state)
            error = future.exception()
            if isinstance(error, JobCancelled):
                return dict(progress, status="cancelled")
            if isinstance(error, TimeoutError):
                return dict(progress, status="failed", reason="execution_timeout")
            if error is not None:
                return dict(progress, status="failed", reason="execution_failed")
            return dict(progress, status="complete", result=future.result())

    def cancel(self, key):
        with self._lock:
            if key not in self._jobs and self._journal is not None:
                self._journal.get_job(key)
                return False
            future = self._jobs[key]
            if future.done() or key in self._committing:
                return False
            self._cancel[key].set()
            if future.cancel() and self._journal is not None:
                self._journal.update_job(key,"cancelled")
            return True

    def discard(self, key):
        with self._lock:
            if key not in self._jobs and self._journal is not None:
                self._journal.get_job(key)
                self._journal.discard_job(key)
                return
            if not self._jobs[key].done():
                raise RuntimeError("Job still active")
            if self._journal is not None:
                self._journal.discard_job(key)
            del self._jobs[key]
            del self._configs[key]
            del self._cancel[key]
            del self._progress[key]
            self._committing.discard(key)

    def close(self):
        with self._lock:
            self._closed = True
            for key, future in self._jobs.items():
                if not future.done() and key not in self._committing:
                    self._cancel[key].set()
                    if future.cancel() and self._journal is not None:
                        self._journal.update_job(key,"cancelled")
        self._pool.shutdown(wait=True, cancel_futures=True)
