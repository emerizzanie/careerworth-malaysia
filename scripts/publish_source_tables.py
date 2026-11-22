"""Copy each extracted source table into 02_processed/<publisher>/ with a clear, self-explaining file name.

Name pattern:  <publisher>_<publication+year>_<table number>_<what it contains>.csv
e.g. dosm_col2024_app1-7_pakw_rm_by_state_household_size.csv
     = DOSM, Cost of Living 2024, Appendix 1.7, PAKW in RM by state and household size.
These files are the tables exactly as extracted (long format) - the cleaned/joined versions are in 02_processed/cleaned/.
"""
import os, shutil, hashlib

EXT = "/home/claude/cw/out"          # output of the extract_*.py scripts
FIN = "/home/claude/cw/final"        # project folder being built (02_processed, 03_outputs, ...)
HERE = os.path.dirname(os.path.abspath(__file__))

TABLES = {
    # ---- DOSM
    "col2024_pakw_rm_district_percapita.csv":   "dosm/dosm_col2024_app1-11_pakw_rm_per_capita_by_district.csv",
    "col2024_pakw_rm_district_household.csv":   "dosm/dosm_col2024_app1-6_pakw_rm_household_by_district.csv",
    "col2024_pakw_rm_state_hhsize.csv":         "dosm/dosm_col2024_app1-7_pakw_rm_by_state_household_size.csv",
    "col2024_pakw_index_district_hhsize.csv":   "dosm/dosm_col2024_tab1-2_pakw_index_by_district_household_size.csv",
    "col2024_pakw_index_capital_hhsize.csv":    "dosm/dosm_col2024_tab1-3_pakw_index_by_state_capital.csv",
    "gs2024_tables_long.csv":                   "dosm/dosm_gs2024_tables_6d_6i_6j_10a-10n_long.csv",
    "jmi_job_ads_all_editions.csv":             "dosm/dosm_jmi_editions-2024q2-to-2026q3_online_job_ads_long.csv",
    "jmi_top5_states_q1_2024.csv":              "dosm/dosm_jmi_infographic-2024q1_top5_states_online_job_ads.csv",
    "sws2025_wages_by_certificate.csv":         "dosm/dosm_sws2025_tabA5_salary_by_certificate.csv",
    "sws2025_rse_state_occupation.csv":         "dosm/dosm_sws2025_tabE1-E2_relative_standard_errors.csv",
    # ---- MOHE
    "skpg2024_position_status_by_field.csv":    "mohe/mohe_skpg2024_jadual4f_position_status_by_field.csv",
    "skpg2024_occupation_by_field.csv":         "mohe/mohe_skpg2024_jadual4k_occupation_group_by_field.csv",
    "skpg2024_income_bands_by_field.csv":       "mohe/mohe_skpg2024_jadual4o_income_bands_by_field.csv",
    "skpg2024_sector_by_field.csv":             "mohe/mohe_skpg2024_jadual4s_economic_sector_by_field.csv",
    "spt2024_ge_by_field.csv":                  "mohe/mohe_spt2024_tab7-4_graduate_employment_by_field.csv",
    "spt2024_ge_by_state.csv":                  "mohe/mohe_spt2024_tab7-5_graduate_employment_by_state.csv",
    # ---- TalentCorp
    "mycol_occupation_skills.csv":              "talentcorp/talentcorp_mycol2024-25_occupation_reports_skills.csv",
    f"{HERE}/manual/mycol_table7_national.csv": "talentcorp/talentcorp_mycol2024-25_table7_national_critical_occupations.csv",
    f"{HERE}/manual/mycol_table10_regional.csv":"talentcorp/talentcorp_mycol2024-25_table10_regional_critical_occupations.csv",
    # ---- validation output of the job-ads extractor
    "jmi_edition_revision_check.csv":           "validation/jmi_edition_revision_check.csv",
}

def md5(p):
    return hashlib.md5(open(p, "rb").read()).hexdigest()[:8]

for src, dst in TABLES.items():
    s = src if os.path.isabs(src) else os.path.join(EXT, src)
    d = os.path.join(FIN, "02_processed", dst)
    os.makedirs(os.path.dirname(d), exist_ok=True)
    status = "same" if os.path.exists(d) and md5(d) == md5(s) else ("updated" if os.path.exists(d) else "new")
    shutil.copy(s, d)
    print(f"{status:8s} {dst}")
