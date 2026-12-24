"""Evidence-based descriptive reporting for stored offline experiments."""
from .research_verify import verify_result
from .research_contract import ResearchConfig
from .oracle import analyze

def report(experiment):
    config=ResearchConfig(**experiment["config"])
    result=experiment["result"]
    verified=verify_result(result)
    if verified["events"]>config.bets_to_simulate:
        raise ValueError("Event budget exceeded")
    from decimal import Decimal
    if Decimal(result["starting_balance"])!=config.starting_balance or result["seed"]!=config.seed:
        raise ValueError("Configuration mismatch")
    if Decimal(result["worst_drawdown_vu"])>config.loss_cap or Decimal(verified["net"]) < -config.loss_cap:
        raise ValueError("Loss boundary exceeded")
    return {"provider":"deterministic_offline","schema_version":1,
            "events":verified["events"],"net_vu":verified["net"],
            "stop_reason":result["stop_reason"],"drawdown_vu":result["worst_drawdown_vu"],
            "accounting_verified":True,"limits_verified":True,
            "analysis":analyze([result]),
            "note":"Descriptive evidence from one synthetic experiment; no predictive inference."}
