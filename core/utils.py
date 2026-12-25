"""Legacy utility compatibility; live outcome derivation and seed generation are retired."""


def calculate_ema(data, period):
    """Generic arithmetic helper retained for compatibility, unused by the research engine."""
    if type(period) is not int or period <= 0:
        raise ValueError("Invalid period")
    if not data:
        return None
    if len(data) < period:
        return sum(data) / len(data)
    multiplier = 2 / (period + 1)
    ema = sum(data[:period]) / period
    for value in data[period:]:
        ema = (value - ema) * multiplier + ema
    return ema


def _disabled(*args, **kwargs):
    raise RuntimeError("Legacy outcome derivation and seed generation are disabled")


stake_derive_roll = dragon_tower_derive_game = generate_new_seeds = _disabled
