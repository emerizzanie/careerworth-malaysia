# CareerWorth Malaysia – Data Integration Report

## 1. How the sources connect

```
                     dim_field_of_study (ISCED-F, 11)
                               │
   MOHE SKPG/SPT ──────────────┼─────── fact_graduate_outcomes_by_field
   (fresh graduates 2024)      │        fact_graduate_occupation_by_field ──┐
                               │        fact_fresh_graduate_salary_by_field │ masco_major
                               │                                            ▼
   DOSM SWS / JMI ─── masco_major ─── dim_occupation_major (MASCO 1-9) ◄── dim_occupation_4d_mycol ◄── TalentCorp MyCOL
   (salary, job ads)                                                        │ (masco_4d → first digit, exact)
                                                                             │
   DOSM Graduates Stats ─ state_code ─ dim_state (16) ─ mycol_region ────────┘ fact_critical_occupation_by_region
   DOSM PAKW 2024 ─────── state_code / district_id ─ dim_district (162)
```

## 2. Join keys and compatibility

| Link | Key | Compatibility | Status |
|---|---|---|---|
| Any DOSM table ↔ MOHE state table | `state_code` | Same 16 states after name standardisation | ✅ exact |
| PAKW district ↔ state | `state_code` / `district_id` | DOSM's own hierarchy | ✅ exact |
| State ↔ MyCOL region | `mycol_region` | MyCOL defines the regions in its text (Northern: Perlis, Kedah, Penang, Perak; Central: Selangor, KL, Putrajaya, N. Sembilan, Melaka; Eastern: Kelantan, Terengganu, Pahang; Southern: Johor; Sabah; Sarawak) | ✅; **Labuan not assigned** → left blank |
| MyCOL 4-digit ↔ DOSM / MOHE occupation group | first digit of MASCO-2013 code | Both use MASCO-2013 | ✅ exact |
| MOHE occupation groups ↔ DOSM groups | `masco_major` | MOHE uses the same 9 groups + armed forces | ✅ exact (armed forces has no DOSM skill level) |
| JMI education level ↔ master `qualification` | `qualification_link` (Bachelor, Diploma, Certificate only) | exact level match | ✅ other levels deliberately not linked |
| JMI industries ↔ SKPG / SWS sectors | MSIC section → 5 broad sectors | DOSM convention | ✅ (D & E counted in services) |
| **Field of study ↔ occupation** | none | **No official crosswalk** | Observed link = MOHE Jadual 4k (distribution). Indicative link = team crosswalk, flagged |
| **Field of study ↔ state (salary)** | none | **Not published** | Estimation: field salary × graduate state factor (methodology §4) |
| Fresh vs all-age graduate salary | – | Different populations | Not joined; used only as a ratio (state factor) |
| Years | `year` | 2024 common to all core sources | ✅; SWS 2025 / JMI 2019–2026 used as trend only |

## 3. Relationships that were *rejected* (similar labels, different meaning)

| Looks similar | Why not linked |
|---|---|
| MOHE "Pendidikan" field ↔ MASCO 23 Teaching professionals | MOHE's education field also includes ILKA KESUMA TVET graduates; only 68.8% work as professionals |
| DOSM "Graduates" ↔ MOHE "Graduan" | DOSM = everyone with a tertiary certificate (≥ 2 years study), all ages; MOHE = one cohort of leavers |
| PAKW ↔ HIES household expenditure (`hh_expenditure_parlimen`) | PAKW is a normative decent-living standard; HIES is actual spending of all household sizes. Expenditure is kept only for validation |
| SKPG economic sector ↔ JMI industry ads | SKPG has 5 broad sectors only; JMI has 21 sections. Linked only at the 5-sector level |
| MyCOL national list ↔ regional list | MyCOL states the regional list was built with different indicators. Kept as two separate flags; regional has 4 occupations not in the national list (2432, 3134, 3221, 7322) |

## 4. Limitations from integration
1. Location-specific salary is modelled, not observed (see methodology).
2. Job ads have no state or regional breakdown (checked in all 10 editions); regional demand comes from MyCOL only. The only state figures are a top-5 list for Q1 2024 (partial).
3. The MyCOL → field crosswalk is indicative.
4. The mismatch proxy combines degree, diploma and certificate graduates.
