"""Bounded educational loss-risk experiment, not a betting strategy runner."""
import random
from decimal import Decimal
from .ledger import units, settle
from .guardian import stop_reason, reconcile

def run_simulation_internal(data, engine_class=None, *, checkpoint=None):
    allowed = {"starting_balance", "bets_to_simulate", "seed", "loss_cap"}
    if not isinstance(data, dict) or set(data) - allowed:
        raise ValueError("Unsupported simulation parameters")
    start = units(data.get("starting_balance", 100))
    cap = units(data.get("loss_cap", 10))
    count = data.get("bets_to_simulate", 100)
    seed = data.get("seed", 0)
    if type(count) is not int or not 1 <= count <= 10000:
        raise ValueError("Invalid event count")
    if type(seed) is not int or not 0 <= seed < 2**64:
        raise ValueError("Invalid seed")
    if not 0 < cap <= start:
        raise ValueError("Invalid loss cap")
    rng = random.Random(seed)
    balance = peak = start
    stake = Decimal(1)
    wins = losses = 0
    worst = Decimal(0)
    curve = [{"time": 0, "value": str(start)}]
    reason = "event_limit"
    for i in range(count):
        if checkpoint is not None:
            checkpoint(i)
        blocked = stop_reason(balance, start, cap, peak, i)
        if blocked:
            reason = blocked
            break
        won = rng.randrange(1000) < 495
        before = balance
        balance = settle(balance, stake, 2 if won else 0)
        reconcile(before, balance, won)
        wins += int(won)
        losses += int(not won)
        peak = max(peak, balance)
        worst = max(worst, peak - balance)
        # Retain the actual bounded event ledger for independent audit.
        curve.append({"time": i + 1, "value": str(balance)})
        if balance <= start - cap:
            reason = "capital_loss_limit"
            break
    if checkpoint is not None:
        checkpoint(wins + losses)
    return {"mode": "synthetic_offline", "unit": "VU", "seed": seed,
            "starting_balance": str(start), "final_balance": str(balance),
            "wins": wins, "losses": losses, "peak_balance": str(peak),
            "worst_drawdown_vu": str(worst), "stop_reason": reason,
            "nominal_expected_loss_per_event_vu": "0.01", "equity_curve": curve}
