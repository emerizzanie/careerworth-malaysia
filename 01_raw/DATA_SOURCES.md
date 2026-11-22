# 01_raw – original source files

**Rule:** files in this folder are the original downloads. **Never edit or rename them.** The scripts find them by their exact names.

**On GitHub:** only the small CSV and XLSX files are stored. PDFs are not (`.gitignore`). `Laporan SKPG Tahun 2024.pdf` alone is 193 MB, above GitHub's 100 MB limit. Download PDFs from the links below if you need to rebuild the PDF tables. The extracted tables are already in `02_processed/`.

Role key: **CORE** = used directly · **SUPPORT** = secondary / validation · **SUMMARY** = press release or infographic of a CORE file · **EDITION** = an older quarterly edition (newest value wins) · **NOT DATA** = no statistics used

## `dosm/cost_of_living/`

Where to download: https://www.dosm.gov.my/portal-main/release-content/cost-of-living-indicators-2024 (full publication on eStatistik); OpenDOSM: https://open.dosm.gov.my/data-catalogue/hh_expenditure_parlimen

| File | Role | In GitHub? |
|---|---|---|
| `COST OF LIVING INDICATORS.pdf` | CORE - PAKW 2024 full publication (RM values) | no (PDF) |
| `INDIKATOR KOS SARA HIDUP.pdf` | SUPPORT - PAKW 2023 edition (trend/back-up) | no (PDF) |
| `THE COST OF LIVING INDICATORS REPORT, MALAYSIA, 2024.pdf` | CROSS-CHECK - press release (index only) | no (PDF) |
| `hh_expenditure_parlimen.csv` | SUPPORT - household spending by parliament seat (validation) | yes |

## `dosm/graduates_statistics/`

Where to download: https://www.dosm.gov.my/portal-main/release-content/graduates-statistics-2024

| File | Role | In GitHub? |
|---|---|---|
| `STATISTIK SISWAZAH.pdf` | CORE - Graduates Statistics 2024 full publication | no (PDF) |
| `GRADUATES STATISTICS 2024.pdf` | SUMMARY - press release of the above | no (PDF) |
| `GRADUATES STATISTICS 2024 2.0.pdf` | SUMMARY - infographic of the above | no (PDF) |

## `dosm/salaries_and_wages/`

Where to download: OpenDOSM: https://open.dosm.gov.my/data-catalogue/wages_state (also wages_education, wages_occupation, wages_real_state); SWS 2025 report & tables on eStatistik / DOSM release page

| File | Role | In GitHub? |
|---|---|---|
| `SALARIES & WAGES SURVEY REPORT.pdf` | SUPPORT - full report (definitions) | no (PDF) |
| `Salaries and Wages Survey Publication Table 2025.xlsx` | CORE - SWS 2025 tables (A5 E1 E2) | yes |
| `DRAF INFOGRAFIK SGU 2025 V2.pdf` | SUMMARY - infographic (no data used) | no (PDF) |
| `Annual Salaries & Wages by Sector & Sex.csv` | SUPPORT - OpenDOSM salary by sector | yes |
| `wages_education.csv` | CORE - OpenDOSM salary by education | yes |
| `wages_occupation.csv` | CORE - OpenDOSM salary by occupation | yes |
| `wages_real_state.csv` | CORE - OpenDOSM real salary by state | yes |
| `wages_state.csv` | CORE - OpenDOSM salary by state | yes |

## `dosm/labour_force/`

Where to download: https://open.dosm.gov.my/data-catalogue/lfs_qtr_sru_age and https://open.dosm.gov.my/data-catalogue/lfs_qtr_sru_sex

| File | Role | In GitHub? |
|---|---|---|
| `lfs_qtr_sru_age.csv` | CORE - skills-related underemployment by age | yes |
| `lfs_qtr_sru_sex.csv` | CORE - skills-related underemployment by sex | yes |

## `dosm/job_market_insights/`

Where to download: DOSM release pages "Big Data Analytics: Job Market Insights (and My Job Profile)", one per quarter, e.g. https://www.dosm.gov.my/portal-main/release-content/big-data-analytics-job-market-insights-q12026 – the data file is the XLSX attached to each release

| File | Role | In GitHub? |
|---|---|---|
| `Data JMI & MJP Q2 2024.xlsx` | EDITION 2024Q2 - online job ads tables | yes |
| `Data JMI MJP Q3 2024.xlsx` | EDITION 2024Q3 - online job ads tables | yes |
| `Data JMI MJP Q4 2024.xlsx` | EDITION 2024Q4 - online job ads tables | yes |
| `Data JMI & MJP Q1 2025.xlsx` | EDITION 2025Q1 - online job ads tables | yes |
| `Big Data Analytics_ Job Market Insights and My Job Profile, Second Quarter of 2025.xlsx` | EDITION 2025Q2 - online job ads tables | yes |
| `Summary Table JMI MJP Q3 2025.xlsx` | EDITION 2025Q3 - online job ads tables | yes |
| `Data JMI Q4 2025.xlsx` | EDITION 2025Q4 - online job ads tables | yes |
| `Data JMI Q1 2026.xlsx` | EDITION 2026Q1 - online job ads tables | yes |
| `Data JMI Q2 2026.xlsx` | EDITION 2026Q2 - newest edition with monthly + annual columns | yes |
| `Data JMI Q3 2026.xlsx` | CORE - NEWEST edition (quarterly; adds education level / job level / job type) | yes |
| `Job Market Insight.pdf` | SUPPORT - Q1 2024 infographic (only source of top-5 states) | no (PDF) |
| `BIG DATA ANALYTICS JOB MARKET INSIGHTS.pdf` | SUMMARY - Q1 2026 slide summary | no (PDF) |
| `JMI & TEASER ST1Q1 2026.pdf` | SUMMARY - Q1 2026 infographic | no (PDF) |
| `JOB OFFERINGS ADVERTISED ONLINE IN MALAYSIA.pdf` | SUPPORT - Q1 2026 media statement (top detailed occupations) | no (PDF) |

## `mohe/`

Where to download: SKPG 2024: https://mohe.gov.my/en/download/publications-journals-and-reports/lkpg/2024-5/1740-laporan-skpg-tahun-2024-pdf/file · SPT 2024 Bab 7: https://mohe.gov.my/en/download/statistics/2024-4/1708-bab-7-tracer-study-2024-pdf/file

| File | Role | In GitHub? |
|---|---|---|
| `Laporan SKPG Tahun 2024.pdf` | CORE - Graduate Tracer Study 2024 (193 MB - never push to GitHub) | **no – 193 MB** |
| `Statistik Pendidikan Tinggi 2024.pdf` | SUPPORT - Higher Education Statistics 2024 chapter 7 | no (PDF) |

## `talentcorp/`

Where to download: TalentCorp / MyMahir – search "MyCOL 2024/2025 PDF"

| File | Role | In GitHub? |
|---|---|---|
| `MyMahir-Malaysia-Critical-Occupations-List-MyCOL20242025-1773385490.pdf` | CORE - MyCOL 2024/2025 | no (PDF) |

## `competition/`

Where to download: From the MDIT Datathon 2026 organisers

| File | Role | In GitHub? |
|---|---|---|
| `SLOT 1 (Competition Briefing by Dr. Ahmad Fazreen).pdf` | NOT DATA - competition rules and rubric | no (PDF) |

## Removed on 22 Nov 2026 (exact copies / old versions)

- `Data JMI Q1 2026 (1).xlsx`, `Data JMI Q1 2026 (2).xlsx`: byte-identical to `Data JMI Q1 2026.xlsx` (same MD5).
- `Pass/`, `Pass.zip`: old v1.0 copy of `03_outputs/` and `documentation/`.
- `00_DOWNLOAD_CHECKLIST.md`: replaced by this file.
