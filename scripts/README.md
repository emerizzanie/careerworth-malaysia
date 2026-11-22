# CareerWorth – data pipeline scripts

Python 3 + pandas (`pip install pandas openpyxl pyarrow`), plus `pdftotext` (poppler) for PDF text.
Set `RAW` in the scripts to the folder holding the original downloads (never modified).

## Run order
| Step | Script | Output |
|---|---|---|
| 1 | `split_pages.py` | per-page text of each PDF (keeps page numbers for traceability) |
| 2 | `extract_col2024.py` | DOSM PAKW tables (App. 1.6, 1.7, 1.11; Tables 1.2, 1.3) |
| 3 | `extract_gs2024.py` | DOSM Graduates Statistics tables 6d, 6i, 6j, 10a–10n |
| 4 | `extract_mohe2024.py` | MOHE SKPG Jadual 4f, 4k, 4o, 4s + SPT Tables 7.4, 7.5 |
| 5 | `extract_jmi_sws.py` | DOSM job ads (annual/quarterly/monthly) + SWS A5, E1, E2 |
| 6 | `verify_mycol_ticks.py <img_dir>` | pixel check of the manual MyCOL Table 10 transcription |
| 7 | `build_dimensions.py` | dim_state, dim_field, dim_occupation, dim_industry, MyCOL crosswalk |
| 8 | `build_facts.py` | cleaned fact tables + star schema |
| 9 | `build_master.py` | master_dataset (CSV + Parquet), district cost table |
| 10 | `validate.py` | data quality + cross-source checks |
| 11 | `build_docs_tables.py` | data_dictionary.xlsx, source_reference.xlsx |

`affordability.py` holds the salary-quantile, tax and take-home functions (statutory rates in one `RATES` dict, so they're easy to update).
`manual/` holds the two MyCOL tables transcribed from images (Table 7, Table 10).
