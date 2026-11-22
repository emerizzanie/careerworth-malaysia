# CareerWorth Malaysia

**What will a fresh graduate actually have left after living costs, by field of study and state?**

CareerWorth Malaysia combines official graduate salary, employment and cost-of-living data (DOSM, MOHE, TalentCorp) to estimate each fresh graduate's take-home pay and **remaining income** after the DOSM decent-living cost (PAKW). Results are broken down by field of study, qualification and state.

Project for the **MDIT Datathon 2026** · Submission deadline: **29 Nov 2026**

---

## Start here

| If you are… | Open first | Then |
|---|---|---|
| **Dashboard** | `03_outputs/master_dataset.csv` (464 rows, ready to chart) | `03_outputs/master_district_cost_of_living.csv` for the district map; `03_outputs/star_schema/` for extra pages |
| **Analysis & Methodology** | `documentation/data_methodology.md` | `03_outputs/star_schema/` (all fact tables), `02_processed/validation/` |
| **Everyone** | `03_outputs/data_dictionary.xlsx` (every column, unit and value type) | `03_outputs/source_reference.xlsx` (for the report's References) |

> **Golden rule:** any column starting with `est_` is our **estimate**. Label it on every chart: *"Estimated from MOHE SKPG 2024 and DOSM data"*.

Full handover notes: [`documentation/handover_report.md`](documentation/handover_report.md)

---

## Repository structure

```
careerworth-malaysia/
├── 01_raw/            Small source CSV/XLSX files + DATA_SOURCES.md (links to the PDF reports)
├── 02_processed/
│   ├── dosm/          Tables extracted from DOSM publications
│   ├── mohe/          Tables extracted from MOHE SKPG 2024 / SPT 2024
│   ├── talentcorp/    MyCOL 2024/2025 tables
│   ├── mappings/      Dimension tables and crosswalks
│   ├── cleaned/       Cleaned fact tables
│   └── validation/    Data quality and cross-source checks
├── 03_outputs/
│   ├── master_dataset.csv / .parquet     Main table: field × qualification × state
│   ├── master_district_cost_of_living.csv
│   ├── data_dictionary.xlsx, source_reference.xlsx
│   └── star_schema/   Dimension + fact tables for the dashboard
├── documentation/     Methodology, data inventory, cleaning log, quality report, gap analysis, handover
├── scripts/           Data pipeline (extract → clean → star schema → master → validate)
├── notebooks/         Analysis work (clustering, recommendation score, …)
└── dashboard/         Dashboard files
```

## Data sources

| Source | Data used |
|---|---|
| **DOSM / OpenDOSM** | Salaries & Wages Survey 2025, Graduates Statistics 2024, Cost of Living Indicators 2024 (PAKW), Job Market Insights Q1 2026, wages by state/education/occupation, skills-related underemployment |
| **MOHE** | Laporan SKPG 2024 (graduate tracer study), Statistik Pendidikan Tinggi 2024 – Bab 7 |
| **TalentCorp** | Malaysia Critical Occupations List (MyCOL) 2024/2025 |

The original PDF reports are not stored in this repo (too large). See [`01_raw/DATA_SOURCES.md`](01_raw/DATA_SOURCES.md) for download links.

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
print(df.shape)
df.head()
```

### Re-running the pipeline (only needed by Data Engineering)

All outputs in `02_processed/` and `03_outputs/` are already built, so **you don't need to run the scripts to use the data**.

To rebuild from scratch, see [`scripts/README.md`](scripts/README.md) for the run order. Before running:
- Download the source PDFs into a local folder (links in `01_raw/DATA_SOURCES.md`) and install `pdftotext` (poppler).
- Update the path constants at the top of each script (`RAW`, `OUT`, `EXT`, `FIN`) and the `CW_PAGES` environment variable in `common.py`. They still point to the original build environment.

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
