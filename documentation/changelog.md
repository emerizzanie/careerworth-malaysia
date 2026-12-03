# CareerWorth Data – Changelog

Newest changes first. Each version keeps everything from the previous one unless it says otherwise.

---

## v1.3 – 3 Dec 2026 · Final submission sync (no data changes)

- **Dashboard added:** `dashboard/` now holds the submitted Streamlit app (from `Error404_Datathon2026_dashboard.zip`, 29 Nov 2026), with its own `data/`, `requirements.txt`, launchers and validation scripts. `Data Product.pdf` is not included (PDFs are git-ignored); it stays in the submission folder.
- **Documents aligned with the final report** (`Error404_Datathon2026_Report.pdf`): research objectives use the report's wording; the affordability result is the report's 27.1% respondent-weighted headline (default 432 scenarios), with the 195 of 464 equal-weight count kept for reference; the final dashboard weights (30/40/30) are recorded next to the initial 30/30/20/20 model; report section numbers and citation years updated.
- **Fixed:** the master dataset has **10** fields of study, not 11 (the 11th MOHE field, code 00 "General programmes", has 39 graduates and is excluded).
- All data files in `01_raw/`, `02_processed/` and `03_outputs/` are unchanged from v1.2.

---

## v1.2 – 22 Nov 2026 · Online job ads (10 DOSM editions) + folder clean-up

### In one sentence
We read every DOSM job-ads workbook we downloaded (2024 Q2 → 2026 Q3). The data now runs to **2026 Q3** and has new breakdowns by **education level, job level and job type**. But **no edition has job ads by state**, so the friend's request for "vacancies by state" still can't be met with official data.

### Does the new data meet the requests?

| Request | Answer after checking all 10 files |
|---|---|
| Job vacancies by state × occupation | ❌ **Not in any file.** The workbooks are national only. The only state numbers DOSM published are a **top-5 list on the Q1 2024 infographic** (Selangor 27,521 · KL 26,878 · Johor 8,374 · Penang 5,109 · Perak 2,810 ads), which covers only 18% of that quarter's ads. Saved as `fact_job_ads_top5_states_2024q1` and labelled partial. |
| Job vacancies by state × industry | ❌ Same: national only. |
| Job demand by education level | ✅ **NEW.** `fact_job_ads_online`, `dimension = education_level`, 2020 Q1–2026 Q3. In 2026 Q3, of ads that state a level: SPM 28%, Diploma 25%, Bachelor 23%. |
| Job demand by job level (entry, junior…) | ✅ **NEW.** Only about **8%** of ads that state a level are entry or junior (2026 Q3), a strong point for the "fresh graduate" story. |
| Job demand trend by occupation & industry | ✅ Extended to 2026 Q3 (quarterly) and June 2026 (monthly). |

> ⚠️ **Correction to v1.1:** v1.1 said the older "JMI & MJP" releases also have job ads by state and field of study. Now that we have those files, that is **not true** for the data workbooks. State figures exist only as a top-5 list on an infographic.

### Three things you must know before using job ads
1. **Online job ads ≠ vacancies.** They are ads DOSM collected from job portals. Always write "online job ads".
2. **Coverage break in 2025 Q3.** Totals jump from 281,736 (2025 Q2) to 588,148 (2025 Q3) because DOSM's data coverage changed, not because demand doubled. Use the `series_segment` column and compare only within one segment.
3. **Lots of "Unclassified".** In 2026 Q3, 68% of ads don't state an education level and 43% don't state a job level. Shares must be "of ads that state…".

### Files changed
| File | Change |
|---|---|
| `03_outputs/star_schema/fact_job_ads_online.csv` | Rebuilt from 10 editions. New columns: `value_as_published`, `qualification_link`, `series_segment`, `source_edition`, `source_file`, `table_title`, `measure`. 3,833 → 4,936 rows. |
| `03_outputs/star_schema/fact_job_ads_top5_states_2024q1.csv` | **New**, partial state table (see above). |
| `02_processed/dosm/dosm_jmi_editions-2024q2-to-2026q3_online_job_ads_long.csv` | **New:** every value from every edition (32,043 rows), for traceability. |
| `02_processed/dosm/dosm_jmi_infographic-2024q1_top5_states_online_job_ads.csv` | **New** (manual transcription, checked at 200 dpi). |
| `02_processed/validation/jmi_edition_revision_check.csv` | **New:** 145 cells DOSM revised between editions. |
| `02_processed/dosm/dosm_jmi_q1-2026_online_job_ads_long.csv` | **Removed** (replaced by the all-editions file). |
| `scripts/extract_jmi_all_editions.py`, `scripts/extract_sws2025.py`, `scripts/publish_source_tables.py`, `scripts/raw_layout.csv` | **New.** `extract_jmi_sws.py` was split into the first two. |
| `scripts/common.py` | New `find_raw()` so scripts find raw files inside the new `01_raw/` sub-folders. |
| `data_dictionary.xlsx`, `source_reference.xlsx` (S08 updated, **S15** added), all docs | Updated. |
| `master_dataset.csv` / `.parquet` | **Unchanged** (job ads are not part of it). |

### Folder clean-up
- Raw files moved into `01_raw/dosm/{cost_of_living, graduates_statistics, salaries_and_wages, labour_force, job_market_insights}`, `01_raw/mohe`, `01_raw/talentcorp`, `01_raw/competition`. **File names unchanged**, so each still matches the original download.
- Exact copies removed: `Data JMI Q1 2026 (1).xlsx`, `Data JMI Q1 2026 (2).xlsx` (same MD5 hash), and the old v1.0 copies `Pass/` and `Pass.zip`.
- `changelog_v1.1_and_data_requests.md` merged into this file.

---

## v1.1 – 22 Nov 2026 · Skills per occupation + employer-reported field mapping

### v1.1 – answer to the 5 requested datasets

| # | Requested | Exists? | What we did / where to get it |
|---|---|---|---|
| 1 | Graduate job vacancies by state × occupation ("GS 2024 Table 4.15") | **No.** Graduates Statistics 2024 has no such table: its tables run 1a–10n and contain no vacancy data. No official source publishes vacancies by state × occupation. | Closest official proxy was thought to be DOSM online job ads by state – **checked in v1.2: not available** (see above). |
| 2 | Graduate job vacancies by state × industry ("Table 4.18") | **No** (same reason). DOSM's Employment Statistics give vacancies by sector and skill level only, nationally. | Same proxy as #1. |
| 3 | Actual fresh-graduate starting salary by state (SKPG) | **No.** SKPG publishes income only by field of study and by institution type. | Already handled: estimated salary × DOSM graduate state factor (see `data_methodology.md` §4), clearly labelled as an estimate. |
| 4 | Fresh-graduate salary by field / occupation | **By field: yes**, already in v1.0. **By occupation: no** (only all-worker salary by occupation). | Use `fact_fresh_graduate_salary_by_field` and `fact_salary_by_occupation`. |
| 5 | Skills required per occupation | **Yes**, in the MyCOL 2024/2025 occupation reports. | **NEW in v1.1** → `fact_occupation_skills_mycol.csv` (see §2). MYFutureJobs has no open dataset and is not needed. |

### v1.1 – what was new

| File | What it is |
|---|---|
| `03_outputs/star_schema/fact_occupation_skills_mycol.csv` | **66 critical occupations** × job titles, experience level, minimum qualification, **preferred study background**, **top basic skills, top specific skills, technology tools**, automation outlook, time to fill, why they are hard to fill, employer responses, and the full report text. 61 reports have every structured field. 5 reports (2121, 2166, 2523, 2531, 3114) are stakeholder narratives, so only `report_text` is filled. |
| `03_outputs/star_schema/map_mycol_occupation_to_field_BEST.csv` | Occupation → field-of-study link, now based on **what employers reported** (MyCOL survey) for 61 occupations. It falls back to the team's indicative mapping for 9 occupations. It agrees with the old indicative mapping for 82% of occupations. |
| `03_outputs/master_dataset.csv` / `.parquet` (v1.1) | **Only 3 columns changed**: `n_mycol_national_critical_occupations_primary`, `n_mycol_regional_critical_occupations_primary`, `example_critical_occupations` (now from the employer-reported link). One new column: `mycol_mapping_basis`. **All salary, take-home, PAKW and remaining-income values are identical to v1.0.** |
| `03_outputs/data_dictionary.xlsx` | Updated with the new tables and columns |

Interesting differences that employers reported (worth a dashboard note):
- Database Designers: employers prefer **business** or **natural-science** backgrounds, not only ICT.
- Physiotherapists: **biological / physical sciences** and occupational-health backgrounds.
- Motor Vehicle Mechanics, Crane and Plant Operators: **no specific field**. Employers ask only for literacy, numeracy and personal skills (TVET routes).


---

## v1.0 – 20 Nov 2026 · First complete data hand-over
Master dataset (464 scenarios: 10 fields × 3 qualifications × 16 states; Certificate has 9 fields, so 29 × 16 = 464), district cost-of-living table, star schema, data dictionary, source list, methodology and validation. See `handover_report.md`.
