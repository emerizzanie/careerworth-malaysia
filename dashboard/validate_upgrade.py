"""Independent data/model checks; does not launch Streamlit."""
import ast
from pathlib import Path
import pandas as pd
import numpy as np
from affordability import take_home
from deduction_tables import take_home_tables

tree=ast.parse(Path(__file__).with_name('app.py').read_text())
ns={'pd':pd,'np':np}
exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in {'minmax','career_score','wshare','wmedian'}],type_ignores=[]),'app.py','exec'),ns)
m=pd.read_csv(Path(__file__).parent/'data/master_dataset.csv')
m['take_home']=m.est_gross_salary_p50_rm.map(lambda x:take_home(x)['take_home_rm'])
m['remaining']=m.take_home-m.pakw_1person_total_rm
m['score']=ns['career_score'](m,30,40,30,0,True)
ok=m[m.salary_reliability=='OK']
assert len(m)==464 and len(ok)==432
assert not m.duplicated(['field_code','qualification','state_code']).any()
assert m.score.between(0,100).all() and m.score.notna().all()
assert np.isclose(ns['wshare'](ok.remaining<0,ok.respondents_field_qualification),27.147076367483763)
assert abs(m.take_home-m.est_take_home_rm).max()<.01
tt=m.est_gross_salary_p50_rm.map(lambda x:take_home_tables(x)['take_home_rm'])
assert abs(tt-m.take_home).max()<5
assert ((tt<m.pakw_1person_total_rm)==(m.remaining<0)).all()
cs=pd.read_csv(Path(__file__).parent/'data/fact_cost_of_living_state.csv',dtype={'household_size':str})
for state in m.state.unique():
 for size in ['1','2','3','4']:
  assert len(cs[(cs.state==state)&(cs.strata=='total')&(cs.household_size==size)])==1
dist=pd.read_csv(Path(__file__).parent/'data/master_district_cost_of_living.csv')
assert dist[[f'pakw_rm_derived_{i}p' for i in range(1,5)]].notna().all().all()
for gross in [0,1500,3000,6000,30000]:
 for lind in [True,False]:
  t=take_home(gross,lind)
  assert np.isclose(t['take_home_rm']+t['total_deductions_rm'],gross)
assert ns['minmax'](pd.Series([1,1])).eq(.5).all()
print('PASS: 464 scenarios; 432 default; weighted headline 27.147%; score range; salary and deduction reconciliation; all offer-lab state/household benchmark lookups; contribution arithmetic.')
