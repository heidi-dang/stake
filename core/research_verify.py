"""Independent reconciliation of completed unit-step synthetic reports."""
from decimal import Decimal, localcontext
from .ledger import units

def verify_result(result):
    with localcontext() as ctx:
        ctx.prec = 40
        start, end, peak, drawdown = (units(result[k]) for k in
            ("starting_balance","final_balance","peak_balance","worst_drawdown_vu"))
        wins, losses = result["wins"], result["losses"]
        if any(type(n) is not int or n < 0 for n in (wins,losses)):
            raise ValueError("Invalid outcome counts")
        if end != start + wins - losses or peak < max(start,end):
            raise ValueError("Accounting mismatch")
        if not peak-end <= drawdown <= peak:
            raise ValueError("Invalid drawdown")
        curve = result["equity_curve"]
        if not curve or curve[0] != {"time":0,"value":str(start)}:
            raise ValueError("Invalid initial checkpoint")
        if curve[-1]["time"] != wins+losses or units(curve[-1]["value"]) != end:
            raise ValueError("Invalid final checkpoint")
        for point in curve:
            if type(point["time"]) is not int or not 0 <= point["time"] <= wins+losses:
                raise ValueError("Invalid checkpoint time")
            if units(point["value"]) > peak:
                raise ValueError("Checkpoint exceeds peak")
        for a,b in zip(curve,curve[1:]):
            distance=b["time"]-a["time"]
            delta=units(b["value"])-units(a["value"])
            if abs(delta)>distance or (distance-delta)%2:
                raise ValueError("Impossible checkpoint movement")
        if any(a["time"] >= b["time"] for a,b in zip(curve,curve[1:])):
            raise ValueError("Nonmonotonic checkpoints")
        return {"verified":True,"events":wins+losses,"net":str(end-start)}
