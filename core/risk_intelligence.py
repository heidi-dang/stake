"""Educational risk diagnostics; no strategy selection or live execution."""
from fractions import Fraction

def depletion_probability(events=1000):
    """Exact-model finite horizon probability via absorbing random walk.
    Fixed initial 100 VU, unit steps, p(win)=.495, no session cap.
    Float arithmetic approximates the probability; no live prediction.
    """
    if type(events) is not int or not 0 <= events <= 1000:
        raise ValueError("Invalid horizon")
    states = {100: 1.0}
    absorbed = 0.0
    for _ in range(events):
        nxt = {}
        for balance, mass in states.items():
            nxt[balance+1] = nxt.get(balance+1, 0.0) + mass*.495
            if balance == 1:
                absorbed += mass*.505
            else:
                nxt[balance-1] = nxt.get(balance-1, 0.0) + mass*.505
        states = nxt
    return min(1.0, absorbed)

def diagnostics(runs):
    """Summarize fixed capped trials and separate uncapped risk illustration."""
    n = len(runs)
    if not n:
        raise ValueError("No trials")
    losses = sorted(100-float(r["final_balance"]) for r in runs)
    return {
        "model": "fixed educational risk diagnostics",
        "uncapped_depletion_probability_1000_events": depletion_probability(),
        "uncapped_model_note": "Separate hypothetical fixed random walk without loss cap; not a live forecast.",
        "loss_p95_vu": losses[(95*n+99)//100-1],
        "mean_exposure_vu": sum(r["wins"]+r["losses"] for r in runs)/n,
        "ten_consecutive_losses_probability": float(Fraction(505,1000)**10),
        "stress_note": "Probability of ten losses in one specified ten-event block, not anywhere in a session.",
        "nominal_house_edge": 0.01,
        "live_execution": False,
    }
