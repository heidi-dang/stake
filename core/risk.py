"""Fixed synthetic risk experiment; no strategy ranking."""
from .research_contract import ResearchConfig
from .research_service import execute
from decimal import Decimal
from statistics import mean
import math

def report():
    n = 100
    runs = [execute(ResearchConfig(seed=i))["result"] for i in range(n)]
    losses = [100 - float(Decimal(r["final_balance"])) for r in runs]
    stopped = sum(r["stop_reason"] != "event_limit" for r in runs)
    p = stopped / n
    z = 1.96
    center = (p + z*z/(2*n))/(1+z*z/n)
    half = z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/(1+z*z/n)
    return {"mode":"synthetic_offline","replications":n,"mean_loss_vu":mean(losses),
            "stop_fraction":p,"stop_fraction_wilson_95":[min(p,max(0,center-half)),max(p,min(1,center+half))],
            "mean_peak_drawdown_vu":mean(float(r["worst_drawdown_vu"]) for r in runs)}
