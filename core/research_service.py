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
    experiment = {"schema_version":2,"model_version":"bounded-unit-walk-v1","mode":"synthetic_offline",
                  "config":config.payload(),"result":result,
                  "verification":verification,"analysis":analyze([result])}
    # Do not return an experiment that fails independent safety/termination review.
    from .experiment_report import report
    report(experiment)
    return experiment

def describe(experiment):
    from .experiment_report import report
    return report(experiment)
