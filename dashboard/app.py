"""
CareerWorth Malaysia - interactive data product (Streamlit)
MDIT Datathon 2026

Question answered: after deductions (EPF, SOCSO, EIS, LINDUNG 24 Jam, income tax) and the official
decent-living cost (PAKW) for the state, how much is left for a fresh Malaysian graduate,
by field of study, qualification and state?

Everything on screen is calculated from the CSV files in ./data (no hardcoded results).
Run:  streamlit run app.py
"""
from pathlib import Path
from html import escape
from insight_engine import affordability_audit, contribution_breakdown, offer_difference
import json

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import plotly.io as pio
import streamlit as st
from scipy.stats import spearmanr
from sklearn.cluster import KMeans
from sklearn.metrics import adjusted_rand_score, silhouette_score
from sklearn.preprocessing import StandardScaler

from affordability import take_home  # flat-rate take-home calculator (from the team's analysis)
from deduction_tables import take_home_tables  # table-faithful version, used as a robustness check

DATA = Path(__file__).parent / "data"
pio.templates.default = "plotly_dark"  # light-on-dark defaults for every figure (reference lines, colour bars, hover)

# ----------------------------------------------------------------------------------------------
# Design tokens
# ----------------------------------------------------------------------------------------------
# Colours / fonts live in theme.py (dark "midnight data-intelligence" theme). Names are unchanged so chart code is untouched.
from theme import (NAVY, TEAL, CORAL, AMBER, GREY, INK, DIVERGING, SEQUENTIAL, FONT, GRID, AXIS, MUTED, TEXT2,
                   THEME_CSS, BRAND_HTML, apply_theme)

STATE_ADJ, NATIONAL = "State-adjusted salary (default)", "National salary (no state adjustment)"
QUALS = ["Certificate", "Diploma", "Bachelor's degree"]
SHORT_FIELD = {
    1: "Education", 2: "Arts & humanities", 3: "Social sciences & journalism", 4: "Business & law",
    5: "Natural sciences & maths", 6: "ICT", 7: "Engineering & construction",
    8: "Agriculture & vet", 9: "Health & welfare", 10: "Services",
}
ABBR = {"Education": "EDU", "Arts & humanities": "ARTS", "Social sciences & journalism": "SOC", "Business & law": "BUS",
        "Natural sciences & maths": "SCI", "ICT": "ICT", "Engineering & construction": "ENG", "Agriculture & vet": "AGRI",
        "Health & welfare": "HLTH", "Services": "SERV"}
BAND_ORDER = ["Deficit", "Tight", "Moderate", "Comfortable"]
BAND_COLOURS = {"Deficit": CORAL, "Tight": AMBER, "Moderate": "#7FC8D1", "Comfortable": TEAL}
PAGES = ["Overview", "My Career", "Where to Work", "Compare & Decide", "Cost of Living", "Job Offer Lab"]

st.set_page_config(page_title="CareerWorth Malaysia", page_icon=":bar_chart:", layout="wide")

apply_theme(st)  # full component-level dark theme (see theme.py)


# ----------------------------------------------------------------------------------------------
# Data loading
# ----------------------------------------------------------------------------------------------
@st.cache_data(show_spinner=False)
def load_data() -> dict:
    """Read every CSV once. Codes are cast so the joins in this app line up (see README: join keys)."""
    rd = lambda f, **k: pd.read_csv(DATA / f, **k)
    d = {
        "master": rd("master_dataset.csv"),
        "district": rd("master_district_cost_of_living.csv"),
        "outcomes": rd("fact_graduate_outcomes_by_field.csv", dtype={"field_code": str}),
        "occ_field": rd("fact_graduate_occupation_by_field.csv", dtype={"field_code": str}),
        "bands": rd("fact_graduate_income_bands.csv", dtype={"field_code": str}),
        "fresh": rd("fact_fresh_graduate_salary_by_field.csv", dtype={"field_code": str}),
        "sru_annual": rd("fact_graduate_underemployment_annual.csv"),
        "sru_q": rd("fact_underemployment_quarterly.csv"),
        "ads": rd("fact_job_ads_online.csv", low_memory=False),
        "crit_region": rd("fact_critical_occupation_by_region.csv"),
        "occ4d": rd("dim_occupation_4d_mycol.csv"),
        "occ_major": rd("dim_occupation_major.csv"),
        "map_best": rd("map_mycol_occupation_to_field_BEST.csv"),
        "skills": rd("fact_occupation_skills_mycol.csv"),
        "col_state": rd("fact_cost_of_living_state.csv", dtype={"household_size": str}),
        "employed": rd("fact_employed_graduates_by_occupation.csv"),
        "m2_scores": rd("member2_career_recommendations.csv"),
        "m2_clusters": rd("member2_field_clusters.csv"),
    }
    m = d["master"]
    m["field_key"] = m["field_code"].map(lambda x: f"{int(x):02d}")
    m["field_short"] = m["field_code"].map(SHORT_FIELD)
    d["geojson"] = json.loads((DATA / "malaysia_states.geojson").read_text(encoding="utf-8"))
    return d


@st.cache_data(show_spinner=False)
def build_scenarios(basis: str, lindung: bool) -> pd.DataFrame:
    """
    One row per field x qualification x state (464). Take-home is RE-CALCULATED here from gross salary
    with flat EPF/PERKESO/LHDN rates (affordability.take_home), so the LINDUNG toggle and the salary-basis
    toggle flow through every chart. remaining = take-home - PAKW (1 person, state).
    """
    m = load_data()["master"].copy()
    cols = (
        ("est_gross_salary_p25_rm", "est_gross_salary_p50_rm", "est_gross_salary_p75_rm")
        if basis == STATE_ADJ
        else ("national_fresh_grad_salary_p25_rm", "national_fresh_grad_salary_p50_rm", "national_fresh_grad_salary_p75_rm")
    )
    calc = lambda s: pd.DataFrame([take_home(float(g), include_lindung=lindung) for g in s], index=s.index)
    t25, t50, t75 = (calc(m[c]) for c in cols)
    m["gross"], m["gross_p25"], m["gross_p75"] = m[cols[1]], m[cols[0]], m[cols[2]]
    for k, name in [("epf_rm", "epf"), ("socso_rm", "socso"), ("eis_rm", "eis"), ("lindung24_rm", "lindung"),
                    ("income_tax_rm", "tax"), ("take_home_rm", "take_home")]:
        m[name] = t50[k]
    m["pakw"] = m["pakw_1person_total_rm"]
    m["remaining"] = m["take_home"] - m["pakw"]
    m["rem_p25"] = t25["take_home_rm"] - m["pakw"]
    m["rem_p75"] = t75["take_home_rm"] - m["pakw"]
    m["band"] = pd.cut(m["remaining"], [-np.inf, 0, 500, 1000, np.inf], labels=BAND_ORDER, right=False)
    m["weight"] = m["respondents_field_qualification"].astype(float)
    m["flag_state"] = m["state_factor_caveat"].notna() & (basis == STATE_ADJ)
    m["flag_low"] = m["salary_reliability"].astype(str).str.upper().str.startswith("LOW")
    return m


# ----------------------------------------------------------------------------------------------
# Small helpers
# ----------------------------------------------------------------------------------------------
def wmedian(x, w) -> float:
    """Respondent-weighted median (falls back to plain median if every weight is zero)."""
    x, w = np.asarray(x, float), np.asarray(w, float)
    ok = ~np.isnan(x)
    x, w = x[ok], w[ok]
    if x.size == 0:
        return np.nan
    if w.sum() <= 0:
        return float(np.median(x))
    o = np.argsort(x)
    x, w = x[o], w[o]
    cw = np.cumsum(w)
    return float(x[np.searchsorted(cw, 0.5 * cw[-1])])


def wshare(mask, w) -> float:
    w = np.asarray(w, float)
    return float((w * np.asarray(mask)).sum() / w.sum() * 100) if w.sum() > 0 else float(np.mean(mask) * 100)


def breakeven_gross(pakw: float, lindung: bool) -> float:
    """Smallest monthly gross salary whose take-home covers PAKW (take-home is monotonic in gross -> bisection)."""
    lo, hi = 500.0, 15000.0
    for _ in range(40):
        mid = (lo + hi) / 2
        if take_home(mid, include_lindung=lindung)["take_home_rm"] >= pakw:
            hi = mid
        else:
            lo = mid
    return round(hi, 0)


def rm(x, signed=False) -> str:
    if pd.isna(x):
        return "n/a"
    return f"{'+' if signed and x > 0 else ''}{'-' if x < 0 else ''}RM{abs(x):,.0f}"


def kpi(col, value, label, sub="", style=""):
    col.markdown(f'<div class="kpi {style}"><div class="v">{value}</div><div class="l">{label}</div>'
                 f'<div class="s">{sub}</div></div>', unsafe_allow_html=True)


def insight(label, headline, detail, tone="teal"):
    st.markdown(f'<div class="cw-insight {tone}"><div class="cw-insight-label">{escape(label)}</div>'
                f'<div class="cw-insight-title">{escape(headline)}</div><div class="cw-insight-detail">{escape(detail)}</div></div>',
                unsafe_allow_html=True)

def navigate_to(target):
    st.session_state.cw_nav = target

def src_tag(kind: str, text: str):
    cls = "off" if kind == "official" else "est"
    word = "OFFICIAL DATA" if kind == "official" else "MODELLED ESTIMATE"
    st.markdown(f'<span class="tag {cls}">{word}</span><span class="srcnote">{text}</span>',
                unsafe_allow_html=True)


def style_fig(fig, height=360, legend=True):
    """Presentation only: transparent chart canvas + light text so charts sit on the dark glass panels."""
    fig.update_layout(
        height=height, margin=dict(l=10, r=10, t=84 if legend else 50, b=10), font=dict(family=FONT, size=12, color=INK),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", showlegend=legend,
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0, title_text="",
                    font=dict(color=INK), bgcolor="rgba(0,0,0,0)"),
        title=dict(font=dict(size=14, color="#FFFFFF"), x=0, xanchor="left", y=0.97, yanchor="top"),
        shapedefaults=dict(line=dict(color=TEXT2)),  # reference lines without an explicit colour stay visible
        hoverlabel=dict(bgcolor="#16224D", bordercolor=TEAL, font=dict(family=FONT, size=12, color="#F4F7FF")),
    )
    fig.update_xaxes(showgrid=False, linecolor=AXIS, zeroline=False, tickfont=dict(color=TEXT2), title_font=dict(color=TEXT2))
    fig.update_yaxes(gridcolor=GRID, zeroline=False, linecolor=AXIS, tickfont=dict(color=TEXT2), title_font=dict(color=TEXT2))
    return fig


def show(fig, **kw):
    st.plotly_chart(fig, width="stretch", config={"displaylogo": False}, **kw)


def period_key(df):
    return df["year"].astype(int) * 10 + df["quarter"].str[1].astype(int)


def aggregate_states(sub: pd.DataFrame, cols) -> pd.DataFrame:
    rows = []
    for s, g in sub.groupby("state"):
        r = {"state": s, "state_code": int(g["state_code"].iloc[0]),
             "flag_state": bool(g["flag_state"].any()), "n_groups": len(g)}
        for c in cols:
            r[c] = wmedian(g[c], g["weight"])
        rows.append(r)
    return pd.DataFrame(rows)


# ----------------------------------------------------------------------------------------------
# Career score + clusters (Member 2 logic, re-implemented so weights are adjustable)
# ----------------------------------------------------------------------------------------------
def minmax(s):
    s = pd.Series(s, dtype=float)
    span = s.max() - s.min()
    return (s - s.min()) / span if span > 0 else pd.Series(0.5, index=s.index)


def career_score(df, w_emp, w_aff, w_skill, w_mis, merge) -> pd.Series:
    """
    Legacy weights 30/30/20/20 reproduce Member 2's `career_score` for audit only.
    merge=True treats 'skilled-job share' and 'mismatch' as ONE criterion (they sum to ~100% in the data).
    """
    emp, aff = minmax(df["field_employment_rate_pct"]), minmax(df["remaining"])
    skl, mis = minmax(df["field_pct_in_skilled_jobs"]), 1 - minmax(df["field_mismatch_proxy_pct"])
    if merge:
        parts, w = [emp, aff, skl], np.array([w_emp, w_aff, w_skill + w_mis], float)
    else:
        parts, w = [emp, aff, skl, mis], np.array([w_emp, w_aff, w_skill, w_mis], float)
    w = w / w.sum() if w.sum() > 0 else np.ones_like(w) / len(w)
    return 100 * sum(p * wi for p, wi in zip(parts, w))


@st.cache_data(show_spinner=False)
def field_clusters(merge: bool) -> tuple[pd.DataFrame, int, float]:
    """K-means on the 10 field profiles (standardised); k chosen by best silhouette over 2..5, as in Member 2's notebook."""
    m = load_data()["master"]
    f = m.groupby(["field_code", "field_short", "field_name_en"], as_index=False)[
        ["field_employment_rate_pct", "field_mismatch_proxy_pct", "field_pct_in_skilled_jobs"]].first()
    feats = ["field_employment_rate_pct", "field_pct_in_skilled_jobs"] if merge else [
        "field_employment_rate_pct", "field_mismatch_proxy_pct", "field_pct_in_skilled_jobs"]
    X = StandardScaler().fit_transform(f[feats])
    best = max(range(2, min(5, len(f) - 1) + 1),
               key=lambda k: silhouette_score(X, KMeans(k, random_state=42, n_init=10).fit_predict(X)))
    f["cluster"] = KMeans(best, random_state=42, n_init=10).fit_predict(X)
    sil = silhouette_score(X, f["cluster"])
    rank = f.groupby("cluster")["field_pct_in_skilled_jobs"].mean().rank(ascending=False).astype(int)
    f["cluster_label"] = f["cluster"].map(lambda c: f"Profile {chr(64 + rank[c])}")
    return f, best, sil


# ----------------------------------------------------------------------------------------------
# Sidebar: navigation + global settings
# ----------------------------------------------------------------------------------------------
D = load_data()
qp = st.query_params.get("page", PAGES[0])
default_idx = PAGES.index(qp) if qp in PAGES else 0
st.sidebar.markdown(BRAND_HTML, unsafe_allow_html=True)
page = st.sidebar.radio("Navigate", PAGES, index=default_idx, label_visibility="collapsed",
                        key="cw_nav", format_func=lambda p: p)
st.sidebar.markdown(f'<div class="cw-nav-progress">PAGE {PAGES.index(page)+1:02d} / {len(PAGES):02d}<div class="cw-nav-meter"><i style="width:{(PAGES.index(page)+1)/len(PAGES)*100:.2f}%"></i></div></div>', unsafe_allow_html=True)
st.sidebar.markdown("---")
st.sidebar.markdown("**Model settings** (apply to model-based pages; Job Offer Lab uses only the LINDUNG setting)")
basis = st.sidebar.radio("Salary basis", [STATE_ADJ, NATIONAL], key="cw_basis",
                         help="State-adjusted = national fresh-graduate pay x a state salary factor. "
                              "National = no state adjustment (removes the composition-effect caveat).")
lindung = st.sidebar.toggle("Include LINDUNG 24 Jam deduction", value=True,
                            help="LINDUNG 24 Jam became voluntary for local employees on 8 Jul 2026 (opt-out window closed 31 Aug 2026; "
                                 "those who did not opt out remain enrolled). 0.75% (Phase 1) of wages up to RM6,000, paid by the employee. "
                                 "Default = included; switch off to see pay for someone who opted out.")
hide_low = st.sidebar.toggle("Hide low-sample groups (n<100)", value=True,
                             help="Certificate x Education (n=19) and Certificate x Natural sciences (n=2).")
st.sidebar.caption("Analytical data: DOSM / OpenDOSM, MOHE (SKPG 2024), TalentCorp MyCOL. "
                   "Only the map boundary file is from an external open-source repository.")

S_FULL = build_scenarios(basis, lindung)
S = S_FULL[~S_FULL["flag_low"]] if hide_low else S_FULL


def banner(title, sub):
    eyebrow = f"{PAGES.index(page) + 1:02d} / {len(PAGES):02d} · {page.upper()} · MDIT 2026"
    trace = ('<svg class="cw-trace" viewBox="0 0 300 160" aria-hidden="true" fill="none">'
             '<path d="M8 130L65 100L112 117L165 53L212 73L290 18" class="path" stroke="#79FFE4" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>'
             '<circle cx="290" cy="18" r="5" fill="#fff"/><path d="M8 146H290" stroke="#C4D5FF" opacity=".3"/>'
             '</svg>')
    st.markdown(f'<div class="banner">{trace}<div class="eyebrow">{eyebrow}</div><h1>{title}</h1><p>{sub}</p></div>',
                unsafe_allow_html=True)


# ==============================================================================================
# PAGE 1 - OVERVIEW
# ==============================================================================================
def page_overview():
    banner("CareerWorth Malaysia | Look beyond the salary.",
           "Official underemployment and job-market data, plus a modelled view of take-home pay against DOSM's Basic Expenditure of "
           "Decent Living (PAKW). Supports SDG 4 (Quality Education) and SDG 8 (Decent Work and Economic Growth).")

    sa, sq, ads, emp = D["sru_annual"], D["sru_q"], D["ads"], D["employed"]
    # --- official KPIs -----------------------------------------------------------------------
    r24 = sa[(sa.year == 2024) & (sa.qualification == "All graduates") & (sa.age_group == "Total")]
    y24 = sa[(sa.year == 2024) & (sa.qualification == "All graduates") & (sa.age_group == "<=24")]
    tot = ads[(ads.period_type == "quarterly") & (ads.dimension == "economic_activity") & (ads.category == "Total")].copy()
    tot["pk"] = period_key(tot)
    tot = tot.sort_values("pk")
    last = tot.iloc[-1]
    prev = tot[(tot.pk == last.pk - 10) & (tot.series_segment == last.series_segment)]
    yoy = (last.job_ads / prev.job_ads.iloc[0] - 1) * 100 if len(prev) else np.nan
    lvl = ads[(ads.period_type == "quarterly") & (ads.dimension == "job_level")]
    lvl = lvl[period_key(lvl) == last.pk]
    lv = lvl.set_index("category").job_ads
    stated = lv["Total"] - lv.get("Unclassified", 0)
    entry_share = (lv.get("Entry", 0) + lv.get("Junior", 0)) / stated * 100
    emp24 = emp[(emp.year == 2024) & (emp.sex == "Total") & (emp.level == "total") & (emp.category == "Total")]

    deficit = wshare(S.remaining < 0, S.weight)
    equal = (S.remaining < 0).mean() * 100
    st.markdown("### Can your salary cover a decent life?")
    insight("THE AFFORDABILITY GAP", f"{deficit:.1f}% of weighted cases cannot cover the living benchmark",
            f"Based on {len(S):,} field × qualification × location cases, not a national estimate of graduates in hardship.", "coral")
    a, b, c = st.columns(3)
    kpi(a, f"{(S.remaining < 0).sum():,}", "Cases below the benchmark", "Unweighted case count", "warn")
    kpi(b, f"{equal:.1f}%", "Below benchmark with equal weights", "Same scenarios; one vote per scenario", "amber")
    kpi(c, f"{len(S):,}", "Scenarios analysed", f"{S.state.nunique()} states and federal territories")
    st.caption("MODELLED ESTIMATES • Not a national graduate poverty or prevalence statistic. Each scenario uses median pay and one-person PAKW.")
    st.markdown("##### Find your next move")
    links = st.columns(3)
    for col, label, destination, description in zip(links,
            ["Explore my career →", "Compare locations →", "Compare job offers →"],
            ["My Career","Where to Work","Job Offer Lab"],
            ["See outcomes by field and qualification", "See what is left across Malaysia", "Enter two offers and compare real purchasing power"]):
        col.caption(description)
        col.button(label, key=f"home_{destination}", on_click=navigate_to, args=(destination,), use_container_width=True)
    with st.expander("How reliable is the headline? Test the assumptions"):
        audit, checks = affordability_audit(S, lindung)
        fig = px.bar(audit, x="Below benchmark (%)", y="Assumption", orientation="h", text="Below benchmark (%)",
                     color_discrete_sequence=[TEAL], title="Same selected cases, different assumptions")
        fig.update_traces(texttemplate="%{x:.1f}%", textposition="outside", cliponaxis=False)
        fig.update_xaxes(range=[0,110], title="Share of modelled scenarios below PAKW (%)")
        fig.update_yaxes(autorange="reversed",title="")
        show(style_fig(fig,height=310,legend=False))
        st.write(f"Band-table cross-check: {checks['classification_changes']} of {checks['scenario_count']} cases change deficit classification; maximum take-home difference RM{checks['max_net_difference']:.2f}.")
        st.caption("P25 and P75 are salary cases, not confidence intervals or probabilities. Respondent weights are repeated across states; equal weights count each case once. This checks sensitivity, not external predictive validity.")
    st.markdown("##### The problem, in official numbers")
    src_tag("official", "DOSM Graduates Statistics 2024 · OpenDOSM LFS · DOSM Job Ads Online")
    c = st.columns(3)
    kpi(c[0], f"{emp24.employed_graduates_thousand.iloc[0] / 1000:.2f}M" if not emp24.empty else "n/a",
        "Employed graduates (2024)", "DOSM Graduates Statistics 2024")
    kpi(c[1], f"{r24.sru_rate_pct.iloc[0]:.1f}%" if not r24.empty else "n/a",
        "Graduates in skill-related underemployment", "2024, all graduates, all ages", "warn")
    kpi(c[2], f"{y24.sru_rate_pct.iloc[0]:.1f}%" if not y24.empty else "n/a",
        "Skill-related underemployment, age ≤24", "2024 - youngest age band", "warn")
    c = st.columns(2)
    kpi(c[0], f"{last.job_ads:,.0f}", f"Online job ads, {int(last.year)} {last.quarter}",
        f"{yoy:+.0f}% vs same quarter last year (expanded coverage)" if pd.notna(yoy) else "", "amber")
    kpi(c[1], f"{entry_share:.1f}%", "Entry + junior share of ads that state a job level",
        "Most ads do not state a level", "amber")

    st.markdown("##### CareerWorth estimate: the affordability gap")
    src_tag("estimate", "Modelled scenarios: fresh-graduate pay (MOHE SKPG 2024) x state factor, minus EPF/SOCSO/EIS/LINDUNG/tax, minus PAKW (DOSM)")
    dip = S[S.qualification == "Diploma"]
    dip_state = aggregate_states(dip, ["remaining"])
    n_def = int((dip_state.remaining < 0).sum())
    top_pakw = S.groupby("state").pakw.first().sort_values(ascending=False)
    be = breakeven_gross(top_pakw.iloc[0], lindung)
    c = st.columns(2)
    kpi(c[0], f"{n_def} of {len(dip_state)}", "States where the typical modelled Diploma scenario is in deficit",
        "Typical = respondent-weighted median across fields", "warn")
    kpi(c[1], rm(be), f"Gross salary needed to cover PAKW in {top_pakw.index[0]}",
        f"Highest-cost state (PAKW {rm(top_pakw.iloc[0])}, 1 person)", "amber")

    with st.expander("How is the headline number calculated, and what does it NOT mean?"):
        st.markdown(
            "**Calculation.** For each selected scenario (field x qualification x state, from 464 total): modelled monthly gross pay "
            "(national fresh-graduate pay x a state factor) minus EPF, SOCSO, EIS, LINDUNG 24 Jam and income tax = take-home; "
            "take-home minus one-person PAKW = remaining income. A scenario is *below PAKW* when remaining income is under RM0. "
            "The headline is the share of scenarios below PAKW, **weighted by the MOHE tracer-study respondents** of each "
            "field x qualification group (the same weight is used in every state).\n\n"
            "**What it is not.** It is not the share of all Malaysian fresh graduates in deficit, and it is not a DOSM or MOHE statistic: "
            "it uses single-person PAKW, ignores bonuses, allowances and household income, and rests on modelled state pay. "
            "DOSM itself notes that earning below PAKW does not mean a household is poor.\n\n"
            "**How sensitive is it?** Equal-weighting the scenarios gives a different figure (shown in the card). Using the exact EPF/PERKESO "
            "band tables instead of flat rates is checked dynamically in the assumption panel above.")
    st.markdown("")
    years = sorted(sa.year.unique())
    sl, _ = st.columns([1, 1])
    yr = sl.select_slider("Year shown in the graduate chart (right) - DOSM Graduates Statistics", years, value=max(years), key="ov_year")
    a, b = st.columns(2)
    with a:  # chart 2: LFS quarterly
        q = sq[sq.category.isin(["15-24", "25-34", "overall"])].drop_duplicates(["year", "quarter", "category"]).copy()
        q["period"] = q["year"].astype(int).astype(str) + " " + q["quarter"]
        q["pk"] = period_key(q)
        q = q.sort_values("pk")
        val = "sru_rate_pct"
        fig = px.line(q, x="period", y=val, color="category",
                      color_discrete_map={"15-24": CORAL, "25-34": AMBER, "overall": NAVY},
                      title="Skill-related underemployment of tertiary-educated workers (LFS, quarterly)")
        fig.update_xaxes(nticks=10, tickangle=-45)
        fig.update_yaxes(title="% of tertiary-educated employed")
        show(style_fig(fig))
        st.caption("Population = tertiary-educated *workers* (OpenDOSM LFS). This is NOT the same population as the "
                   "graduate figures above (DOSM Graduates Statistics), so the levels differ.")
    with b:  # chart 3: annual by qualification x age
        ages = ["<=24", "25-34", "35-44", ">=45"]
        t = sa[(sa.year == yr) & sa.age_group.isin(ages) & sa.qualification.isin(["Degree", "Diploma", "All graduates"])]
        fig = px.bar(t, x="age_group", y="sru_rate_pct", color="qualification", barmode="group",
                     color_discrete_map={"Degree": NAVY, "Diploma": CORAL, "All graduates": GREY},
                     category_orders={"age_group": ages},
                     title=f"Skill-related underemployment of graduates by age and qualification, {yr}")
        fig.update_yaxes(title="% of employed graduates")
        fig.update_xaxes(title="Age group")
        show(style_fig(fig))
    a, b = st.columns(2)
    with a:  # chart 4: job ads
        fig = go.Figure()
        for seg, g in tot.groupby("series_segment"):
            g = g.assign(period=g.year.astype(int).astype(str) + " " + g.quarter)
            fig.add_trace(go.Scatter(x=g.period, y=g.job_ads, mode="lines+markers", name=seg,
                                     line=dict(color=TEAL if "expanded" in seg else GREY)))
        fig.update_layout(title="Online job ads per quarter (DOSM Job Ads Online, 'Total' rows only)")
        order = [f"{int(y)} {q}" for y, q in tot.sort_values("pk")[["year", "quarter"]].itertuples(index=False)]
        fig.update_xaxes(type="category", categoryorder="array", categoryarray=order, nticks=10, tickangle=-45)
        fig.update_yaxes(title="Job advertisements")
        show(style_fig(fig))
        st.caption("Coverage was widened from 2025 Q3, so the series is split rather than read as one trend. "
                   "Ads are national only; no state breakdown exists.")
    with b:  # chart 5: deficit by qualification
        rows = []
        for qn in QUALS:
            g = S[S.qualification == qn]
            if len(g):
                rows.append({"Qualification": qn, "Share in deficit (%)": wshare(g["remaining"] < 0, g["weight"]),
                             "Share in deficit, equal weight (%)": (g["remaining"] < 0).mean() * 100})
        r = pd.DataFrame(rows)
        fig = px.bar(r, x="Qualification", y="Share in deficit (%)", text=r["Share in deficit (%)"].round(0).astype(int).astype(str) + "%",
                     title="Modelled share of scenarios with take-home below one-person PAKW")
        fig.update_traces(marker_color=[CORAL if v > 40 else AMBER if v > 15 else TEAL for v in r["Share in deficit (%)"]],
                          textposition="outside", customdata=r[["Share in deficit, equal weight (%)"]],
                          hovertemplate="%{x}: %{y:.1f}% (respondent-weighted)<br>Equal-weight: %{customdata[0]:.1f}%<extra></extra>")
        fig.update_yaxes(range=[0, 100], title="% of scenarios (weighted)")
        show(style_fig(fig, legend=False))
        st.caption("MODELLED ESTIMATE, not an official statistic. One-person PAKW; reflects the salary basis and LINDUNG settings in the sidebar.")


# ==============================================================================================
# PAGE 2 - MY CAREER
# ==============================================================================================
def page_my_career():
    banner("My Career: what happens to graduates of this field?",
           "Outcomes, occupations, pay distribution and in-demand roles for one field and qualification.")
    st.caption("This page shows published official figures and national fresh-graduate pay. The sidebar model settings (salary basis, LINDUNG, low-sample) do not change it.")
    fields = {v: k for k, v in SHORT_FIELD.items()}
    c1, c2 = st.columns(2)
    fname = c1.selectbox("Field of study", list(fields), index=5)
    qual = c2.selectbox("Qualification", QUALS, index=1)
    fkey = f"{fields[fname]:02d}"

    out = D["outcomes"][D["outcomes"].field_code == fkey]
    fresh = D["fresh"][(D["fresh"].field_code == fkey) & (D["fresh"].qualification == qual)]
    st.markdown("##### Graduate outcomes")
    st.info("Your field determines employment and skilled-job indicators; your qualification determines the national salary estimate. Field-level indicators do not change with qualification.")
    src_tag("official", "MOHE Graduate Tracer Study (SKPG) 2024 - field-level, all qualifications combined")
    c = st.columns(5)
    if len(out):
        o = out.iloc[0]
        kpi(c[0], f"{o.employment_rate_pct:.1f}%", "Employment rate", "Within the field")
        kpi(c[1], f"{o.pct_jobs_skilled:.1f}%", "In skilled jobs (MASCO 1-3)", "Share of employed")
        kpi(c[2], f"{o.mismatch_proxy_pct:.1f}%", "Mismatch proxy", "Share in semi/low-skilled jobs", "warn")
        kpi(c[3], f"{o.pct_permanent:.1f}%", "Permanent contract", "Share of employed", "amber")
    if len(fresh):
        f = fresh.iloc[0]
        kpi(c[4], rm(f.salary_p50_rm), f"Median fresh-graduate pay ({qual})",
            f"P25 {rm(f.salary_p25_rm)} - P75 {rm(f.salary_p75_rm)} · n={int(f.respondents):,}", "amber")
    else:
        kpi(c[4], "n/a", f"No {qual} group for this field", "Not reported in the tracer study", "warn")

    a, b = st.columns(2)
    with a:
        occ = D["occ_field"]
        names = D["occ_major"].set_index("masco_major").occupation_name_en
        f1 = occ[occ.field_code == fkey].copy()
        f0 = occ[occ.field_code == "TOTAL"].copy()
        f1["name"] = f1.masco_major.map(names)
        f0["name"] = f0.masco_major.map(names)
        order = [1, 2, 3, 4, 5, 6, 7, 8, 9, 0]
        f1 = f1.set_index("masco_major").loc[order].reset_index().iloc[::-1]
        skill_col = "dosm_skill_level" if "dosm_skill_level" in f1.columns else None
        cmap = {"skilled": TEAL, "semi_skilled": AMBER, "low_skilled": CORAL, "armed_forces": GREY}
        fig = go.Figure()
        fig.add_bar(y=f1["name"], x=f1.share_of_employed_pct, orientation="h", name=fname,
                    marker_color=[cmap.get(s, GREY) for s in f1[skill_col]] if skill_col else TEAL)
        fig.add_trace(go.Scatter(y=f0.set_index("masco_major").loc[f1.masco_major, "name"],
                                 x=f0.set_index("masco_major").loc[f1.masco_major, "share_of_employed_pct"],
                                 mode="markers", name="All fields", marker=dict(symbol="diamond", size=10, color=NAVY)))
        fig.update_layout(title=f"Where {fname} graduates work (share of employed, by MASCO group)")
        fig.update_xaxes(title="% of employed graduates")
        show(style_fig(fig, height=420))
        st.caption("Field-level (all qualifications of the field). Bar colour: teal = skilled, amber = semi-skilled, coral = low-skilled. Diamonds = all fields.")
    with b:
        bd = D["bands"][(D["bands"].field_code == fkey) & (D["bands"].qualification == qual)].sort_values("band_min_rm")
        if bd.empty:
            st.info(f"No income distribution is published for {fname} x {qual}.")
        else:
            bd = bd.copy()
            bd["label"] = [f"{int(a):,}+" if pd.isna(b_) else f"{int(a):,}-{int(b_):,}" for a, b_ in zip(bd.band_min_rm, bd.band_max_rm)]
            cum = bd.share_pct.cumsum() / bd.share_pct.sum() * 100
            med_i = int(np.argmax(cum.values >= 50))
            colours = [AMBER if i == med_i else TEAL for i in range(len(bd))]
            fig = go.Figure(go.Bar(x=bd.label, y=bd.share_pct, marker_color=colours,
                                   hovertemplate="RM%{x}<br>%{y:.1f}% of graduates<extra></extra>"))
            fig.update_layout(title=f"Salary distribution, {fname} x {qual} (monthly, RM)")
            fig.update_yaxes(title="% of graduates")
            fig.update_xaxes(title="Monthly salary band (RM)", tickangle=-30)
            show(style_fig(fig, height=420, legend=False))
            note = f"Amber bar = band containing the median. "
            if len(fresh):
                note += f"National P25 / P50 / P75 = {rm(fresh.iloc[0].salary_p25_rm)} / {rm(fresh.iloc[0].salary_p50_rm)} / {rm(fresh.iloc[0].salary_p75_rm)}."
            st.caption(note)

    st.markdown("##### In-demand roles linked to this field")
    src_tag("official", "TalentCorp MyCOL critical occupations, mapped to fields by the team (map_mycol_occupation_to_field_BEST)")
    mb = D["map_best"]
    mb = mb[mb.field_code == fields[fname]]
    only_primary = st.checkbox("Show primary matches only", value=True)
    if only_primary:
        mb = mb[mb.relevance == "primary"]
    key = "masco_4d"
    t = mb.drop(columns=["occupation"], errors="ignore").merge(D["occ4d"][[key, "occupation_name_en"]], on=key, how="left")
    t = t.merge(D["skills"].drop_duplicates(key)[[key, "minimum_qualification", "top_specific_skills", "hard_to_fill_vs_last_year"]],
                on=key, how="left")
    reg = D["crit_region"].groupby(key)["mycol_region"].agg(lambda s_: ", ".join(sorted(set(map(str, s_))))).rename("regions")
    t = t.merge(reg, left_on=key, right_index=True, how="left")
    show_cols = [key, "occupation_name_en", "relevance", "minimum_qualification", "top_specific_skills",
                 "hard_to_fill_vs_last_year", "regions"]
    if t.empty:
        st.info("No MyCOL critical occupation is mapped to this field.")
    else:
        st.dataframe(t[show_cols].drop_duplicates().rename(columns={"masco_4d": "MASCO 4-digit", "occupation_name_en": "Occupation", "relevance": "Match", "minimum_qualification": "Min. qualification", "top_specific_skills": "Top specific skills", "hard_to_fill_vs_last_year": "Hard to fill vs last year", "regions": "Regions listing it as critical"}), width="stretch", hide_index=True)


# ==============================================================================================
# PAGE 3 - WHERE TO WORK
# ==============================================================================================
def page_where():
    banner("Where to Work: the geography of what is left",
           "Modelled take-home pay minus DOSM's PAKW benchmark (Basic Expenditure of Decent Living, one person), by state.")
    c1, c2 = st.columns(2)
    qual = c1.selectbox("Qualification", QUALS, index=1, key="w_q")
    field = c2.selectbox("Field of study", ["All fields (respondent-weighted)"] + list(SHORT_FIELD.values()), key="w_f")
    sub = S[S.qualification == qual]
    if not field.startswith("All"):
        sub = sub[sub.field_short == field]
    if sub.empty:
        st.info("No data for this selection (the group does not exist, or it was hidden as low-sample).")
        return
    stt = aggregate_states(sub, ["gross", "take_home", "pakw", "remaining", "rem_p25", "rem_p75"])
    stt["breakeven"] = [breakeven_gross(p, lindung) for p in stt.pakw]
    stt = stt.sort_values("remaining", ascending=False).reset_index(drop=True)
    src_tag("estimate", "Gross pay modelled from MOHE SKPG 2024; PAKW is a DOSM benchmark; deductions use EPF/PERKESO/LHDN rates (flat-rate approximation)")

    c = st.columns(4)
    n_def = int((stt.remaining < 0).sum())
    best, worst = stt.iloc[0], stt.iloc[-1]
    kpi(c[0], rm(wmedian(sub.take_home, sub.weight)), "Typical monthly take-home", "Respondent-weighted median", "")
    kpi(c[1], f"{n_def} of {len(stt)}", "States in deficit", "Take-home below PAKW", "warn")
    kpi(c[2], f"{best.state}", f"Most left over: {rm(best.remaining, True)}", "Highest remaining income")
    kpi(c[3], f"{worst.state}", f"Least left over: {rm(worst.remaining, True)}", f"Break-even gross: {rm(worst.breakeven)}", "warn")
    national = build_scenarios(NATIONAL, lindung)
    national = national[national.scenario_id.isin(sub.scenario_id)]
    nat_rank = aggregate_states(national, ["remaining"]).sort_values("remaining", ascending=False)
    nat_best = nat_rank.iloc[0]
    st.info(f"Decision insight: {best.state} leads on the selected salary basis ({rm(best.remaining, True)} per month). "
            f"Without state salary adjustment, {nat_best.state} leads ({rm(nat_best.remaining, True)}). "
            "Compare actual offers and vacancies before relocating; salary estimates are not surveyed state offers.")
    st.download_button("Download state comparison (CSV)", stt.to_csv(index=False), "careerworth_state_comparison.csv", "text/csv")
    st.markdown("")

    a, b = st.columns([1.12, 1])
    with a:
        gj = D["geojson"]
        zmax = float(np.nanmax(np.abs(stt.remaining))) or 1.0
        fig = go.Figure(go.Choropleth(  # same data and colours; a geo canvas avoids the white "white-bg" map panel on the dark theme
            geojson=gj, featureidkey="properties.state_id", locations=stt.state_code, z=stt.remaining,
            colorscale=DIVERGING, zmid=0, zmin=-zmax, zmax=zmax, marker_line_width=0.8, marker_line_color="rgba(234,240,255,.55)",
            colorbar=dict(title="RM / month", thickness=12, outlinewidth=0),
            customdata=stt[["state","take_home","pakw","breakeven"]].to_numpy(dtype=object),
            hovertemplate="<b>%{customdata[0]}</b><br>Remaining: RM%{z:,.0f}<br>Take-home: RM%{customdata[1]:,.0f}"
                          "<br>PAKW: RM%{customdata[2]:,.0f}<br>Break-even gross: RM%{customdata[3]:,.0f}<extra></extra>"))
        fig.update_layout(geo=dict(visible=False, fitbounds="locations", bgcolor="rgba(0,0,0,0)", projection=dict(type="mercator"),
                                  showland=False, showlakes=False, showocean=False, showcountries=False, showcoastlines=False,
                                  showframe=False, showrivers=False, showsubunits=False),
                          title="Remaining income by state (map)")
        show(style_fig(fig, height=500, legend=False))
        st.caption("Small territories (Perlis, KL, Putrajaya, Labuan) are hard to see on a map - use the ranking beside it.")
    with b:
        err_plus = (stt.rem_p75 - stt.remaining).clip(lower=0)
        err_minus = (stt.remaining - stt.rem_p25).clip(lower=0)
        fig = go.Figure(go.Bar(
            y=stt.state, x=stt.remaining, orientation="h",
            marker=dict(color=[CORAL if v < 0 else TEAL for v in stt.remaining],
                        pattern=dict(shape=["/" if f else "" for f in stt.flag_state], fgcolor="white", size=6)),
            error_x=dict(type="data", symmetric=False, array=err_plus, arrayminus=err_minus, color=GREY, thickness=1.2),
            hovertemplate="<b>%{y}</b><br>Remaining: RM%{x:,.0f}<extra></extra>"))
        fig.update_layout(title="State ranking with P25-P75 range", yaxis=dict(autorange="reversed"))
        fig.add_vline(x=0, line_color=NAVY, line_width=1)
        fig.update_xaxes(title="RM per month after deductions and PAKW")
        show(style_fig(fig, height=500, legend=False))
        flagged = stt[stt.flag_state].state.tolist()
        st.caption("Whiskers = P25 to P75 salary cases, not confidence intervals. " + (f"Hatched bars = states whose salary factor carries a composition-effect caveat: {', '.join(flagged)}." if flagged else
                   "No composition-effect caveat applies on the national-salary basis."))

    with st.expander("State table (all values behind the map and ranking)"):
        tbl = stt.assign(caveat=np.where(stt.flag_state, "Yes", "No"))[
            ["state", "gross", "take_home", "pakw", "remaining", "rem_p25", "rem_p75", "breakeven", "caveat"]]
        st.dataframe(tbl.rename(columns={"state": "State", "gross": "Gross pay (RM)", "take_home": "Take-home (RM)", "pakw": "PAKW 1 person (RM)",
                                         "remaining": "Remaining (RM)", "rem_p25": "Remaining, P25 pay", "rem_p75": "Remaining, P75 pay",
                                         "breakeven": "Break-even gross (RM)", "caveat": "Salary-factor caveat"}).round(0),
                     width="stretch", hide_index=True)
    a, b = st.columns([1, 1.7])
    with a:  # waterfall
        s_pick = st.selectbox("State for the pay waterfall", stt.state.tolist(), index=0, key="w_state")
        g = sub[sub.state == s_pick]
        wm = lambda col: float(np.average(g[col], weights=g.weight)) if g.weight.sum() > 0 else float(g[col].mean())
        gross, epf, socso, eis, lind, tax, pakw = (wm(c_) for c_ in ["gross", "epf", "socso", "eis", "lindung", "tax", "pakw"])
        take = gross - epf - socso - eis - lind - tax
        fig = go.Figure(go.Waterfall(
            x=["Gross salary", "EPF", "SOCSO", "EIS", "LINDUNG", "Income tax", "Take-home", "PAKW (1 person)", "Remaining"],
            measure=["absolute", "relative", "relative", "relative", "relative", "relative", "total", "relative", "total"],
            y=[gross, -epf, -socso, -eis, -lind, -tax, take, -pakw, take - pakw],
            decreasing=dict(marker_color=CORAL), increasing=dict(marker_color=TEAL), totals=dict(marker_color=NAVY),
            connector=dict(line=dict(color=GREY, width=1)), texttemplate="%{y:,.0f}", textposition="outside"))
        fig.update_layout(title=f"From gross pay to what is left - {s_pick}")
        fig.update_yaxes(title="RM per month")
        show(style_fig(fig, height=400, legend=False))
        st.caption("Weighted average across the selected field(s). EPF/SOCSO/EIS/LINDUNG use flat rates that approximate the official band tables (max difference RM3.63).")
    with b:  # heatmap
        hq = S[S.qualification == qual]
        pv = hq.pivot_table(index="field_short", columns="state", values="remaining", aggfunc="first")
        order = stt.state.tolist()
        pv = pv.reindex(columns=[s for s in order if s in pv.columns])
        zmax = float(np.nanmax(np.abs(pv.values))) or 1.0
        fig = go.Figure(go.Heatmap(z=pv.values, x=pv.columns, y=pv.index, colorscale=DIVERGING, zmid=0, zmin=-zmax, zmax=zmax,
                                   text=np.round(pv.values, 0), texttemplate="%{text:,.0f}", textfont=dict(size=9),
                                   colorbar=dict(thickness=12, title="RM"), hoverongaps=False,
                                   hovertemplate="%{y} · %{x}<br>Remaining: RM%{z:,.0f}<extra></extra>"))
        fig.update_layout(title=f"Every field x state - {qual} (remaining income, RM)")
        fig.update_xaxes(tickangle=-45)
        fig.update_yaxes(autorange="reversed")
        show(style_fig(fig, height=400, legend=False))
        st.caption("Blank cell = no such group (e.g. Social sciences has no Certificate group).")


# ==============================================================================================
# PAGE 4 - COMPARE & DECIDE
# ==============================================================================================
def page_decide():
    banner("Compare & Decide: the decision criteria, made adjustable",
           "A transparent career score: employment, affordability and job quality. Change the weights and watch the ranking respond.")
    st.markdown("##### 1 · Set the criteria weights")
    st.caption("What matters most to you? Employment = finding work, affordability = money left, job quality = skilled-work share.")
    c = st.columns(3)
    w_emp = c[0].slider("Employment rate", 0, 100, 30, 5)
    w_aff = c[1].slider("Affordability (remaining income)", 0, 100, 40, 5)
    w_skl = c[2].slider("Job quality (skilled-job share)", 0, 100, 30, 5)
    w_mis, merge = 0, True
    tot_w = w_emp + w_aff + w_skl
    if not tot_w:
        st.warning("Choose at least one non-zero weight.")
        return
    shares = np.array([w_emp, w_aff, w_skl]) / tot_w * 100
    st.caption(f"Normalised weights: employment {shares[0]:.0f}% · affordability {shares[1]:.0f}% · job quality {shares[2]:.0f}%. "
               "The mismatch proxy is omitted from scoring because it is almost the exact inverse of skilled-job share. "
               "Weights are user preferences, not estimated probabilities.")
    scored = S_FULL.copy()
    scored["score"] = career_score(scored, w_emp, w_aff, w_skl, w_mis, merge).values  # normalised over all 464 scenarios

    with st.expander("Filters for the ranking", expanded=False):
        f1, f2 = st.columns(2)
        q_sel = f1.multiselect("Qualification", QUALS, default=QUALS)
        s_sel = f2.multiselect("State", sorted(scored.state.unique()), default=sorted(scored.state.unique()))
    view = scored[scored.qualification.isin(q_sel) & scored.state.isin(s_sel)]
    if hide_low:
        view = view[~view.flag_low]
    if view.empty:
        st.warning("No scenarios match these filters. Select at least one covered qualification and state.")
        return
    topn = st.slider("Show top N scenarios", 5, 25, 10)
    top = view.nlargest(topn, "score").copy()
    winner = top.iloc[0]
    st.success(f"Top matching scenario: {winner.field_short} · {winner.qualification} · {winner.state} | "
               f"Score {winner.score:.1f}/100 | {rm(winner.remaining, True)} after PAKW. "
               + ("Salary-factor caveat applies. " if winner.flag_state else "")
               + ("Low-sample group. " if winner.flag_low else "")
               + "This is a decision-support rank, not a prediction.")
    with st.expander("Why did this scenario rank first?"):
        points = contribution_breakdown(scored, winner.name, [w_emp, w_aff, w_skl])
        fig = px.bar(points, x="Points", y="Criterion", orientation="h", text="Points", color_discrete_sequence=[TEAL],
                     title="Points contributed to the winner's career score")
        fig.update_traces(texttemplate="%{x:.1f} points", textposition="outside",cliponaxis=False)
        fig.update_xaxes(range=[0,105],title="Points (total across all three criteria = score out of 100)")
        fig.update_yaxes(title="")
        show(style_fig(fig,height=230,legend=False))
        st.dataframe(points.round(1),hide_index=True,width="stretch")
        st.caption("Points are min-max-normalised across all 464 cases, multiplied by your normalised weights; this is a preference score, not a probability.")
    st.download_button("Download ranked scenarios (CSV)", view.sort_values("score", ascending=False).to_csv(index=False),
                       "careerworth_ranked_scenarios.csv", "text/csv")

    a, b = st.columns([1.2, 1])
    with a:
        st.markdown("##### 2 · Ranking")
        top["label"] = top.field_short + " · " + top.qualification.str.replace(" degree", "") + " · " + top.state
        top["status"] = np.where(top.flag_low, "Low sample", np.where(top.flag_state, "State salary-factor caveat", "No caveat"))
        fig = px.bar(top, x="score", y="label", orientation="h", color="status",
                     color_discrete_map={"No caveat": TEAL, "State salary-factor caveat": AMBER, "Low sample": GREY},
                     title=f"Top {len(top)} field x qualification x state scenarios by career score",
                     hover_data={"remaining": ":,.0f", "gross": ":,.0f", "status": False, "label": False})
        fig.update_xaxes(title="Career score (0-100)", range=[0, 100])
        fig.update_yaxes(title="", categoryorder="array", categoryarray=top["label"].tolist(), autorange="reversed")
        show(style_fig(fig, height=max(340, 30 * topn + 80)))
        flagged_n = int((top.status != "No caveat").sum())
        st.caption(f"{flagged_n} of the top {len(top)} carry a data warning. Field-level indicators (employment, skills mix) are the same "
                   "for every state and qualification; the state only changes modelled pay and PAKW.")
    with b:
        st.markdown("##### 3 · Field profiles (clusters)")
        f, k, sil = field_clusters(merge)
        fr = scored.groupby("field_short").apply(lambda g: wmedian(g.remaining, g.weight), include_groups=False).rename("remaining_med")
        f = f.merge(fr, left_on="field_short", right_index=True)
        f["abbr"] = f["field_short"].map(ABBR)
        zmax = float(f.remaining_med.abs().max()) or 1.0
        fig = px.scatter(f, x="field_employment_rate_pct", y="field_pct_in_skilled_jobs", symbol="cluster_label",
                         color="remaining_med", color_continuous_scale=DIVERGING, range_color=[-zmax, zmax],
                         text="abbr", hover_name="field_short",
                         hover_data={"abbr": False, "cluster_label": False, "remaining_med": ":,.0f",
                                     "field_employment_rate_pct": ":.1f", "field_pct_in_skilled_jobs": ":.1f"},
                         title=f"Field profiles - k-means, k={k}, silhouette {sil:.2f}")
        fig.update_traces(marker=dict(size=15, line=dict(width=1, color=NAVY)), textposition="top center", textfont=dict(size=10))
        fig.update_xaxes(title="Employment rate (%)")
        fig.update_yaxes(title="Employed in skilled jobs (%)")
        fig.update_layout(coloraxis_colorbar=dict(title="Median<br>remaining RM", thickness=10))
        fig.update_xaxes(range=[89, 96])
        show(style_fig(fig, height=max(340, 30 * topn + 80)))
        st.caption("Labels: " + ", ".join(f"{v} = {k_}" for k_, v in ABBR.items()) + ". Profile A has the highest mean skilled-job share among the clusters. Colour = respondent-weighted median remaining income (all qualifications and states). "
                   "Clusters describe field profiles; they do not predict outcomes.")

    st.markdown("##### 4 · Do the top picks survive the data caveats?")
    st.caption("Seven states carry a salary-factor caveat. The same career score is recomputed three ways using your weights and filters above.")
    sa_df, na_df = build_scenarios(STATE_ADJ, lindung), build_scenarios(NATIONAL, lindung)
    caveat_states = sorted(sa_df[sa_df.flag_state].state.unique())

    def scored_view(df):
        d = df.copy()
        d["score"] = career_score(d, w_emp, w_aff, w_skl, w_mis, merge).values
        d = d[d.qualification.isin(q_sel) & d.state.isin(s_sel)]
        return d[~d.flag_low] if hide_low else d

    vA = scored_view(sa_df)
    vB = scored_view(na_df)
    vC = vA[~vA.state.isin(caveat_states)]
    tops = {"A": vA.nlargest(10, "score"), "B": vB.nlargest(10, "score"), "C": vC.nlargest(10, "score")}
    heads = {"A": "A · State-adjusted pay", "B": "B · National pay, no state adjustment",
             "C": "C · State-adjusted, caveat states excluded"}
    cc = st.columns(3)
    for col, key in zip(cc, "ABC"):
        t = tops[key]
        col.markdown(f"**{heads[key]}**")
        col.dataframe(pd.DataFrame({"#": range(1, len(t) + 1),
                                    "Scenario": (t.field_short + " · " + t.qualification.str.replace(" degree", "") + " · " + t.state).values,
                                    "Score": t.score.round(1).values}),
                      width="stretch", hide_index=True, height=390)
    in_cav = lambda t: int(t.state.isin(caveat_states).sum())
    idsA, idsB, idsC = (set(tops[k].scenario_id) for k in "ABC")
    st.markdown(f"- **{in_cav(tops['A'])} of the top 10 under A** sit in caveat states, versus **{in_cav(tops['B'])} of 10 under B**. "
                f"Top-10 overlap: A and B share **{len(idsA & idsB)}**, A and C share **{len(idsA & idsC)}**.")
    pk = sa_df.groupby("state").agg(pakw=("pakw", "first"), factor=("state_salary_factor", "first"), cav=("flag_state", "max"))
    n_low = len(set(pk[pk.cav].index) & set(pk.nsmallest(len(caveat_states), "pakw").index))
    st.markdown(f"- **How living costs affect the ranking under B:** median PAKW is **RM{pk[pk.cav].pakw.median():,.0f}** in the caveat states versus "
                f"RM{pk[~pk.cav].pakw.median():,.0f} elsewhere, while their median salary factor is {pk[pk.cav].factor.median():.3f} versus "
                f"{pk[~pk.cav].factor.median():.3f} (no uplift), and {n_low} of the {len(caveat_states)} lowest-cost states are caveat states. "
                "Under national pay, geographic affordability differences reflect PAKW rather than the salary factor. These picks say little about "
                "job availability or private-sector pay, which this dataset does not measure at state level.")
    with st.expander("What the caveat means (from the team's data notes)"):
        cav = sa_df[sa_df.flag_state].groupby("state").agg(factor=("state_salary_factor", "first"),
                                                         stability=("state_factor_stability", "first"),
                                                         note=("state_factor_caveat", "first")).reset_index()
        st.markdown("A state is flagged when its graduate salary factor exceeds the all-worker factor by more than 0.10. "
                    "The data notes attribute this to workforce composition (for example public-sector share) rather than higher "
                    "private-sector offers, so state-adjusted pay there may overstate what a private-sector graduate is offered. "
                    "Read column A as an assumption-sensitive estimate for these states and use B and C to check whether a pick still holds.")
        st.dataframe(cav.rename(columns={"state": "State", "factor": "Graduate salary factor", "stability": "Factor stability", "note": "Data note"}),
                     width="stretch", hide_index=True)

    st.markdown("##### 5 · How stable is the ranking? (sensitivity)")
    presets = {"Current weights": (w_emp, w_aff, w_skl, 0), "CareerWorth 30/40/30": (30, 40, 30, 0),
               "Employment-first 50/20/30": (50, 20, 30, 0), "Affordability-first 20/50/30": (20, 50, 30, 0),
               "Job-quality-first 20/20/60": (20, 20, 60, 0)}
    cur = career_score(S_FULL, w_emp, w_aff, w_skl, w_mis, merge).loc[view.index]
    base_top = set(cur.nlargest(10).index)
    nat = build_scenarios(NATIONAL, lindung)
    rows = []
    for name, w in presets.items():
        sc = career_score(S_FULL, *w, merge).loc[view.index]
        i = sc.idxmax()
        rows.append({"Scenario": name, "Top pick": f"{S_FULL.loc[i, 'field_short']} · {S_FULL.loc[i, 'qualification']} · {S_FULL.loc[i, 'state']}",
                     "Rank correlation vs current": round(spearmanr(cur, sc)[0], 3) if len(cur) > 1 and cur.nunique() > 1 and sc.nunique() > 1 else None,
                     "Top-10 overlap with current": len(base_top & set(sc.nlargest(10).index))})
    sc = career_score(nat, w_emp, w_aff, w_skl, w_mis, merge).loc[view.index]
    i = sc.idxmax()
    rows.append({"Scenario": "Current weights, national salary (no state adjustment)",
                 "Top pick": f"{nat.loc[i, 'field_short']} · {nat.loc[i, 'qualification']} · {nat.loc[i, 'state']}",
                 "Rank correlation vs current": round(spearmanr(cur, sc)[0], 3) if len(cur) > 1 and cur.nunique() > 1 and sc.nunique() > 1 else None,
                 "Top-10 overlap with current": len(base_top & set(sc.nlargest(10).index))})
    st.dataframe(pd.DataFrame(rows), width="stretch", hide_index=True)
    st.caption("Sensitivity is computed within your selected filters. A high rank correlation with a low top-10 overlap means the overall order is stable but the very top positions move with the weights.")

    with st.expander("Detailed table of the ranked scenarios"):
        cols = ["field_short", "qualification", "state", "score", "gross", "take_home", "pakw", "remaining", "band", "status"]
        st.dataframe(top[cols].rename(columns={"field_short": "Field", "qualification": "Qualification", "state": "State",
                                               "score": "Score", "gross": "Gross", "take_home": "Take-home", "pakw": "PAKW",
                                               "remaining": "Remaining", "band": "Band", "status": "Data warning"}).round(1),
                     width="stretch", hide_index=True)


# ==============================================================================================
# PAGE 5 - COST OF LIVING
# ==============================================================================================
def page_col():
    banner("Cost of Living: what a decent life costs, by state and district",
           "PAKW (Perbelanjaan Asas Kehidupan Wajar / Basic Expenditure of Decent Living), DOSM Cost of Living Indicators 2024, "
           "with district values derived from DOSM district indices.")
    dist = D["district"]
    states = sorted(dist.state.unique())
    sel = st.selectbox("State", states, index=states.index("Selangor") if "Selangor" in states else 0)
    d1 = dist[dist.state == sel].copy()
    pcol = "pakw_rm_derived_1p"
    d1 = d1.sort_values(pcol, ascending=False)
    state_p = S_FULL[S_FULL.state == sel].pakw.iloc[0]
    if not d1.empty:
        high, low = d1.iloc[0], d1.iloc[-1]
        insight("LOCATION MATTERS", f"{rm(high[pcol]-low[pcol])} monthly benchmark gap within {sel}",
                f"{high['district']} has the highest derived single-person PAKW ({rm(high[pcol])}); {low['district']} has the lowest ({rm(low[pcol])}). These are derived estimates, not surveyed district expenses.")
    q = st.selectbox("Qualification used for the take-home line (right chart)", QUALS, index=1, key="c_q")
    a, b = st.columns(2)
    with a:
        name_col = "district" if "district" in d1.columns else d1.columns[2]
        fig = px.bar(d1, x=pcol, y=name_col, orientation="h", title=f"District PAKW, 1 person - {sel}",
                     color=pcol, color_continuous_scale=SEQUENTIAL)
        fig.add_vline(x=state_p, line_dash="dash", line_color=CORAL, annotation_text=f"State PAKW {rm(state_p)}", annotation_position="top")
        fig.update_layout(yaxis=dict(autorange="reversed"), coloraxis_showscale=False)
        fig.update_xaxes(title="RM per month")
        fig.update_yaxes(title="")
        show(style_fig(fig, height=max(340, 22 * len(d1) + 100), legend=False))
        st.caption("DERIVED from DOSM state PAKW and district cost-of-living indices (not a direct DOSM district publication). "
                   "The district file covers 12 states; Perlis and the three federal territories are not in it.")
    with b:
        cs = D["col_state"]
        cs = cs[(cs.strata == "total") & (cs.household_size.isin(["1", "2", "3", "4"]))]
        pick = cs[cs.state.isin([sel, "Malaysia"])]
        g = S[(S.state == sel) & (S.qualification == q)]
        th = wmedian(g.take_home, g.weight)
        fig = px.bar(pick, x="household_size", y="pakw_rm", color="state", barmode="group",
                     color_discrete_map={sel: TEAL, "Malaysia": GREY}, title=f"PAKW by household size vs one graduate's take-home - {sel}")
        fig.add_hline(y=th, line_dash="dash", line_color=CORAL, annotation_text=f"Typical {q} take-home {rm(th)}", annotation_position="top left")
        fig.update_xaxes(title="Household size (persons)")
        fig.update_yaxes(title="RM per month")
        show(style_fig(fig, height=max(340, 22 * len(d1) + 100)))
        st.caption("PAKW is for the whole household, so one graduate's pay stops covering it once the household grows. "
                   "The dashboard's main comparison uses one-person PAKW; this is a scope limit, not a forecast.")
    with st.expander("District table"):
        st.dataframe(d1, width="stretch", hide_index=True)


# ==============================================================================================
# PAGE 6 - ABOUT THE DATA
# ==============================================================================================
def page_offer():
    banner("Job Offer Lab | Turn an offer into a decision",
           "Compare two real monthly gross salary offers against the same transparent decent-living benchmark methodology.")
    st.caption("User-entered hypothetical offers are not additional observed data. PAKW is the DOSM 2024 benchmark; district estimates are derived.")
    cs = D["col_state"]
    cs = cs[(cs.strata == "total") & (cs.household_size.astype(str).isin(["1", "2", "3", "4"]))]
    states = sorted(S_FULL.state.unique())
    household = st.selectbox("Household size (one graduate's salary compared with the whole household benchmark)", [1, 2, 3, 4])
    target = st.number_input("Desired monthly buffer (RM)", min_value=0, max_value=5000, value=500, step=50)
    results = []
    for i, col in enumerate(st.columns(2)):
        with col:
            st.markdown(f"### Offer {'AB'[i]}")
            state = st.selectbox("Work location", states, index=states.index("Selangor") if i == 0 else states.index("Johor"), key=f"offer_state_{i}")
            districts = D["district"][D["district"].state == state]
            district = st.selectbox("Cost benchmark", ["State benchmark"] + sorted(districts.district.unique()), key=f"offer_dist_{i}")
            gross = st.number_input("Monthly gross salary (RM)", 0, 30000, 3000 if i == 0 else 2800, 50, key=f"offer_pay_{i}")
            extra = st.number_input("Additional monthly costs not already in PAKW (RM)", 0, 10000, 0, 50, key=f"offer_extra_{i}")
            if district == "State benchmark":
                benchmark = float(cs[(cs.state == state) & (cs.household_size.astype(str) == str(household))].pakw_rm.iloc[0])
            else:
                benchmark = float(districts[districts.district == district][f"pakw_rm_derived_{household}p"].iloc[0])
            t = take_home(float(gross), include_lindung=lindung)
            net = t["take_home_rm"]
            remaining = net - benchmark - extra
            # Visual salary bridge: all displayed figures come from the existing calculation.
            steps = [("Gross salary", rm(gross)), ("Take-home", rm(net)),
                     ("Living + extra costs", rm(benchmark + extra)), ("Remaining", rm(remaining, True))]
            blocks = []
            for j, (label, value) in enumerate(steps):
                cls = "cw-step" if j < 3 else ("cw-step shortfall" if remaining < 0 else "cw-step final")
                blocks.append(f'<div class="{cls}" style="animation-delay:{j*.10}s"><small>{label}</small><strong>{value}</strong></div>')
            st.markdown('<div class="cw-flow">' + '<span class="cw-arrow" aria-hidden="true">›</span>'.join(blocks) + '</div>', unsafe_allow_html=True)
            st.metric("Monthly take-home (estimated)", rm(net))
            st.metric("After PAKW and additional costs", rm(remaining, True))
            st.caption(f"PAKW {rm(benchmark)} · additional costs {rm(extra)} · deductions {rm(t['total_deductions_rm'])}")
            coverage = min(1.0, max(0.0, net / max(benchmark + extra + target, 1)))
            st.caption(f"Coverage of living costs + buffer target: {coverage*100:.0f}% (capped at 100%)")
            st.progress(coverage)
            if remaining < 0:
                st.error(f"Shortfall: {rm(-remaining)} per month")
            elif remaining < target:
                st.warning(f"Below desired buffer by {rm(target-remaining)}")
            else:
                st.success("Meets your selected buffer")
            results.append({"Offer": "AB"[i], "State": state, "Benchmark": district, "Gross": gross,
                            "Take-home": net, "PAKW": benchmark, "Additional costs": extra, "Remaining": remaining,
                            "Buffer target": target, "Annual remaining": remaining*12})
    res = pd.DataFrame(results)
    winner = res.loc[res.Remaining.idxmax()]
    delta = abs(res.Remaining.iloc[0]-res.Remaining.iloc[1])
    st.markdown("### Your decision, at a glance")
    if delta >= 0.005:
        insight("MORE MONTHLY MONEY LEFT", f"Offer {winner.Offer} leaves {rm(delta)} more each month",
                f"That is {rm(delta*12)} more over 12 months if the inputs stay the same. A larger balance does not guarantee a better job.")
    else:
        insight("SAME ESTIMATED BALANCE","Both offers leave the same amount","Consider job security, commute, learning and other benefits.")
    diff = offer_difference(results[0], results[1])
    with st.expander("Why do these offers differ?", expanded=True):
        fig = go.Figure(go.Waterfall(x=diff["Factor"].tolist()+["A minus B remaining"], measure=["relative"]*4+["total"],
                        y=diff["Impact RM"].tolist()+[0], increasing=dict(marker_color=TEAL), decreasing=dict(marker_color=CORAL),
                        totals=dict(marker_color=NAVY), textposition="outside", texttemplate="%{text}",
                        text=[f"{v:+,.0f}" for v in diff["Impact RM"]]+[f"{diff['Impact RM'].sum():+,.0f}"]))
        fig.update_layout(title="How salary, deductions and costs explain the balance difference")
        fig.update_yaxes(title="RM per month (positive favours A, negative favours B)")
        show(style_fig(fig,height=350,legend=False))
        st.caption("The final total is Offer A remaining minus Offer B remaining; components reconcile to the actual calculated difference.")
    fig = px.bar(res, x="Offer", y="Remaining", color="Offer", text=res.Remaining.round(0).astype(int).astype(str),
                 color_discrete_map={"A": TEAL, "B": NAVY}, title="Remaining income after selected costs")
    fig.add_hline(y=target, line_dash="dash", annotation_text="Desired buffer")
    fig.add_hline(y=0, line_color=CORAL)
    show(style_fig(fig, height=320, legend=False))
    st.dataframe(res.round(2), width="stretch", hide_index=True)
    st.download_button("Download offer comparison (CSV)", res.to_csv(index=False), "careerworth_job_offers.csv", "text/csv")
    st.caption("Flat-rate EPF/PERKESO approximation; annualised YA2025 resident tax; LINDUNG follows sidebar setting. "
               "No bonus, employer benefits, other tax reliefs or additional household income included. "
               "Salary-basis and low-sample settings do not affect entered offers. "
               "Use for comparison only, not personalised financial advice.")


{"Overview": page_overview, "My Career": page_my_career, "Where to Work": page_where,
 "Compare & Decide": page_decide, "Cost of Living": page_col, "Job Offer Lab": page_offer}[page]()
