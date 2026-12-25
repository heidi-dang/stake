"""Independent synthetic study accounting and empirical tail diagnostics."""
from statistics import mean
from .research_verify import verify_result
from decimal import Decimal

def analyze(runs):
    if not isinstance(runs,(list,tuple)) or not runs:
        raise ValueError("Empty or invalid study")
    losses=[]
    for r in runs:
        try:
            verified=verify_result(r)
        except (KeyError,TypeError,IndexError,ArithmeticError) as exc:
            raise ValueError("Incomplete or malformed research record") from exc
        losses.append(-Decimal(verified["net"]))
    losses.sort()
    n=len(losses)
    tail=losses[-max(1,(n+19)//20):]
    return {"empirical_var95_vu":float(losses[(95*n+99)//100-1]),
            "worst_five_percent_mean_vu":float(mean(tail)),
            "accounting_verified":True,"sample_count":n,
            "sample_sufficient_for_tail_estimate":n>=100,
            "note":"Descriptive empirical tail summaries only; fewer than 100 trials are insufficient for a meaningful tail estimate."}
