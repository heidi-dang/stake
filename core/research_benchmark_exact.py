"""Independent finite-state benchmark for bounded synthetic unit walks."""
from fractions import Fraction
from .research_contract import ResearchConfig

def benchmark(config: ResearchConfig):
    if config.bets_to_simulate > 100 or config.loss_cap > 20:
        raise ValueError("Exact benchmark limited to 100 events and cap 20")
    p=Fraction(99,200)
    states={(0,0):Fraction(1)}
    terminal={}
    expected_events=Fraction(0)
    for _ in range(config.bets_to_simulate):
        following={}
        for (net,peak),mass in states.items():
            if net-1 < -config.loss_cap or peak-net+1 > config.loss_cap or config.starting_balance+net<1:
                terminal[net]=terminal.get(net,0)+mass
                continue
            expected_events+=mass
            for delta,prob in ((1,p),(-1,1-p)):
                nxt=net+delta
                key=(nxt,max(peak,nxt))
                following[key]=following.get(key,0)+mass*prob
        states=following
    for (net,_),mass in states.items():
        terminal[net]=terminal.get(net,0)+mass
    mean=sum(net*mass for net,mass in terminal.items())
    if sum(terminal.values())!=1 or mean!=-expected_events/100:
        raise ArithmeticError("Benchmark reconciliation failed")
    return {"expected_events":str(expected_events),"expected_net":str(mean),
            "distribution":{str(k):str(v) for k,v in sorted(terminal.items())}}
