"""Retired shared live-operation state.

No mutable wagering configuration or financial state is maintained.
Use the offline ResearchConfig and ExperimentStore instead.
"""

def __getattr__(name):
    if name in {"DEFAULT_CONFIG", "state", "state_lock"}:
        raise RuntimeError("Legacy financial runtime state is disabled")
    raise AttributeError(name)
