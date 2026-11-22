"""Extract PAKW (Basic Expenditure of Decent Living) tables from DOSM Cost of Living Indicators, Malaysia 2024.
Source file: 'COST OF LIVING INDICATORS.pdf' (140 pp, published Dec 2025). Values copied as published."""
import re, pandas as pd
from common import page, split_row, std_state, to_num, STATES, indent

SRC = "COST OF LIVING INDICATORS.pdf"
OUT = "/home/claude/cw/out"

def parse_geo_rows(doc, pages, ncols, title_regex):
    """Rows of state (or district under a state) followed by ncols numbers."""
    rows, cur_state = [], None
    for p in pages:
        txt = page(doc, p)
        assert re.search(title_regex, txt), f"title not on page {p}"
        for line in txt.splitlines():
            label, vals = split_row(line)
            if not label or len(vals) != ncols: continue
            if label.lower().startswith(("nota", "note", "jumlah", "total")): continue
            st = std_state(label)
            if st == "Malaysia":
                rows.append(("Malaysia", None, "national", p, vals)); continue
            if st and st in STATES:
                cur_state = st; rows.append((st, None, "state", p, vals)); continue
            if cur_state is None: continue
            rows.append((cur_state, label, "district", p, vals))
    return rows

# --- Appendix 1.7: PAKW RM by household size x state x strata (pp.131-132)
hh = []
for p, sizes in [(131, ["1","2","3"]), (132, ["4","5","6+"])]:
    for st, d, lvl, pg, vals in parse_geo_rows("col2024", [p], 9, r"Appendix 1\.7"):
        for i, s in enumerate(sizes):
            for j, strata in enumerate(["total","urban","rural"]):
                hh.append(dict(state=st, geo_level=lvl, household_size=s, strata=strata,
                               pakw_rm=to_num(vals[i*3+j]), source_table="Appendix 1.7", source_page=pg))
hh = pd.DataFrame(hh)
hh.to_csv(f"{OUT}/col2024_pakw_rm_state_hhsize.csv", index=False)

# --- Table 1.2: PAKW index (KL=100) by household size x administrative district (pp.77-80)
idx_pages = [p for p in range(74, 84) if re.search(r"Table 1\.2:", page("col2024", p))]
ix = []
for st, d, lvl, pg, vals in parse_geo_rows("col2024", idx_pages, 4, r"Table 1\.2:"):
    for i, s in enumerate(["1","2","3","4"]):
        ix.append(dict(state=st, district=d, geo_level=lvl, household_size=s, pakw_index=to_num(vals[i]),
                       source_table="Table 1.2", source_page=pg))
ix = pd.DataFrame(ix)
ix.to_csv(f"{OUT}/col2024_pakw_index_district_hhsize.csv", index=False)

# --- Table 1.1: PAKW index by household size x state (and strata?) -- inspect columns
t11_pages = [p for p in range(70, 80) if re.search(r"Table 1\.1:", page("col2024", p))]

# --- Table 1.3: PAKW index by household size x state capital (p.81)
cap = []
for p in [p for p in range(78, 86) if re.search(r"Table 1\.3:", page("col2024", p))]:
    for line in page("col2024", p).splitlines():
        label, vals = split_row(line)
        if label and len(vals) == 4 and not label.lower().startswith(("nota","note")):
            for i, s in enumerate(["1","2","3","4"]):
                cap.append(dict(capital_raw=label, household_size=s, pakw_index=to_num(vals[i]),
                                source_table="Table 1.3", source_page=p))
pd.DataFrame(cap).to_csv(f"{OUT}/col2024_pakw_index_capital_hhsize.csv", index=False)

# --- Appendix 1.6: PAKW RM per household by district x strata (pp.127-130)
p16 = [p for p in range(120, 135) if re.search(r"Appendix 1\.6", page("col2024", p))]
d16 = []
for st, d, lvl, pg, vals in parse_geo_rows("col2024", p16, 3, r"Appendix 1\.6"):
    for j, strata in enumerate(["total","urban","rural"]):
        d16.append(dict(state=st, district=d, geo_level=lvl, strata=strata, pakw_rm_household=to_num(vals[j]),
                        source_table="Appendix 1.6", source_page=pg))
pd.DataFrame(d16).to_csv(f"{OUT}/col2024_pakw_rm_district_household.csv", index=False)

# --- Appendix 1.11: PAKW RM per capita by district x strata (pp.136-139)
p111 = [p for p in range(134, 141) if re.search(r"Appendix 1\.11", page("col2024", p))]
d111 = []
for st, d, lvl, pg, vals in parse_geo_rows("col2024", p111, 3, r"Appendix 1\.11"):
    for j, strata in enumerate(["total","urban","rural"]):
        d111.append(dict(state=st, district=d, geo_level=lvl, strata=strata, pakw_rm_per_capita=to_num(vals[j]),
                         source_table="Appendix 1.11", source_page=pg))
pd.DataFrame(d111).to_csv(f"{OUT}/col2024_pakw_rm_district_percapita.csv", index=False)

print("App1.7 rows", len(hh), "| states", hh.state.nunique())
print("Table1.2 rows", len(ix), "| districts", ix.district.nunique(), "| pages", idx_pages)
print("Table1.3 rows", len(cap), "| capitals", len(cap)//4)
print("App1.6 rows", len(d16), "| districts", pd.DataFrame(d16).district.nunique(), "| pages", p16)
print("App1.11 rows", len(d111), "| districts", pd.DataFrame(d111).district.nunique(), "| pages", p111)
print("Table 1.1 pages", t11_pages)
