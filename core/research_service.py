"""Offline research lifecycle with independently verified results."""
from .research_contract import ResearchConfig
from .simulator import run_simulation_internal
from .research_verify import verify_result
from .oracle import analyze

def execute(config: ResearchConfig, *, checkpoint=None):
    if not isinstance(config, ResearchConfig):
        raise ValueError("ResearchConfig required")
    result = run_simulation_internal(config.payload(), checkpoint=checkpoint)
    verification = verify_result(result)
    return {"schema_version":1,"mode":"synthetic_offline",
            "config":config.payload(),"result":result,
            "verification":verification,"analysis":analyze([result])}

def describe(experiment):
    result=experiment["result"]
    verified=verify_result(result)
    return {"provider":"deterministic_offline",
            "events":verified["events"],"net_vu":verified["net"],
            "stop_reason":result["stop_reason"],
            "drawdown_vu":result["worst_drawdown_vu"],
            "note":"Descriptive synthetic result; not a forecast."}
