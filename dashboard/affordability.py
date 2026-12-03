"""Salary estimation + take-home pay + affordability functions (CareerWorth methodology).
All rates are the rules in force for a Malaysian citizen employee under 60 as at Nov 2026; see data_methodology.md."""
import numpy as np, pandas as pd

RATES = dict(
    epf_employee=0.11,            # KWSP, citizen < 60 (EPF Act 1991, Third Schedule; % approximation of the band table)
    socso_employee=0.005,         # PERKESO Act 4 first category, employee share
    eis_employee=0.002,           # PERKESO Act 800, employee share
    lindung_employee=0.0075,      # SKBBK / LINDUNG 24 Jam from 1 Jun 2026; voluntary for locals since Jul 2026
    perkeso_wage_ceiling=6000.0,  # Act 4 & Act 800 ceiling since 1 Oct 2024
    individual_relief=9000.0, epf_relief_cap=4000.0, socso_eis_relief_cap=350.0,
    rebate=400.0, rebate_threshold=35000.0,
)
# Resident individual income tax bands (LHDN, YA 2025; MOF baseline for 2026 MTD). (upper bound of band, rate)
TAX_BANDS = [(5000,0.0),(20000,0.01),(35000,0.03),(50000,0.06),(70000,0.11),(100000,0.19),
             (400000,0.25),(600000,0.26),(2000000,0.28),(float("inf"),0.30)]

def grouped_quantile(bands, q):
    """bands: list of (lo, hi, share_pct) sorted; linear interpolation inside the band holding quantile q."""
    cum = 0.0
    for lo, hi, s in bands:
        if s > 0 and cum + s >= q * 100:
            if hi is None or (isinstance(hi, float) and np.isnan(hi)): return np.nan   # open top band
            lo_edge = 0.0 if lo == 0 else lo - 0.5          # class boundaries: RM1,001-1,500 -> 1000.5-1500.5
            hi_edge = hi + 0.5
            return lo_edge + (q * 100 - cum) / s * (hi_edge - lo_edge)
        cum += s
    return np.nan

def annual_tax(chargeable):
    tax, lower = 0.0, 0.0
    for upper, rate in TAX_BANDS:
        if chargeable > lower:
            tax += (min(chargeable, upper) - lower) * rate
        lower = upper
    return tax

def take_home(gross, include_lindung=True, r=RATES):
    """Monthly take-home pay from monthly gross salary (no bonus, no other reliefs, single-person household)."""
    capped = min(gross, r["perkeso_wage_ceiling"])
    epf = gross * r["epf_employee"]
    socso = capped * r["socso_employee"]
    eis = capped * r["eis_employee"]
    lindung = capped * r["lindung_employee"] if include_lindung else 0.0
    chargeable = max(0.0, 12*gross - r["individual_relief"] - min(12*epf, r["epf_relief_cap"])
                     - min(12*(socso+eis), r["socso_eis_relief_cap"]))
    tax = annual_tax(chargeable)
    if chargeable <= r["rebate_threshold"]: tax = max(0.0, tax - r["rebate"])
    tax_m = tax / 12
    net = gross - epf - socso - eis - lindung - tax_m
    return dict(epf_rm=epf, socso_rm=socso, eis_rm=eis, lindung24_rm=lindung, income_tax_rm=tax_m,
                total_deductions_rm=epf+socso+eis+lindung+tax_m, take_home_rm=net, annual_chargeable_income_rm=chargeable)

if __name__ == "__main__":
    for g in [1800, 2500, 3200, 4500, 6500]:
        t = take_home(g); print(g, {k: round(v, 2) for k, v in t.items()})
    # self-check against a published worked example: chargeable RM52,580 -> tax RM1,784 (YA 2025)
    print("tax(52,580) =", round(annual_tax(52580), 1), "(expected ~1,784)")
