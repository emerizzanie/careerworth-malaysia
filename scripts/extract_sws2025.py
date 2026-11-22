"""Extract extra tables from the DOSM Salaries & Wages Survey 2025 workbook:
Table A5 (salary by highest certificate, citizens) and Tables E1/E2 (relative standard errors).
(Job-ads extraction moved to extract_jmi_all_editions.py.)"""
import re, os, pandas as pd, numpy as np
OUT = "/home/claude/cw/out"
from common import std_state, find_raw


# ---------- SWS 2025 workbook: salary by highest certificate (A5, citizens) and RSE tables (E1 state, E2 occupation)
x = pd.ExcelFile(find_raw("Salaries and Wages Survey Publication Table 2025.xlsx"))
a5 = pd.read_excel(x, "JADUAL A5 Sijil Jumlah", header=None)
years = [int(v) for v in a5.iloc[3, 1:17]]
CERT_EN = {"Tiada sijil/Tidak Berkenaan":"No certificate / not applicable","SPM dan ke bawah":"SPM and below",
           "STPM/Sijil1":"STPM / certificate","Diploma":"Diploma","Ijazah":"Degree"}
rec = []
measure = None
for r in range(4, 22):
    lab = str(a5.iloc[r, 0]).strip()
    if lab.startswith("Bil. Penerima"): measure = "recipients_thousand"; continue
    if lab.startswith("Penengah"): measure = "wages_median_rm"; continue
    if lab.startswith("Purata"): measure = "wages_mean_rm"; continue
    for y, v in zip(years, a5.iloc[r, 1:17]):
        rec.append(dict(certificate_ms=lab, certificate_en=CERT_EN.get(lab, lab), year=y, measure=measure, value=float(v),
                        source_table="SWS 2025 Table A5 (citizens)"))
a5l = pd.DataFrame(rec).pivot_table(index=["certificate_ms","certificate_en","year","source_table"], columns="measure", values="value").reset_index()
a5l.to_csv(f"{OUT}/sws2025_wages_by_certificate.csv", index=False)
print("A5 rows:", len(a5l), "| degree median 2024/2025:", a5l[(a5l.certificate_en=="Degree")&(a5l.year>=2024)][["year","wages_median_rm"]].values.tolist())

for sheet, dimname in [("Jadual E1 Negeri", "state"), ("JADUAL E2  RSE PEKERJAAN", "occupation")]:
    e = pd.read_excel(x, sheet, header=None)
    print(f"--- {sheet}"); print(e.iloc[0:12, 0:10].to_string(max_colwidth=25))

rse_all = []
for sheet, dimname in [("Jadual E1 Negeri", "state"), ("JADUAL E2  RSE PEKERJAAN", "occupation")]:
    e = pd.read_excel(x, sheet, header=None)
    for r in range(6, e.shape[0]):
        lab = e.iloc[r, 0]
        if not isinstance(lab, str) or pd.isna(e.iloc[r, 1]): continue
        try: mean = float(e.iloc[r, 1])
        except: continue
        lab_clean = lab.split("\n")[0].strip()
        rse_all.append(dict(dimension=dimname, category_ms=lab_clean, category_en=lab.split("\n")[-1].strip(),
                            state=std_state(lab_clean) if dimname == "state" else None,
                            year=2025, wages_mean_rm=mean, rse_pct=float(e.iloc[r, 2]), standard_error_rm=float(e.iloc[r, 3]),
                            ci95_low_rm=float(e.iloc[r, 4]), ci95_high_rm=float(e.iloc[r, 6]), source_table=f"SWS 2025 {sheet.split()[0]} {sheet.split()[1]}"))
rse = pd.DataFrame(rse_all)
rse.to_csv(f"{OUT}/sws2025_rse_state_occupation.csv", index=False)
print("RSE rows:", rse.groupby("dimension").size().to_dict(), "| max RSE %:", round(rse.rse_pct.max(), 2), "| unmapped states:",
      rse[(rse.dimension=="state") & rse.state.isna()].category_ms.tolist())
