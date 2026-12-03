"""
Table-faithful employee deductions (used as a ROBUSTNESS CHECK against the flat-rate calculator in affordability.py).

Rules (each verified against an official worked example, see tests below):
- EPF (citizen < 60, 11%): wages up to RM5,000 are read from RM20 bands, wages RM5,000-20,000 from RM100 bands;
  contribution = 11% of the band's upper limit, rounded UP to the next ringgit.
  KWSP's own example: wages RM3,250 -> employee RM359.
- SOCSO invalidity (0.5%), EIS (0.2%), LINDUNG 24 Jam (0.75%, Phase 1): RM100 wage bands, rate x band mid-point,
  wage ceiling RM6,000.  PERKESO examples at RM3,000 wages: SOCSO RM14.75, LINDUNG RM22.15 (rounded up to 5 sen).
Income tax is the same annualised YA2025 resident calculation as affordability.py.
"""
import math
from affordability import RATES, annual_tax

def _up5(x):  # round up to the next 5 sen
    return math.ceil(round(x * 20, 6)) / 20

def epf_employee(wage):
    if wage > 20000:
        return wage * 0.11
    step = 20 if wage <= 5000 else 100
    return float(math.ceil(round(0.11 * (math.ceil(wage / step) * step), 6)))

def _perkeso(wage, rate):
    w = min(wage, RATES["perkeso_wage_ceiling"])
    mid = math.ceil(w / 100) * 100 - 50
    return _up5(rate * mid)

def take_home_tables(gross, include_lindung=True):
    epf = epf_employee(gross)
    socso, eis = _perkeso(gross, 0.005), _perkeso(gross, 0.002)
    lindung = _perkeso(gross, 0.0075) if include_lindung else 0.0
    r = RATES
    chargeable = max(0.0, 12 * gross - r["individual_relief"] - min(12 * epf, r["epf_relief_cap"])
                     - min(12 * (socso + eis), r["socso_eis_relief_cap"]))
    tax = annual_tax(chargeable)
    if chargeable <= r["rebate_threshold"]:
        tax = max(0.0, tax - r["rebate"])
    net = gross - epf - socso - eis - lindung - tax / 12
    return dict(epf_rm=epf, socso_rm=socso, eis_rm=eis, lindung24_rm=lindung, income_tax_rm=tax / 12, take_home_rm=net)

if __name__ == "__main__":
    assert epf_employee(3250) == 359, epf_employee(3250)             # KWSP worked example
    assert abs(_perkeso(3000, 0.005) - 14.75) < 1e-9                   # PERKESO: invalidity at RM3,000
    assert abs(_perkeso(3000, 0.0075) - 22.15) < 1e-9                  # PERKESO: LINDUNG 24 Jam at RM3,000
    print("official worked examples reproduced")
