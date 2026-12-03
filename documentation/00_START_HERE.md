# START HERE – CareerWorth Malaysia data (v1.2, 22 Nov 2026)

> **Tip:** you can paste this whole file into ChatGPT or Claude, then ask your question. It gives the AI the context it needs.

## 1. The project in 3 lines
- **Question:** *After a fresh graduate in Malaysia pays deductions and living costs, how much money is left, by field of study, qualification and state?*
- **Competition:** MDIT Datathon 2026 (UiTM). SDG 4 (Quality Education) + SDG 8 (Decent Work). Submitted on **29 Nov 2026**: report, English video and an interactive Streamlit dashboard (source in `dashboard/`).
- **Data:** official Malaysian statistics only: DOSM, MOHE, TalentCorp. Nothing is made up. Anything we estimated is clearly marked.

## 2. Which file do I open?

| I am doing… | Open this | What it is |
|---|---|---|
| **Dashboard** | `03_outputs/master_dataset.csv` | **The main table.** 464 rows = 29 field × qualification combinations (10 fields; Certificate has 9) × 16 states. One row = one "scenario", e.g. ICT · Bachelor's · Selangor. |
| Dashboard (map drill-down) | `03_outputs/master_district_cost_of_living.csv` | Decent-living cost (PAKW) for 162 districts. |
| Dashboard (extra pages) | `03_outputs/star_schema/` | Smaller tables: job ads, salaries, skills, underemployment… |
| **Analysis / methodology** | `documentation/data_methodology.md` | How every number was calculated and why. |
| **Everyone** | `03_outputs/data_dictionary.xlsx` | What every column means, its unit, and whether it is OFFICIAL or ESTIMATE. |
| Report references | `03_outputs/source_reference.xlsx` | Full list of sources S01–S15 with tables and pages. |
| What changed recently | `documentation/changelog.md` | v1.0 → v1.1 → v1.2. |

## 3. The most important columns in `master_dataset.csv`

| Column | Meaning (simple) |
|---|---|
| `est_gross_salary_p50_rm` | Estimated typical (median) monthly salary of a fresh graduate. `p25`/`p75` = lower/upper range. |
| `est_take_home_rm` | Salary after EPF 11%, SOCSO, EIS, LINDUNG 24 Jam and income tax. |
| `pakw_1person_total_rm` | **Official** DOSM cost of a decent living for 1 person in that state (PAKW 2024). |
| `est_remaining_income_rm` | **Headline number** = take-home − PAKW. Negative = salary can't cover a decent living. |
| `affordability_band` | Deficit / Tight / Moderate / Comfortable. |
| `field_employment_rate_pct` | % of the field's fresh graduates who are employed (MOHE 2024). |
| `field_mismatch_proxy_pct` | % working in semi-/low-skilled jobs (a sign of skills mismatch). |
| `salary_reliability`, `state_factor_caveat` | Warning flags. **Show them as tooltips.** |

## 4. Rules everyone must follow (judges will check)
1. **Columns starting with `est_` are our estimates.** Label them on charts: *"Estimated from MOHE SKPG 2024 and DOSM data"*. Never call them official.
2. **Job ads are "online job ads", not "vacancies".** DOSM collects them from job portals.
3. **Job ads are national only.** There is no official job-ads-by-state data (we checked all 10 DOSM editions). For regional demand use MyCOL regions (`fact_critical_occupation_by_region`).
4. **Don't say "job ads doubled in 2025".** DOSM changed its data coverage in 2025 Q3. Use the `series_segment` column and compare within one segment.
5. **PAKW is a decent-living standard** for one person living alone, not a poverty line.
6. Salary by state is **modelled** (MOHE doesn't publish it by state). Use `est_remaining_income_national_salary_rm` as a sanity check.

## 5. Key findings you can use
- **Diploma holders:** estimated take-home pay is below the decent-living cost in **7–8 of 16 states**.
- **Youth (≤24) skills-related underemployment:** **66.0%** in 2024 (DOSM).
- **Online job ads, 2026 Q3:** **654,655**. Professionals = 47%. Only about **8%** of ads that state a job level are entry/junior level, so fresh graduates compete for a small slice.
- **Of ads that state an education level (2026 Q3):** SPM 28%, Diploma 25%, Bachelor 23%.

## 6. Folder map
```
Datathon Innovation/   (= GitHub repo careerworth-malaysia, without the big PDFs)
├── 01_raw/            Original downloads, never edited (names unchanged)
│   ├── dosm/          cost_of_living, graduates_statistics, salaries_and_wages, labour_force, job_market_insights
│   ├── mohe/          Graduate tracer study (SKPG) 2024, Higher Education Statistics 2024
│   ├── talentcorp/    MyCOL 2024/2025 critical occupations
│   └── competition/   Competition briefing
├── 02_processed/      Tables extracted from each source (dosm/, mohe/, talentcorp/), cleaned tables (cleaned/), mappings, validation
├── 03_outputs/        ★ Final files for the dashboard and analysis
├── documentation/     This file, methodology, data quality, changelog, …
└── scripts/           Python pipeline that rebuilds everything (see scripts/README.md)
```

## 7. Example prompts for ChatGPT / Claude
- *"Here is my data dictionary [paste the 'columns' sheet]. Write Python (pandas + plotly) to make a map of `est_remaining_income_rm` for Diploma, field 06 (ICT)."*
- *"Using `fact_job_ads_online.csv`, plot quarterly online job ads by occupation from 2025 Q3 onwards. Filter `period_type == 'quarterly'` and `series_segment == 'expanded coverage (2025 Q3 onwards)'`."*
- *"Explain in simple words why remaining income is negative for certificate holders in Selangor."*
