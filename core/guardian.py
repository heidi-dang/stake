"""Independent fail-closed checks for synthetic unit-step research."""
from decimal import Decimal, localcontext
from .ledger import units

def stop_reason(balance, start, cap, peak, events):
    balance,start,cap,peak=map(units,(balance,start,cap,peak))
    if type(events) is not int or not 0<=events<=10000 or not 0<cap<=start or peak<max(balance,start):
        raise ValueError("Invalid research state")
    if events >= 10000:
        return "event_limit"
    if balance < 1:
        return "insufficient_balance"
    with localcontext() as ctx:
        ctx.prec = 40
        if balance-1 < start-cap:
            return "capital_loss_limit"
        if peak-balance+1 > cap:
            return "peak_drawdown_limit"
    return None

def allow_event(balance, start, cap, peak, events):
    return stop_reason(balance, start, cap, peak, events) is None

def reconcile(before, after, won):
    with localcontext() as ctx:
        ctx.prec = 40
        if type(won) is not bool or units(after)!=units(before)+(Decimal(1) if won else Decimal(-1)):
            raise ValueError("Synthetic ledger reconciliation failed")
