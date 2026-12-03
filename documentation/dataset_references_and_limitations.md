# CareerWorth Malaysia – Dataset References and Limitations

**Owner:** Member 1 (Emer) · **Updated:** 3 Dec 2026 · Final report Sections 3.5 and 4.1–4.2 · Full table/page list: `03_outputs/source_reference.xlsx`

## 1. Dataset references

| ID | Dataset | Publisher | Link | Used for |
|---|---|---|---|---|
| S01 | Cost of Living Indicators, Malaysia 2024 (full publication) | DOSM | https://www.dosm.gov.my/portal-main/release-content/cost-of-living-indicators-2024 | PAKW in RM by state, district, household size |
| S04 | Graduates Statistics 2024 | DOSM | https://www.dosm.gov.my/portal-main/release-content/graduates-statistics-2024 | Graduate salary by state; underemployment |
| S05 | Laporan Kajian Pengesanan Graduan (SKPG) 2024 | MOHE | https://mohe.gov.my/en/download/publications-journals-and-reports/lkpg/2024-5/1740-laporan-skpg-tahun-2024-pdf/file | Fresh-graduate income bands, occupation, job status by field |
| S06 | Statistik Pendidikan Tinggi 2024, Bab 7 | MOHE | https://mohe.gov.my/en/download/statistics/2024-4/1708-bab-7-tracer-study-2024-pdf/file | Employment rate by field and state |
| S07 | MyCOL 2024/2025 | TalentCorp | https://www.mymahir.my | Critical occupations, national and regional |
| S08 | Big Data Analytics: Job Market Insights (10 quarterly editions) | DOSM | DOSM release pages, one per quarter | Online job ads (national trends) |
| S10 | Salaries & Wages Survey Report 2025 – publication tables | DOSM | DOSM / eStatistik | Salary by certificate; RSE |
| S11 | wages_state, wages_occupation, wages_education, wages_real_state | OpenDOSM | https://open.dosm.gov.my/data-catalogue/wages_state | Salary time series 2010–2025 |
| S12 | lfs_qtr_sru_age, lfs_qtr_sru_sex | OpenDOSM | https://open.dosm.gov.my/data-catalogue/lfs_qtr_sru_age | Skill-related underemployment 2017 Q1–2026 Q3 |
| S13 | hh_expenditure_parlimen | OpenDOSM | https://open.dosm.gov.my/data-catalogue/hh_expenditure_parlimen | Validation only |
| S14 | EPF, SOCSO, EIS, LINDUNG 24 Jam, income tax rules | KWSP, PERKESO, LHDN | Official websites (checked Nov 2026) | Take-home pay |

## 2. Limitations

| # | Limitation | Effect | How we handled it |
|---|---|---|---|
| 1 | Salary by state is **modelled** (no official field × state salary) | State salaries are estimates | Transparent formula; validated vs DOSM (+8.4%); `est_` prefix; no-state-adjustment column kept |
| 2 | **Public-sector composition effect** in Perlis, Kelantan, Perak, Sabah, Terengganu, Pahang, Sarawak | May overstate private-sector pay there | `state_factor_caveat` flag; show as dashboard warning; robustness check with national salary |
| 3 | Salary from **RM500 income bands** | Percentiles approximate (±RM250) | Report P25–P75 range |
| 4 | **PAKW = one adult living alone** | Living with family costs less; supporting family costs more | Scope stated; 2–4 person PAKW available by district |
| 5 | **Job demand national/regional only**; ads ≠ vacancies; coverage break 2025 Q3 | No state-level demand | MyCOL regions; job ads as national trend; `series_segment` flag |
| 6 | **MyCOL → field link partly team judgement** | Occupation suggestions indicative | Employer-reported basis where available; `mycol_mapping_basis` |
| 7 | 2024 salaries + **Nov 2026 deduction rules**; Budget 2027 not applied | Remaining income may be slightly understated | Stated as assumption; rates in one place (`scripts/affordability.py`) |
| 8 | **Small samples**: 32 scenarios from groups with < 100 respondents | Less reliable | `salary_reliability = LOW` |
