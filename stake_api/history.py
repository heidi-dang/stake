"""Explicitly read-only completed-record preview; no financial operations."""
import json
import re
import ssl
import time
import os
from decimal import Decimal, localcontext
from threading import Lock
from urllib.request import Request, build_opener, HTTPSHandler, HTTPRedirectHandler, ProxyHandler
from urllib.error import HTTPError, URLError

URL="https://api.stake.com/bet/preview"
# No authoritative provider schema or authorized completed-record fixture is established.
PROVIDER_CONTRACT_VERIFIED = False
class PreviewError(Exception): pass
class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs): return None

def _unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate JSON key")
        result[key] = value
    return result


def _reject_constant(value):
    raise ValueError("Non-finite JSON constant")


def parse_completed_response(raw, expected_id=None):
    """Strict parser for offline fixtures and bounded completed-record responses."""
    if not isinstance(raw, bytes) or len(raw) > 65536:
        raise PreviewError("response_too_large_or_invalid")
    try:
        data = json.loads(raw.decode("utf-8"), parse_float=Decimal,
                          object_pairs_hook=_unique_object, parse_constant=_reject_constant)
        if expected_id is not None:
            # Internal offline candidate schema only; never assume provider parity.
            if not isinstance(data,dict) or set(data)!={"bet"}:
                raise ValueError("Unexpected response fields")
            bet = data["bet"]
            if not isinstance(bet,dict) or set(bet)!={"id","game"} or not isinstance(bet["id"],str) or bet["id"].lower()!=expected_id.lower():
                raise ValueError("Record identity mismatch")
            if not isinstance(bet["game"],dict) or set(bet["game"])!={"active","currency","amount","payout","payoutMultiplier"}:
                raise ValueError("Unexpected record fields")
        return validate_record(data)
    except (UnicodeError, ValueError, RecursionError) as exc:
        raise PreviewError("invalid_response") from exc


def validate_record(data):
    try:
        b=data["bet"]; g=b["game"]
        if g["active"] is not False: raise ValueError()
        if not isinstance(g["currency"],str) or not re.fullmatch(r"[a-zA-Z0-9]{1,16}",g["currency"]): raise ValueError()
        result={"source":"historical_preview","active":False,"currency":g["currency"]}
        for k in ("amount","payout","payoutMultiplier"):
            v=g[k]
            if type(v) not in (int,Decimal): raise ValueError()
            d=Decimal(v)
            if not d.is_finite() or d<0 or d>Decimal("1e18") or d.as_tuple().exponent < -18: raise ValueError()
            result[k]=str(d)
        with localcontext() as ctx:
            ctx.prec=40
            result["net"]=str(Decimal(result["payout"])-Decimal(result["amount"]))
        return result
    except (KeyError,TypeError,ValueError,ArithmeticError):
        raise PreviewError("invalid_or_incomplete_record") from None

class HistoricalPreview:
    def __init__(self):
        self._lock=Lock()
        self._next=0
        self._failures=0
        self._opener=build_opener(ProxyHandler({}),NoRedirect(),HTTPSHandler(context=ssl.create_default_context()))
    def preview(self,bet_id):
        if not isinstance(bet_id,str) or not re.fullmatch(r"[0-9a-fA-F]{8}(?:-[0-9a-fA-F]{4}){3}-[0-9a-fA-F]{12}",bet_id):
            raise PreviewError("invalid_record_id")
        if not PROVIDER_CONTRACT_VERIFIED:
            raise PreviewError("provider_contract_unverified")
        token=os.environ.get("GORK_HISTORY_API_TOKEN","")
        if not token or len(token)>4096 or not token.isascii() or any(ord(c)<33 or ord(c)>126 for c in token):
            raise PreviewError("credential_unavailable")
        with self._lock:
            now=time.monotonic()
            if now<self._next: raise PreviewError("cooldown")
            self._next=now+5
            req=Request(URL,data=json.dumps({"betId":bet_id}).encode(),headers={"x-access-token":token,"Content-Type":"application/json","Accept":"application/json"},method="POST")
            try:
                with self._opener.open(req,timeout=8) as response:
                    if response.status!=200 or response.headers.get_content_type()!="application/json": raise PreviewError("invalid_response")
                    raw=response.read(65537)
                    if len(raw)>65536: raise PreviewError("response_too_large")
                    result=parse_completed_response(raw, bet_id)
                self._failures=0
                return result
            except HTTPError as e:
                status=e.code
                e.close()
                if status==429: self._next=time.monotonic()+60
                error={401:"unauthorized",403:"forbidden",404:"not_found",429:"rate_limited"}.get(status,"upstream_error")
            except (URLError,OSError,ValueError,PreviewError,RecursionError):
                error="invalid_or_unavailable_response"
            self._failures+=1
            if self._failures>=3: self._next=time.monotonic()+300
            raise PreviewError(error) from None
