# CareerWorth Malaysia – Data Completeness & Gap Analysis

**Audit date:** 20 Nov 2026 · see `data_inventory.md` for file details.

## 1. Completeness by component

| Component | Status | Evidence (file → table) |
|---|---|---|
| **A. Graduate education & employment outcomes** | **COMPLETE** | SKPG 2024: employment rate by field (3.1.3), job position level by field (4.2.3), occupation group by field (4.4.3), monthly income bands by field & level (4.5.3–4.5.4), by state of residence (3.1.6, 5.2.5). Graduates Statistics 2024: employment by qualification, occupation & skill level (6d), 2020–2024. |
| **B. Employment & occupation demand** | **PARTIALLY COMPLETE** (acceptable) | MyCOL 2024/2025: 66 critical occupations (MASCO 4D) + 6-region list. JMI (10 editions, updated 22 Nov): online job ads by industry & 9 occupation groups 2019 Q3–2026 Q3, plus **education level, job level, job type** 2020 Q1–2026 Q3. Missing: job ads by **state** (only a top-5 list for Q1 2024 exists) and at **detailed occupation** level. |
| **C. Salary information** | **COMPLETE** | SWS 2010–2025 (CSV + XLSX): by state, occupation, education, certificate, industry, real salary, RSE. Graduates Statistics 2024: graduate median/mean salary **by state** (10m/10n) and **skill level** (10i/10j). |
| **D. Cost of living** | **COMPLETE** (updated 20 Nov) | Full *Cost of Living Indicators, Malaysia 2024*: PAKW **RM** by household size × state × strata (App. 1.7), RM per household & per capita by district (App. 1.6, 1.11), index by district × household size (Table 1.2). |
| **E. Skills-related underemployment** | **COMPLETE** | OpenDOSM SRU by age & sex, quarterly 2017–2026 Q3. Graduates Statistics 2024 Tables 6i/6j (graduate SRU by age, 2020–2024). Field-level mismatch derivable from SKPG 4.4.3 (share of each field in semi/low-skilled occupation groups). |

## 2. Gap details

| # | What is missing | Why it matters | Feature affected | Solution | Essential? |
|---|---|---|---|---|---|
| G1 | **PAKW in RM** (at minimum the W.P. Kuala Lumpur 1-person-household RM value for 2024; ideally RM by state/district/household size) | The index alone cannot be subtracted from a salary. Without an RM anchor, "remaining income" cannot be calculated. | Core feature #5 *Estimated remaining income* and the whole affordability score | Full publication **Indikator Kos Sara Hidup / Cost of Living Indicators, Malaysia 2024** (its Chapter 2 is titled *Basic Expenditure of Decent Living 2024*). Fallback: **2023 edition** (publishes RM by household size, e.g. KL 1-person RM2,233 in 2023) + CPI uplift – an estimate, to be labelled as such. Cross-check: MyPAKW calculator (mypakw.dosm.gov.my). | **ESSENTIAL – RESOLVED 20 Nov** (official 2024 RM values found in Appendix 1.7 of the full publication; no CPI uplift or 2023 fallback needed) |
| G2 | PAKW appendix tables are images | Need machine-readable district table | District-level cost comparison | Full publication (G1) has the same tables as text. Otherwise OCR + manual check of 160+ rows. | Resolved by G1 |
| G3 | Job ads by state | Location-specific demand | "Where are the jobs" map | **Checked again 22 Nov with all 10 JMI/MJP data workbooks (2024 Q2–2026 Q3): none has a state table.** The only state figures are the top-5 states on the Q1 2024 infographic (Selangor, KL, Johor, Penang, Perak; covering 18% of ads) → `fact_job_ads_top5_states_2024q1` (partial, label it). Regional demand signal = MyCOL 6 regions; state map uses graduate employment rate by state of residence (SPT Table 7.5). | Optional – **closed: not available** |
| G4 | Job ads at detailed occupation level (full table) | Link ads to MyCOL 4-digit occupations | Occupation-level demand ranking | Only top-3/top-5 in the press release. Use the 9 major groups for ad volumes; MyCOL for detailed criticality. | Optional |
| G5 | Salary by field of study × state | Personalised salary per location | Salary simulator | **Does not exist officially.** Requires an estimation method (field income from SKPG × state factor from Graduates Statistics 10n). Decision deferred to the methodology stage – populations differ (fresh vs all graduates). | Method, not a download |
| G6 | Salary by occupation × state | Same | Same | Not published. Same estimation caveat. | Method, not a download |

## 3. Decision (initial audit): STOP before full processing

> **Update 20 Nov 2026:** both requested files were added. Gap G1 is resolved with official 2024 data, so processing went ahead. The section below is kept as the audit record.

Components A, B, C and E are sufficient. **Component D has one essential gap (G1).** Following the brief's stop condition, no cleaning or integration has been done yet, and nothing has been estimated or invented.

### Files to download → place in `Datathon Innovation/01_raw/dosm/` (or the top folder)

| Priority | File | Where |
|---|---|---|
| **1 (must)** | *Indikator Kos Sara Hidup / Cost of Living Indicators, **Malaysia**, 2024* – full publication (not the press release, not a single-state edition) | https://www.dosm.gov.my/uploads/release-content/file_20260327171809.pdf – if that link fails, eStatistik portal → search "Cost of Living Indicators 2024" |
| **2 (strongly recommended)** | *Indikator Kos Sara Hidup, Malaysia, 2023* (fallback with RM values) | https://storage.dosm.gov.my/col/col_2023.pdf |
| **3 (recommended, 5 min)** | Screenshot of the MyPAKW calculator for: W.P. Kuala Lumpur, 1-person household, 1 working adult aged ~23 | https://mypakw.dosm.gov.my |

When these are in, processing continues with: deep inspection → table extraction (with source page numbers) → cleaning → mappings → master dataset → methodology → validation → handover.
