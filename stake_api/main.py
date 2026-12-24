"""Real-money integration permanently disabled in the offline edition."""

class Stake:
    def __init__(self, *args, **kwargs):
        raise RuntimeError("External Stake API disabled")
