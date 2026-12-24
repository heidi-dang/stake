"""Independent fixed-study probability and empirical tail diagnostics."""
from statistics import mean

def analyze(runs):
    losses=sorted(100-float(r["final_balance"]) for r in runs)
    if not losses:
        raise ValueError("Empty study")
    n=len(losses)
    tail=losses[-max(1,(n+19)//20):]
    for r in runs:
        if float(r["final_balance"]) != 100+r["wins"]-r["losses"]:
            raise ValueError("Independent accounting check failed")
    return {"empirical_var95_vu":losses[(95*n+99)//100-1],
            "worst_five_percent_mean_vu":mean(tail),
            "accounting_verified":True,
            "sample_count":n,
            "note":"Empirical tail estimates for capped synthetic trials only."}
