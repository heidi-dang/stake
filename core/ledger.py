"""Pure virtual-unit settlement. No external services."""
from decimal import Decimal, InvalidOperation

def units(value):
    if isinstance(value, bool):
        raise ValueError("Boolean is not a quantity")
    try:
        result = Decimal(str(value))
    except (InvalidOperation, ValueError):
        raise ValueError("Invalid quantity") from None
    if not result.is_finite() or result < 0 or result > Decimal("1000000000"):
        raise ValueError("Quantity out of range")
    return result

def settle(balance, stake, gross_payout):
    balance, stake, gross_payout = map(units, (balance, stake, gross_payout))
    if not 0 < stake <= balance:
        raise ValueError("Stake exceeds available virtual units or is zero")
    return balance - stake + gross_payout
