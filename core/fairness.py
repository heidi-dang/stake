"""Experimental comparison of completed historical records only."""
import hashlib
import hmac
import re

def verify(record):
    fields = {"revealed_seed", "commitment", "client_seed", "nonce", "recorded_cents"}
    if not isinstance(record, dict) or set(record) != fields:
        raise ValueError("Completed historical record required")
    seed, commitment, client = (record[k] for k in ("revealed_seed", "commitment", "client_seed"))
    nonce, observed = record["nonce"], record["recorded_cents"]
    if not all(isinstance(x, str) and 0 < len(x) <= 256 for x in (seed, commitment, client)):
        raise ValueError("Invalid seed fields")
    if not re.fullmatch(r"[0-9a-f]{64}", commitment):
        raise ValueError("Invalid commitment")
    if type(nonce) is not int or not 0 <= nonce < 2**53 or type(observed) is not int or not 0 <= observed <= 10000:
        raise ValueError("Invalid historical record")
    if not hmac.compare_digest(hashlib.sha256(seed.encode()).hexdigest(), commitment):
        return {"status": "commitment_mismatch", "experimental": True}
    digest = hmac.digest(seed.encode(), f"{client}:{nonce}:0".encode(), "sha256")
    cents = int.from_bytes(digest[:4], "big") * 10001 // 2**32
    return {"status": "experimental_match" if cents == observed else "roll_mismatch",
            "experimental": True}
