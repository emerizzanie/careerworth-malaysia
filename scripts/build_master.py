"""CareerWorth master dataset: one row per field of study x qualification x state (fresh graduate, single-person household).
Every estimated column is flagged; official inputs keep their source."""
import pandas as pd, numpy as np, os
from affordability import take_home
FIN = "/home/claude/cw/final"; CLN = f"{FIN}/02_processed/cleaned"; MAP = f"{FIN}/02_processed/mappings"
OUT = f"{FIN}/03_outputs"
rd = lambda n, **k: pd.read_csv(f"{CLN}/{n}.csv", **k)

sal = rd("fact_fresh_graduate_salary_by_field", dtype={"field_code": str})
sal = sal[(sal.field_code != "TOTAL") & (sal.field_code != "00")]                         # generic programmes: n<50 -> excluded
fo = rd("fact_graduate_outcomes_by_field", dtype={"field_code": str})
dim_state = pd.read_csv(f"{MAP}/dim_state.csv", dtype={"state_code": str})
dim_field = pd.read_csv(f"{MAP}/dim_field_of_study.csv", dtype={"field_code": str})

# --- state salary adjustment factor: graduate median salary by state / national, mean of 2020-2024 (DOSM GS 2024 Table 10n)
g = rd("fact_graduate_salary_all_ages", dtype={"state_code": str})
g = g[(g.source_table=="10n")].pivot_table(index="state", columns="year", values="salary_rm")
ratio = g.div(g.loc["Malaysia"], axis=1).drop("Malaysia")
fac = pd.DataFrame({"state_salary_factor": ratio.mean(axis=1).round(3),
                    "state_salary_factor_sd": ratio.std(axis=1).round(3),
                    "state_salary_factor_2024": ratio[2024].round(3),
                    "graduate_median_salary_all_ages_2024_rm": g.loc[g.index != "Malaysia", 2024]}).reset_index()
fac["state_factor_stability"] = np.where(fac.state_salary_factor_sd > 0.04, "LESS STABLE (sd>0.04)", "STABLE")
fac.to_csv(f"{CLN}/fact_state_salary_factor.csv", index=False)

# --- cost of living: PAKW one-person household, RM (DOSM App. 1.7)
col = rd("fact_cost_of_living_state", dtype={"household_size": str})
c1 = col[(col.household_size=="1")].pivot_table(index="state", columns="strata", values="pakw_rm").add_prefix("pakw_1person_").add_suffix("_rm").reset_index()
emp_state = rd("fact_graduate_employment_by_state")[["state","employment_rate_pct"]].rename(columns={"employment_rate_pct":"state_graduate_employment_rate_pct"})

# --- demand: MyCOL critical occupations linked to field (indicative crosswalk)
import os as _os
_best = f"{MAP}/map_mycol_occupation_to_field_BEST.csv"
cw = pd.read_csv(_best if _os.path.exists(_best) else f"{MAP}/map_mycol_occupation_to_field_INDICATIVE.csv", dtype={"masco_4d": str, "field_code": str})
cw = cw.rename(columns={"occupation": "occupation_name_en"})
dim4 = pd.read_csv(f"{MAP}/dim_occupation_4d_mycol.csv", dtype={"masco_4d": str})
reg = rd("fact_critical_occupation_by_region", dtype={"masco_4d": str})
nat = cw[cw.masco_4d.isin(dim4[dim4.in_mycol_national_2024_25].masco_4d)]
nat_cnt = nat[nat.relevance=="primary"].groupby("field_code").masco_4d.nunique().rename("n_mycol_national_critical_occupations_primary")
nat_names = nat[nat.relevance=="primary"].groupby("field_code").occupation_name_en.apply(lambda s: "; ".join(sorted(s)[:8])).rename("example_critical_occupations")
regf = reg.merge(cw[cw.relevance=="primary"][["masco_4d","field_code"]], on="masco_4d")
reg_cnt = regf.groupby(["field_code","mycol_region"]).masco_4d.nunique().rename("n_mycol_regional_critical_occupations_primary").reset_index()

rows = []
for _, s in sal.iterrows():
    for _, st in dim_state.iterrows():
        f = fac[fac.state==st.state_name].iloc[0]
        rows.append(dict(field_code=s.field_code, qualification=s.qualification, state_code=st.state_code, state=st.state_name,
                         mycol_region=st.mycol_region, respondents_field_qualification=s.respondents, salary_reliability=s.reliability,
                         national_fresh_grad_salary_p25_rm=s.salary_p25_rm, national_fresh_grad_salary_p50_rm=s.salary_p50_rm,
                         national_fresh_grad_salary_p75_rm=s.salary_p75_rm,
                         state_salary_factor=f.state_salary_factor, state_factor_stability=f.state_factor_stability))
m = pd.DataFrame(rows)
for p in ["p25","p50","p75"]:
    m[f"est_gross_salary_{p}_rm"] = (m[f"national_fresh_grad_salary_{p}_rm"] * m.state_salary_factor).round(0)
for col_in, tag in [("est_gross_salary_p50_rm", "")]:
    th = m[col_in].apply(lambda x: pd.Series(take_home(x, include_lindung=True)))
    m = pd.concat([m, th.round(2).add_prefix("est_")], axis=1)
m["est_take_home_without_lindung24_rm"] = m.est_gross_salary_p50_rm.apply(lambda x: take_home(x, include_lindung=False)["take_home_rm"]).round(2)
m["est_take_home_p25_rm"] = m.est_gross_salary_p25_rm.apply(lambda x: take_home(x)["take_home_rm"]).round(2)
m["est_take_home_p75_rm"] = m.est_gross_salary_p75_rm.apply(lambda x: take_home(x)["take_home_rm"]).round(2)
m["est_take_home_national_salary_rm"] = m.national_fresh_grad_salary_p50_rm.apply(lambda x: take_home(x)["take_home_rm"]).round(2)
m = m.merge(c1, on="state", how="left")
m["est_remaining_income_national_salary_rm"] = (m.est_take_home_national_salary_rm - m.pakw_1person_total_rm).round(2)
m["est_remaining_income_rm"] = (m.est_take_home_rm - m.pakw_1person_total_rm).round(2)
m["est_remaining_income_urban_rm"] = (m.est_take_home_rm - m.pakw_1person_urban_rm).round(2)
m["est_remaining_income_p25_rm"] = (m.est_take_home_p25_rm - m.pakw_1person_total_rm).round(2)
m["est_remaining_income_p75_rm"] = (m.est_take_home_p75_rm - m.pakw_1person_total_rm).round(2)
m["est_cost_of_living_share_of_take_home_pct"] = (m.pakw_1person_total_rm / m.est_take_home_rm * 100).round(1)
m["affordability_band"] = pd.cut(m.est_remaining_income_rm, [-1e9, 0, 500, 1000, 1e9],
                                 labels=["Deficit (<RM0)", "Tight (RM0-500)", "Moderate (RM500-1,000)", "Comfortable (>RM1,000)"]).astype(str)
m = (m.merge(fo[["field_code","employment_rate_pct","mismatch_proxy_pct","pct_jobs_skilled","pct_permanent"]]
             .rename(columns={"employment_rate_pct":"field_employment_rate_pct","mismatch_proxy_pct":"field_mismatch_proxy_pct",
                              "pct_jobs_skilled":"field_pct_in_skilled_jobs","pct_permanent":"field_pct_permanent_position"}), on="field_code", how="left")
       .merge(emp_state, on="state", how="left")
       .merge(fac[["state","graduate_median_salary_all_ages_2024_rm"]], on="state", how="left")
       .merge(nat_cnt, on="field_code", how="left").merge(nat_names, on="field_code", how="left")
       .merge(reg_cnt, on=["field_code","mycol_region"], how="left")
       .merge(dim_field[["field_code","field_name_en"]], on="field_code", how="left"))
m["n_mycol_national_critical_occupations_primary"] = m.n_mycol_national_critical_occupations_primary.fillna(0).astype(int)
m["n_mycol_regional_critical_occupations_primary"] = np.where(m.mycol_region.isna(), np.nan, m.n_mycol_regional_critical_occupations_primary.fillna(0))
m.insert(0, "scenario_id", m.field_code + "-" + m.qualification.map({"Bachelor's degree":"BD","Diploma":"DP","Certificate":"CT"}) + "-" + m.state_code)
ws = rd("fact_salary_by_state"); w24 = ws[(ws.sex=="both")&(ws.year==2024)].set_index("state").wages_median_rm
fac["all_worker_salary_factor_2024"] = fac.state.map(w24 / w24["Malaysia"]).round(3)
fac["graduate_vs_all_worker_factor_gap"] = (fac.state_salary_factor - fac.all_worker_salary_factor_2024).round(3)
fac.to_csv(f"{CLN}/fact_state_salary_factor.csv", index=False)
COMPOSITION = set(fac[fac.graduate_vs_all_worker_factor_gap > 0.10].state)
m["state_factor_caveat"] = np.where(m.state.isin(COMPOSITION),
    "Graduate pay here is close to/above national mainly because of workforce composition (e.g. public-sector share), not higher private-sector offers - compare with the national-salary column",
    None)
m["mycol_mapping_basis"] = "Employer-reported study background (MyCOL survey); indicative team mapping only where no survey data"
m["reference_year"] = 2024
m["deduction_rules_as_at"] = "Nov 2026 (EPF 11%, SOCSO 0.5%, EIS 0.2%, LINDUNG 24 Jam 0.75% optional, LHDN YA2025 bands)"
m["estimate_flag"] = "ESTIMATE - salary, deductions and remaining income are modelled, not official statistics"
front = ["scenario_id","field_code","field_name_en","qualification","state_code","state","mycol_region"]
m = m[front + [c for c in m.columns if c not in front]]
os.makedirs(OUT, exist_ok=True)
m.to_csv(f"{OUT}/master_dataset.csv", index=False); m.to_parquet(f"{OUT}/master_dataset.parquet", index=False)
dist = rd("fact_cost_of_living_district")
dist.to_csv(f"{OUT}/master_district_cost_of_living.csv", index=False)
print(m.shape, "| scenarios by qualification:", m.qualification.value_counts().to_dict())
print("composition-flagged states:", sorted(COMPOSITION))
_ = (m[(m.field_code=="06")&(m.qualification=="Bachelor's degree")][["state","est_gross_salary_p50_rm","est_take_home_rm","pakw_1person_total_rm","est_remaining_income_rm","affordability_band"]])
