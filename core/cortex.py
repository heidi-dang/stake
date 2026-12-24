"""Deterministic read-only report writer, not a language model."""
from .legendary import report
from .research_v3 import risk_report

MODES=("chief","quant","risk","strategy","auditor","reporter")

def analyze(mode):
    if mode not in MODES:
        raise ValueError("Unknown analyst")
    r=report()
    o=r["oracle"]
    d=r["risk_intelligence"]
    sections={
        "chief":f"Mean observed loss: {r['mean_loss']:.2f} VU. Nominal expected loss: {r['mean_nominal_expected_loss']:.2f} VU.",
        "quant":f"Empirical 95th percentile loss: {o['empirical_var95_vu']:.2f} VU. Worst five percent mean: {o['worst_five_percent_mean_vu']:.2f} VU.",
        "risk":f"Mean peak drawdown: {r['mean_peak_drawdown']:.2f} VU. Loss cap violations: {r['loss_cap_violations']}. Separate uncapped hypothetical depletion probability: {d['uncapped_depletion_probability_1000_events']:.4%}.",
        "strategy":"Fixed synthetic unit-step model only. No strategy selection or profitability claim.",
        "auditor":f"Independent accounting reconciliation: {o['accounting_verified']}. This is not a security certification.",
        "reporter":f"Research sample: {r['replications']} trials. Loss-limit stop fraction: {r['loss_limit_stop_fraction']:.2%}."
    }
    body="\n\n".join(sections.values()) if mode=="chief" else sections[mode]
    if mode in ("chief", "risk", "quant"):
        body += "\n\n" + risk_report()["interpretation"]
        body += f" Peak drawdown violations: {r['peak_drawdown_violations']}. Observed minus nominal expected loss: {r['mean_loss']-r['mean_nominal_expected_loss']:.3f} VU. Sampling variability and stopping conditions limit interpretation."
        body += f" Illustrative independent-session failure probability: {risk_report()['illustrative_failure_probability']:.2%}. This is not an empirical recovery estimate."
    return {"mode":mode,"provider":"deterministic_offline","text":"GORK Cortex — "+mode.title()+"\n\n"+body+"\n\nLimitations: fixed synthetic research; no live prediction or execution."}
