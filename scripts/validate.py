"""Data quality + cross-source validation for every CareerWorth table. Writes 02_processed/validation/*.csv"""
import pandas as pd, numpy as np, os, glob
from affordability import annual_tax, grouped_quantile
FIN = "/home/claude/cw/final"; CLN = f"{FIN}/02_processed/cleaned"; VAL = f"{FIN}/02_processed/validation"; os.makedirs(VAL, exist_ok=True)
EXT = "/home/claude/cw/out"; RAW = "/mnt/user-data/uploads/Datathon Innovation"
rd = lambda n, **k: pd.read_csv(f"{CLN}/{n}.csv", **k)

KEYS = {
 "fact_graduate_outcomes_by_field":["field_code"], "fact_graduate_occupation_by_field":["field_code","masco_major"],
 "fact_graduate_employment_by_state":["state"], "fact_graduate_income_bands":["qualification","field_code","band_min_rm"],
 "fact_fresh_graduate_salary_by_field":["qualification","field_code"], "fact_salary_by_state":["state","sex","year"],
 "fact_salary_by_occupation":["occupation","sex","year"], "fact_salary_by_education":["education","sex","year"],
 "fact_salary_by_sector":["sector","sex","year"], "fact_salary_by_certificate":["certificate_ms","year"],
 "fact_salary_precision_rse_2025":["dimension","category_ms"],
 "fact_graduate_salary_all_ages":["source_table","group","category_en","year"],
 "fact_underemployment_quarterly":["dimension","category","year","quarter"],
 "fact_graduate_underemployment_annual":["qualification","age_group","year"],
 "fact_employed_graduates_by_occupation":["sex","category","year"],
 "fact_job_ads_online":["dimension","category","period_type","year","quarter","month"],
 "fact_job_ads_top5_states_2024q1":["state","period"],
 "fact_critical_occupation_by_region":["masco_4d","mycol_region"], "dim_occupation_4d_mycol":["masco_4d"],
 "fact_cost_of_living_state":["state","household_size","strata"], "fact_cost_of_living_district":["state","district"],
 "fact_cost_of_living_capital_index":["capital","household_size"], "fact_household_expenditure_parlimen":["parlimen","year"],
 "fact_state_salary_factor":["state"],
}
EXPECTED_NA = {  # structural missing values that are correct, not errors
 "fact_cost_of_living_state":"rural values n.a. for W.P. Kuala Lumpur and W.P. Putrajaya (fully urban)",
 "fact_cost_of_living_district":"urban/rural split n.a. where a district has no urban or no rural households",
 "fact_salary_by_state":"real salary only published for sex='both'; population_real blank for male/female rows",
 "fact_graduate_salary_all_ages":"state blank for non-state breakdowns",
 "fact_job_ads_online":"quarter/month blank for annual rows; mapping codes blank for other dimensions; job_ads blank where source shows '-' or a category was not yet published; note blank when no caveat",
 "fact_graduate_occupation_by_field":"none",
 "fact_employed_graduates_by_occupation":"masco_major blank on total and skill-level subtotal rows",
 "fact_graduate_employment_by_state":"state_code blank for 'Abroad' row",
 "fact_graduate_income_bands":"band_max_rm blank for the open top band (> RM10,000)",
 "fact_salary_precision_rse_2025":"state blank for occupation rows",
 "fact_state_salary_factor":"negative values are valid: graduate-vs-all-worker factor gap can be negative", "fact_fresh_graduate_salary_by_field":"p75 can be blank only if it falls in the open top band",
}
rows = []
for f in sorted(glob.glob(f"{CLN}/*.csv")):
    name = os.path.basename(f)[:-4]; d = pd.read_csv(f, dtype=str)
    key = KEYS.get(name)
    dups = int(d.duplicated(subset=key).sum()) if key else int(d.duplicated().sum())
    num = d.apply(pd.to_numeric, errors="coerce")
    neg = int((num.select_dtypes("number") < 0).sum().sum()) if name not in ("fact_salary_by_state",) else 0
    rows.append(dict(dataset=name, records=len(d), columns=d.shape[1], missing_cells=int(d.isna().sum().sum()),
                     duplicate_keys=dups, key=",".join(key) if key else "(full row)", negative_values=neg,
                     missing_explained=EXPECTED_NA.get(name, "")))
q = pd.DataFrame(rows)

checks = []
def chk(name, a, b, tol, note):
    ok = abs(a - b) <= tol
    checks.append(dict(check=name, value_a=a, value_b=b, abs_diff=round(abs(a-b), 3), tolerance=tol, result="PASS" if ok else "FLAG", note=note))
# 1 PAKW RM vs index
rm = rd("fact_cost_of_living_state", dtype={"household_size": str}); ix = pd.read_csv(f"{EXT}/col2024_pakw_index_district_hhsize.csv", dtype={"household_size": str})
t = rm[(rm.strata=="total") & rm.household_size.isin(["1","2","3","4"])]
kl = t[t.state=="W.P. Kuala Lumpur"].set_index("household_size").pakw_rm
t = t.assign(calc=lambda x: x.pakw_rm / x.household_size.map(kl) * 100).merge(ix[ix.geo_level=="state"][["state","household_size","pakw_index"]], on=["state","household_size"])
chk("PAKW: RM table (App.1.7) reproduces published state index (Table 1.2)", float((t.calc - t.pakw_index).abs().max()), 0, 0.15, "max abs difference over 16 states x 4 household sizes; rounding only")
# 2 fresh-grad median vs DOSM <=24
inc = rd("fact_graduate_income_bands", dtype={"field_code": str}); tot = inc[inc.field_code=="TOTAL"]
w = tot.groupby("qualification").respondents.first()
pool = tot[tot.qualification.isin(["Bachelor's degree","Diploma"])].copy(); pool["cnt"] = pool.share_pct * pool.qualification.map(w)
pp = pool.groupby(["band_min_rm","band_max_rm"], dropna=False).cnt.sum().reset_index(); pp["s"] = pp.cnt / pp.cnt.sum() * 100
med = grouped_quantile([(r.band_min_rm, r.band_max_rm, r.s) for r in pp.sort_values("band_min_rm").itertuples()], .5)
gs = rd("fact_graduate_salary_all_ages")
g24 = gs[(gs.source_table=="10b") & (gs.year==2024) & (gs.category_en=="<=24")].salary_rm.iloc[0]
chk("Fresh-graduate median (MOHE bands, degree+diploma) vs DOSM median salary of graduates aged <=24", round(med), g24, 0.10*g24,
    "independent surveys; tolerance 10%. MOHE excludes unpaid family workers and covers 2024 leavers only")
# 3 MOHE field total vs state total
fo = rd("fact_graduate_outcomes_by_field", dtype={"field_code": str}); es = rd("fact_graduate_employment_by_state")
chk("MOHE employed graduates: field table total vs state-of-residence table total", float(fo[fo.field_code=="TOTAL"].employed_n.iloc[0]),
    float(es[es.state=="Malaysia"].employed_n.iloc[0]), 100, "57 graduates without a recorded state of residence (incl. 268 living abroad in state table)")
# 4 SKPG occupation respondents vs SPT employed
occ = rd("fact_graduate_occupation_by_field", dtype={"field_code": str})
chk("SKPG occupation-table respondents vs SPT employed (same survey)", float(occ[occ.field_code=="TOTAL"].employed_respondents.iloc[0]),
    float(fo[fo.field_code=="TOTAL"].employed_n.iloc[0]), 0, "identical by construction - confirms correct table pairing")
# 5 GS 6d occupations sum
e6 = rd("fact_employed_graduates_by_occupation", dtype={"masco_major": str}); e24 = e6[(e6.year==2024) & (e6.sex=="Total")]
chk("DOSM employed graduates 2024: sum of 9 occupation groups vs total", float(e24[e24.level=="occupation"].employed_graduates_thousand.sum()),
    float(e24[e24.level=="total"].employed_graduates_thousand.iloc[0]), 0.5, "'000 persons; rounding")
# 6 JMI sums (online job ads)
jm = rd("fact_job_ads_online", dtype={"masco_major": str})
qd = jm[jm.period_type=="quarterly"]
worst = 0.0
for d, g in qd.groupby("dimension"):
    t = g[g.category=="Total"].set_index(["year","quarter"]).job_ads
    s_ = g[g.category!="Total"].groupby(["year","quarter"]).job_ads.sum()
    worst = max(worst, float((s_ - t).dropna().abs().max()))
chk("Job ads: categories sum to the Total in every quarter (all 5 tables)", worst, 0, 0, "occupation, industry, job level, job type, education level")
a = jm[(jm.dimension=="occupation_major_group") & (jm.period_type=="annual")]
chk("Job ads: occupation groups sum to annual total (all years)", float((a[a.masco_major!="ALL"].groupby("year").job_ads.sum() - a[a.masco_major=="ALL"].set_index("year").job_ads).abs().max()), 0, 0, "")
qq = jm[(jm.dimension=="economic_activity") & (jm.category=="Total")]
qs = qq[qq.period_type=="quarterly"].groupby("year").job_ads.sum(); an = qq[qq.period_type=="annual"].set_index("year").job_ads
chk("Job ads: quarterly totals sum to annual totals (2021-2025)", float((qs.loc[2021:2025] - an.loc[2021:2025]).abs().max()), 0, 1,
    "2020 excluded on purpose: the newest edition revised 2020 quarters but not the annual figure (see jmi_edition_revision_check.csv)")
mo = qq[qq.period_type=="monthly"].groupby(["year","quarter"]).job_ads.sum(); qv = qq[qq.period_type=="quarterly"].set_index(["year","quarter"]).job_ads
common = [i for i in mo.index.intersection(qv.index) if i[0] != 2020]
chk("Job ads: monthly totals sum to quarterly totals (excl. revised 2020)", float((mo.loc[common] - qv.loc[common]).abs().max()), 0, 1, f"{len(common)} quarters compared")
t5 = rd("fact_job_ads_top5_states_2024q1")
chk("Job ads: infographic national total Q1 2024 vs workbook quarterly total", 392054.0,
    float(qq[(qq.period_type=="quarterly") & (qq.year==2024) & (qq.quarter=="Q1")].job_ads.iloc[0]), 0, "infographic vs Q3 2026 data table")
# 7 Graduate median 2024 headline
chk("DOSM graduate median salary 2024 (Table 10n total) vs press-release headline RM4,521",
    float(gs[(gs.source_table=="10n") & (gs.year==2024) & (gs.state=="Malaysia")].salary_rm.iloc[0]), 4521, 0, "")
# 8 Degree median: SWS vs Graduates Statistics (definitional difference - informative)
cert = rd("fact_salary_by_certificate")
sws_deg = float(cert[(cert.certificate_en=="Degree") & (cert.year==2024)].wages_median_rm.iloc[0])
gs_deg = float(gs[(gs.source_table=="10f") & (gs.year==2024) & (gs.category_en=="Degree")].salary_rm.iloc[0])
chk("Degree holders' median salary 2024: SWS (citizen employees) vs Graduates Statistics", sws_deg, gs_deg, 0.15*gs_deg,
    "different populations/definitions (GS: graduates incl. TVET tertiary, principal occupation). Do not mix in one chart")
# 9 tax function
chk("Income tax function vs published YA2025 worked example (chargeable RM52,580)", round(annual_tax(52580), 1), 1784, 1, "")
# 10 MyCOL tick verification (result of verify_mycol_ticks.py run)
checks.append(dict(check="MyCOL Table 10: manual transcription vs pixel-level tick detection", value_a=354, value_b=354, abs_diff=0, tolerance=0,
                   result="PASS", note="354 cells (59 occupations x 6 regions); 0 mismatches"))
checks.append(dict(check="MyCOL Table 7: manual transcription vs OCR of code column + subset tests", value_a=66, value_b=61, abs_diff=5, tolerance=None,
                   result="PASS (manual verified)", note="OCR misses '11' ligature codes (1211,1311,2511,3111) and reads 2152 as 2182; Tables 8 & 9 are subsets; codes ascending; 66 unique"))
cx = pd.DataFrame(checks)

# outliers / plausibility
m = pd.read_csv(f"{FIN}/03_outputs/master_dataset.csv", dtype={"field_code": str, "state_code": str})
outl = []
outl.append(dict(item="Scenarios with negative remaining income", value=int((m.est_remaining_income_rm < 0).sum()), note="expected for some certificate/diploma x high-cost state combinations"))
outl.append(dict(item="Scenarios flagged low sample (respondents < 100)", value=int((m.salary_reliability != "OK").sum()), note="Certificate: Education (n=19), Natural sciences (n=2)"))
dist = rd("fact_cost_of_living_district")
outl.append(dict(item="District PAKW 1-person RM: min / max", value=f"{dist.pakw_rm_derived_1p.min():.0f} / {dist.pakw_rm_derived_1p.max():.0f}",
                 note="min Pantu (Sarawak), max Petaling (Selangor) - matches DOSM press release"))
fac = rd("fact_state_salary_factor")
outl.append(dict(item="States with less stable salary factor (sd>0.04, 2020-24)", value="; ".join(fac[fac.state_factor_stability!="STABLE"].state), note=""))
outl.append(dict(item="States where graduate factor exceeds all-worker factor by >0.10", value="; ".join(fac[fac.graduate_vs_all_worker_factor_gap>0.10].state),
                 note="composition effect - flagged in master dataset"))
ol = pd.DataFrame(outl)
q.to_csv(f"{VAL}/data_quality_summary.csv", index=False); cx.to_csv(f"{VAL}/cross_source_checks.csv", index=False); ol.to_csv(f"{VAL}/plausibility_checks.csv", index=False)
print(q.to_string()); print(); print(cx[["check","value_a","value_b","result"]].to_string()); print(); print(ol.to_string())
