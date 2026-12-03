"""Regression and arithmetic tests of the new explanation features."""
import ast
from pathlib import Path
import numpy as np
import pandas as pd
from affordability import take_home
from insight_engine import affordability_audit, contribution_breakdown, offer_difference
from deduction_tables import take_home_tables
tree=ast.parse(Path(__file__).with_name("app.py").read_text())
ns={"pd":pd,"np":np}
exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in {"minmax","career_score","wshare"}],type_ignores=[]),"app.py","exec"),ns)
m=pd.read_csv(Path(__file__).parent/"data/master_dataset.csv")
for basis in ["est_gross_salary","national_fresh_grad_salary"]:
    for lindung in [False,True]:
        case=m.copy()
        case["gross"]=case[basis+"_p50_rm"]
        case["pakw"]=case.pakw_1person_total_rm
        case["weight"]=case.respondents_field_qualification
        for q,target in [("p25","rem_p25"),("p50","remaining"),("p75","rem_p75")]:
            net=case[basis+"_"+q+"_rm"].map(lambda x: take_home(float(x),lindung)["take_home_rm"])
            case[target]=net-case.pakw
            if q=="p50":case["take_home"]=net
        for f in [case,case[case.salary_reliability=="OK"]]:
            audit,checks=affordability_audit(f,lindung)
            v=audit["Below benchmark (%)"]
            assert v.between(0,100).all() and v.iloc[0]>=v.iloc[1]>=v.iloc[2]
            assert np.isclose(v.iloc[1],ns["wshare"](f.remaining<0,f.weight))
            assert np.isclose(v.iloc[3],(f.remaining<0).mean()*100)
            assert checks["scenario_count"]==len(f)
            for weights in [(30,40,30),(0,100,0),(100,0,0),(5,10,90)]:
                score=ns["career_score"](case,*weights,0,True)
                for idx in [f.index[0],score.idxmax(),f.index[-1]]:
                    points=contribution_breakdown(case,idx,weights)
                    assert np.isclose(points.Points.sum(),score.loc[idx])
                    assert np.isclose(points.Weight.sum(),100)
            if basis=="est_gross_salary" and lindung and len(f)==432:
                print(audit.to_string(index=False)); print(checks)
for a,b in [(3000,2800),(0,30000),(2000,2000),(10000,12000)]:
    def offer(g,p,e):
        net=take_home(g)["take_home_rm"]
        return {"Gross":g,"Take-home":net,"PAKW":p,"Additional costs":e,"Remaining":net-p-e}
    o1,o2=offer(a,1900,100),offer(b,1450,200)
    assert np.isclose(offer_difference(o1,o2)["Impact RM"].sum(),o1["Remaining"]-o2["Remaining"])
print("PASS: 8 audit variants; contribution totals under multiple weights; offer difference reconciliation; P25/P50/P75 ordering.")
