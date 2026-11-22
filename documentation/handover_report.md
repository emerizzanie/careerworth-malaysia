# CareerWorth Malaysia – Data Handover

**From:** Data Engineering · **To:** Analysis & Methodology, Dashboard · **Date:** 20 Nov 2026 · **Updated:** 22 Nov 2026 (v1.2 – see `changelog.md`)
**Status:** all essential data is ready. Submission deadline: 29 Nov 2026.

---

## 1. Start here

| If you are… | Open first | Then |
|---|---|---|
| **Dashboard** | `03_outputs/master_dataset.csv` (one file, 464 rows, ready to chart) | `03_outputs/master_district_cost_of_living.csv` for the district map; `star_schema/` for extra pages |
| **Analysis & Methodology** | `documentation/data_methodology.md` | `03_outputs/star_schema/` (all fact tables), `02_processed/validation/` |
| **Everyone** | `03_outputs/data_dictionary.xlsx` (every column, unit and value type) | `03_outputs/source_reference.xlsx` (for the report's References) |

**Golden rule:** any column starting with `est_` is our **estimate**. Label it as such on every chart: *"Estimated from MOHE SKPG 2024 and DOSM data"*.

## 2. What is ready

| Dataset | Grain | Use it for |
|---|---|---|
| `master_dataset` | field × qualification × state | Salary simulator, remaining-income comparison, affordability map, field ranking |
| `master_district_cost_of_living` | 162 districts | Drill-down cost-of-living map (PAKW RM, 1–4 persons) |
| `fact_graduate_outcomes_by_field` | 11 fields | Employment rate, % in skilled jobs, mismatch proxy, % permanent, sector mix |
| `fact_graduate_occupation_by_field` | field × MASCO group | "Where graduates of my field actually work" (stacked bar) |
| `fact_graduate_income_bands` | qualification × field × band | Salary distribution histogram |
| `fact_salary_by_state`, `_by_occupation`, `_by_education` | 2010–2025 | Salary trend lines (all workers) |
| `fact_graduate_salary_all_ages` | 2020–2024 | Graduate salary by state / age / skill level (career progression) |
| `fact_underemployment_quarterly`, `fact_graduate_underemployment_annual` | 2017–2026 / 2020–2024 | Skills-related underemployment trends (youth ≤ 24: 66.0% in 2024) |
| `fact_job_ads_online` | 2019Q3–2026Q3, national | Demand trend by occupation group & industry; **NEW:** by education level, job level, job type (filter `series_segment` = expanded coverage for shares) |
| `fact_job_ads_top5_states_2024q1` | 5 states, Q4 2023 & Q1 2024 | Only if you need a state example – partial (top 5 only) |
| `fact_occupation_skills_mycol` | 66 occupations | Skills, tools and preferred study background per critical occupation |
| `dim_occupation_4d_mycol` + `fact_critical_occupation_by_region` | 70 occupations, 6 regions | Critical-occupations list & regional heat table |
| `fact_cost_of_living_state` | state × household size × urban/rural | PAKW comparisons, household-size slider |

## 3. Important columns in `master_dataset`

| Column | Meaning |
|---|---|
| `scenario_id` | Key, e.g. `06-BD-10` = ICT · Bachelor's · Selangor |
| `est_gross_salary_p50_rm` (p25/p75) | Estimated gross monthly salary of a fresh graduate (median and range) |
| `est_take_home_rm` | After EPF, SOCSO, EIS, LINDUNG 24 Jam and income tax |
| `est_take_home_without_lindung24_rm` | For an "opt out of LINDUNG 24 Jam" toggle |
| `pakw_1person_total_rm` | **Official** DOSM decent-living cost for one person in the state |
| `est_remaining_income_rm` | Take-home − PAKW → the headline number |
| `est_remaining_income_national_salary_rm` | Same, but without the state salary adjustment (cost-of-living effect only) |
| `affordability_band` | Deficit / Tight / Moderate / Comfortable |
| `field_mismatch_proxy_pct` | % of the field's fresh graduates in semi-/low-skilled jobs |
| `salary_reliability`, `state_factor_stability`, `state_factor_caveat` | **Show these as tooltips or warnings** |

## 4. Calculations already done (don't redo them)
- Grouped quantiles (P25/P50/P75) from MOHE income bands
- The state salary factor (2020–2024 mean) and its stability and composition checks
- Take-home pay under current EPF, SOCSO, EIS, LINDUNG 24 and YA2025 tax rules
- District PAKW in RM for 1–4 person households
- Remaining income, cost-of-living share of take-home pay, affordability band
- Field mismatch proxy, % skilled jobs, MyCOL counts per field and region
- All validation checks (see `data_quality_report.md`)

## 5. Suggested for the Analysis teammate
1. **Clustering (K-Means)** on `fact_graduate_outcomes_by_field` plus the median `est_remaining_income_rm` per field → "career-outcome profiles" (e.g. *high pay–low mismatch*: ICT, Health; *low pay–high mismatch*: Services, Agriculture).
2. **Recommendation score** per field × state. Suggested weights for the team to decide and justify: remaining income, employment rate, (100 − mismatch), MyCOL regional demand. Do a sensitivity test on the weights.
3. **Trend/forecast** of skills-related underemployment (quarterly 2017–2026) and job ads by occupation (use 2025 Q3 onwards, or model the break explicitly). Simple models (ETS/ARIMA) are enough; report MAE on a hold-out.
4. **Insight to test and present:** the decent-living gap for diploma holders (below PAKW in 7–8 of 16 states) and how it changes with household size (2–4 persons, district table).
5. **Evaluation metrics** to report: salary-estimate validation (+8% vs DOSM ≤ 24 median), cross-source checks, and sensitivity (with vs without state factor; with vs without LINDUNG 24).

## 6. Suggested for the Dashboard teammate
- **Page 1 · Overview:** KPI cards (graduates 5.98 mil; youth underemployment 66.0%; online job ads Q3 2026 654,655), underemployment trend, job-ads trend (mark the 2025 Q3 coverage break on the chart).
- **Page 2 · My career:** pick field + qualification → employment rate, occupation mix (stacked bar), salary histogram (income bands), MyCOL occupations to explore.
- **Page 3 · Where should I work?** Malaysia map coloured by `est_remaining_income_rm`, a toggle for the state salary adjustment, and a waterfall chart (gross → deductions → take-home → PAKW → remaining).
- **Page 4 · District drill-down:** PAKW by district, household-size slider.
- Always show the **estimate disclaimer** and the warning flags. Hosting must stay online until judging ends (Power BI publish-to-web, Tableau Public, Looker Studio or Streamlit Cloud).

## 7. Limitations you must know (and can defend in Q&A)
1. Salary by state is **modelled**. MOHE does not publish income by state.
2. In 7 states the state factor reflects workforce composition (public sector), so use the national-salary column as a sanity check.
3. PAKW assumes a single person living alone. It's a decent-living standard, not a poverty line.
4. Job ads are **online ads, not vacancies**, national only (checked in all 10 DOSM editions), with a coverage break in 2025 Q3. Regional demand comes from MyCOL (6 regions; Labuan not covered).
5. The MyCOL → field mapping is employer-reported for 61 occupations and team judgement for 9 (`mycol_mapping_basis`).
6. Salary quantiles are interpolated from RM500 to RM1,000 bands (precision about ±RM250).
7. Deductions follow Nov 2026 rules. The Budget 2027 relief change is not applied.

## 8. Source citation format for the report
Example: *Department of Statistics Malaysia. (2025). Cost of Living Indicators, Malaysia, 2024. DOSM.* The full list is in `source_reference.xlsx` (S01–S15).
