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
| **Time** | OpenDOSM `date` (YYYY-01-01) → `year`; quarterly dates → `year` + `quarter`; JMI 2026 annual flagged `is_partial_year` (Q1 only); unpublished JMI placeholder zeros (2026 Q2–Q4, "Unclassified") **removed**. |
| **Field of study** | MOHE Malay labels → ISCED-F 2013 broad field codes 00–10 (official UNESCO classification); asterisks/footnote marks stripped. |
| **Occupation** | All sources mapped to MASCO-2013 major group 1–9 (0 = armed forces, MOHE only); MyCOL 4-digit kept with derived major/sub-major. DOSM skill category added (1–3 skilled, 4–8 semi, 9 low). |
| **Industry** | JMI MSIC sections A–U (+X unclassified) mapped to DOSM's 5 broad sectors. |
| **Money** | All values are RM per month unless named `_year`; median and mean kept in separate columns; real wages labelled `_rm_2010`. MOHE income bands kept as bands; quantiles are a separate, flagged estimate table. |
| **Populations** | Kept apart and labelled in a `population` column: citizens vs all employees (SWS); all graduates (DOSM) vs fresh graduates (MOHE). Never merged into one column. |
| **Series break** | SWS values from 2020 are re-benchmarked to Census 2020 → `series_break_note`. |
| **Removed** | Nothing except the 3 JMI placeholder zeros above. Duplicate files (press releases, infographics) were not processed. |

## 3. Things deliberately *not* done
- No imputation of missing urban/rural values (they are structurally n.a.).
- No conversion of MOHE "Pendidikan" (which includes ILKA KESUMA graduates) into a narrower definition.
- No mixing of SWS degree salary (RM5,110, 2024) with Graduates Statistics degree salary (RM5,724, 2024). They have different populations and definitions, and both are kept and labelled.
