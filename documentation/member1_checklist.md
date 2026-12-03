# Member 1 (Emer) – Checklist Index

**Updated:** 3 Dec 2026 · Member 1's report sections (1.0 Introduction, 2.0 Literature Review, 3.0 Reframed Problem Statement, 4.1 Data Collection, 4.2 Data Preprocessing and Integration, 8.0 Conclusion) are in the submitted report, `Error404_Datathon2026_Report.pdf` (OneDrive `Datathon Innovation/Error404_Datathon2026/`; PDFs are not stored in GitHub).

| # | Checklist item | Status | File(s) |
|---|---|---|---|
| 1 | Research papers and government reports | ✅ | `references/literature_matrix.md` (11 government/official reports + 8 research papers, with links and what each shows) |
| 2 | Problem statement and objectives | ✅ | `documentation/problem_statement_and_objectives.md` |
| 3 | Raw datasets | ✅ | `01_raw/` (CSV/XLSX); PDFs in OneDrive `Datathon Innovation/01_raw/`; links in `01_raw/DATA_SOURCES.md` |
| 4 | Cleaned datasets | ✅ | `02_processed/cleaned/` (25 tables), `02_processed/mappings/`, extracted tables in `02_processed/dosm|mohe|talentcorp/` |
| 5 | Integrated datasets where compatible | ✅ | `03_outputs/master_dataset.csv` (464 × 53), `03_outputs/master_district_cost_of_living.csv`, `03_outputs/star_schema/` |
| 6 | Data dictionary | ✅ | `03_outputs/data_dictionary.xlsx` (313 columns; OFFICIAL vs ESTIMATE) |
| 7 | Data cleaning notebook | ✅ | `notebooks/01_data_cleaning.ipynb` (executed; rebuilds the master dataset with RM0.00 difference) |
| 8 | Dataset references and limitations | ✅ | `documentation/dataset_references_and_limitations.md`, `03_outputs/source_reference.xlsx` |

## How to run the cleaning notebook

```bash
pip install -r requirements.txt   # pandas, numpy, openpyxl, pyarrow, Pillow, matplotlib, jupyter
jupyter notebook notebooks/01_data_cleaning.ipynb
```
Works in Google Colab too: upload the repo folder (or `git clone` it) and run all cells. No PDFs are needed.
