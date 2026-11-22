# CareerWorth Malaysia – Data Cleaning Log

All raw files in the project top folder are **untouched**. Every step below is reproducible with the scripts in `scripts/` (run order in `scripts/README.md`).

## 1. Extraction (PDF / XLSX → tidy CSV, as published) → `02_processed/dosm|mohe|talentcorp/`

| # | Source table | Method | Checks passed |
|---|---|---|---|
| E1 | DOSM COL 2024 App. 1.7 (pp.131–132) – PAKW RM by state × household size × strata | Layout-text parser | 17 geographies × 6 sizes × 3 strata = 306 rows; reproduces Table 1.2 index ±0.06 |
| E2 | DOSM COL 2024 Table 1.2 (pp.77–80) – PAKW index by district × household size | Layout-text parser, state header → district rows | 16 states + 162 districts; no missing values |
| E3 | DOSM COL 2024 App. 1.6, 1.11 – PAKW RM per household / per capita by district | Same | 178 rows each; n.a. only where no urban/rural households |
| E4 | DOSM COL 2024 Table 1.3 – index by state capital | Same | 13 capitals + Malaysia |
| E5 | DOSM Graduates Statistics 2024 Tables 6d, 6i, 6j, 10a–10n | Block parser (5 year columns); 6d labels wrap → assigned by fixed published order | 6d occupations sum to total (4,976.6 vs 4,976.7); 10n total = headline RM4,521 |
| E6 | MOHE SKPG 2024 Jadual 4o, 4k, 4f, 4s | Wrapped-label parser (label starts with capital, continuation lowercase) | Respondents per field sum **exactly** to each published total; band % sum to 100 ± 0.2 |
| E7 | MOHE SPT 2024 Tables 7.4, 7.5 | Bilingual row parser | 7.4 employed = SKPG 4k respondents (214,398) |
| E8 | TalentCorp MyCOL Table 7 (66 occ.) | **Manual transcription** (image table) | 66 unique ascending codes; Tables 8 & 9 are subsets; OCR agrees on 61 codes (the other 5 are known OCR errors) |
| E9 | TalentCorp MyCOL Table 10 (59 occ. × 6 regions) | **Manual transcription** + independent pixel-level tick detection | 354/354 cells agree |
| E10 | DOSM JMI Q1 2026 workbook | Sheet parser; split annual / quarterly / monthly blocks | Groups sum to total; months sum to quarters; quarters sum to years |
| E11 | DOSM SWS 2025 workbook Tables A5, E1, E2 | Sheet parser | 16 years × 5 certificate levels; RSE ≤ 2.9% |

## 2. Cleaning & standardisation → `02_processed/cleaned/`

| Area | Decision |
|---|---|
| **States** | One spelling for all sources (`W.P. Kuala Lumpur`, `Pulau Pinang`); MOHE's "Wilayah Persekutuan …" mapped; DOSM two-digit codes added (`00` = Malaysia). MOHE's "Luar Negara" kept as `Abroad` (no code). |
| **Districts** | 162 DOSM administrative districts; ID = `state_code-sequence`. Perlis and the Federal Territories have no districts in the source. |
| **Time** | OpenDOSM `date` (YYYY-01-01) → `year`; quarterly dates → `year` + `quarter`; JMI annual figure for the current year flagged `is_partial_year`; unpublished JMI placeholder zeros after the newest quarter **removed** (see §4 for the v1.2 job-ads rules). |
| **Field of study** | MOHE Malay labels → ISCED-F 2013 broad field codes 00–10 (official UNESCO classification); asterisks/footnote marks stripped. |
| **Occupation** | All sources mapped to MASCO-2013 major group 1–9 (0 = armed forces, MOHE only); MyCOL 4-digit kept with derived major/sub-major. DOSM skill category added (1–3 skilled, 4–8 semi, 9 low). |
| **Industry** | JMI MSIC sections A–U (+X unclassified) mapped to DOSM's 5 broad sectors. |
| **Money** | All values are RM per month unless named `_year`; median and mean kept in separate columns; real wages labelled `_rm_2010`. MOHE income bands kept as bands; quantiles are a separate, flagged estimate table. |
| **Populations** | Kept apart and labelled in a `population` column: citizens vs all employees (SWS); all graduates (DOSM) vs fresh graduates (MOHE). Never merged into one column. |
| **Series break** | SWS values from 2020 are re-benchmarked to Census 2020 → `series_break_note`. |
| **Removed** | Only JMI placeholder cells after the newest published period. Duplicate files (press releases, infographics) were not processed. |

## 3. Things deliberately *not* done
- No imputation of missing urban/rural values (they are structurally n.a.).
- No conversion of MOHE "Pendidikan" (which includes ILKA KESUMA graduates) into a narrower definition.
- No mixing of SWS degree salary (RM5,110, 2024) with Graduates Statistics degree salary (RM5,724, 2024). They have different populations and definitions, and both are kept and labelled.

## 4. v1.2 (22 Nov 2026) – Online job ads rebuilt from 10 DOSM editions

| Step | Rule | Why |
|---|---|---|
| Read every edition | 10 workbooks, 2024 Q2 → 2026 Q3. The script checks that each file's newest quarter matches its name. | Each edition repeats old numbers and adds a new quarter. |
| Pick one value per cell | For each table × category × period, keep the value from the **newest edition** that has it (`source_edition` column). | Newest = DOSM's latest revision. |
| Revisions | 145 cells changed between editions (128 of them in 2020; the rest are small 2024–2026 fixes). Listed in `02_processed/validation/jmi_edition_revision_check.csv`. | Transparency. |
| DOSM error | The 2024 Q3 edition printed the occupation **Total** for 2024 Q3 as 0; later editions show 301,623. The newest value is used. | Source typo. |
| 2020 monthly/annual | The 2026 Q3 edition revised 2020 quarters but has no monthly/annual columns, so 2020 monthly/annual values come from the 2026 Q2 edition and carry a note: *prefer the quarterly rows*. | Not mixing silently. |
| `-` in source | Stored as blank (`job_ads` empty); original kept in `value_as_published`. | `-` = not available, not zero. |
| Elementary Occupations before 2025 Q3 | Published as 0, but DOSM's note says this group is only counted from the new series → stored as blank, original 0 kept in `value_as_published`. | A 0 here would be a fake "no demand". |
| Labels | `Jumlah`/`Total` → `Total`; leading `*` removed (e.g. `*Elementary Occupations`). | One label per category. |
| Series break | From **2025 Q3** totals roughly double (281,736 → 588,148) and job level / education become mostly classified. Column `series_segment` marks old vs expanded coverage. | DOSM gives no explanation in the files, so we flag it rather than "fix" it. |
| Education link | `qualification_link` only where the level is the same: Bachelor → Bachelor's degree, Diploma → Diploma, Certificate → Certificate. Advanced/Graduate Diploma, SPM etc. are **not** linked. | No false relationships. |
| Exact duplicate files | `Data JMI Q1 2026 (1).xlsx` and `(2).xlsx` have the same MD5 hash as `Data JMI Q1 2026.xlsx` → not processed, removed by `organize_folder.ps1`. | Keep one copy. |
