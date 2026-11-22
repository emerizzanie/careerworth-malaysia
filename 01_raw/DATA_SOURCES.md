# CareerWorth Malaysia – Data Sources

> **In this repo:** the small OpenDOSM CSVs and DOSM XLSX tables are stored in this folder.
> **Not in this repo:** the source PDF reports (~265 MB in total; `Laporan SKPG Tahun 2024.pdf` alone is 192 MB, above GitHub's 100 MB limit).
> Download them from the links below if you need to re-run the PDF extraction scripts. The extracted tables are already in `02_processed/`.

---

*Original download checklist:*

Download each file and save it into the matching folder below.
**Rule: if an XLSX/CSV version exists, download that instead of the PDF** (cleaner and faster to process).
Do not rename files – Claude will match them by name.

```
Datathon Innovation/
├── 01_raw/
│   ├── dosm/          <- OpenDOSM CSVs + DOSM reports
│   ├── mohe/          <- MOHE tracer study PDFs
│   └── talentcorp/    <- MyCOL report
├── 02_processed/      <- Claude writes cleaned CSVs here
└── 03_outputs/        <- master dataset for the dashboard
```

---

## A. OpenDOSM datasets (CSV) -> `01_raw/dosm/`
On each page, click **"Full Dataset (CSV)"**.

| # | Dataset | Page |
|---|---|---|
| 1 | [ ] Salaries by state | https://open.dosm.gov.my/data-catalogue/wages_state |
| 2 | [ ] Salaries by education | https://open.dosm.gov.my/data-catalogue/wages_education |
| 3 | [ ] Salaries by occupation | https://open.dosm.gov.my/data-catalogue/wages_occupation |
| 4 | [ ] Real salaries by state | https://open.dosm.gov.my/data-catalogue/wages_real_state |
| 5 | [ ] Skills-related underemployment by age | https://open.dosm.gov.my/data-catalogue/lfs_qtr_sru_age |
| 6 | [ ] Skills-related underemployment by sex | https://open.dosm.gov.my/data-catalogue/lfs_qtr_sru_sex |
| 7 | [ ] (Optional) Household expenditure by parliament | https://open.dosm.gov.my/data-catalogue/hh_expenditure_parlimen |

## B. DOSM reports -> `01_raw/dosm/`

| # | Report | Where |
|---|---|---|
| 8 | [ ] **Cost of Living Indicators, Malaysia 2024** (full publication – needs PAKW tables by state, district, household size) | Release page: https://v2.dosm.gov.my/portal-main/release-content/cost-of-living-indicators-2024 – full report on eStatistik (free account). Table PDF also at: https://www.dosm.gov.my/uploads/release-content/file_20251224115757.pdf |
| 9 | [ ] **Graduates Statistics 2024** (full publication – needs salary by state & skill level) | Release page: https://www.dosm.gov.my/portal-main/release-content/graduates-statistics-2024 – full report on eStatistik. Press release: https://www.dosm.gov.my/uploads/release-content/file_20260401145140.pdf |
| 10 | [ ] Salaries & Wages Survey Report (latest, 2025) – **XLSX if available** | OpenDOSM Publications page or eStatistik |
| 11 | [ ] Job Market Insights (online job ads) – latest quarters | https://www.dosm.gov.my/portal-main/release-content/big-data-analytics-job-market-insights-q12026 |

## C. MOHE -> `01_raw/mohe/`

| # | Report | Link |
|---|---|---|
| 12 | [ ] **Laporan SKPG 2024** (Graduate Tracer Study report – income & occupation group by field of study) | https://mohe.gov.my/en/download/publications-journals-and-reports/lkpg/2024-5/1740-laporan-skpg-tahun-2024-pdf/file |
| 13 | [ ] Statistik Pendidikan Tinggi 2024 – Bab 7 Tracer Study | https://mohe.gov.my/en/download/statistics/2024-4/1708-bab-7-tracer-study-2024-pdf/file |

## D. TalentCorp -> `01_raw/talentcorp/`

| # | Report | Where |
|---|---|---|
| 14 | [ ] **MyCOL 2024/2025** (Malaysia Critical Occupations List – 66 occupations, regional analysis) | TalentCorp / MyMahir website – search "MyCOL 2024/2025 PDF" |

---

**Priority if short on time:** 1, 3, 5, 8, 9, 12, 14 (these are the must-haves).
When done, tell Claude "files are in" – it will read them, extract the tables and save cleaned CSVs into `02_processed/`.
