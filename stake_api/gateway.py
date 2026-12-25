"""Bounded historical preview subprocess, isolated from local session secrets."""
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path
from threading import Lock
from .history import PreviewError, PROVIDER_CONTRACT_VERIFIED

class Gateway:
    def __init__(self):
        self.lock=Lock()
        self.next=0
        self.failures=0
    def diagnostics(self):
        enabled=PROVIDER_CONTRACT_VERIFIED and os.environ.get("GORK_HISTORY_ENABLED")=="1"
        configured=bool(os.environ.get("GORK_HISTORY_API_TOKEN"))
        return {"enabled":enabled,"credential_configured":configured,
                "busy":self.lock.locked(),"cooldown_seconds":max(0,round(self.next-time.monotonic())),
                "consecutive_failures":self.failures,"timeout_seconds":12,
                "live_verified":False,"real_money":False}
    def preview(self,record_id):
        if not isinstance(record_id,str) or not re.fullmatch(r"[0-9a-fA-F]{8}(?:-[0-9a-fA-F]{4}){3}-[0-9a-fA-F]{12}",record_id):
            raise PreviewError("invalid_record_id")
        if not PROVIDER_CONTRACT_VERIFIED or os.environ.get("GORK_HISTORY_ENABLED")!="1" or not os.environ.get("GORK_HISTORY_API_TOKEN"):
            raise PreviewError("historical_access_disabled")
        if not self.lock.acquire(False): raise PreviewError("busy")
        try:
            if time.monotonic()<self.next: raise PreviewError("cooldown")
            self.next=time.monotonic()+5
            started=time.monotonic()
            try:
                p=subprocess.run([sys.executable,"-m","stake_api.history_worker"],input=json.dumps({"id":record_id}),text=True,capture_output=True,timeout=12,cwd=Path(__file__).resolve().parent.parent,env={"GORK_HISTORY_API_TOKEN":os.environ["GORK_HISTORY_API_TOKEN"]})
                if p.returncode: raise ValueError()
                result=json.loads(p.stdout)
                if not isinstance(result,dict) or result.get("source")!="historical_preview" or result.get("active") is not False: raise ValueError()
            except (subprocess.TimeoutExpired,OSError,ValueError):
                self.failures+=1
                self.next=time.monotonic()+(300 if self.failures>=3 else 60)
                raise PreviewError("historical_request_failed") from None
            self.failures=0
            result["latency_ms"]=round((time.monotonic()-started)*1000)
            return result
        finally:
            self.lock.release()
