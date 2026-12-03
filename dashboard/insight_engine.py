"""Transparent analytical diagnostics using the existing modelled scenarios only."""
import numpy as np
import pandas as pd
from deduction_tables import take_home_tables

def affordability_audit(frame, lindung=True):
    """Same selected scenario population; contrasts weighting, pay quartiles and approximations.
    P25/P75 are wage scenarios, not confidence intervals or probabilities."""
    w = frame.weight.to_numpy(float)
    def share(mask):
        return float(np.average(np.asarray(mask, float), weights=w)*100) if w.sum()>0 else float(np.mean(mask)*100)
    table_net = frame.gross.map(lambda x: take_home_tables(float(x), include_lindung=lindung)["take_home_rm"])
    base = frame.remaining < 0
    rows = [
        ("P25 salary (lower-pay case)", share(frame.rem_p25 < 0)),
        ("P50 salary (headline)", share(base)),
        ("P75 salary (higher-pay case)", share(frame.rem_p75 < 0)),
        ("P50 salary, equal scenario weights", float(base.mean()*100)),
        ("P50 salary, band-based deductions", share(table_net < frame.pakw)),
    ]
    return pd.DataFrame(rows, columns=["Assumption", "Below benchmark (%)"]), {
        "max_net_difference": float((table_net-frame.take_home).abs().max()),
        "classification_changes": int(((table_net<frame.pakw)!=base).sum()),
        "scenario_count": len(frame),
        "unweighted_deficit_count": int(base.sum())
    }

def contribution_breakdown(frame, index, weights):
    """Exact existing min-max weighted score, using full candidate universe."""
    cols=["field_employment_rate_pct","remaining","field_pct_in_skilled_jobs"]
    labels=["Employment","Affordability","Skilled-job share"]
    w=np.asarray(weights,float); w=w/w.sum()
    rows=[]
    for col,label,wi in zip(cols,labels,w):
        x=frame[col].astype(float); span=x.max()-x.min()
        normalized=(x.loc[index]-x.min())/span if span>0 else .5
        rows.append(dict(Criterion=label, Weight=wi*100, Points=normalized*wi*100, Maximum=wi*100))
    return pd.DataFrame(rows)

def offer_difference(a,b):
    """Exact signed A-minus-B difference in remaining money, with components."""
    return pd.DataFrame({"Factor":["Gross salary difference","Deduction difference","Living costs difference","Additional costs difference"],
                         "Impact RM":[a["Gross"]-b["Gross"],
                         -((a["Gross"]-a["Take-home"])-(b["Gross"]-b["Take-home"])),
                         -(a["PAKW"]-b["PAKW"]),-(a["Additional costs"]-b["Additional costs"])]})
