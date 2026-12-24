"""Fixed offline loss-risk study. No strategy selection or financial execution."""
from collections import Counter
from statistics import mean, pvariance, stdev
from math import sqrt
from .simulator import run_simulation_internal
from .risk_intelligence import diagnostics
from .oracle import analyze
from .benchmark import compare, fingerprint

def report():
    n = 100
    runs = [run_simulation_internal(dict(starting_balance=100, loss_cap=10,
             bets_to_simulate=1000, seed=i)) for i in range(n)]
    losses = [100-float(r["final_balance"]) for r in runs]
    events = [r["wins"]+r["losses"] for r in runs]
    stops = Counter(r["stop_reason"] for r in runs)
    p = sum(v for k,v in stops.items() if k!="event_limit")/n
    z = 1.96
    d = 1+z*z/n
    center = (p+z*z/(2*n))/d
    half = z*sqrt(p*(1-p)/n+z*z/(4*n*n))/d
    return dict(mode="synthetic_offline", unit="VU", replications=n,
        mean_loss=mean(losses), loss_variance=pvariance(losses),
        mean_loss_standard_error=stdev(losses)/sqrt(n),
        mean_loss_interval_approx95_vu=[mean(losses)-1.984*stdev(losses)/sqrt(n), mean(losses)+1.984*stdev(losses)/sqrt(n)],
        peak_drawdown_cap_violations=sum(float(r['worst_drawdown_vu'])>10 for r in runs),
        sampling_note='Fixed reproducible seeds; intervals are approximate model-based uncertainty, not live forecasts.',
        mean_nominal_expected_loss=mean(events)*0.01,
        mean_peak_drawdown=mean(float(r["worst_drawdown_vu"]) for r in runs),
        loss_limit_stop_fraction=p, stop_interval_wilson_95=[min(p,max(0,center-half)),max(p,min(1,center+half))],
        observed_depletion_fraction=sum(float(r["final_balance"])==0 for r in runs)/n,
        loss_cap_violations=sum(x>10 for x in losses),
        stop_reasons=dict(stops),
        drawdown_samples=[float(r["worst_drawdown_vu"]) for r in runs],
        starting_balance=100, loss_cap=10,
        risk_intelligence=diagnostics(runs), oracle=analyze(runs),
        mathematical_validation=compare(runs), research_fingerprint=fingerprint(runs),
        caveat="Fixed capped experiment; separate uncapped illustration is not a forecast. No live or reward optimization.")

if __name__ == "__main__":
    import json
    print(json.dumps(report(), indent=2))
