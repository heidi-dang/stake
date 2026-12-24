"""Fixed synthetic risk experiment; no strategy ranking."""
from .simulator import run_simulation_internal
from decimal import Decimal
from statistics import mean
import math

def report():
    n = 100
    runs = [run_simulation_internal({"seed": i, "starting_balance": 100,
            "loss_cap": 10, "bets_to_simulate": 1000}) for i in range(n)]
    losses = [100 - float(Decimal(r["final_balance"])) for r in runs]
    stopped = sum(r["stop_reason"] != "event_limit" for r in runs)
    p = stopped / n
    z = 1.96
    center = (p + z*z/(2*n))/(1+z*z/n)
    half = z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/(1+z*z/n)
    return {"mode":"synthetic_offline","replications":n,"mean_loss_vu":mean(losses),
            "stop_fraction":p,"stop_fraction_wilson_95":[min(p,max(0,center-half)),max(p,min(1,center+half))],
            "mean_peak_drawdown_vu":mean(float(r["worst_drawdown_vu"]) for r in runs)}
