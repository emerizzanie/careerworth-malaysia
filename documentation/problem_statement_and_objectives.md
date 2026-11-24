# CareerWorth Malaysia – Problem Statement and Objectives

**Owner:** Member 1 (Emer) · **Updated:** 25 Nov 2026 · Full report text: Member 1 report doc (Sections 1 and 3)

## 1. One-line question

*After a fresh graduate in Malaysia pays statutory deductions and the cost of a decent standard of living, how much money is left, by field of study, qualification and state?*

## 2. Evidence for the problem (all official, 2024)

| Fact | Value | Source |
|---|---|---|
| Graduates in Malaysia | 5.98 million (4.98 million employed) | DOSM Graduates Statistics 2024 |
| Graduate unemployment rate | 3.2% | DOSM Graduates Statistics 2024 |
| Graduates in skill-related underemployment | 1.60 million (32.2%) | DOSM Graduates Statistics 2024, Tables 6i/6j |
| Underemployment, employed graduates aged ≤ 24 | **66.0%** (Diploma ≤ 24: 73.1%) | DOSM Graduates Statistics 2024, Table 6j |
| Fresh-graduate employment rate (~6 months after graduation) | 92.5% | MOHE SPT 2024, Table 7.4 |
| Median fresh-graduate salary (our estimate from MOHE income bands) | Degree RM2,510 · Diploma RM1,823 · Certificate RM1,668 | MOHE SKPG 2024, Jadual 4o |
| Decent-living cost (PAKW), one person | RM1,241 (Kelantan) to RM2,311 (Kuala Lumpur); Malaysia RM1,659 | DOSM Cost of Living Indicators 2024, App. 1.7 |
| Gross salary needed to cover KL PAKW after deductions (our estimate) | about RM2,640 | `scripts/affordability.py` |
| Policy context | Budget 2027 (Oct 2026): RM2,500 starting-wage framework for graduates and semi-skilled workers announced, details pending | Bernama, 9 Oct 2026 |

## 3. Problem statement

Malaysian fresh graduates face a double problem: a high risk of working below their qualification (66.0% of employed graduates aged 24 and below) and starting salaries that may not cover a decent standard of living in the state where they work. The information needed to see this risk is spread across separate DOSM, MOHE and TalentCorp publications that use different classifications, populations and formats, and no official source links graduate salary by field of study to state-level living costs. Without an integrated, location-aware view of take-home pay after a decent standard of living, students, graduates, universities and career counsellors cannot objectively compare which field, qualification and state offer a financially sustainable start to a career.

## 4. Research objectives

1. **To integrate** official graduate outcome, salary, job demand and cost-of-living data from DOSM, MOHE and TalentCorp into one validated dataset of 464 scenarios (10 fields × 3 qualifications × 16 states).
2. **To estimate** take-home pay and remaining income after the DOSM decent-living cost (PAKW 2024) for a fresh graduate in each scenario, and to identify where graduates face a deficit.
3. **To identify** career-outcome profiles of fields of study using K-Means clustering, and to rank field–qualification–state options with a weighted career score whose sensitivity to the weights is tested.
4. **To deliver** the results in an interactive, publicly accessible dashboard for students, graduates and career counsellors.

| Objective | Measured by | Owner | Evidence in repo |
|---|---|---|---|
| RO1 Integrate | 464-row master dataset; 15/15 cross-source checks pass | Member 1 | `03_outputs/master_dataset.csv`, `02_processed/validation/` |
| RO2 Estimate affordability | Remaining income per scenario; number of deficit scenarios (195 of 464) | Member 1 | `notebooks/01_data_cleaning.ipynb` §6–8 |
| RO3 Profile and rank | Clusters (silhouette score), career score, 4 weight scenarios | Member 2 | `member2_outputs/`, `notebooks/03_KMeans_Clustering.py` |
| RO4 Dashboard | Online, functional, all `est_` values labelled | Member 3 | `dashboard/` |

## 5. Reframed problem statement (template section 5)

- **Original problem:** graduates face skills mismatch, underemployment and different living costs, and may accept job offers on salary alone.
- **Team's interpretation:** three issues hide inside it – job quality (underemployment), pay quality (gross vs take-home) and location (PAKW differs by up to 86% between states). The real question is which field, qualification and state give a skilled job that still leaves money after a decent life.
- **Final problem statement:** see §3 above.
- **Scope:** fresh graduates (Certificate, Diploma, Bachelor's) · 10 ISCED-F fields · 16 states, 162 districts for cost of living · one-person household · reference year 2024, deduction rules Nov 2026 · official public data only.
- **Not solved (and why):** individual job matching (needs personal/vacancy data) · job demand by state (does not exist; MyCOL regions used) · exact individual salary (only bands published) · postgraduates (income table covers Certificate–Bachelor's only) · families/living with parents (one standard case) · causes of underemployment (aggregate data shows patterns, not causes) · Budget 2027 changes (not law yet).

## 6. SDG targets

| Target | Link |
|---|---|
| **4.4** relevant skills for employment and decent jobs | Field-level employment rate and skills-mismatch proxy (MOHE) |
| **8.5** full and productive employment and decent work for all, including young people | Take-home pay vs DOSM decent-living cost by field, qualification and state |
| **8.6** reduce youth NEET (supporting) | Youth (≤ 24) underemployment 66.0%; MyCOL regional demand for better school-to-work transition |
