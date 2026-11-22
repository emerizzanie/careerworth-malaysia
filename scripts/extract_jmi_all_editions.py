"""Extract DOSM 'Big Data Analytics: Job Market Insights' (JMI) online job ads from ALL quarterly editions.

What this script does (in plain words)
--------------------------------------
DOSM publishes one Excel workbook per quarter. Each new workbook repeats the old numbers
(sometimes slightly revised) and adds the newest quarter. So we:
  1. read every edition we have (2024 Q2 ... 2026 Q3),
  2. keep every number with the edition it came from  -> jmi_job_ads_all_editions.csv
  3. for each (table, category, period) keep the value from the NEWEST edition
     that contains it                                  -> jmi_job_ads_long.csv (used by build_facts.py)
  4. measure how much DOSM revised old numbers          -> jmi_edition_revision_check.csv
  5. store the only state figures DOSM has published (top-5 states, Q1 2024 infographic,
     typed in by hand)                                   -> jmi_top5_states_q1_2024.csv

Important facts about this data (do not skip)
---------------------------------------------
* These are ONLINE JOB ADS collected by DOSM from job portals (big data), NOT the official
  number of job vacancies. One vacancy can be advertised more than once and many jobs are never posted online.
* The workbooks are NATIONAL ONLY. There is no state breakdown in any edition.
* From 2025 Q3 the totals roughly double (281,736 in 2025 Q2 -> 588,148 in 2025 Q3) and the
  job level / job type / education fields suddenly become mostly classified. This looks like
  a change in DOSM's data coverage. DOSM does not explain it in these files, so we flag it
  (column `series_segment`) and do not compare levels across the break.
* '-' in the source = not available -> stored as blank (NaN). Trailing 0s after the last published
  quarter are placeholders -> dropped. 0s for categories that DOSM says were not published yet
  (e.g. Elementary Occupations before 2025 Q3) -> blank, original value kept in `value_as_published`.
"""
import re, os, pandas as pd, numpy as np
from common import find_raw

OUT = "/home/claude/cw/out"
os.makedirs(OUT, exist_ok=True)

# file name -> edition (the latest quarter it contains). Checked automatically below.
EDITIONS = {
    "Data JMI & MJP Q2 2024.xlsx": "2024Q2",
    "Data JMI MJP Q3 2024.xlsx": "2024Q3",
    "Data JMI MJP Q4 2024.xlsx": "2024Q4",
    "Data JMI & MJP Q1 2025.xlsx": "2025Q1",
    "Big Data Analytics_ Job Market Insights and My Job Profile, Second Quarter of 2025.xlsx": "2025Q2",
    "Summary Table JMI MJP Q3 2025.xlsx": "2025Q3",
    "Data JMI Q4 2025.xlsx": "2025Q4",
    "Data JMI Q1 2026.xlsx": "2026Q1",
    "Data JMI Q2 2026.xlsx": "2026Q2",
    "Data JMI Q3 2026.xlsx": "2026Q3",
}
MONTHS = ["January","February","March","April","May","June","July","August","September","October","November","December"]
DIMENSION_FROM_TITLE = [("economic activity", "economic_activity"), ("occupation", "occupation_major_group"),
                        ("job level", "job_level"), ("job type", "job_type"), ("education level", "education_level")]
BREAK_KEY = 2025 * 10 + 3     # first quarter of the expanded-coverage series


def clean_label(s):
    s = re.sub(r"\s+", " ", str(s)).strip().lstrip("*").strip()
    return "Total" if s in ("Jumlah", "Total") else s

def parse_edition(path, edition):
    df = pd.read_excel(path, header=None)
    rows = []
    titles = [r for r in range(len(df)) if isinstance(df.iloc[r, 1], str) and re.match(r"Table \d+:", df.iloc[r, 1].strip())]
    for t in titles:
        title = df.iloc[t, 1].strip()
        dim = next(d for k, d in DIMENSION_FROM_TITLE if k in title.lower())
        # the year row is the first row after the title with a number in it; the label row follows it
        r_year = next(r for r in range(t + 1, t + 4) if any(isinstance(v, (int, float)) and not pd.isna(v) and 2015 < v < 2035 for v in df.iloc[r, 2:]))
        r_lab = r_year + 1
        cols, cur_year, cur_type = {}, None, None
        for c in range(2, df.shape[1]):
            y, lab = df.iloc[r_year, c], df.iloc[r_lab, c]
            lab = lab.strip() if isinstance(lab, str) else lab
            if isinstance(lab, str) and re.fullmatch(r"Q[1-4]", lab):
                typ = "quarterly"
            elif isinstance(lab, str) and lab in MONTHS:
                typ = "monthly"
            elif pd.isna(lab) and pd.notna(y):
                typ = "annual"
            else:
                continue
            if pd.notna(y):
                cur_year = int(y)
            if typ != cur_type and pd.isna(y):
                continue      # safety: a new block must start with a year
            cur_type = typ
            if typ == "annual":
                cols[c] = ("annual", cur_year, None, None)
            elif typ == "quarterly":
                cols[c] = ("quarterly", cur_year, lab, None)
            else:
                m = MONTHS.index(lab) + 1
                cols[c] = ("monthly", cur_year, f"Q{(m - 1) // 3 + 1}", m)
        r = r_lab + 1
        while r < len(df) and isinstance(df.iloc[r, 1], str) and not df.iloc[r, 1].startswith(("Source", "Table")) \
                and not df.iloc[r, 1].lower().startswith("*elementary occupations statistics"):
            cat = clean_label(df.iloc[r, 1])
            for c, (pt, yr, q, m) in cols.items():
                v = df.iloc[r, c]
                if pd.isna(v):
                    continue
                rows.append(dict(edition=edition, source_file=os.path.basename(path), table_title=title, dimension=dim,
                                 category=cat, period_type=pt, year=yr, quarter=q, month=m, value_as_published=v))
            r += 1
    out = pd.DataFrame(rows)
    out["job_ads"] = pd.to_numeric(out.value_as_published.replace("-", np.nan), errors="coerce")
    # drop placeholder periods after the latest published quarter/month (identified from the Total row)
    tot = out[(out.category == "Total") & (out.job_ads > 0)]
    lastq = (tot[tot.period_type == "quarterly"].year * 10 + tot[tot.period_type == "quarterly"].quarter.str[1].astype(int)).max()
    lastm = (tot[tot.period_type == "monthly"].year * 100 + tot[tot.period_type == "monthly"].month).max() if (tot.period_type == "monthly").any() else None
    kq = out.year * 10 + out.quarter.fillna("Q0").str[1].astype(int)
    km = out.year * 100 + out.month.fillna(0)
    drop = ((out.period_type == "quarterly") & (kq > lastq))
    if lastm is not None:
        drop |= ((out.period_type == "monthly") & (km > lastm))
    out = out[~drop].copy()
    # check: the file name matches the newest quarter inside it
    found = f"{lastq // 10}Q{lastq % 10}"
    assert found == edition, f"{path}: newest quarter is {found}, expected {edition}"
    return out

frames = []
for name, ed in EDITIONS.items():
    frames.append(parse_edition(find_raw(name), ed))
allx = pd.concat(frames, ignore_index=True)

# categories that DOSM did not publish before the 2025 Q3 coverage change: their 0s are 'not published', not real zeros
allx["period_key"] = allx.year * 10 + allx.quarter.fillna("Q0").str[1].astype(int)
not_pub = (allx.dimension == "occupation_major_group") & (allx.category == "Elementary Occupations") & (allx.period_key < BREAK_KEY) & (allx.job_ads == 0)
allx.loc[not_pub, "job_ads"] = np.nan
allx["note"] = np.where(not_pub, "Published as 0 but DOSM only started counting Elementary Occupations separately from the 2025 Q3 series", None)
allx.loc[allx.value_as_published.astype(str).str.strip() == "-", "note"] = "'-' in source (not available)"
allx.to_csv(f"{OUT}/jmi_job_ads_all_editions.csv", index=False)

# ---------- best series: value from the newest edition that has this cell
allx["ed_key"] = allx.edition.str[:4].astype(int) * 10 + allx.edition.str[-1].astype(int)
keys = ["dimension", "category", "period_type", "year", "quarter", "month"]
best = (allx.sort_values("ed_key").groupby(keys, dropna=False).tail(1)
        .rename(columns={"edition": "source_edition"}).drop(columns=["ed_key"]))
# a partial annual figure (current year not finished) is flagged
last_q_overall = allx[allx.period_type == "quarterly"].period_key.max()
best["is_partial_year"] = (best.period_type == "annual") & (best.year == last_q_overall // 10) & (last_q_overall % 10 < 4)
best["series_segment"] = np.where(best.period_type == "annual",
                                  np.where(best.year >= 2025, "annual total mixes old and expanded coverage" , "old coverage (before 2025 Q3)"),
                                  np.where(best.period_key >= BREAK_KEY, "expanded coverage (2025 Q3 onwards)", "old coverage (before 2025 Q3)"))
best.loc[(best.period_type == "annual") & (best.year == 2025), "series_segment"] = "2025 annual = 2 old-coverage + 2 expanded-coverage quarters"
best.loc[(best.period_type == "annual") & (best.year == 2026), "series_segment"] = "expanded coverage (2025 Q3 onwards)"
best.loc[(best.dimension.isin(["job_level", "job_type", "education_level"])) & (best.period_key < BREAK_KEY) & (best.period_type != "annual"), "note"] = \
    best.note.fillna("Before 2025 Q3 most ads were 'Unclassified' for this field - use only 2025 Q3 onwards for shares")
# years whose quarterly TOTALS were revised in later editions (only 2020): the newest edition did not
# republish their monthly/annual figures, so those rows are flagged
tq = allx[(allx.period_type == "quarterly") & (allx.category == "Total") & (allx.dimension == "economic_activity")]
rev_years = sorted(set(tq.groupby(["year", "quarter"]).job_ads.nunique().loc[lambda s: s > 1].index.get_level_values("year")))
newest = allx.edition.max()
stale = best.period_type.isin(["annual", "monthly"]) & best.year.isin(rev_years) & (best.source_edition != newest)
best.loc[stale, "note"] = best.loc[stale, "note"].fillna(
    f"Not revised: the {newest} edition revised {', '.join(map(str, rev_years))} quarterly figures but did not republish monthly/annual ones - prefer the quarterly rows")
partial = best.is_partial_year
best.loc[partial, "note"] = best.loc[partial, "note"].fillna("").map(lambda t: t + "; " if t else t) + \
    best.loc[partial, "source_edition"].map(lambda e: f"Partial year: annual figure from the {e} edition = quarters up to {e[-2:]} only")
best = best.drop(columns=["period_key"]).sort_values(["dimension", "period_type", "year", "quarter", "month", "category"])
best.to_csv(f"{OUT}/jmi_job_ads_long.csv", index=False)

# ---------- revision check: every quarterly cell whose value changed between editions
q = allx[allx.period_type == "quarterly"].sort_values("ed_key")
g = q.groupby(["dimension", "category", "year", "quarter"])
rev = g.agg(first_edition=("edition", "first"), first_value=("value_as_published", "first"),
            newest_edition=("edition", "last"), newest_value=("value_as_published", "last"),
            n_distinct_values=("value_as_published", "nunique")).reset_index()
rev = rev[rev.n_distinct_values > 1].copy()
fv, nv = pd.to_numeric(rev.first_value.replace("-", np.nan), errors="coerce"), pd.to_numeric(rev.newest_value.replace("-", np.nan), errors="coerce")
rev["pct_change_first_to_newest"] = ((nv - fv) / nv * 100).round(2)
rev["comment"] = np.where((rev.category == "Total") & (fv == 0), "Total was published as 0 in the first edition (DOSM error); fixed later", "Revised by DOSM in a later edition")
rev.to_csv(f"{OUT}/jmi_edition_revision_check.csv", index=False)

# ---------- the only state figures DOSM published: top-5 states, JMI infographic Q1 2024 (manual transcription, verified at 200 dpi)
top5 = pd.DataFrame([
    ("Selangor", 27521, 43673), ("W.P. Kuala Lumpur", 26878, 81574), ("Johor", 8374, 19822),
    ("Pulau Pinang", 5109, 10554), ("Perak", 2810, 3557)], columns=["state", "2024Q1", "2023Q4"])
top5 = top5.melt(id_vars="state", var_name="period", value_name="job_ads")
tot = best[(best.dimension == "economic_activity") & (best.category == "Total") & (best.period_type == "quarterly")]
tot = {f"{y}{qq}": v for y, qq, v in zip(tot.year, tot.quarter, tot.job_ads)}
top5["national_total_same_edition_infographic"] = top5.period.map({"2024Q1": 392054, "2023Q4": 448181})
top5["pct_of_national_total"] = (top5.job_ads / top5.national_total_same_edition_infographic * 100).round(1)
top5["coverage_note"] = "Top-5 states only. The other 11 states and ads with no state are not published."
top5["source"] = "DOSM Job Market Insights infographic, First Quarter 2024 (file: Job Market Insight.pdf, page 1)"
top5.to_csv(f"{OUT}/jmi_top5_states_q1_2024.csv", index=False)

print("editions:", allx.edition.nunique(), "| all-edition rows:", len(allx), "| best-series rows:", len(best))
print(best.groupby(["dimension", "period_type"]).size().unstack(fill_value=0))
print("revised cells:", len(rev), "| by year:", rev.groupby("year").size().to_dict())
print("top-5 states share of national total:", top5.groupby("period").pct_of_national_total.sum().to_dict())
