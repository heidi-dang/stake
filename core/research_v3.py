"""Offline aggregate probability and historical accounting research."""
import math
from decimal import Decimal, localcontext
from .ledger import units

def cumulative_failure(success_probability, sessions):
    if isinstance(success_probability, bool) or not isinstance(success_probability, (int, float)) or not 0 <= success_probability <= 1:
        raise ValueError("Invalid probability")
    if type(sessions) is not int or not 1 <= sessions <= 1_000_000_000:
        raise ValueError("Invalid sample size")
    if success_probability == 0:
        return 1.0
    return -math.expm1(sessions * math.log(success_probability))

def aggregate_benchmark():
    """Analytical moments, not simulated samples or measured performance."""
    p = 0.495
    return [{"outcomes": n, "expected_wins": n*p,
             "win_rate_standard_error": math.sqrt(p*(1-p)/n)}
            for n in (10_000, 100_000, 1_000_000, 10_000_000, 100_000_000, 1_000_000_000)]

def historical_net(stakes, payouts, confirmed_rewards):
    with localcontext() as ctx:
        ctx.prec = 40
        values = [units(v) for v in (stakes, payouts, confirmed_rewards)]
        if any(v.as_tuple().exponent < -8 for v in values):
            raise ValueError("Excess precision")
        s, p, r = values
        return {"game_net": str(p-s), "confirmed_rewards": str(r), "net": str(p+r-s)}

def risk_report():
    return {"mode": "offline_analytical", "benchmark": aggregate_benchmark(),
            "illustrative_failure_probability": cumulative_failure(.95, 100),
            "interpretation": "Repeated independent exposure compounds failure risk. Prior losses do not improve independent future odds.",
            "limitations": "Analytical moments only; no billion-event simulation, live execution, recovery optimization or reward forecast."}
