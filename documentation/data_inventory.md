# CareerWorth Malaysia – Data Inventory

**Audit date:** 20 Nov 2026 (updated after 2 cost-of-living files were added) · **Prepared by:** Data Engineering
**Location audited:** `Datathon Innovation/` (at audit time all files were in the top-level folder; since v1.2 they are organised into `01_raw/` sub-folders – see `scripts/raw_layout.csv`)
**Method:** every file was opened; CSV/XLSX profiled with pandas; every PDF text-extracted (pdftotext) and its table list read; image-only pages rendered and checked visually / by OCR.

Status key: **CORE** = primary source for CareerWorth · **SUPPORT** = useful secondary/validation · **DUPLICATE** = same data available in a better file · **NOT DATA** = no usable statistics

| No. | Original filename | Source | Format | Size | Data description | Status |
|---|---|---|---|---|---|---|
| 1 | `wages_state.csv` | OpenDOSM (SWS) | CSV | 34 KB | Median & mean monthly salary + recipients, by state × sex, 2010–2025. 816 rows, 17 geographies (16 states + Malaysia). Citizens only. | **CORE** |
| 2 | `wages_occupation.csv` | OpenDOSM (SWS) | CSV | 21 KB | Median & mean salary by 9 MASCO major groups × sex, 2010–2025. 480 rows. **National only.** | **CORE** |
| 3 | `wages_education.csv` | OpenDOSM (SWS) | CSV | 10 KB | Median & mean salary by education (none/primary/secondary/tertiary) × sex, 2010–2025. 240 rows. National only. | **CORE** |
| 4 | `wages_real_state.csv` | OpenDOSM (SWS) | CSV | 8 KB | Real (2010 prices, state CPI-deflated) median & mean salary by state, 2010–2025. 272 rows. All employees (citizens + non-citizens). | SUPPORT |
| 5 | `Annual Salaries & Wages by Sector & Sex.csv` | OpenDOSM (SWS) | CSV | 13 KB | Salary by 5 economic sectors × sex, 2010–2025. 288 rows. National. | SUPPORT |
| 6 | `lfs_qtr_sru_age.csv` | OpenDOSM (LFS) | CSV | 11 KB | Skills-related underemployment (persons '000 & rate %) by age group, quarterly 2017 Q1–2026 Q3. 390 rows. Population = tertiary-educated workers in semi/low-skilled jobs. | **CORE** |
| 7 | `lfs_qtr_sru_sex.csv` | OpenDOSM (LFS) | CSV | 7 KB | Same indicator by sex, 2017 Q1–2026 Q3. 234 rows. | **CORE** |
| 8 | `hh_expenditure_parlimen.csv` | OpenDOSM (HIES) | CSV | 27 KB | Mean monthly **household** expenditure (RM) by 222 parliamentary seats, 2019/2022/2024. Actual spending of all household sizes – not a decent-living standard. | SUPPORT (validation only) |
| 9 | `Salaries and Wages Survey Publication Table 2025.xlsx` | DOSM SWS Report 2025 | XLSX | 272 KB | 48 sheets: salary by age, education, highest certificate, strata, **state**, occupation, skill category, industry, sector, ethnicity, non-citizens, real salary by state, relative standard errors (RSE). 2010–2025. | **CORE** (RSE + certificate tables not in CSVs) |
| 10 | `SALARIES & WAGES SURVEY REPORT.pdf` | DOSM SWS Report 2025 | PDF, 134 pp | 7.7 MB | Full report incl. methodology & definitions. Tables identical to No. 9. | DUPLICATE (keep for definitions/citation) |
| 11 | `DRAF INFOGRAFIK SGU 2025 V2.pdf` | DOSM | PDF, 1 p | 664 KB | SWS 2025 infographic (headline figures only). | NOT DATA |
| 12 | `STATISTIK SISWAZAH.pdf` | DOSM Graduates Statistics 2024 (full publication) | PDF, 173 pp | 19 MB | Graduates 2020–2024: LFPR, unemployment, employed by occupation & skill level (6d), economic activity (6f), skill-related underemployment by age (6i/6j), 16 state profiles (9a–9p), **graduate mean & median salary by age, certificate, skill level, sector and state (10a–10n)**. Text-extractable. No field-of-study breakdown. | **CORE** |
| 13 | `GRADUATES STATISTICS 2024.pdf` | DOSM press release | PDF, 8 pp | 611 KB | Press release of No. 12. | DUPLICATE |
| 14 | `GRADUATES STATISTICS 2024 2.0.pdf` | DOSM infographic | PDF, 2 pp | 739 KB | Infographic of No. 12. | DUPLICATE |
| 15 | `Laporan SKPG Tahun 2024.pdf` | MOHE Graduate Tracer Study 2024 | PDF, 239 pp | 193 MB | Fresh-graduate outcomes (survey ~6 months after graduation), all by **field of study** (ISCED broad fields, 11 groups): employment rate (3.1.3), by state of residence (3.1.6), job status (4.1.3), job position level (4.2.3), employer sector (4.3.3), **occupation group (4.4.3)**, **monthly income in bands (4.5.3–4.5.4)**, economic sector (4.6.4), not-working rate (5.2.4–5.2.6), trends 2020–2024 (8.x, 9.x). Text-extractable. | **CORE** |
| 16 | `Statistik Pendidikan Tinggi 2024.pdf` | MOHE, Chapter 7 (Tracer Study) | PDF, 12 pp | 644 KB | Graduate Employment (GE) by HEI type, TVET, field of study, state of residence, employment status, job position, sector – 2024. Same survey as No. 15, fewer breakdowns. | SUPPORT (cross-validation) |
| 17 | `MyMahir-Malaysia-Critical-Occupations-List-MyCOL20242025-....pdf` | TalentCorp MyCOL 2024/2025 | PDF, 212 pp | 22 MB | **Table 7: 66 critical occupations with MASCO 4-digit codes** (p. 85–87); Table 8 new entries; Table 9 persistent occupations; **Table 10: critical occupations by 6 regions** (Northern, Central, Eastern, Southern, Sabah, Sarawak); Table 11 by years; occupation reports (skills, hiring difficulty, qualification). Key tables are **images** → need OCR + manual check. | **CORE** |
| 18 | `Data JMI Q1 2026.xlsx` | DOSM Big Data Analytics: Job Market Insights | XLSX, 1 sheet | 349 KB | Online job ads: Table 1 by economic activity (21 sections), Table 2 by 9 MASCO major groups; annual 2020–2026 + quarterly 2019 Q3–2026 Q1. **National only, no state.** | **CORE** |
| 19 | `JOB OFFERINGS ADVERTISED ONLINE IN MALAYSIA.pdf` | DOSM media statement Q1 2026 | PDF, 5 pp | 1.1 MB | Narrative of No. 18 + top detailed occupations (e.g. Software Developers 20,089; TVET/STEM/COL top-3 at MASCO 6-digit). | SUPPORT (only source of detailed-occupation ad counts) |
| 20 | `BIG DATA ANALYTICS JOB MARKET INSIGHTS.pdf` | DOSM | PDF, 2 pp | 489 KB | Slide summary of No. 18. | DUPLICATE |
| 21 | `JMI & TEASER ST1Q1 2026.pdf` | DOSM | PDF, 2 pp | 1.8 MB | Infographic of No. 18. | DUPLICATE |
| 22 | `THE COST OF LIVING INDICATORS REPORT, MALAYSIA, 2024.pdf` | DOSM **press release** (24 Dec 2025) | PDF, 11 pp | 810 KB | PAKW **index** (KL = 100) by state, capital, district; appendix tables are images; no RM values. | DUPLICATE of No. 25 (used for cross-check only) |
| 25 | `COST OF LIVING INDICATORS.pdf` *(added 20 Nov)* | DOSM Cost of Living Indicators, **Malaysia 2024 – full publication** | PDF, 140 pp | 9.8 MB | Statistical Tables 1.1–1.3 & 2.1–2.2 (PAKW index by state, district, capital; cost-of-living index) as text; **Appendix 1.1–2.1 with PAKW in RM**: by state & strata (1.2), by district (1.6), **by household size × state × strata (1.7)**, per capita (1.8–1.11), food/non-food (1.4, 1.9, 1.10). Text-extractable. | **CORE** – resolves gap G1 |
| 26 | `INDIKATOR KOS SARA HIDUP.pdf` *(added 20 Nov)* | DOSM Cost of Living Indicators, Malaysia 2023 | PDF, 170 pp | 7.9 MB | 2023 edition, PAKW RM by state, district, household size. | SUPPORT (back-up / trend; not used in master) |
| 23 | `SLOT 1 (Competition Briefing by Dr. Ahmad Fazreen).pdf` | MDIT organiser | PDF | 432 KB | Competition rules & rubric. | NOT DATA |
| 24 | `00_DOWNLOAD_CHECKLIST.md` | Project | MD | 3 KB | Download checklist. | NOT DATA |

## Added 22 Nov 2026 (v1.2) – online job ads editions

| # | File | Source | Format | Size | Content | Status |
|---|---|---|---|---|---|---|
| 27 | `Data JMI & MJP Q2 2024.xlsx` | DOSM JMI & My Job Profile | XLSX, 1 sheet | 292 KB | Tables 1–2 (industry, occupation); annual, quarterly, monthly to Jun 2024. National. | EDITION (older values) |
| 28 | `Data JMI MJP Q3 2024.xlsx` | DOSM | XLSX | 274 KB | Same layout, to Sep 2024. Occupation Total 2024 Q3 printed as 0 (fixed in later editions). | EDITION |
| 29 | `Data JMI MJP Q4 2024.xlsx` | DOSM | XLSX | 285 KB | Same layout, to Dec 2024. | EDITION |
| 30 | `Data JMI & MJP Q1 2025.xlsx` | DOSM | XLSX | 327 KB | Same layout, to Mar 2025. | EDITION |
| 31 | `Big Data Analytics_ Job Market Insights and My Job Profile, Second Quarter of 2025.xlsx` | DOSM | XLSX | 327 KB | Same layout, to Jun 2025 (= "Q2 2025 edition"). | EDITION |
| 32 | `Summary Table JMI MJP Q3 2025.xlsx` | DOSM | XLSX | 89 KB | Same layout, to Sep 2025; first edition with Elementary Occupations. | EDITION |
| 33 | `Data JMI Q4 2025.xlsx` | DOSM | XLSX | 332 KB | Same layout, to Dec 2025. | EDITION |
| 34 | `Data JMI Q2 2026.xlsx` | DOSM | XLSX | 350 KB | Same layout, to Jun 2026 – **newest edition with monthly and annual columns**. | **CORE** (monthly/annual) |
| 35 | `Data JMI Q3 2026.xlsx` | DOSM | XLSX | 105 KB | **Newest edition.** Quarterly 2020 Q1–2026 Q3 only, 5 tables: occupation, industry, **job level, job type, education level**. 2020 revised. | **CORE** |
| 36 | `Job Market Insight.pdf` | DOSM infographic Q1 2024 | PDF, 2 pp (images) | 353 KB | Q1 2024 headline numbers; **top-5 states** (only state job-ads figures published); My Job Profile TVET/STEM/COL top jobs. | SUPPORT (top-5 states) |
| – | `Data JMI Q1 2026 (1).xlsx`, `Data JMI Q1 2026 (2).xlsx` | – | XLSX | 349 KB each | **Byte-identical copies** of No. 18 (same MD5 `6040d22e…`). | EXACT DUPLICATE → removed |
| – | `Pass/` folder and `Pass.zip` | Project | folder / ZIP | 240 KB | Old v1.0 hand-over copy of `03_outputs/` and `documentation/`. Superseded by v1.2. | OLD COPY → removed |

**Finding:** none of the 10 data workbooks contains a state or field-of-study table. "My Job Profile" (TVET/STEM/COL) appears only in the PDF infographics, as top-5 lists.

**Folder layout (v1.2):** every raw file now sits in a sub-folder of `01_raw/`. The full list is in `scripts/raw_layout.csv`. File names are unchanged, so each one still matches the name DOSM, MOHE or TalentCorp gave it.

## Key observations
1. **All 24 files open successfully.** No corrupted files. All CSVs: 0 missing values, 0 duplicate rows, consistent state names (`W.P. Kuala Lumpur` style).
2. **Duplicates:** Nos. 10, 13, 14, 20, 21 duplicate richer files; No. 11 has no usable data. They will be kept untouched but not processed.
3. **Image-only content** that needs OCR + manual verification: MyCOL Tables 7–11 (No. 17); PAKW appendix tables (No. 22).
4. **Common base year: 2024** – Graduates Statistics 2024, SKPG 2024, PAKW 2024 and HIES 2024 all align. SWS has 2025, which is newer than the other sources (decision to be documented: integrate on 2024, show 2025 only as the latest salary trend).
5. **Classification systems found:** DOSM uses MASCO-2013 major groups (9) and MSIC sections; MOHE uses ISCED broad fields of study (11 groups, Malay labels) and its own occupation groups (same 10 MASCO major groups incl. armed forces); TalentCorp uses MASCO 4-digit. MASCO links TalentCorp → DOSM cleanly; **field of study → occupation has no official crosswalk** except MOHE Table 4.4.3 itself.
