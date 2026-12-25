"""Evidence-based descriptive reporting for stored offline experiments."""
from decimal import Decimal
from .research_verify import verify_result
from .research_contract import ResearchConfig
from .oracle import analyze


def report(experiment):
    if experiment.get("schema_version") not in (1,2) or experiment.get("mode") != "synthetic_offline":
        raise ValueError("Unsupported experiment schema or mode")
    if experiment["schema_version"] == 2 and experiment.get("model_version") != "bounded-unit-walk-v1":
        raise ValueError("Unsupported research model")
    config = ResearchConfig(**experiment["config"])
    result = experiment["result"]
    verified = verify_result(result)
    if verified["events"] > config.bets_to_simulate:
        raise ValueError("Event budget exceeded")
    if Decimal(result["starting_balance"]) != config.starting_balance or type(result["seed"]) is not int or result["seed"] != config.seed:
        raise ValueError("Configuration mismatch")

    peak = previous = Decimal(config.starting_balance)
    cap = Decimal(config.loss_cap)
    floor = config.starting_balance - cap
    for point in result["equity_curve"][1:]:
        if previous < 1 or previous - 1 < floor or peak - previous + 1 > cap:
            raise ValueError("Event occurred beyond safety boundary")
        previous = Decimal(point["value"])
        peak = max(peak, previous)

    if previous <= floor and verified["events"]:
        expected_stop = "capital_loss_limit"
    elif verified["events"] == config.bets_to_simulate:
        expected_stop = "event_limit"
    elif previous < 1:
        expected_stop = "insufficient_balance"
    elif previous - 1 < floor:
        expected_stop = "capital_loss_limit"
    elif peak - previous + 1 > cap:
        expected_stop = "peak_drawdown_limit"
    else:
        raise ValueError("Unexplained early termination")
    if result["stop_reason"] != expected_stop:
        raise ValueError("Incorrect stop reason")

    return {"provider": "deterministic_offline", "schema_version": 1,
            "events": verified["events"], "net_vu": verified["net"],
            "stop_reason": result["stop_reason"], "drawdown_vu": result["worst_drawdown_vu"],
            "accounting_verified": True, "limits_verified": True,
            "analysis": analyze([result]),
            "note": "Descriptive evidence from one synthetic experiment; insufficient for predictive inference."}
