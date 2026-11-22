# CareerWorth – data pipeline scripts

**You do NOT need to run these to use the data.** Everything in `02_processed/` and `03_outputs/` is already built.
These scripts are here so anyone can see exactly how each number was made, and rebuild it if a source changes.

## Setup
- Python 3.10+ and `pip install -r requirements.txt` (pandas, numpy, openpyxl, pyarrow, Pillow)
- `pdftotext` / `pdfinfo` from **poppler** (only for the PDF steps 1–4 and 6). On Windows: `conda install -c conda-forge poppler`, or download poppler and add its `bin` folder to PATH.
- Tell the scripts where the original downloads are:
  `set CW_RAW=C:\path\to\Datathon Innovation\01_raw` (Windows) or `export CW_RAW=/path/to/01_raw` (macOS/Linux).
  `common.find_raw()` then finds each file in any sub-folder, so the `01_raw/` layout can change without breaking anything.
- Work folders: `EXT`/`OUT` (= `.../out`, extracted tables) and `FIN` (= project folder being built) are set at the top of each script. Change them to your own paths.

## Run order
| Step | Script | What it does | Output |
|---|---|---|---|
| 1 | `split_pages.py` | Saves the text of every PDF page, so each table can cite its page number | `pages/` |
| 2 | `extract_col2024.py` | DOSM Cost of Living 2024: PAKW in RM and index (App. 1.6, 1.7, 1.11; Tables 1.2, 1.3) | `out/col2024_*.csv` |
| 3 | `extract_gs2024.py` | DOSM Graduates Statistics 2024: Tables 6d, 6i, 6j, 10a–10n | `out/gs2024_tables_long.csv` |
| 4 | `extract_mohe2024.py` | MOHE SKPG 2024 Jadual 4f, 4k, 4o, 4s + SPT 2024 Tables 7.4, 7.5 | `out/skpg2024_*`, `out/spt2024_*` |
| 5a | `extract_jmi_all_editions.py` | DOSM online job ads from **all 10 quarterly editions** (newest value per cell, revision check, top-5 states) | `out/jmi_*.csv` |
| 5b | `extract_sws2025.py` | DOSM Salaries & Wages Survey 2025: Tables A5, E1, E2 | `out/sws2025_*.csv` |
| 6 | `verify_mycol_ticks.py <img_dir>` | Pixel check of the hand-typed MyCOL Table 10 | console report |
| 6b | `extract_mycol_skills.py` | Skills, tools, qualification etc. from the 66 MyCOL occupation reports | `out/mycol_occupation_skills.csv` |
| 7 | `build_dimensions.py` | dim_state, dim_field, dim_occupation, dim_industry, MyCOL crosswalk | `02_processed/mappings/` |
| 7b | `build_mycol_field_map.py` | Occupation → field of study link from employer answers (SURVEY + BEST) | `02_processed/mappings/` |
| 8 | `publish_source_tables.py` | Copies each extracted table into `02_processed/{dosm,mohe,talentcorp}` with a clear name | `02_processed/<publisher>/` |
| 9 | `build_facts.py` | Cleaned fact tables + star schema | `02_processed/cleaned/`, `03_outputs/star_schema/` |
| 10 | `build_master.py` | Master dataset (CSV + Parquet) and district cost table | `03_outputs/` |
| 11 | `validate.py` | Data quality + cross-source checks | `02_processed/validation/` |
| 12 | `build_docs_tables.py` | `data_dictionary.xlsx`, `source_reference.xlsx` | `03_outputs/` |

## Helper files
- `common.py`: state names and codes, field-of-study codes, `find_raw()`.
- `affordability.py`: salary quantiles, EPF/SOCSO/EIS/LINDUNG/tax rules (all rates in one `RATES` dict, so they're easy to update).
- `manual/`: the two MyCOL tables typed in by hand from images (Table 7, Table 10).
- `raw_layout.csv`: which sub-folder of `01_raw/` each original file belongs in, plus its role (CORE / SUPPORT / SUMMARY …).

## File naming in 02_processed
`<publisher>_<publication+year>_<table>_<content>.csv`. For example, `dosm_col2024_app1-7_pakw_rm_by_state_household_size.csv` = DOSM · Cost of Living 2024 · Appendix 1.7 · PAKW in RM by state and household size.
