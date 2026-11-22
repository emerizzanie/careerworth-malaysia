# CareerWorth Malaysia – Data Methodology

**Version:** 1.0 · 20 Nov 2026 · Data Engineering
**Scope:** how every number in `03_outputs/master_dataset.csv` is produced, and what it can and cannot be used for.

> **Rule for the whole team:** columns starting with `est_` are **our estimates**. Never present them as official DOSM/MOHE figures. Use wording such as *"estimated from MOHE and DOSM data"*.

---

## 1. The question the master dataset answers

*"If I graduate in field F with qualification Q and take a job in state S, roughly how much will I earn, how much will I take home, and how much is left after a decent standard of living?"*

One row = one **field (10) × qualification (3) × state (16)** scenario = **464 rows**. Generic Programmes (n = 29 / 5) are excluded, and Certificate × Social Sciences does not exist in the source.

## 2. Reference year decision

| Input | Year used | Why |
|---|---|---|
| Fresh-graduate income (MOHE SKPG) | 2024 | Latest tracer study |
| State salary factor (DOSM Graduates Statistics) | Mean 2020–2024 | Smooths single-year sampling noise (see §4) |
| Cost of living (DOSM PAKW) | 2024 | Latest; built from HIES 2024 + CPI 2024 |
| Statutory deductions | Rules in force Nov 2026 | Shows take-home pay under today's rules |
| Salary trend charts (SWS) | 2010–2025 | 2025 is the latest; shown as trend, not mixed into scenarios |

**Integration year = 2024.** The only deliberate mix is applying current (2026) deduction rules to 2024 salary levels. Fresh-graduate salaries have risen slightly since 2024, so the remaining income may be marginally understated.

## 3. Step 1 – Fresh-graduate salary by field (national)

**Source:** MOHE SKPG 2024, Jadual 4o (4.5.4). This gives the % of employed fresh graduates in 9 monthly income bands, by qualification × field.

**Method:** grouped-data quantiles. Find the band containing the 25th/50th/75th percentile, then interpolate linearly using class boundaries (e.g. RM2,001–2,500 → 2,000.5–2,500.5).

```
P_q = L + (q·100 − F) / f × w
L = lower class boundary, F = cumulative % below band, f = band %, w = band width
```

**Validation:** pooling degree + diploma gives a fresh-graduate median of **RM2,200**. DOSM's independent median for employed graduates aged ≤ 24 (Graduates Statistics 2024, Table 10b) is **RM2,031**. The difference is 8%, inside our 10% tolerance. This is reasonable because MOHE excludes unpaid family workers and DOSM's ≤ 24 group also contains some earlier cohorts.

**Reliability:** cells with fewer than 100 respondents are flagged `LOW` (Certificate × Education n = 19; Certificate × Natural sciences n = 2).

## 4. Step 2 – State salary adjustment (investigated before use)

MOHE publishes **no income by state**. To give a location view we tested a state factor:

```
state_salary_factor(S) = mean over 2020–2024 of [ graduate median salary in S / graduate median salary Malaysia ]
source: DOSM Graduates Statistics 2024, Table 10n
```

| Test | Result | Decision |
|---|---|---|
| Comparable population? | All employed graduates (all ages), not fresh graduates | Acceptable for a *relative* factor only; never used as a level |
| Same salary definition? | Monthly salaries & wages, principal job (DOSM) vs monthly income (MOHE) | Close enough for a ratio |
| Stable over time? | sd of yearly factor ≤ 0.04 in 14/16 states; Kelantan 0.056, Putrajaya 0.064 | Use 5-year mean; flag the 2 less stable states |
| Agrees with another source? | Correlation 0.84 with DOSM all-worker state factor (SWS 2024) | Direction confirmed |
| Where it disagrees | Graduate factor > all-worker factor by > 0.10 in **Perlis, Kelantan, Perak, Sabah, Terengganu, Pahang, Sarawak** | Reflects workforce composition (larger public-sector share, national pay scales), **not** higher private-sector offers. Flagged in `state_factor_caveat` |
| Can field × state be validated? | No ground truth exists | Provide `*_national_salary_*` columns (no state adjustment) so users can isolate the cost-of-living effect |

```
est_gross_salary_pXX_rm = national_fresh_grad_salary_pXX_rm × state_salary_factor
```

**Assumption:** the relative state pay gap of fresh graduates equals that of all graduates. This is the main limitation of the model.

## 5. Step 3 – Take-home pay (Malaysian citizen, under 60, single, no other reliefs)

| Deduction | Rule applied | Source / status |
|---|---|---|
| EPF (KWSP) | 11% of gross | EPF Act 1991, Third Schedule; the % is an approximation of the RM band table |
| SOCSO (Act 4, first category) | 0.5% of wages up to RM6,000 | Ceiling RM6,000 since 1 Oct 2024 |
| EIS (Act 800) | 0.2% of wages up to RM6,000 | Same ceiling |
| LINDUNG 24 Jam (SKBBK) | 0.75% of wages up to RM6,000, **included by default** | Started 1 Jun 2026; voluntary for local employees since Jul 2026 → `est_take_home_without_lindung24_rm` provided |
| Income tax | Annual resident tax on 12 × gross − RM9,000 individual relief − EPF relief (max RM4,000) − SOCSO/EIS relief (max RM350); YA2025 bands; RM400 rebate if chargeable ≤ RM35,000; ÷ 12 | LHDN YA2025 (current MTD baseline). Function reproduces a published worked example (RM52,580 → RM1,784) |

```
est_take_home_rm = gross − EPF − SOCSO − EIS − LINDUNG24 − monthly tax
```

*Not included:* bonuses, allowances, zakat, other reliefs (lifestyle, insurance), PTPTN repayment. PCB (monthly tax deduction) is approximated by annual tax ÷ 12.

## 6. Step 4 – Cost of a decent living

**Source:** DOSM Cost of Living Indicators 2024, Appendix 1.7. This is the mean monthly *Basic Expenditure of Decent Living* (PAKW) for a **one-person household**, by state, in RM (official values).

**District level:** DOSM publishes the district PAKW for household sizes 1–4 only as an **index (KL = 100)** (Table 1.2). We convert it as follows:

```
pakw_rm_derived_Np(district) = PAKW_RM(KL, N persons) × index(district, N) / 100
```

This is exact by DOSM's own definition. We proved it at state level: the RM table divided by KL's RM reproduces the published index to within **0.06 points** for all 16 states × 4 household sizes.

**What PAKW is:** the expenditure needed for a *decent* standard of living, including participation in society. It is **not** a poverty line and it is **not** what people actually spend.

## 7. Step 5 – Remaining income and affordability band

```
est_remaining_income_rm = est_take_home_rm − pakw_1person_total_rm
```

| Band | Rule |
|---|---|
| Deficit | < RM0 |
| Tight | RM0 – 500 |
| Moderate | RM500 – 1,000 |
| Comfortable | > RM1,000 |

The bands are a presentation choice by the team, not an official threshold.

## 8. Step 6 – Skills mismatch and demand indicators

- **`field_mismatch_proxy_pct`** = % of a field's employed fresh graduates working in semi-skilled or low-skilled occupations (MASCO 4–9). It comes from MOHE Jadual 4k and uses DOSM's skill categories (skilled = MASCO 1–3), which is the same logic DOSM uses for skills-related underemployment. *Caveat:* it covers all qualification levels together, so fields with many diploma or certificate graduates (Services, Agriculture) score higher.
- **MyCOL demand link:** each of the 70 MyCOL occupations is mapped to its most relevant field(s) by MASCO sub-major group rules plus 22 documented 4-digit overrides (`map_mycol_occupation_to_field_INDICATIVE.csv`). **This is team judgement, not an official crosswalk.** Use it only for "occupations to explore". No official field-to-occupation crosswalk exists in Malaysia. The *observed* link is MOHE Jadual 4k, which the dashboard should show alongside it.

## 8b. Job demand from online job ads (v1.2)
- Source: DOSM *Big Data Analytics: Job Market Insights*, 10 quarterly editions (2024 Q2 to 2026 Q3). For each cell we use the newest edition.
- Grain: **national only**, quarterly (2019 Q3 to 2026 Q3), monthly to June 2026 (industry and occupation only).
- Breakdowns: industry (MSIC section), occupation (MASCO major group), and from the newest edition **education level, job level and job type**.
- Use it for **trends and shares within one coverage segment**. A coverage change in 2025 Q3 roughly doubled the totals.
- Not used in the master dataset. It's context for the "demand" story only. It is never a vacancy count and never per state.

## 9. What the dashboard may and may not claim

| ✅ Can say | ❌ Must not say |
|---|---|
| "Estimated take-home pay of a typical fresh ICT graduate in Selangor is about RM3,080" | "ICT graduates in Selangor earn RM3,517" (presents an estimate as fact) |
| "DOSM sets the decent-living cost for one person in Selangor at RM2,126 a month" | "Perlis pays graduates more than Penang" (composition effect) |
| "A typical fresh diploma holder's estimated take-home pay falls below DOSM's decent-living cost for a single adult in 7–8 of 16 states (7 with national salary, 8 with state adjustment)" | "Diploma holders are poor" (PAKW ≠ poverty line; many live with family) |
