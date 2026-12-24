"""Finite virtual accounting exercise. No network, random wagering or financial actions."""
from decimal import Decimal
from .ledger import settle

# Fixed teaching fixtures, not user-selectable betting parameters.
OUTCOMES=(False,True,False,False,True,True,False,True,False,False)
def exercise():
    balance=Decimal(100)
    rows=[]
    for i,won in enumerate(OUTCOMES,1):
        before=balance
        gross=Decimal(2 if won else 0)
        balance=settle(before,Decimal(1),gross)
        rows.append({"id":i,"opening":str(before),"debit":"1","gross_credit":str(gross),"closing":str(balance),"net":str(balance-before)})
    debits=sum(Decimal(r["debit"]) for r in rows)
    credits=sum(Decimal(r["gross_credit"]) for r in rows)
    if balance!=100-debits+credits: raise ValueError("Reconciliation failed")
    return {"mode":"synthetic_fixture","unit":"VU","opening":"100","closing":str(balance),"total_debits":str(debits),"total_credits":str(credits),"net":str(balance-100),"reconciled":True,"transactions":rows,"real_money":False}
