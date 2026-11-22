"""Extract MOHE Graduate Tracer Study 2024 tables.
Sources: 'Laporan SKPG Tahun 2024.pdf' (239 pp) and 'Statistik Pendidikan Tinggi 2024.pdf' (Chapter 7, 12 pp).
Field-of-study labels follow ISCED-F 2013 broad fields (Malay labels in source)."""
import re, pandas as pd
from common import page, std_state, to_num

OUT = "/home/claude/cw/out"
NUMTOK = re.compile(r"^-?[\d,]+(?:\.\d+)?$|^-$")

from common import FIELDS
def norm(s): return re.sub(r"[^a-z]", "", s.lower().replace("&", "dan"))
FIELD_KEY = {norm(ms): code for code, (ms, en) in FIELDS.items()}
def field_code(label):
    k = norm(label.replace("*", ""))
    if k in FIELD_KEY: return FIELD_KEY[k]
    if k in ("keseluruhan", "jumlah", "total"): return "TOTAL"
    raise ValueError(f"unknown field label: {label!r}")

LEVEL_WORDS = {"ijazah", "pertama", "diploma", "sijil", "peringkat", "pengajian"}

def wrapped_rows(pages, n_values, start_marker, end_marker=None):
    """Rows whose label may wrap over several lines. A label starts with a capital letter or '*';
    lowercase lines continue it. Numeric rows belong to the most recently started label."""
    rows, labels, active = [], [], False
    for p in pages:
        for line in page("skpg2024", p).splitlines():
            if start_marker in line: active = True; continue
            if not active: continue
            if end_marker and end_marker in line: active = False; break
            toks = [t for t in re.split(r"\s{2,}", line.strip()) if t]
            nums, text = [], []
            for t in toks:
                parts = t.split()
                if all(NUMTOK.match(x) for x in parts): nums += parts
                else:
                    words = [w for w in t.split() if w.lower() not in LEVEL_WORDS]
                    if words: text.append(" ".join(words))
            frag = " ".join(text).strip()
            if frag and not frag.lower().startswith(("nota", "*pendidikan merujuk", "*pertanian merujuk", "n=")):
                if frag[0].isupper() or frag[0] == "*":
                    labels.append([frag, p])
                elif labels:
                    labels[-1][0] += " " + frag
            if len(nums) == n_values and labels:
                rows.append((len(labels) - 1, nums, p))
    out = []
    for li, nums, p in rows:
        out.append((labels[li][0], nums, p))
    return out

# ---------- Table 4o: monthly income bands, first degree / diploma / certificate by field (SKPG 4.5.4)
BANDS = [(0,1000),(1001,1500),(1501,2000),(2001,2500),(2501,3000),(3001,4000),(4001,5000),(5001,10000),(10001,None)]
pages_4o = [p for p in range(85, 95) if "Jadual 4o" in page("skpg2024", p) or "4.5.4" in page("skpg2024", p)]
pages_4o = sorted(set(pages_4o + [p+1 for p in pages_4o]))
rows = wrapped_rows(pages_4o, 10, "Jadual 4o", end_marker="4.6        Sektor Ekonomi")
levels, li, inc = ["Bachelor's degree", "Diploma", "Certificate"], 0, []
for lab, nums, p in rows:
    code = field_code(lab)
    for (lo, hi), v in zip(BANDS, nums[1:]):
        inc.append(dict(qualification=levels[li], field_code=code, field_label_ms=lab.replace("*",""),
                        respondents=to_num(nums[0]), band_min_rm=lo, band_max_rm=hi,
                        share_pct=to_num(v) if v != "-" else 0.0,
                        source_table="SKPG 2024 Jadual 4o (4.5.4)", source_page=p))
    if code == "TOTAL": li += 1
inc = pd.DataFrame(inc)
inc.to_csv(f"{OUT}/skpg2024_income_bands_by_field.csv", index=False)

# ---------- Table 4k: occupation group by field (SKPG 4.4.3) -- 11 values (respondents + 10 MASCO groups)
OCC = ["1","2","3","4","5","6","7","8","9","0"]  # MASCO major groups; 0 = armed forces
rows = wrapped_rows(range(85, 95), 11, "Jadual 4k", end_marker="4.5         Pendapatan Bulanan")
occ = []
for lab, nums, p in rows:
    code = field_code(lab)
    for g, v in zip(OCC, nums[1:]):
        occ.append(dict(field_code=code, field_label_ms=lab.replace("*",""), respondents=to_num(nums[0]),
                        masco_major=g, share_pct=to_num(v) if v != "-" else 0.0,
                        source_table="SKPG 2024 Jadual 4k (4.4.3)", source_page=p))
occ = pd.DataFrame(occ); occ.to_csv(f"{OUT}/skpg2024_occupation_by_field.csv", index=False)

# ---------- Table 4f: job position status by field (SKPG 4.2.3) -- respondents + permanent/contract/temporary/part-time
rows = wrapped_rows(range(75, 90), 5, "Jadual 4f", end_marker="4.3            Sektor Pekerjaan")
pos = []
for lab, nums, p in rows:
    code = field_code(lab)
    for g, v in zip(["permanent","contract","temporary","part_time"], nums[1:]):
        pos.append(dict(field_code=code, respondents=to_num(nums[0]), position_status=g, share_pct=to_num(v) if v!="-" else 0.0,
                        source_table="SKPG 2024 Jadual 4f (4.2.3)", source_page=p))
pos = pd.DataFrame(pos); pos.to_csv(f"{OUT}/skpg2024_position_status_by_field.csv", index=False)

# ---------- Table 4s: economic sector by field (SKPG 4.6.4) -- respondents + 5 sectors
rows = wrapped_rows(range(90, 96), 6, "Jadual 4s", end_marker="Keseluruhan                   214,398           2.0              0.4              10.6             6.8              80.2X")
sec = []
for lab, nums, p in rows:
    code = field_code(lab)
    for g, v in zip(["agriculture","mining","manufacturing","construction","services"], nums[1:]):
        sec.append(dict(field_code=code, respondents=to_num(nums[0]), sector=g, share_pct=to_num(v) if v!="-" else 0.0,
                        source_table="SKPG 2024 Jadual 4s (4.6.4)", source_page=p))
sec = pd.DataFrame(sec).drop_duplicates(); sec.to_csv(f"{OUT}/skpg2024_sector_by_field.csv", index=False)

# ---------- SPT 2024 Table 7.4 (field) and 7.5 (state of residence): Graduate Employment counts
def spt_table(p, kind):
    out, lines = [], page("spt2024", p).splitlines()
    for i, line in enumerate(lines):
        toks = [t for t in re.split(r"\s{2,}", line.strip()) if t]
        nums = [x for t in toks for x in t.split() if NUMTOK.match(x)]
        if len(nums) != 6: continue
        # Malay label: same line text or nearest previous non-empty text line
        txt = " ".join(t for t in toks if not NUMTOK.match(t.split()[0])).strip()
        j = i - 1
        while not txt and j >= 0:
            if lines[j].strip(): txt = lines[j].strip()
            j -= 1
        en = next((lines[k].strip() for k in range(i+1, min(i+3, len(lines))) if lines[k].strip()), "")
        out.append(dict(label_ms=re.sub(r"\s+"," ",txt), label_en=en, employed=to_num(nums[0]), employed_pct=to_num(nums[1]),
                        not_working=to_num(nums[2]), not_working_pct=to_num(nums[3]), total=to_num(nums[4]), source_page=p))
    return pd.DataFrame(out)

t74 = spt_table(5, "field"); t74["field_code"] = t74.label_ms.map(field_code); t74["source_table"] = "SPT 2024 Table 7.4"
t74.to_csv(f"{OUT}/spt2024_ge_by_field.csv", index=False)
p75 = [p for p in range(1, 13) if "7.5" in page("spt2024", p) and "Negeri" in page("spt2024", p)]
t75 = spt_table(p75[0], "state"); t75["state"] = t75.label_ms.map(std_state); t75["source_table"] = "SPT 2024 Table 7.5"
t75.to_csv(f"{OUT}/spt2024_ge_by_state.csv", index=False)

# ---------- checks
for lvl, d in inc.groupby("qualification", sort=False):
    tot = d[d.field_code=="TOTAL"].respondents.iloc[0]
    fs = d[d.field_code!="TOTAL"].drop_duplicates("field_code").respondents.sum()
    band = d.groupby("field_code").share_pct.sum()
    print(f"4o {lvl}: fields={d[d.field_code!='TOTAL'].field_code.nunique()} sum_resp={fs:.0f} total={tot:.0f} "
          f"band%sum range=({band.min():.1f},{band.max():.1f}) pages={sorted(d.source_page.unique())}")
for name, d in [("4k", occ), ("4f", pos), ("4s", sec)]:
    tot = d[d.field_code=="TOTAL"].respondents.iloc[0]
    fs = d[d.field_code!="TOTAL"].drop_duplicates("field_code").respondents.sum()
    s = d.groupby("field_code").share_pct.sum()
    print(f"{name}: fields={d[d.field_code!='TOTAL'].field_code.nunique()} sum_resp={fs:.0f} total={tot:.0f} %sum=({s.min():.1f},{s.max():.1f})")
print("7.4:", len(t74), "rows, total employed", t74[t74.field_code=='TOTAL'].employed.tolist())
print("7.5 page", p75, len(t75), "rows; unmapped:", t75[t75.state.isna()].label_ms.tolist())
