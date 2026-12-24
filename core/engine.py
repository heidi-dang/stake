"""Legacy strategy engine retired. Use the pure offline ledger."""
from .ledger import settle

class GorkEngine:
    def __init__(self, *args, **kwargs):
        raise RuntimeError("Legacy strategy execution disabled")
