"""Build cleaned fact tables, the CareerWorth master dataset and the district cost table.
Inputs: extracted tables (02_processed/extracted) + OpenDOSM CSVs (raw). Outputs: 02_processed/cleaned, 03_outputs."""
import pandas as pd, numpy as np, os, shutil
from common import std_state, STATE_CODE, FIELDS, find_raw
from affordability import grouped_quantile, take_home, RATES

EXT = "/home/claude/cw/out"
FIN = "/home/claude/cw/final"
MAP = f"{FIN}/02_processed/mappings"
CLN = f"{FIN}/02_processed/cleaned"; os.makedirs(CLN, exist_ok=True)
STAR = f"{FIN}/03_outputs/star_schema"; os.makedirs(STAR, exist_ok=True)
def sc(s): return STATE_CODE.get(s)
def save(df, name, star=False):
    df.to_csv(f"{CLN}/{name}.csv", index=False)
    if star: df.to_csv(f"{STAR}/{name}.csv", index=False)
    return df
LOW_N = 100   # cells with fewer respondents are flagged unreliable

# ---------------------------------------------------------------- graduate outcomes (MOHE 2024)
ge = pd.read_csv(f"{EXT}/spt2024_ge_by_field.csv")
occ = pd.read_csv(f"{EXT}/skpg2024_occupation_by_field.csv", dtype={"masco_major": str, "field_code": str})
pos = pd.read_csv(f"{EXT}/skpg2024_position_status_by_field.csv", dtype={"field_code": str})
sec = pd.read_csv(f"{EXT}/skpg2024_sector_by_field.csv", dtype={"field_code": str})
ge["field_code"] = ge.field_code.astype(str).str.zfill(2).replace({"TOTAL".zfill(2): "TOTAL"})
skill = {"1":"skilled","2":"skilled","3":"skilled","4":"semi_skilled","5":"semi_skilled","6":"semi_skilled",
         "7":"semi_skilled","8":"semi_skilled","9":"low_skilled","0":"armed_forces"}
occ["dosm_skill_level"] = occ.masco_major.map(skill)
fo = occ.pivot_table(index="field_code", columns="dosm_skill_level", values="share_pct", aggfunc="sum").add_prefix("pct_jobs_").reset_index()
fp = pos.pivot_table(index="field_code", columns="position_status", values="share_pct").add_prefix("pct_").reset_index()
fs = sec.pivot_table(index="field_code", columns="sector", values="share_pct").add_prefix("pct_sector_").reset_index()
out = (ge.rename(columns={"employed":"employed_n","not_working":"not_working_n","total":"labour_force_n","employed_pct":"employment_rate_pct",
                          "not_working_pct":"not_working_rate_pct"})[["field_code","employed_n","not_working_n","labour_force_n","employment_rate_pct","not_working_rate_pct"]]
       .merge(fo, on="field_code", how="left").merge(fp, on="field_code", how="left").merge(fs, on="field_code", how="left"))
out["mismatch_proxy_pct"] = (out.pct_jobs_semi_skilled + out.pct_jobs_low_skilled).round(1)
out["reliability"] = np.where(out.labour_force_n < LOW_N, "LOW - fewer than 100 respondents", "OK")
out["reference_year"] = 2024
out["source"] = "MOHE SPT 2024 Table 7.4; SKPG 2024 Jadual 4f, 4k, 4s"
save(out, "fact_graduate_outcomes_by_field", star=True)
occ_long = occ.rename(columns={"share_pct":"share_of_employed_pct","respondents":"employed_respondents"})
occ_long["reference_year"] = 2024
save(occ_long[["field_code","masco_major","dosm_skill_level","share_of_employed_pct","employed_respondents","reference_year","source_table","source_page"]],
     "fact_graduate_occupation_by_field", star=True)

st = pd.read_csv(f"{EXT}/spt2024_ge_by_state.csv")
st["state_code"] = st.state.map(sc)
st = st.rename(columns={"employed":"employed_n","not_working":"not_working_n","total":"labour_force_n",
                        "employed_pct":"employment_rate_pct","not_working_pct":"not_working_rate_pct"})
st["reference_year"] = 2024
save(st[["state_code","state","employed_n","not_working_n","labour_force_n","employment_rate_pct","not_working_rate_pct","reference_year","source_table","source_page"]],
     "fact_graduate_employment_by_state", star=True)

# ---------------------------------------------------------------- fresh-graduate salary (SKPG income bands)
inc = pd.read_csv(f"{EXT}/skpg2024_income_bands_by_field.csv", dtype={"field_code": str})
save(inc.assign(reference_year=2024), "fact_graduate_income_bands", star=True)
q = []
for (ql, fc), d in inc.groupby(["qualification", "field_code"]):
    b = [(r.band_min_rm, r.band_max_rm, r.share_pct) for r in d.sort_values("band_min_rm").itertuples()]
    n = d.respondents.iloc[0]
    q.append(dict(qualification=ql, field_code=fc, respondents=n,
                  salary_p25_rm=round(grouped_quantile(b, .25)), salary_p50_rm=round(grouped_quantile(b, .50)),
                  salary_p75_rm=round(grouped_quantile(b, .75)),
                  share_above_rm3000_pct=round(d[d.band_min_rm >= 3001].share_pct.sum(), 1),
                  reliability="LOW - fewer than 100 respondents" if n < LOW_N else "OK"))
salq = pd.DataFrame(q)
salq["value_type"] = "ESTIMATE - grouped quantile interpolated from published income bands"
salq["population"] = "Fresh graduates 2024 (MOHE tracer study, ~6 months after graduation), employed, excl. unpaid family workers"
salq["reference_year"] = 2024
salq["source"] = "MOHE SKPG 2024 Jadual 4o (4.5.4)"
save(salq, "fact_fresh_graduate_salary_by_field", star=True)

# ---------------------------------------------------------------- salary (DOSM SWS, OpenDOSM CSVs, 2010-2025)
def ocsv(fn): 
    d = pd.read_csv(find_raw(fn)); d["year"] = d.date.str[:4].astype(int); return d.drop(columns="date")
ws = ocsv("wages_state.csv"); ws["state_code"] = ws.state.map(sc)
wr = ocsv("wages_real_state.csv")
wsf = ws.merge(wr, on=["state","year"], how="left")
wsf.loc[wsf.sex != "both", ["wages_median_real","wages_mean_real"]] = np.nan   # real series is not split by sex
wsf = wsf.rename(columns={"recipients":"recipients_thousand","wages_median":"wages_median_rm","wages_mean":"wages_mean_rm",
                          "wages_median_real":"wages_median_real_rm_2010","wages_mean_real":"wages_mean_real_rm_2010"})
wsf["population_nominal"] = "Employees who are Malaysian citizens"
wsf["population_real"] = np.where(wsf.sex=="both", "All employees (citizens + non-citizens), deflated by state CPI to 2010 prices", None)
wsf["series_break_note"] = np.where(wsf.year >= 2020, "From 2020 estimates are benchmarked to Census 2020", "Pre-2020 benchmark")
save(wsf, "fact_salary_by_state", star=True)
wo = ocsv("wages_occupation.csv")
key2masco = {"managers":"1","professionals":"2","technicians":"3","clerical":"4","service_sales":"5","agriculture":"6","craft":"7","operators":"8","elementary":"9","overall":"ALL"}
wo["masco_major"] = wo.occupation.map(key2masco)
save(wo.rename(columns={"recipients":"recipients_thousand","wages_median":"wages_median_rm","wages_mean":"wages_mean_rm"}).assign(geography="Malaysia (national only)"),
     "fact_salary_by_occupation", star=True)
we = ocsv("wages_education.csv")
save(we.rename(columns={"recipients":"recipients_thousand","wages_median":"wages_median_rm","wages_mean":"wages_mean_rm"}).assign(geography="Malaysia (national only)"),
     "fact_salary_by_education", star=True)
wsec = ocsv("Annual Salaries & Wages by Sector & Sex.csv")
save(wsec.rename(columns={"recipients":"recipients_thousand","wages_median":"wages_median_rm","wages_mean":"wages_mean_rm"}), "fact_salary_by_sector")
shutil.copy(f"{EXT}/sws2025_wages_by_certificate.csv", f"{CLN}/fact_salary_by_certificate.csv")
shutil.copy(f"{EXT}/sws2025_rse_state_occupation.csv", f"{CLN}/fact_salary_precision_rse_2025.csv")

gs = pd.read_csv(f"{EXT}/gs2024_tables_long.csv")
gsal = gs[gs.table.str.startswith("10")].copy()
gsal["statistic"] = np.where(gsal.unit.str.contains("median"), "median", "mean")
gsal["breakdown"] = gsal.table.map({"10a":"age","10b":"age","10e":"certificate_sex","10f":"certificate_sex","10g":"certificate_strata",
                                    "10h":"certificate_strata","10i":"skill_level","10j":"skill_level","10m":"state","10n":"state"})
gsal["state_code"] = gsal.state.map(sc)
gsal = gsal.rename(columns={"value":"salary_rm","table":"source_table"})
gsal["population"] = "All employed graduates (any age), DOSM Graduates Statistics 2024"
save(gsal[["source_table","breakdown","statistic","group","category_en","state","state_code","year","salary_rm","population","source_page"]],
     "fact_graduate_salary_all_ages", star=True)

# ---------------------------------------------------------------- underemployment
def sru(fn, dim):
    d = pd.read_csv(find_raw(fn)); d["date"] = pd.to_datetime(d.date)
    d["year"] = d.date.dt.year; d["quarter"] = "Q" + d.date.dt.quarter.astype(str)
    d = d.pivot_table(index=["year","quarter",dim], columns="variable", values="sru").reset_index()
    return d.rename(columns={"persons":"sru_persons_thousand","rate":"sru_rate_pct", dim:"category"}).assign(dimension=dim)
lfs = pd.concat([sru("lfs_qtr_sru_age.csv","age"), sru("lfs_qtr_sru_sex.csv","sex")], ignore_index=True)
lfs["population"] = "Workers with tertiary education in semi-skilled or low-skilled jobs (LFS, quarterly)"
save(lfs, "fact_underemployment_quarterly", star=True)
gu = gs[gs.table.isin(["6i","6j"])].copy()
gu["measure"] = gu.table.map({"6i":"sru_persons_thousand","6j":"sru_rate_pct"})
gu["qualification"] = gu.group.map({"Jumlah":"All graduates","Ijazah":"Degree","Diploma":"Diploma"})
gu = gu.pivot_table(index=["qualification","category_en","year"], columns="measure", values="value").reset_index().rename(columns={"category_en":"age_group"})
gu["population"] = "Employed graduates (DOSM definition) in semi-/low-skilled jobs"
save(gu.assign(source="DOSM Graduates Statistics 2024 Tables 6i, 6j (pp.93-94)"), "fact_graduate_underemployment_annual", star=True)
ge6d = gs[gs.table=="6d"].rename(columns={"value":"employed_graduates_thousand","group":"sex","category_en":"category"})
save(ge6d[["sex","category","level","masco_major","year","employed_graduates_thousand","source_page"]], "fact_employed_graduates_by_occupation")

# ---------------------------------------------------------------- job demand
jm = pd.read_csv(f"{EXT}/jmi_job_ads_long.csv")   # built by extract_jmi_all_editions.py (newest edition per cell)
dim_occ = pd.read_csv(f"{MAP}/dim_occupation_major.csv", dtype=str)
dim_ind = pd.read_csv(f"{MAP}/dim_industry.csv", dtype=str)
is_occ, is_ind, is_edu = jm.dimension=="occupation_major_group", jm.dimension=="economic_activity", jm.dimension=="education_level"
jm["masco_major"] = np.where(is_occ, jm.category.map(dict(zip(dim_occ.jmi_label, dim_occ.masco_major))), None)
jm.loc[is_occ & (jm.category=="Total"), "masco_major"] = "ALL"
jm.loc[is_occ & (jm.category=="Unclassified"), "masco_major"] = "X"
jm["msic_section"] = np.where(is_ind, jm.category.map(dict(zip(dim_ind.industry_name_en, dim_ind.msic_section))), None)
jm.loc[is_ind & (jm.category=="Total"), "msic_section"] = "ALL"
# link to master_dataset.qualification ONLY where the level is the same (no guessing for Advanced/Graduate Diploma etc.)
jm["qualification_link"] = np.where(is_edu, jm.category.map({"Bachelor":"Bachelor's degree","Diploma":"Diploma","Certificate":"Certificate"}), None)
jm["geography"] = "Malaysia (national only)"
jm["measure"] = "Online job ads (DOSM big data) - NOT official vacancies"
assert jm[is_occ & ~jm.category.isin(["Total","Unclassified"])].masco_major.notna().all(), "unmapped JMI occupation label"
assert jm[is_ind & ~jm.category.isin(["Total"])].msic_section.notna().all(), "unmapped JMI industry label"
jm = jm[["dimension","category","period_type","year","quarter","month","job_ads","value_as_published","masco_major","msic_section",
         "qualification_link","is_partial_year","series_segment","note","source_edition","source_file","table_title","geography","measure"]]
save(jm, "fact_job_ads_online", star=True)
t5 = pd.read_csv(f"{EXT}/jmi_top5_states_q1_2024.csv")
t5["state"] = t5.state.map(std_state); t5["state_code"] = t5.state.map(sc)
save(t5[["state_code","state","period","job_ads","national_total_same_edition_infographic","pct_of_national_total","coverage_note","source"]],
     "fact_job_ads_top5_states_2024q1", star=True)
dim4 = pd.read_csv(f"{MAP}/dim_occupation_4d_mycol.csv", dtype={"masco_4d": str})
t10 = pd.read_csv("manual/mycol_table10_regional.csv", dtype={"masco_4d": str})
reg = t10.melt(id_vars=["masco_4d","occupation","pdf_page"], value_vars=["northern","central","eastern","southern","sabah","sarawak"],
               var_name="mycol_region", value_name="is_critical")
reg["mycol_region"] = reg.mycol_region.str.capitalize()
reg = reg[reg.is_critical == 1].drop(columns="is_critical")
reg["source"] = "TalentCorp MyCOL 2024/2025 Table 10 (verified by pixel check)"
save(reg, "fact_critical_occupation_by_region", star=True)
save(dim4.assign(source="TalentCorp MyCOL 2024/2025 Tables 7-10"), "dim_occupation_4d_mycol", star=True)

# ---------------------------------------------------------------- cost of living (DOSM PAKW 2024)
rm = pd.read_csv(f"{EXT}/col2024_pakw_rm_state_hhsize.csv", dtype={"household_size": str})
rm["state_code"] = rm.state.map(sc)
rm["value_type"] = "OFFICIAL - published RM value"
save(rm.assign(reference_year=2024), "fact_cost_of_living_state", star=True)
ix = pd.read_csv(f"{EXT}/col2024_pakw_index_district_hhsize.csv", dtype={"household_size": str})
hh = pd.read_csv(f"{EXT}/col2024_pakw_rm_district_household.csv")
pc = pd.read_csv(f"{EXT}/col2024_pakw_rm_district_percapita.csv")
kl = rm[(rm.state=="W.P. Kuala Lumpur") & (rm.strata=="total")].set_index("household_size").pakw_rm
d = ix[ix.geo_level=="district"].copy()
d["kl_reference_rm"] = d.household_size.map(kl)
d["pakw_rm_derived"] = (d.kl_reference_rm * d.pakw_index / 100).round(0)
dw = d.pivot_table(index=["state","district"], columns="household_size", values=["pakw_index","pakw_rm_derived"])
dw.columns = [f"{a}_{b}p" for a, b in dw.columns]; dw = dw.reset_index()
hhw = hh[hh.geo_level=="district"].pivot_table(index=["state","district"], columns="strata", values="pakw_rm_household").add_prefix("pakw_rm_household_").reset_index()
pcw = pc[pc.geo_level=="district"].pivot_table(index=["state","district"], columns="strata", values="pakw_rm_per_capita").add_prefix("pakw_rm_per_capita_").reset_index()
dist = dw.merge(hhw, on=["state","district"], how="left").merge(pcw, on=["state","district"], how="left")
dist["state_code"] = dist.state.map(sc)
dist = dist.sort_values(["state_code","district"]).reset_index(drop=True)
dist.insert(0, "district_id", dist.state_code + "-" + (dist.groupby("state_code").cumcount() + 1).astype(str).str.zfill(2))
dist["derived_note"] = "pakw_rm_derived_* = KL RM (App. 1.7) x district index (Table 1.2) / 100 - exact by DOSM index definition; index and RM tables reconcile to +/-0.1 at state level"
dist["reference_year"] = 2024
save(dist, "fact_cost_of_living_district", star=True)
dim_district = dist[["district_id","state_code","state","district"]]
dim_district.to_csv(f"{MAP}/dim_district.csv", index=False); dim_district.to_csv(f"{STAR}/dim_district.csv", index=False)
cap = pd.read_csv(f"{EXT}/col2024_pakw_index_capital_hhsize.csv", dtype={"household_size": str})
cap["capital"] = cap.capital_raw.str.split(",").str[0].str.strip()
cap["state"] = cap.capital_raw.str.split(",").str[-1].str.strip().map(std_state)
save(cap.drop(columns="capital_raw"), "fact_cost_of_living_capital_index")
hp = pd.read_csv(find_raw("hh_expenditure_parlimen.csv")); hp["year"] = hp.date.str[:4].astype(int)
save(hp.drop(columns="date").assign(state_code=lambda x: x.state.map(sc), measure="Mean monthly household consumption expenditure (actual spending, all household sizes)"),
     "fact_household_expenditure_parlimen")

for f in ["dim_state","dim_field_of_study","dim_occupation_major","dim_industry"]:
    shutil.copy(f"{MAP}/{f}.csv", f"{STAR}/{f}.csv")
shutil.copy(f"{MAP}/map_mycol_occupation_to_field_INDICATIVE.csv", f"{STAR}/map_mycol_occupation_to_field_INDICATIVE.csv")
print("cleaned tables:", len(os.listdir(CLN)), "| star schema files:", len(os.listdir(STAR)))
