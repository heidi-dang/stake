"""Explicit local performance measurement for fixed offline RNG validation."""
import argparse
import json
import platform
import time
from .hpc_research import run

def measure(events=10000):
    if type(events) is not int or not 1 <= events <= 1_000_000:
        raise ValueError("Benchmark size must be between 1 and 1000000")
    start = time.perf_counter()
    result = run(events,42)
    elapsed = time.perf_counter()-start
    return {"events":events,"seconds":elapsed,
            "events_per_second":events/max(elapsed,1e-12),
            "python":platform.python_version(),"machine":platform.machine(),
            "fingerprint":result["fingerprint"],
            "note":"Measured locally; not a billion-event throughput certification."}

if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--events",type=int,default=10000)
    print(json.dumps(measure(parser.parse_args().events),indent=2))
