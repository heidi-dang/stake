"""Independent fixed-study probability and empirical tail diagnostics."""
from statistics import mean
from .research_verify import verify_result
from decimal import Decimal

def analyze(runs):
    losses=sorted(float(Decimal(r["starting_balance"])-Decimal(r["final_balance"])) for r in runs)
    if not losses:
        raise ValueError("Empty study")
    n=len(losses)
    tail=losses[-max(1,(n+19)//20):]
    for r in runs:
        verify_result(r)
    return {"empirical_var95_vu":losses[(95*n+99)//100-1],
            "worst_five_percent_mean_vu":mean(tail),
            "accounting_verified":True,
            "sample_count":n,
            "note":"Empirical tail estimates for capped synthetic trials only."}
