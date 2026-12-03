CAREERWORTH MALAYSIA - MDIT 2026 GLOBAL CHALLENGE
Team: Error 404
Product: CareerWorth Malaysia - Elite Analytics Edition

START HERE
==========
1. Extract the entire ZIP into a local folder (do not run inside the ZIP).
2. Open Data Product.pdf for the static, six-page dashboard documentation.
3. To interact with the dashboard, follow the instructions below.

1. SOFTWARE AND REQUIREMENTS
============================
Python 3.12 recommended (Python 3.11+ required by the original package).
Verified installation in a clean Python 3.12 environment:
Streamlit 1.67.0, Plotly 7.2.0, pandas 3.0.6, NumPy 2.5.4,
SciPy 1.18.1 and scikit-learn 1.9.1 (requirements.txt).
A modern web browser is required.
Internet access is needed on first setup to download Python packages.
All analytical data are included in data/; no external data API or
additional dashboard plug-in is required. No hosted link is supplied.

2. OPEN THE WORKABLE DASHBOARD
=============================
Windows: double-click run_dashboard.bat.
macOS/Linux: open Terminal in the extracted folder and run:
    bash run_dashboard.sh

The launcher creates an isolated .venv, installs the pinned packages
and opens the Streamlit server. If setup fails, an error is displayed.
Manual setup (Windows):
    python -m venv .venv
    .venv\Scripts\python.exe -m pip install -r requirements.txt
    .venv\Scripts\python.exe -m streamlit run app.py
Manual setup (macOS/Linux):
    python3 -m venv .venv
    .venv/bin/python -m pip install -r requirements.txt
    .venv/bin/python -m streamlit run app.py
Open http://localhost:8501 if your browser does not open automatically.
To stop the app, press Ctrl+C in the terminal.

3. NAVIGATION AND INTERACTIVE FEATURES
======================================
Overview: headline affordability gap, official KPIs, sensitivity panel.
My Career: choose field and qualification; inspect employment, pay and
    MyCOL occupations. Published indicators are not affected by model settings.
Where to Work: select field/qualification, compare state map and ranking,
    pay waterfall, P25-P75 pay range, heatmap; export state comparison.
Compare & Decide: adjust employment/affordability/skilled-job weights
    (default 30/40/30), ranking filters, score attribution, robustness and
    clustering; export rankings.
Cost of Living: compare derived district benchmarks and household sizes.
Job Offer Lab: enter two salary offers, states or districts, household size,
    extra costs and monthly buffer; inspect take-home/remaining income,
    difference waterfall and export comparison.

Sidebar model controls: state-adjusted or national salary; LINDUNG 24 Jam
on/off; hide groups below 100 respondents. Job Offer Lab uses manual salary
inputs and the deduction toggle. Default: 432 displayed of 464 scenarios,
171 below benchmark (39.6% equal-weight; 27.1% respondent-weighted).
The score is decision support, not a prediction.

=====================================================================
4. DATA, SDG AND MALAYSIAN-DATA STATEMENT
=====================================================================
- MALAYSIAN OFFICIAL DATA USED (bonus marks): YES. All analytical datasets come from
  Malaysian government and official institutional publications: DOSM / OpenDOSM,
  the Ministry of Higher Education (MOHE) Graduate Tracer Study (SKPG 2024) and
  TalentCorp MyCOL. No fabricated, simulated or fictional data is used.
  The only external file is the map boundary file (open-source, MIT licence),
  used solely to draw the map; it is not used in any calculation.
- PAKW = Perbelanjaan Asas Kehidupan Wajar (Basic Expenditure of Decent Living),
  DOSM Cost of Living Indicators 2024. It is a benchmark, not a poverty line.
- SDG alignment: SDG 4 (Quality Education) and SDG 8 (Decent Work and Economic Growth).
- State boundaries: github.com/atifmustaffa/malaysia-geojson (MIT licence, see
  data/malaysia_states_LICENSE.txt). Used only to draw the map.

=====================================================================
5. LIMITATIONS, ASSUMPTIONS AND SPECIAL CONSIDERATIONS
=====================================================================
- Fresh-graduate pay by state is MODELLED: national fresh-graduate pay (MOHE SKPG 2024)
  multiplied by a state salary factor. It is an estimate built from official data,
  not a surveyed state salary. Take-home pay is calculated from gross pay with
  EPF, SOCSO, EIS, LINDUNG 24 Jam and income-tax rates (affordability.py; flat-rate approximation, see below).
- Deductions use FLAT rates: EPF 11%, SOCSO 0.5%, EIS 0.2%, LINDUNG 24 Jam 0.75%
  (PERKESO wage ceiling RM6,000), and annualised YA2025 resident income tax with
  standard reliefs. The official EPF and PERKESO schedules are band tables, so flat
  rates are an approximation. Check (validate_upgrade.py): using the band-table rules
  (deduction_tables.py, verified on official worked examples: EPF RM3,250 -> RM359;
  SOCSO RM3,000 -> RM14.75; LINDUNG RM3,000 -> RM22.15) changes take-home by at most
  RM3.63 and changes the deficit status of 0 of 464 scenarios.
- LINDUNG 24 Jam became voluntary for local employees on 8 July 2026 (opt-out window
  closed 31 August 2026; employees who did not opt out remain enrolled). It is included
  by default and can be switched off in the sidebar.
- The headline "27.1%" is the respondent-weighted share of the 464 MODELLED
  field x qualification x state scenarios whose take-home is below one-person PAKW
  (27.15% across all 464 scenarios; 27.1% with the 32 low-sample scenarios hidden,
  the default). It is a model estimate, not an official statistic and not the share
  of all Malaysian fresh graduates. Equal-weighting the scenarios gives about 40-42%.
- Remaining income = take-home minus PAKW (one-person, state level).
  Real households cost more (see the Cost of Living page).
- Employment, skilled-job and mismatch indicators are field-level only: they are the
  same for every qualification and state.
- Seven states carry a composition-effect caveat on their salary factor
  (hatched / amber in the charts).
  Compare & Decide section 4 re-ranks with (A) state-adjusted pay, (B) national pay and
  (C) caveat states excluded. The same states still lead under B because their living
  costs (PAKW) are lower, not because their salary factor is higher. Certificate x Education (n=19) and
  Certificate x Natural sciences (n=2) are low-sample and hidden by default.
- Career-score weights (default 30/40/30: employment, affordability, skilled-job share)
  are a judgement, not estimated from data. Mismatch remains descriptive only because
  it is almost the exact inverse of skilled-job share. Original model checks are retained for audit.
- Respondent weights come from the MOHE tracer-study sample, not the full graduate
  population, and are applied equally across states.
- Two underemployment series are shown and must not be mixed: graduates (DOSM Graduates
  Statistics, annual) and tertiary-educated workers (OpenDOSM LFS, quarterly).
- Online job ads are national only and are split at 2025 Q3 (coverage widened).
- The district PAKW file is derived from DOSM district indices and covers 12 states
  (not Perlis or the three federal territories).
- Data Product.pdf contains browser screenshots of the six-page dashboard supplied by the team,
  captured on 29 November 2026. The interactive app remains the primary product.
  Offer Lab inputs are illustrative user-entered examples, not observed job offers.
- Run python validate_upgrade.py to independently reproduce core calculations.
- The packaged validation scripts, syntax checks and Streamlit AppTest interactions
  were run on the extracted submission using the pinned packages. All six pages
  and the tested controls passed. See VALIDATION_RESULTS.txt. Full browser click-through
  and actual file download were not verified because the browser executable was unavailable.
- The interactive product is a Python/Streamlit application. Confirm organiser acceptance
  of this interactive format if not already approved.


6. VALIDATION AND FILES
=======================
Data Product.pdf       Actual dashboard screenshots (static documentation)
app.py                 Main interactive Streamlit application
theme.py               Dashboard design and theme
affordability.py       Estimated take-home and deduction calculations
deduction_tables.py    Deduction-table robustness comparison
insight_engine.py      Explainable score and offer difference functions
data/                  CSV datasets, GeoJSON and map licence
.streamlit/            Application configuration
requirements.txt       Python dependency versions
validate_upgrade.py    Data and arithmetic checks
validate_elite.py      Sensitivity and regression checks
VALIDATION_RESULTS.txt Observed validation outcomes and limitations

Once dependencies are installed, run:
    python validate_upgrade.py
    python validate_elite.py
For full judge-side review, open each page and operate the filters,
weights, chart hover, offer inputs and CSV downloads.
