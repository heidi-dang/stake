"""Independent exact reconciliation of bounded, complete synthetic event traces."""
from decimal import localcontext
from .ledger import units


def verify_result(result):
    try:
        with localcontext() as ctx:
            ctx.prec = 40
            start, end, reported_peak, reported_drawdown = (
                units(result[k]) for k in (
                    "starting_balance", "final_balance", "peak_balance", "worst_drawdown_vu"
                )
            )
            wins, losses = result["wins"], result["losses"]
            if any(type(n) is not int or not 0 <= n <= 10000 for n in (wins, losses)):
                raise ValueError("Invalid outcome counts")
            events = wins + losses
            curve = result["equity_curve"]
            if events > 10000 or not isinstance(curve, list) or len(curve) != events + 1:
                raise ValueError("Complete bounded event trace required")
            before = peak = start
            drawdown = observed_wins = observed_losses = 0
            for index, point in enumerate(curve):
                if not isinstance(point, dict) or type(point.get("time")) is not int or point["time"] != index:
                    raise ValueError("Invalid event index")
                value = units(point["value"])
                if index == 0:
                    if value != start:
                        raise ValueError("Invalid initial balance")
                    continue
                delta = value - before
                if delta == 1:
                    observed_wins += 1
                elif delta == -1:
                    observed_losses += 1
                else:
                    raise ValueError("Invalid event settlement")
                peak = max(peak, value)
                drawdown = max(drawdown, peak - value)
                before = value
            if (observed_wins, observed_losses) != (wins, losses) or before != end:
                raise ValueError("Accounting mismatch")
            if peak != reported_peak or drawdown != reported_drawdown:
                raise ValueError("Extrema mismatch")
            return {"verified": True, "events": events, "net": str(end - start)}
    except (KeyError, TypeError, IndexError, ArithmeticError) as exc:
        raise ValueError("Malformed event trace") from exc
