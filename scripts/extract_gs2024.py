"""Extract tables from DOSM Graduates Statistics 2024 (file 'STATISTIK SISWAZAH.pdf', 173 pp, Oct 2025).
Tables are 2020-2024 time series. Rows keep Malay label, English label, parent group and source page."""
import re, pandas as pd
from common import page, split_row, std_state, to_num

OUT = "/home/claude/cw/out"
YEARS = [2020, 2021, 2022, 2023, 2024]
EN = {"Jumlah":"Total","Lelaki":"Male","Perempuan":"Female","Ijazah":"Degree","Diploma":"Diploma",
      "Bandar":"Urban","Luar Bandar":"Rural","Mahir":"Skilled","Separuh mahir":"Semi-skilled",
      "Berkemahiran rendah":"Low-skilled","≤ 24":"<=24","25 - 34":"25-34","35 - 44":"35-44","≥ 45":">=45",
      "Awam":"Public","Swasta":"Private","Kerajaan":"Public","Sektor awam":"Public sector","Sektor swasta":"Private sector"}

def parse_table(code, pages, unit):
    """Find block starting at table code; rows with exactly 5 numeric values."""
    rows, active, parent = [], False, None
    for p in pages:
        lines = page("gs2024", p).splitlines()
        for i, line in enumerate(lines):
            s = line.strip()
            if re.match(rf"^{code}\b", s) or re.match(rf"^\S*\s*{code}\s", line.lstrip()):
                active = True; parent = None; continue
            if active and re.match(r"^(\d{1,2}[a-z])\b", s) and not s.startswith(code):
                active = False  # next table starts
            if not active: continue
            label, vals = split_row(line)
            if label is None or len(vals) != 5: continue
            ind = len(line) - len(line.lstrip())
            lbl = re.sub(r"\s+", " ", label).replace("*", "").strip()
            if ind < 4:   # top-level row (Total, Degree, Diploma ...)
                parent = lbl; level = "group"
            else:
                level = "item"
            for y, v in zip(YEARS, vals):
                rows.append(dict(table=code, group=parent if level=="item" else lbl,
                                 category_ms=lbl, category_en=EN.get(lbl, lbl), level=level,
                                 year=y, value=to_num(v), unit=unit, source_page=p))
    return pd.DataFrame(rows)

specs = [("6d",[85,86],"thousand persons"),("6i",[93],"thousand persons"),("6j",[94],"percent"),
         ("10a",[141],"RM/month (mean)"),("10b",[141],"RM/month (median)"),
         ("10e",[142],"RM/month (mean)"),("10f",[143],"RM/month (median)"),
         ("10g",[143],"RM/month (mean)"),("10h",[144],"RM/month (median)"),
         ("10i",[144],"RM/month (mean)"),("10j",[144],"RM/month (median)"),
         ("10m",[146],"RM/month (mean)"),("10n",[147],"RM/month (median)")]
allt = []
for code, pgs, unit in specs:
    df = parse_table(code, pgs, unit)
    allt.append(df)
    print(code, len(df)//5, "rows ->", df.category_ms.unique()[:20].tolist())
gs = pd.concat(allt, ignore_index=True)
# Table 6d: labels wrap across lines, so assign categories by their fixed published order (13 rows per sex block)
ORDER_6D = [("Total","total",None),("Skilled","skill_level",None),("Managers","occupation","1"),("Professionals","occupation","2"),
            ("Technicians and associate professionals","occupation","3"),("Semi-skilled","skill_level",None),
            ("Clerical support workers","occupation","4"),("Service and sales workers","occupation","5"),
            ("Skilled agricultural, forestry, livestock and fishery workers","occupation","6"),
            ("Craft and related trades workers","occupation","7"),("Plant and machine operators and assemblers","occupation","8"),
            ("Low-skilled","skill_level",None),("Elementary occupations","occupation","9")]
d6 = gs[gs.table=="6d"].copy()
n = len(d6)//5
assert n == 39, n
cats, sexes, kinds, masco = [], [], [], []
for i in range(n):
    lab, kind, code = ORDER_6D[i % 13]
    sex = ["Total","Male","Female"][i // 13]
    cats += [lab]*5; sexes += [sex]*5; kinds += [kind]*5; masco += [code]*5
d6["category_en"], d6["group"], d6["level"] = cats, sexes, kinds
d6["masco_major"] = masco
gs = pd.concat([gs[gs.table!="6d"], d6], ignore_index=True)
gs["state"] = gs.apply(lambda r: std_state(r.category_ms) if r.table in ("10m","10n") else None, axis=1)
gs.loc[(gs.table.isin(["10m","10n"])) & (gs.category_ms=="Jumlah"), "state"] = "Malaysia"
gs.to_csv(f"{OUT}/gs2024_tables_long.csv", index=False)
