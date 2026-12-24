"""Bounded-memory offline RNG validation, not a strategy simulator."""
import hashlib
import json
import math
import platform
import random
from fractions import Fraction

MAX_EVENTS = 1_000_000_000
CHUNK = 100_000

def exact_moments(n):
    if type(n) is not int or not 1 <= n <= MAX_EVENTS:
        raise ValueError("Invalid sample size")
    p = Fraction(99, 200)
    return n*p, n*p*(1-p)

def run(n=10000, seed=0):
    """Explicit CLI-only research; runtime scales linearly with n."""
    expected, variance = exact_moments(n)
    if type(seed) is not int or not 0 <= seed < 2**64:
        raise ValueError("Invalid seed")
    rng = random.Random(seed)
    wins = done = 0
    checkpoints = []
    targets = sorted({max(1,n//10), max(1,n//2), n})
    for target in targets:
        while done < target:
            size = min(CHUNK, target-done)
            wins += sum(rng.randrange(1000) < 495 for _ in range(size))
            done += size
        checkpoints.append({"events":done,"wins":wins,"win_rate":wins/done})
    metadata = {"model":"fixed-bernoulli-v1","events":n,"seed":seed,
                "python":platform.python_version(),"wins":wins}
    fingerprint = hashlib.sha256(json.dumps(metadata,sort_keys=True).encode()).hexdigest()
    return dict(metadata, losses=n-wins, expected_wins=float(expected),
                theoretical_variance=float(variance),
                z_score=(wins-float(expected))/math.sqrt(float(variance)),
                checkpoints=checkpoints, fingerprint=fingerprint,
                mode="offline_rng_validation")

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--events", type=int, default=10000)
    parser.add_argument("--seed", type=int, default=0)
    args = parser.parse_args()
    print(json.dumps(run(args.events,args.seed),indent=2))
