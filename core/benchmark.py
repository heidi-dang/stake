"""Independent probability propagation for the fixed capped educational study."""
from collections import defaultdict
from functools import lru_cache
from statistics import mean
import hashlib
import json
import sys

@lru_cache(maxsize=1)
def benchmark():
    # Integer displacement from initial 100, peak displacement.
    states={(0,0):1.0}
    stopped=defaultdict(float)
    expected_events=expected_loss=0.0
    for _ in range(1000):
        nxt=defaultdict(float)
        for (x,h),mass in states.items():
            if x-1 < -10 or h-x+1>10:
                stopped["capital_loss_limit" if x-1 < -10 else "peak_drawdown_limit"]+=mass
                expected_loss-=x*mass
                continue
            expected_events+=mass
            for step,p in ((1,.495),(-1,.505)):
                y=x+step
                if y<=-10:
                    stopped["capital_loss_limit"]+=mass*p
                    expected_loss-=y*mass*p
                else:
                    nxt[y,max(h,y)]+=mass*p
        states=nxt
    stopped["event_limit"]=sum(states.values())
    expected_loss-=sum(x*m for (x,h),m in states.items())
    return {"stop_probabilities":dict(stopped),"expected_loss_vu":expected_loss,
            "expected_events":expected_events,"probability_mass":sum(stopped.values()),
            "note":"Finite-state probability propagation with floating-point arithmetic; fixed synthetic model."}

def compare(runs):
    b=benchmark()
    losses=[100-float(r["final_balance"]) for r in runs]
    exact=b["expected_loss_vu"]
    return {"benchmark":b,"observed_minus_model_vu":mean(losses)-exact,
            "convergence":[{"trials":n,"mean_loss_vu":mean(losses[:n]),"absolute_error_vu":abs(mean(losses[:n])-exact)} for n in (10,25,50,100) if n<=len(losses)],
            "note":"Nested sample checkpoints are descriptive; error need not decrease monotonically."}

def fingerprint(runs):
    payload={"model":"fixed-capped-v2","python":sys.version.split()[0],"runs":runs}
    return hashlib.sha256(json.dumps(payload,sort_keys=True,separators=(",",":"),allow_nan=False).encode()).hexdigest()
