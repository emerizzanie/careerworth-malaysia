"""Extract (1) DOSM Job Market Insights online job ads (Data JMI Q1 2026.xlsx) and
(2) extra tables from DOSM Salaries & Wages Survey 2025 workbook (certificate level + relative standard errors)."""
import re, pandas as pd, numpy as np
RAW = "/mnt/user-data/uploads/Datathon Innovation"
OUT = "/home/claude/cw/out"
from common import std_state

# ---------- JMI: two tables stacked in one sheet; annual cols 2..8, quarterly from col 10
jmi = pd.read_excel(f"{RAW}/Data JMI Q1 2026.xlsx", header=None)
def jmi_block(r_title, r_years, r_q, r_first, r_last, dim):
    rows = []
    years = jmi.iloc[r_years]; quarters = jmi.iloc[r_q]
    cur_year = None
    qcols = {}
    MONTHS = ["January","February","March","April","May","June","July","August","September","October","November","December"]
    mcols = {}
    for c in range(10, jmi.shape[1]):
        y = years[c]
        if pd.notna(y) and str(y).strip() not in ("", "nan"):
            try: cur_year = int(float(y))
            except: pass
        q = quarters[c]
        if cur_year and isinstance(q, str) and re.match(r"Q[1-4]$", q.strip()):
            qcols[c] = (cur_year, q.strip())
        elif cur_year and isinstance(q, str) and q.strip() in MONTHS:
            mcols[c] = (cur_year, MONTHS.index(q.strip()) + 1)
    for r in range(r_first, r_last + 1):
        lab = jmi.iloc[r, 1]
        if not isinstance(lab, str) or lab.startswith("Source"): continue
        for c in range(2, 9):
            yr = jmi.iloc[r_years, c]
            if pd.notna(yr):
                rows.append(dict(dimension=dim, category=lab.strip(), period_type="annual", year=int(yr), quarter=None, month=None,
                                 job_ads=jmi.iloc[r, c]))
        for c, (yr, q) in qcols.items():
            v = jmi.iloc[r, c]
            if pd.notna(v):
                rows.append(dict(dimension=dim, category=lab.strip(), period_type="quarterly", year=yr, quarter=q, month=None, job_ads=v))
        for c, (yr, m) in mcols.items():
            v = jmi.iloc[r, c]
            if pd.notna(v):
                rows.append(dict(dimension=dim, category=lab.strip(), period_type="monthly", year=yr, quarter=f"Q{(m-1)//3+1}", month=m, job_ads=v))
    return rows
# locate rows
r_t1 = 0; r_t2 = 29
rows = jmi_block(r_t1, 2, 3, 4, 27, "economic_activity") + jmi_block(r_t2, 31, 32, 33, 43, "occupation_major_group")
jm = pd.DataFrame(rows)
jm["job_ads"] = pd.to_numeric(jm.job_ads, errors="coerce")
# drop placeholder cells for periods after the latest published total (e.g. 0s for 2026 Q2-Q4 in 'Unclassified')
tot = jm[jm.category=="Jumlah"]
lastq = tot[tot.period_type=="quarterly"].assign(k=lambda d: d.year*10+d.quarter.str[1].astype(int)).k.max()
lastm = tot[tot.period_type=="monthly"].assign(k=lambda d: d.year*100+d.month).k.max()
keyq = jm.year*10 + jm.quarter.fillna("Q0").str[1].astype(int)
keym = jm.year*100 + jm.month.fillna(0)
jm = jm[~(((jm.period_type=="quarterly") & (keyq > lastq)) | ((jm.period_type=="monthly") & (keym > lastm)))]
jm["source_table"] = np.where(jm.dimension=="economic_activity", "JMI Table 1", "JMI Table 2")
jm.to_csv(f"{OUT}/jmi_job_ads_long.csv", index=False)
print("JMI rows:", len(jm), jm.groupby(["dimension","period_type"]).size().to_dict())
print("quarters:", sorted(set(zip(jm[jm.period_type=='quarterly'].year, jm[jm.period_type=='quarterly'].quarter)))[:3], "...",
      sorted(set(zip(jm[jm.period_type=='quarterly'].year, jm[jm.period_type=='quarterly'].quarter)))[-2:])
# check: occupation groups sum to Jumlah
a = jm[(jm.dimension=="occupation_major_group")&(jm.period_type=="annual")]
chk = a[a.category!="Jumlah"].groupby("year").job_ads.sum() - a[a.category=="Jumlah"].set_index("year").job_ads
print("occupation sum - total by year:", chk.to_dict())
b = jm[(jm.dimension=="economic_activity")&(jm.period_type=="annual")]
print("activity categories:", b.category.unique().tolist())

# ---------- SWS 2025 workbook: salary by highest certificate (A5, citizens) and RSE tables (E1 state, E2 occupation)
x = pd.ExcelFile(f"{RAW}/Salaries and Wages Survey Publication Table 2025.xlsx")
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
q = jm[jm.period_type=="quarterly"]
print("quarterly range:", q.year.min(), q[q.year==q.year.min()].quarter.min(), "->", q.year.max(), q[q.year==q.year.max()].quarter.max())
m = jm[jm.period_type=="monthly"]
print("monthly range:", m.year.min(), int(m[m.year==m.year.min()].month.min()), "->", m.year.max(), int(m[m.year==m.year.max()].month.max()))
