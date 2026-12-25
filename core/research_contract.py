"""Shared, immutable configuration for bounded offline research."""
from dataclasses import dataclass, asdict
from .ledger import units

@dataclass(frozen=True)
class ResearchConfig:
    starting_balance: int = 100
    loss_cap: int = 10
    bets_to_simulate: int = 1000
    seed: int = 0

    def __post_init__(self):
        for key, low, high in (("starting_balance",1,100000),("loss_cap",1,100000),
                               ("bets_to_simulate",1,10000),("seed",0,2**64-1)):
            value = getattr(self,key)
            if type(value) is not int or not low <= value <= high:
                raise ValueError("Invalid " + key)
        if self.loss_cap > self.starting_balance:
            raise ValueError("Loss cap exceeds starting balance")

    def payload(self):
        return asdict(self)
