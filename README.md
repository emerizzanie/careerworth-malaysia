# CareerWorth Malaysia

**After a fresh graduate in Malaysia pays deductions and living costs, how much money is left, by field of study, qualification and state?**

CareerWorth Malaysia combines official graduate salary, employment, job-demand and cost-of-living data from **DOSM, MOHE and TalentCorp**. For each fresh graduate scenario it estimates take-home pay and **remaining income** after the DOSM decent-living cost (PAKW).

MDIT Datathon 2026 · SDG 4 (Quality Education) + SDG 8 (Decent Work) · Submitted **29 Nov 2026** · Data version **v1.2** (22 Nov 2026) · Repo synced with final submission **3 Dec 2026**

---

## 👉 New to this repo? Read [`documentation/00_START_HERE.md`](documentation/00_START_HERE.md) first

It explains the project, which file to open, and the rules for labelling estimates, all in simple words. You can paste it into ChatGPT or Claude as context.

## Which file do I need?

| If you are… | Open first | Then |
|---|---|---|
| **Dashboard** | `03_outputs/master_dataset.csv` (464 rows, ready to chart) | `03_outputs/master_district_cost_of_living.csv` (district map), `03_outputs/star_schema/` (extra pages) |
| **Analysis & Methodology** | `documentation/data_methodology.md` | `03_outputs/star_schema/`, `02_processed/validation/` |
| **Everyone** | `03_outputs/data_dictionary.xlsx` (every column, unit, OFFICIAL vs ESTIMATE) | `03_outputs/source_reference.xlsx` (sources S01–S15 for the report) |
| **How the data was cleaned** | `notebooks/01_data_cleaning.ipynb` (step-by-step, re-runnable) | `documentation/member1_checklist.md` |
| **Report: problem & literature** | `documentation/problem_statement_and_objectives.md` | `references/literature_matrix.md`, `documentation/dataset_references_and_limitations.md` |
| **Run the dashboard** | `dashboard/README.txt` | `dashboard/VALIDATION_RESULTS.txt` |
| **AI / analysis results** | `member2_outputs/` | `notebooks/02_EDA.py`, `notebooks/03_KMeans_Clustering.py`, `scripts/career_recommendation.py` |
| **What changed?** | `documentation/changelog.md` | |

> **Golden rules:** (1) Any column starting with `est_` is **our estimate**. Label it on every chart: *"Estimated from MOHE SKPG 2024 and DOSM data"*. (2) Job ads are **online job ads, not vacancies**, and are **national only**.

---

## Repository structure

```
careerworth-malaysia/
├── 01_raw/                    Original downloads, never edited (small CSV/XLSX only - PDFs are too big for GitHub)
│   ├── DATA_SOURCES.md        Every source file, its role, and where to download it
│   ├── dosm/
│   │   ├── cost_of_living/        PAKW (decent-living cost), household spending
│   │   ├── graduates_statistics/  (PDF only - not in GitHub)
│   │   ├── salaries_and_wages/    OpenDOSM wages_*.csv, Salaries & Wages Survey 2025 tables
│   │   ├── labour_force/          Skills-related underemployment (lfs_qtr_sru_*.csv)
│   │   └── job_market_insights/   Online job ads, 10 quarterly editions (2024 Q2 – 2026 Q3)
│   ├── mohe/                  (PDF only) Graduate Tracer Study 2024, Higher Education Statistics 2024
│   ├── talentcorp/            (PDF only) MyCOL 2024/2025 critical occupations
│   └── competition/           (PDF only) Competition briefing
├── 02_processed/
│   ├── dosm/ mohe/ talentcorp/    Tables extracted from each source (name = publisher_publication_table_content)
│   ├── cleaned/               Cleaned fact tables
│   ├── mappings/              Dimension tables and crosswalks (state, field, occupation, industry)
│   └── validation/            Data quality and cross-source checks (all PASS)
├── 03_outputs/                ★ Final files: master dataset, district table, star schema, data dictionary, source list
├── documentation/             START HERE guide, methodology, inventory, cleaning log, quality report, gap analysis, changelog
├── scripts/                   Python pipeline (extract → clean → star schema → master → validate)
├── notebooks/                 Data cleaning notebook, EDA and K-Means clustering
├── member2_outputs/           Clustering, career-score and affordability results (CSV)
├── references/                Literature matrix for the report
└── dashboard/                 Submitted Streamlit dashboard (app.py, data/, launchers, validation)
```

## Data sources

| Source | Data used |
|---|---|
| **DOSM / OpenDOSM** | Cost of Living Indicators 2024 (PAKW), Graduates Statistics 2024, Salaries & Wages Survey 2025, wages by state/education/occupation, skills-related underemployment, **Big Data Analytics: Job Market Insights** (online job ads, 2019 Q3 – 2026 Q3) |
| **MOHE** | Laporan SKPG 2024 (Graduate Tracer Study), Statistik Pendidikan Tinggi 2024 – Bab 7 |
| **TalentCorp** | Malaysia Critical Occupations List (MyCOL) 2024/2025, including skills per occupation |

The original PDF reports are not stored here. See [`01_raw/DATA_SOURCES.md`](01_raw/DATA_SOURCES.md) for download links.

---

## Setup

```bash
git clone https://github.com/emerizzanie/careerworth-malaysia.git
cd careerworth-malaysia
python -m venv .venv
# Windows: .venv\Scripts\activate   |   macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

Quick check in Python:

```python
import pandas as pd
df = pd.read_csv("03_outputs/master_dataset.csv")
print(df.shape)          # (464, 53)
df.head()
```

### Running the dashboard
The dashboard has its own pinned packages (Python 3.12):

```bash
cd dashboard
python -m venv .venv
# Windows: .venv\Scripts\activate   |   macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```
Or double-click `dashboard/run_dashboard.bat` (Windows) / run `bash dashboard/run_dashboard.sh`. Details and limitations: `dashboard/README.txt`.

> **Key results (final report):** 464 scenarios, 432 shown by default after hiding 32 low-sample groups; **27.1%** (respondent-weighted) take home less than the one-person PAKW. The dashboard's career score uses **30/40/30** (employment / remaining income / skilled-job share); the initial model in `scripts/career_recommendation.py` used 30/30/20/20 and is kept as the baseline.

### Re-running the pipeline (only needed by Data Engineering)
You **don't** need to run the scripts to use the data. Everything in `02_processed/` and `03_outputs/` is already built.
To rebuild, follow [`scripts/README.md`](scripts/README.md). Short version: download the PDFs into `01_raw/`, install poppler (`pdftotext`), set `CW_RAW` to your `01_raw` folder, then run the scripts in the listed order.

---

## Team workflow

1. **Pull before you start:** `git pull`
2. **Work on your own branch:** `git checkout -b <your-task>` (e.g. `analysis-clustering`, `dashboard-map`)
3. **Commit small and often:** `git add . && git commit -m "Describe the change"`
4. **Push and open a Pull Request:** `git push -u origin <your-task>`, then create a PR on GitHub into `main`
5. **Keep `main` working.** Don't commit large files (>50 MB), PDFs, `.env` files or virtual environments.

Notebooks: use one notebook per person/task (e.g. `notebooks/02_clustering_<name>.ipynb`) to avoid merge conflicts.

| Role | Main folders |
|---|---|
| Data Engineering | `01_raw/`, `02_processed/`, `03_outputs/`, `scripts/`, `documentation/` |
| Analysis & Methodology | `notebooks/`, `documentation/` |
| Dashboard | `dashboard/` |
