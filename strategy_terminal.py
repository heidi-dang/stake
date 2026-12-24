"""Arbitrary strategy execution is disabled; no Python sandbox is provided."""

class StrategyTerminal:
    def __init__(self, *args, **kwargs):
        raise RuntimeError("Executable strategies disabled")
