"""
CareerWorth Malaysia - visual theme (presentation only; no data, calculation or analytical logic lives here).

One dark "midnight data-intelligence" theme, applied in three layers so that no Streamlit default can leak through:
  1. .streamlit/config.toml   -> base="dark" + explicit colours (drives canvas widgets such as st.dataframe).
  2. THEME_CSS (this file)    -> component-by-component selectors for text, inputs, placeholders, selects, dropdown
                                 menus, alerts, KPI cards, buttons, tables, expanders, tabs, sidebar, charts, nav.
  3. style_fig() in app.py    -> Plotly charts use transparent backgrounds + light text so they sit on the glass panels.

Contrast rule used everywhere: light text (#EAF0FF / #B4C0DC / #93A1C4) on dark surfaces (#070B1F ... #16224D).
Every pair is checked by check_contrast() at the bottom of this file (run: python theme.py).
"""
from urllib.parse import quote

# ----------------------------------------------------------------------------------------------
# Palette
# ----------------------------------------------------------------------------------------------
BG, BG2, SURFACE, SURFACE2 = "#070B1F", "#0C1433", "#101A3E", "#16224D"
TEXT, TEXT2, MUTED = "#EAF0FF", "#B4C0DC", "#93A1C4"
TEAL, CORAL, AMBER, VIOLET, INDIGO = "#2DD4BF", "#FF6B57", "#FBBF4D", "#8B7CFF", "#8C9CFF"
GREY = "#8E9BB5"
FONT = "Inter, 'Segoe UI Variable Display', 'Segoe UI', 'SF Pro Display', system-ui, Helvetica, Arial, sans-serif"

# Legacy token names used throughout app.py (kept so chart code is unchanged). On the dark theme the old
# "navy" series colour must be LIGHT to stay visible, so NAVY now maps to a light indigo.
NAVY, INK = INDIGO, TEXT
DIVERGING = [[0.0, CORAL], [0.5, "#26335F"], [1.0, TEAL]]          # deficit (coral) <- 0 -> surplus (teal)
SEQUENTIAL = [[0, "#27406B"], [1, "#5EEAD4"]]                       # low cost -> high cost on dark background
GRID, AXIS = "rgba(148,163,255,.13)", "rgba(148,163,255,.32)"


def _svg(s: str) -> str:
    return "url(\"data:image/svg+xml;utf8," + quote(s) + "\")"


# subtle dot-grid (data-matrix feel) used on the page background
_DOTS = _svg('<svg xmlns="http://www.w3.org/2000/svg" width="30" height="30"><circle cx="1.5" cy="1.5" r="1" fill="#94A3FF" fill-opacity=".13"/></svg>')

# abstract "network + rising line chart" artwork used inside the hero banner
_HERO_ART = _svg(
    '<svg xmlns="http://www.w3.org/2000/svg" width="560" height="220" viewBox="0 0 560 220" fill="none">'
    '<g stroke="#2DD4BF" stroke-opacity=".35" stroke-width="1.2">'
    '<path d="M20 180 L110 140 L190 156 L280 96 L360 112 L450 52 L540 30"/>'
    '<path d="M110 140 L150 80 L280 96 M360 112 L400 170 L450 52" stroke="#8B7CFF" stroke-opacity=".35"/></g>'
    '<g fill="#2DD4BF"><circle cx="20" cy="180" r="3.5"/><circle cx="110" cy="140" r="3.5"/><circle cx="190" cy="156" r="3.5"/>'
    '<circle cx="280" cy="96" r="4.5"/><circle cx="360" cy="112" r="3.5"/><circle cx="450" cy="52" r="4.5"/><circle cx="540" cy="30" r="5"/></g>'
    '<g fill="#8B7CFF" fill-opacity=".9"><circle cx="150" cy="80" r="3"/><circle cx="400" cy="170" r="3"/></g>'
    '<g fill="#94A3FF" fill-opacity=".22"><rect x="60" y="196" width="14" height="14" rx="3"/><rect x="84" y="186" width="14" height="24" rx="3"/>'
    '<rect x="108" y="176" width="14" height="34" rx="3"/><rect x="132" y="190" width="14" height="20" rx="3"/>'
    '<rect x="156" y="170" width="14" height="40" rx="3"/><rect x="180" y="160" width="14" height="50" rx="3"/></g></svg>')

# ----------------------------------------------------------------------------------------------
# CSS  (plain string, NOT an f-string, so braces are literal)
# ----------------------------------------------------------------------------------------------
_CSS = r"""
:root{
  --bg:__BG__; --bg2:__BG2__; --surface:__SURFACE__; --surface2:__SURFACE2__;
  --text:__TEXT__; --text2:__TEXT2__; --muted:__MUTED__;
  --teal:__TEAL__; --coral:__CORAL__; --amber:__AMBER__; --violet:__VIOLET__; --indigo:__INDIGO__;
  --line:rgba(148,163,255,.18); --line2:rgba(148,163,255,.30);
  --glass:linear-gradient(145deg,rgba(30,42,94,.62),rgba(14,22,52,.58));
  --input:#0E1738; --shadow:0 10px 30px rgba(2,6,23,.45);
}
html, body, .stApp, button, input, textarea, select, [data-baseweb]{ font-family:__FONT__; }
html{ color-scheme:dark; }

/* ============ 1. PAGE BACKGROUND ============ */
body .stApp, body [data-testid="stAppViewContainer"]{
  background:
    radial-gradient(1100px 560px at 6% -8%, rgba(99,102,241,.30), transparent 62%),
    radial-gradient(900px 520px at 102% 2%, rgba(45,212,191,.15), transparent 58%),
    radial-gradient(900px 700px at 72% 112%, rgba(168,85,247,.20), transparent 62%),
    __DOTS__,
    linear-gradient(180deg,#070B1F 0%,#0A1030 52%,#080C24 100%) !important;
  background-attachment: fixed !important;
  color:var(--text);
}
[data-testid="stMain"], [data-testid="stMainBlockContainer"], section.main, .main{ background:transparent !important; }
[data-testid="stHeader"]{ background:transparent !important; }
[data-testid="stDecoration"], [data-testid="stAppDeployButton"], .stDeployButton{ display:none !important; }
[data-testid="stToolbar"] button, [data-testid="stToolbar"] svg, [data-testid="stHeader"] button{ color:var(--text2) !important; }
.block-container{ padding-top:1.5rem; padding-bottom:2.5rem; max-width:1440px; }
hr{ border:none !important; height:1px; background:linear-gradient(90deg,transparent,var(--line2),transparent) !important; margin:1rem 0; }
::-webkit-scrollbar{ width:10px; height:10px; } ::-webkit-scrollbar-track{ background:#0A1030; }
::-webkit-scrollbar-thumb{ background:#2A3770; border-radius:8px; } ::-webkit-scrollbar-thumb:hover{ background:#3B4A94; }

/* ============ 2. TEXT ============ */
.stApp, .stMarkdown, [data-testid="stMarkdownContainer"], [data-testid="stMarkdownContainer"] p,
[data-testid="stMarkdownContainer"] li, [data-testid="stMarkdownContainer"] span{ color:var(--text); }
[data-testid="stMarkdownContainer"] p, [data-testid="stMarkdownContainer"] li{ line-height:1.6; }
[data-testid="stMarkdownContainer"] strong{ color:#FFFFFF; font-weight:650; }
[data-testid="stMarkdownContainer"] em{ color:var(--text2); }
[data-testid="stMarkdownContainer"] a, .stApp a{ color:var(--teal) !important; text-decoration:none; border-bottom:1px solid rgba(45,212,191,.35); }
[data-testid="stMarkdownContainer"] a:hover{ border-bottom-color:var(--teal); }
[data-testid="stMarkdownContainer"] code{ background:#1A2658; color:#C7D2FF; border-radius:5px; padding:1px 6px; }
h1, h2, h3, h4, h5, h6, [data-testid="stHeading"] *{ color:#FFFFFF !important; letter-spacing:-.012em; }
h3{ font-weight:700; margin-top:.4rem; }
h5, [data-testid="stMarkdownContainer"] h5{ font-size:1.02rem !important; font-weight:650 !important; color:var(--text) !important;
  padding-left:12px; border-left:3px solid var(--teal); margin:1.1rem 0 .55rem 0; letter-spacing:.01em; }
[data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] *, .stCaption{ color:var(--muted) !important; font-size:.82rem; line-height:1.5; }
label, [data-testid="stWidgetLabel"], [data-testid="stWidgetLabel"] p, [data-testid="stWidgetLabel"] span{ color:var(--text2) !important; font-weight:550; }
[data-testid="stTooltipIcon"] svg, [data-testid="stTooltipHoverTarget"] svg{ color:var(--muted) !important; fill:var(--muted) !important; }

/* ============ 3. HERO BANNER ============ */
.banner{ position:relative; overflow:hidden; border-radius:20px; padding:28px 34px 28px 34px; margin-bottom:18px;
  background:__HERO_ART__ no-repeat right 18px center / 520px auto,
             linear-gradient(118deg,#111C4A 0%,#2A1B6B 48%,#0E5560 100%);
  border:1px solid rgba(148,163,255,.28);
  box-shadow:0 18px 44px rgba(3,7,28,.55), inset 0 1px 0 rgba(255,255,255,.10), 0 0 60px rgba(99,102,241,.14); }
.banner .eyebrow{ display:inline-block; font-size:.70rem; font-weight:700; letter-spacing:.16em; color:#A7F3E8;
  background:rgba(45,212,191,.12); border:1px solid rgba(45,212,191,.35); padding:3px 10px; border-radius:999px; margin-bottom:12px; }
.banner h1{ color:#FFFFFF !important; font-size:1.72rem; line-height:1.22; margin:0; padding:0; max-width:880px; font-weight:750; }
.banner p{ color:#D3DCF2 !important; margin:10px 0 0 0; font-size:.94rem; line-height:1.55; max-width:860px; }

/* ============ 4. KPI CARDS (glass) ============ */
.kpi{ position:relative; background:var(--glass); backdrop-filter:blur(12px); -webkit-backdrop-filter:blur(12px);
  border:1px solid var(--line); border-left:4px solid var(--teal); border-radius:14px; padding:16px 18px; height:100%; min-height:126px;
  box-shadow:var(--shadow), inset 0 1px 0 rgba(255,255,255,.06); transition:transform .15s ease, border-color .15s ease; }
.kpi:hover{ transform:translateY(-2px); border-color:var(--line2); }
.kpi.warn{ border-left-color:var(--coral); } .kpi.amber{ border-left-color:var(--amber); }
.kpi .v{ font-size:1.95rem; font-weight:750; color:#FFFFFF; line-height:1.15; letter-spacing:-.02em; text-shadow:0 0 22px rgba(45,212,191,.25); }
.kpi.warn .v{ text-shadow:0 0 22px rgba(255,107,87,.30); } .kpi.amber .v{ text-shadow:0 0 22px rgba(251,191,77,.28); }
.kpi .l{ font-size:.85rem; font-weight:620; color:var(--text); margin-top:4px; line-height:1.35; }
.kpi .s{ font-size:.80rem; color:var(--muted); margin-top:5px; line-height:1.4; }
.tag{ display:inline-block; font-size:.68rem; font-weight:700; padding:2px 9px; border-radius:20px; margin-right:8px; letter-spacing:.05em; }
.tag.off{ background:rgba(45,212,191,.14); color:#7FF0DF; border:1px solid rgba(45,212,191,.40); }
.tag.est{ background:rgba(251,191,77,.14); color:#FFD27A; border:1px solid rgba(251,191,77,.40); }
.srcnote{ font-size:.80rem; color:var(--muted); }

/* ============ 5. SIDEBAR ============ */
[data-testid="stSidebar"]{ background:linear-gradient(185deg,#0C1336 0%,#0A1030 55%,#0B1A3A 100%) !important;
  border-right:1px solid var(--line); box-shadow:6px 0 30px rgba(2,6,23,.35); }
[data-testid="stSidebar"] *{ color:var(--text); }
[data-testid="stSidebar"] [data-testid="stCaptionContainer"] *, [data-testid="stSidebar"] .stCaption{ color:var(--muted) !important; }
[data-testid="stSidebar"] [data-testid="stWidgetLabel"] *, [data-testid="stSidebar"] label{ color:var(--text2) !important; }
[data-testid="stSidebar"] [data-testid="stSidebarHeader"], [data-testid="stSidebarCollapseButton"] button{ background:transparent !important; }
.brand{ display:flex; align-items:center; gap:12px; padding:6px 2px 2px 2px; }
.brand .mark{ width:40px; height:40px; border-radius:12px; display:flex; align-items:center; justify-content:center; flex:none;
  background:linear-gradient(135deg,#6366F1,#2DD4BF); box-shadow:0 6px 18px rgba(99,102,241,.45); }
.brand .mark svg{ width:24px; height:24px; }
.brand .name{ font-size:1.12rem; font-weight:760; color:#FFFFFF; line-height:1.1; letter-spacing:-.01em; }
.brand .name span{ color:var(--teal); }
.brand .tagline{ font-size:.60rem; font-weight:650; letter-spacing:.08em; color:var(--muted); margin-top:3px; white-space:nowrap; }
.navlabel{ font-size:.68rem; font-weight:700; letter-spacing:.16em; color:var(--muted); margin:14px 0 2px 2px; }
/* navigation + radio pills */
[data-testid="stSidebar"] [role="radiogroup"]{ gap:4px; }
[data-testid="stSidebar"] [role="radiogroup"] label{ padding:8px 12px; border-radius:10px; border:1px solid transparent; transition:background .12s ease, border-color .12s ease; width:100%; }
[data-testid="stSidebar"] [role="radiogroup"] label:hover{ background:rgba(99,102,241,.14); border-color:var(--line); }
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked){ background:linear-gradient(100deg,rgba(99,102,241,.34),rgba(45,212,191,.16)); border-color:rgba(148,163,255,.45); box-shadow:0 0 18px rgba(99,102,241,.22); }
[data-testid="stSidebar"] [role="radiogroup"] label p{ color:var(--text) !important; font-weight:560; }
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) p{ color:#FFFFFF !important; font-weight:700; }

/* ============ 6. INPUTS, PLACEHOLDERS, SELECTS, DROPDOWNS ============ */
[data-baseweb="input"], [data-baseweb="base-input"], [data-baseweb="textarea"], [data-baseweb="select"] > div,
[data-testid="stNumberInput"] > div > div, [data-testid="stTextInput"] > div > div{
  background:var(--input) !important; border:1px solid var(--line) !important; border-radius:10px !important; color:var(--text) !important; }
[data-baseweb="input"]:focus-within, [data-baseweb="select"] > div:focus-within, [data-baseweb="textarea"]:focus-within{ border-color:var(--teal) !important; box-shadow:0 0 0 3px rgba(45,212,191,.18) !important; }
input, textarea, [data-baseweb="input"] input, [data-baseweb="select"] input{ background:transparent !important; color:var(--text) !important; -webkit-text-fill-color:var(--text) !important; caret-color:var(--teal); }
input::placeholder, textarea::placeholder, [data-baseweb="select"] input::placeholder{ color:#8392B8 !important; -webkit-text-fill-color:#8392B8 !important; opacity:1 !important; }
[data-baseweb="select"] *, [data-baseweb="select"] [data-baseweb="tag"] *{ color:var(--text) !important; }
[data-baseweb="select"] svg, [data-baseweb="input"] svg{ fill:var(--text2) !important; color:var(--text2) !important; }
[data-testid="stNumberInput"] button{ background:var(--surface2) !important; border:1px solid var(--line) !important; color:var(--text) !important; }
[data-testid="stNumberInput"] button:hover{ background:#22306B !important; border-color:var(--teal) !important; }
[data-testid="stNumberInput"] button svg{ fill:var(--text) !important; }
[data-baseweb="tag"]{ background:linear-gradient(100deg,#2A3A86,#1E6C78) !important; border-radius:8px !important; }
[data-baseweb="tag"] span, [data-baseweb="tag"] svg{ color:#FFFFFF !important; fill:#FFFFFF !important; }
/* dropdown menus are rendered in a portal at <body> level, so these selectors are global on purpose */
[data-baseweb="popover"], [data-baseweb="popover"] > div, [data-baseweb="menu"], [data-baseweb="menu"] ul, ul[role="listbox"],
div[role="listbox"]{ background:var(--surface) !important; color:var(--text) !important; border-radius:12px !important; }
[data-baseweb="popover"] > div{ border:1px solid var(--line2) !important; box-shadow:0 18px 40px rgba(2,6,23,.65) !important; }
li[role="option"], [data-baseweb="menu"] li, [data-baseweb="menu"] li *{ background:transparent !important; color:var(--text) !important; }
li[role="option"]:hover, li[role="option"][aria-selected="true"], [data-baseweb="menu"] li:hover{ background:rgba(99,102,241,.30) !important; }
[data-baseweb="tooltip"], [data-baseweb="tooltip"] > div, [data-testid="stTooltipContent"]{ background:#1B2750 !important; color:var(--text) !important; border:1px solid var(--line2); border-radius:10px; }
[data-baseweb="tooltip"] *, [data-testid="stTooltipContent"] *{ color:var(--text) !important; }
/* sliders / toggles / checkboxes */
[data-testid="stSlider"] [data-testid="stThumbValue"], [data-testid="stSliderThumbValue"]{ color:var(--teal) !important; font-weight:700; }
[data-testid="stTickBarMin"], [data-testid="stTickBarMax"], [data-testid="stSliderTickBarMin"], [data-testid="stSliderTickBarMax"]{ color:var(--muted) !important; }
[data-testid="stSlider"] [role="slider"]{ background:var(--teal) !important; box-shadow:0 0 0 4px rgba(45,212,191,.22) !important; }
[data-testid="stCheckbox"] label, [data-testid="stCheckbox"] label *{ color:var(--text) !important; }

/* ============ 7. ALERTS / INFO / WARNING / PANELS ============ */
[data-testid="stAlert"], [data-testid="stAlert"] > div, [data-testid="stAlert"] [data-baseweb="notification"]{
  background:linear-gradient(120deg,rgba(35,50,110,.55),rgba(16,26,62,.80)) !important; border:1px solid var(--line) !important;
  border-left:4px solid var(--indigo) !important; border-radius:12px !important; color:var(--text) !important; box-shadow:var(--shadow); }
[data-testid="stAlert"] *{ color:var(--text) !important; }
[data-testid="stAlert"] svg{ fill:currentColor; }
[data-testid="stAlert"]:has([data-testid="stAlertContentInfo"]), [data-testid="stAlert"]:has([data-testid="stAlertContentInfo"]) > div{ border-left-color:var(--indigo) !important; }
[data-testid="stAlert"]:has([data-testid="stAlertContentSuccess"]), [data-testid="stAlert"]:has([data-testid="stAlertContentSuccess"]) > div{
  border-left-color:var(--teal) !important; background:linear-gradient(120deg,rgba(18,94,92,.50),rgba(14,28,58,.82)) !important; }
[data-testid="stAlert"]:has([data-testid="stAlertContentWarning"]), [data-testid="stAlert"]:has([data-testid="stAlertContentWarning"]) > div{
  border-left-color:var(--amber) !important; background:linear-gradient(120deg,rgba(120,84,12,.46),rgba(24,26,52,.82)) !important; }
[data-testid="stAlert"]:has([data-testid="stAlertContentError"]), [data-testid="stAlert"]:has([data-testid="stAlertContentError"]) > div{
  border-left-color:var(--coral) !important; background:linear-gradient(120deg,rgba(130,38,32,.50),rgba(24,22,50,.82)) !important; }

/* ============ 8. BUTTONS ============ */
[data-testid^="stBaseButton"], .stButton button, .stDownloadButton button, [data-testid="stDownloadButton"] button{
  background:linear-gradient(135deg,#243275,#1B5B6E) !important; color:#FFFFFF !important; border:1px solid rgba(148,163,255,.40) !important;
  border-radius:10px !important; font-weight:620 !important; box-shadow:0 6px 16px rgba(2,6,23,.40); transition:all .14s ease; }
[data-testid^="stBaseButton"] *, .stButton button *, .stDownloadButton button *{ color:#FFFFFF !important; }
[data-testid^="stBaseButton"]:hover, .stButton button:hover, .stDownloadButton button:hover{
  border-color:var(--teal) !important; box-shadow:0 0 0 3px rgba(45,212,191,.20), 0 8px 20px rgba(2,6,23,.45); transform:translateY(-1px); }
[data-testid="stElementToolbar"], [data-testid="stElementToolbar"] button{ background:var(--surface2) !important; border-radius:8px; }
[data-testid="stElementToolbar"] button, [data-testid="stElementToolbar"] svg{ color:var(--text2) !important; fill:var(--text2) !important; border:none !important; box-shadow:none !important; }

/* ============ 9. TABLES / DATAFRAMES ============ */
[data-testid="stDataFrame"], [data-testid="stTable"]{ border:1px solid var(--line); border-radius:14px; overflow:hidden; background:var(--surface); box-shadow:var(--shadow); }
[data-testid="stDataFrame"] > div, [data-testid="stDataFrameResizable"]{ background:var(--surface) !important; }
table{ color:var(--text); background:var(--surface); border-collapse:collapse; } th{ background:var(--surface2) !important; color:#FFFFFF !important; }
td{ color:var(--text) !important; border-color:var(--line) !important; }

/* ============ 10. EXPANDERS / TABS ============ */
[data-testid="stExpander"]{ background:var(--glass); border:1px solid var(--line) !important; border-radius:14px !important; box-shadow:var(--shadow); overflow:hidden; }
[data-testid="stExpander"] details, [data-testid="stExpander"] details > div{ background:transparent !important; color:var(--text) !important; border:none !important; }
[data-testid="stExpander"] summary{ background:rgba(99,102,241,.10) !important; color:var(--text) !important; font-weight:620; padding:.65rem 1rem; }
[data-testid="stExpander"] summary:hover{ background:rgba(99,102,241,.20) !important; }
[data-testid="stExpander"] summary *{ color:var(--text) !important; } [data-testid="stExpander"] summary svg{ fill:var(--text2) !important; }
[data-testid="stExpander"] [data-testid="stExpanderDetails"]{ padding:.4rem 1rem 1rem 1rem; }
[data-baseweb="tab-list"]{ background:rgba(16,26,62,.65) !important; border-radius:12px; padding:4px; gap:4px; border:1px solid var(--line); }
[data-baseweb="tab"]{ background:transparent !important; color:var(--text2) !important; border-radius:9px !important; font-weight:600; }
[data-baseweb="tab"][aria-selected="true"]{ background:linear-gradient(100deg,rgba(99,102,241,.45),rgba(45,212,191,.22)) !important; color:#FFFFFF !important; }
[data-baseweb="tab-highlight"], [data-baseweb="tab-border"]{ background:transparent !important; }

/* ============ 11. METRICS / PROGRESS ============ */
[data-testid="stMetric"]{ background:var(--glass); border:1px solid var(--line); border-radius:14px; padding:14px 16px; box-shadow:var(--shadow); }
[data-testid="stMetricLabel"], [data-testid="stMetricLabel"] *{ color:var(--text2) !important; font-weight:600; }
[data-testid="stMetricValue"], [data-testid="stMetricValue"] *{ color:#FFFFFF !important; font-weight:740; }
[data-testid="stMetricDelta"], [data-testid="stMetricDelta"] *{ color:var(--teal) !important; }
[data-testid="stProgress"] [role="progressbar"]{ background:#1A2658 !important; border-radius:8px; }
[data-testid="stProgress"] [role="progressbar"] > div{ background:linear-gradient(90deg,#6366F1,#2DD4BF) !important; border-radius:8px; }
[data-testid="stStatusWidget"], [data-testid="stStatusWidget"] *{ color:var(--text2) !important; }

/* ============ 12. CHART CONTAINERS ============ */
[data-testid="stPlotlyChart"]{ background:var(--glass); backdrop-filter:blur(10px); -webkit-backdrop-filter:blur(10px); border:1px solid var(--line);
  border-radius:16px; padding:10px 8px 4px 8px; box-shadow:var(--shadow), inset 0 1px 0 rgba(255,255,255,.05); }
.js-plotly-plot .modebar-btn path{ fill:var(--muted) !important; } .js-plotly-plot .modebar-btn:hover path{ fill:var(--teal) !important; }
.js-plotly-plot .modebar{ background:transparent !important; }
.js-plotly-plot .plotly .main-svg{ background:transparent !important; }
/* every iframe / generic element container keeps the dark surface instead of a default white box */
[data-testid="stVerticalBlockBorderWrapper"]{ border-color:var(--line) !important; border-radius:14px; }
[data-testid="stCode"], pre{ background:var(--surface) !important; color:var(--text) !important; border:1px solid var(--line); border-radius:12px; }
"""


def _build_css() -> str:
    repl = {"__BG__": BG, "__BG2__": BG2, "__SURFACE__": SURFACE, "__SURFACE2__": SURFACE2, "__TEXT__": TEXT, "__TEXT2__": TEXT2,
            "__MUTED__": MUTED, "__TEAL__": TEAL, "__CORAL__": CORAL, "__AMBER__": AMBER, "__VIOLET__": VIOLET, "__INDIGO__": INDIGO,
            "__FONT__": FONT, "__DOTS__": _DOTS, "__HERO_ART__": _HERO_ART}
    css = _CSS
    for k, v in repl.items():
        css = css.replace(k, v)
    return css


THEME_CSS = _build_css()

BRAND_HTML = (
    '<div class="brand"><div class="mark"><svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2.2" stroke-linecap="round" '
    'stroke-linejoin="round"><path d="M3 17l6-6 4 4 8-9"/><path d="M15 6h6v6"/></svg></div>'
    '<div><div class="name">Career<span>Worth</span> Malaysia</div><div class="tagline">KNOW YOUR PAY · KNOW YOUR OPTIONS</div></div></div>'
    '<div class="navlabel">NAVIGATE</div>')


def apply_theme(st) -> None:
    """Inject the theme. Must be called once, right after st.set_page_config()."""
    st.markdown(f"<style>{THEME_CSS}</style>", unsafe_allow_html=True)


# ----------------------------------------------------------------------------------------------
# Contrast self-check (WCAG 2.x relative-luminance ratio). Run:  python theme.py
# ----------------------------------------------------------------------------------------------
def _lum(h: str) -> float:
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    c = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]


def contrast(fg: str, bg: str) -> float:
    a, b = sorted((_lum(fg), _lum(bg)), reverse=True)
    return (a + 0.05) / (b + 0.05)


def check_contrast(min_ratio: float = 4.5) -> list:
    pairs = [
        ("body text on page", TEXT, BG), ("body text on panel", TEXT, SURFACE), ("body text on raised panel", TEXT, SURFACE2),
        ("secondary text on page", TEXT2, BG), ("secondary text on panel", TEXT2, SURFACE), ("muted caption on page", MUTED, BG),
        ("muted caption on panel", MUTED, SURFACE), ("input text on input bg", TEXT, "#0E1738"), ("placeholder on input bg", "#8392B8", "#0E1738"),
        ("KPI value on KPI glass (darkest)", "#FFFFFF", "#1E2A5E"), ("KPI sub-text on KPI glass (lightest)", MUTED, "#1E2A5E"),
        ("tag 'official' on its fill", "#7FF0DF", "#0F2B45"), ("tag 'estimate' on its fill", "#FFD27A", "#2A2B44"),
        ("hero subtitle on hero (lightest stop)", "#D3DCF2", "#2A1B6B"), ("hero eyebrow on hero", "#A7F3E8", "#111C4A"),
        ("button text on button (lightest stop)", "#FFFFFF", "#1B5B6E"), ("selected multiselect tag", "#FFFFFF", "#1E6C78"),
        ("link teal on page", TEAL, BG), ("chart: coral series on page", CORAL, BG), ("chart: amber series on page", AMBER, BG),
        ("chart: indigo series on page", INDIGO, BG), ("chart: grey series on page", GREY, BG), ("dropdown option on menu", TEXT, SURFACE),
    ]
    return [(n, fg, bg, round(contrast(fg, bg), 2), contrast(fg, bg) >= min_ratio) for n, fg, bg in pairs]


if __name__ == "__main__":
    rows = check_contrast()
    for n, fg, bg, r, ok in rows:
        print(f"{'PASS' if ok else 'FAIL'}  {r:5.2f}:1  {n}  ({fg} on {bg})")
    raise SystemExit(0 if all(r[-1] for r in rows) else 1)

# MOTION EDITION: presentation-only enhancements, native CSS, no CDN or JS.
MOTION_CSS = r"""
@keyframes cw-enter { from { opacity:0; transform:translateY(14px); } to { opacity:1; transform:translateY(0); } }
@keyframes cw-orbit { 0%,100% { background-position:0% 50%; } 50% { background-position:100% 50%; } }
@keyframes cw-trace { from { stroke-dashoffset:480; } to { stroke-dashoffset:0; } }
@keyframes cw-sweep { from { transform:translateX(-120%); } to { transform:translateX(420%); } }
@keyframes cw-expand { from { clip-path:inset(0 100% 0 0); opacity:.35; } to { clip-path:inset(0 0 0 0); opacity:1; } }
@keyframes cw-rise { from { opacity:0; transform:translateY(8px); } to { opacity:1; transform:translateY(0); } }
.banner { isolation:isolate; min-height:190px; display:flex; flex-direction:column; justify-content:center;
  background:linear-gradient(115deg,#16234f 0%,#30216c 55%,#07565c 100%); 
  background-size:180% 180%; border-radius:24px; padding:28px 34px; animation:cw-enter .6s ease-out both,cw-orbit 14s ease-in-out infinite; }
.banner::before { content:""; position:absolute; inset:0; z-index:-1; pointer-events:none;
  background:radial-gradient(ellipse at 86% 10%,rgba(45,212,191,.23),transparent 42%),radial-gradient(ellipse at 20% 90%,rgba(139,124,255,.25),transparent 46%); }
.banner h1 { font-size:clamp(1.55rem,2.7vw,2.4rem); font-weight:820; max-width:75%; letter-spacing:-.04em; }
.banner p { max-width:75%; }
.banner .eyebrow { align-self:flex-start; }
.cw-trace { position:absolute; right:2%; top:15%; width:24%; height:70%; opacity:.72; pointer-events:none; }
.cw-trace .path { stroke-dasharray:480; stroke-dashoffset:0; animation:cw-trace 1.6s .2s cubic-bezier(.18,.7,.25,1) both; }
.kpi { overflow:hidden; min-height:145px; border-radius:18px; border-left-width:3px; background:linear-gradient(140deg,#1B2856,#101A38);
  animation:cw-enter .5s cubic-bezier(.18,.8,.2,1) backwards; transition:transform .25s ease,box-shadow .25s ease,border-color .25s ease; }
.kpi:hover { transform:translateY(-5px); box-shadow:0 15px 36px #0007,0 0 25px #2dd4bf22; }
.kpi::after { content:""; position:absolute; height:1px; width:32%; top:0; left:0; background:linear-gradient(90deg,transparent,#a3ffe7,transparent);
  animation:cw-sweep 1.4s .15s ease-out both; pointer-events:none; }
.kpi .v { font-size:clamp(1.4rem,2.1vw,2.3rem); font-variant-numeric:tabular-nums; line-height:1.15; overflow-wrap:anywhere; animation:cw-rise .6s .12s both; }
.kpi .l { font-size:.88rem; font-weight:700; }
[data-testid="stColumn"]:nth-child(2) .kpi { animation-delay:.07s; }
[data-testid="stColumn"]:nth-child(3) .kpi { animation-delay:.14s; }
[data-testid="stColumn"]:nth-child(4) .kpi { animation-delay:.21s; }
[data-testid="stColumn"]:nth-child(5) .kpi { animation-delay:.28s; }
[data-testid="stPlotlyChart"] { animation:cw-enter .65s .08s both; }
[data-testid="stPlotlyChart"] .cartesianlayer, [data-testid="stPlotlyChart"] .pielayer { animation:cw-expand .85s .12s cubic-bezier(.18,.7,.25,1) both; }
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) { border-left:3px solid #2DD4BF; background:linear-gradient(100deg,#303268,#14434c); }
[data-testid="stSidebar"] [role="radiogroup"] label { transition:background .2s,border-color .2s,transform .2s; }
[data-testid="stSidebar"] [role="radiogroup"] label:hover { transform:translateX(3px); }
[data-testid="stMetric"] { padding:12px 16px; border:1px solid #425486; background:linear-gradient(135deg,#1b2856,#101a38); border-radius:14px; animation:cw-enter .48s both; }
[data-testid="stProgress"] [role="progressbar"] > div { animation:cw-expand .8s ease both; }
.cw-flow { display:flex; flex-wrap:wrap; align-items:center; gap:8px; padding:14px 0 7px; }
.cw-step { flex:1; min-width:116px; background:#131f43; border:1px solid #435584; border-radius:13px; padding:12px; animation:cw-enter .5s both; }
.cw-step strong { display:block; font-size:1.12rem; color:#fff; }
.cw-step small { display:block; margin-bottom:5px; color:#C6D2EC; font-size:.75rem; }
.cw-arrow { color:#9BF4E5; font-size:1.35rem; }
.cw-step.final { border:1px solid #2DD4BF; background:#11383c; }
.cw-step.shortfall { border-color:#FF6B57; background:#3b2438; }
@media(max-width:850px){ .banner h1,.banner p {max-width:100%;} .cw-trace{display:none;} .banner {padding:22px;} .kpi{min-height:125px;} }
@media(prefers-reduced-motion:reduce){ .banner,.kpi,.kpi .v,.kpi::after,.cw-trace .path,[data-testid="stMetric"],[data-testid="stPlotlyChart"],[data-testid="stPlotlyChart"] .cartesianlayer,[data-testid="stPlotlyChart"] .pielayer,[data-testid="stProgress"] [role="progressbar"]>div,.cw-step {animation:none!important;} .kpi:hover,[data-testid="stSidebar"] [role="radiogroup"] label:hover{transform:none;} }
"""
THEME_CSS += MOTION_CSS

# Sidebar upgrade; retains native radio buttons and switches.
THEME_CSS += r"""
@keyframes cw-nav-width {from{width:0;}}
[data-testid="stSidebar"] {background:radial-gradient(ellipse at 0% 0%,#362357 0%,transparent 42%),linear-gradient(170deg,#101933,#080d23 65%,#0c2631)!important;border-right:1px solid #394768;}
[data-testid="stSidebar"] .brand {padding:12px 9px;margin-bottom:10px;border:1px solid #3e4d73;border-radius:18px;background:linear-gradient(135deg,#27284e,#15283d);}
[data-testid="stSidebar"] .brand .name {font-size:1rem;}
[data-testid="stSidebar"] .brand .tagline {font-size:.55rem;letter-spacing:.02em;}
[data-testid="stSidebar"] .navlabel {color:#a2f4e5;letter-spacing:.17em;font-size:.7rem;margin:12px 0 4px 7px;}
[data-testid="stSidebar"] .st-key-cw_nav [role="radiogroup"] {gap:6px;}
[data-testid="stSidebar"] .st-key-cw_nav [role="radiogroup"] label {position:relative;min-height:46px;display:flex;align-items:center;gap:0;padding:8px 12px!important;border:1px solid #303b5d;border-left:3px solid transparent;border-radius:13px;background:#131e35;transition:transform .2s,background .2s,border-color .2s,box-shadow .2s;}
[data-testid="stSidebar"] .st-key-cw_nav [role="radiogroup"] label > div:first-child {position:absolute;opacity:0;width:1px;height:1px;overflow:hidden;}
[data-testid="stSidebar"] .st-key-cw_nav [role="radiogroup"] label p {display:flex;align-items:center;gap:10px;font-size:.90rem;font-weight:600;}
[data-testid="stSidebar"] .st-key-cw_nav [role="radiogroup"] label p::before {display:inline-flex;align-items:center;justify-content:center;flex:0 0 29px;width:29px;height:29px;border-radius:9px;background:#263450;border:1px solid #4c597b;color:#bbddff;font-size:1rem;font-weight:750;}
[data-testid="stSidebar"] .st-key-cw_nav [role="radiogroup"] label:nth-child(1) p::before {content:"◈";}
[data-testid="stSidebar"] .st-key-cw_nav [role="radiogroup"] label:nth-child(2) p::before {content:"↗";}
[data-testid="stSidebar"] .st-key-cw_nav [role="radiogroup"] label:nth-child(3) p::before {content:"⌖";}
[data-testid="stSidebar"] .st-key-cw_nav [role="radiogroup"] label:nth-child(4) p::before {content:"⇄";}
[data-testid="stSidebar"] .st-key-cw_nav [role="radiogroup"] label:nth-child(5) p::before {content:"RM";font-size:.69rem;}
[data-testid="stSidebar"] .st-key-cw_nav [role="radiogroup"] label:nth-child(6) p::before {content:"◎";}
[data-testid="stSidebar"] .st-key-cw_nav [role="radiogroup"] label:hover {transform:translateX(3px);border-color:#7b72e3;background:#252c50;}
[data-testid="stSidebar"] .st-key-cw_nav [role="radiogroup"] label:has(input:checked) {background:linear-gradient(100deg,#35316c,#15494b);border-color:#73ead4;border-left:3px solid #9affdc;box-shadow:0 3px 20px #2dd4bf22;}
[data-testid="stSidebar"] .st-key-cw_nav [role="radiogroup"] label:has(input:checked) p::before {background:#78f3d9;color:#092a33;border-color:#78f3d9;}
[data-testid="stSidebar"] .st-key-cw_nav [role="radiogroup"] label:has(input:checked)::after {content:"";position:absolute;right:11px;width:6px;height:6px;border-radius:50%;background:#96ffde;box-shadow:0 0 10px #5eead4;}
[data-testid="stSidebar"] .st-key-cw_nav label:focus-within {outline:2px solid #b2ffe7;outline-offset:2px;}
.cw-nav-progress {padding:2px 8px 8px;display:flex;align-items:center;gap:10px;font-size:.65rem;font-weight:750;letter-spacing:.08em;color:#b5c7e4!important;white-space:nowrap;}
.cw-nav-meter {height:4px;background:#354261;flex:1;border-radius:5px;overflow:hidden;}
.cw-nav-meter i {height:100%;display:block;border-radius:5px;background:linear-gradient(90deg,#a78bfa,#5eead4);animation:cw-nav-width .55s ease-out;}
[data-testid="stSidebar"] .st-key-cw_basis [role="radiogroup"] label {border:1px solid #354261;border-radius:10px;background:#141e36;padding:8px;}
[data-testid="stSidebar"] .st-key-cw_basis [role="radiogroup"] label:has(input:checked) {border-color:#9285ff;background:#252651;}
[data-testid="stSidebar"] [data-testid="stToggle"] {border:1px solid #3b4b6e;border-radius:13px;padding:12px 10px;background:#131e35;transition:border-color .2s,background .2s;}
[data-testid="stSidebar"] [data-testid="stToggle"]:has(input:checked) {background:linear-gradient(100deg,#162a3e,#123b40);border-color:#48bba9;}
[data-testid="stSidebar"] [data-testid="stToggle"] label p {font-size:.84rem;font-weight:600;line-height:1.4;}
[data-testid="stSidebar"] [data-testid="stToggle"] label[data-baseweb="checkbox"] > div:first-child {transition:background .2s,box-shadow .2s;}
[data-testid="stSidebar"] [data-testid="stToggle"] label[data-baseweb="checkbox"]:has(input:checked) > div:first-child {background:#2dd4bf!important;box-shadow:0 0 12px #2dd4bf55;}
[data-testid="stSidebarCollapseButton"] button,[data-testid="stSidebarCollapsedControl"] button {border:1px solid #586d98!important;border-radius:11px!important;background:#263654!important;color:#b5ffe9!important;transition:background .2s,box-shadow .2s;}
[data-testid="stSidebarCollapseButton"] button:hover,[data-testid="stSidebarCollapsedControl"] button:hover {background:#304b62!important;box-shadow:0 0 16px #2dd4bf55;}
@media(prefers-reduced-motion:reduce){.cw-nav-meter i{animation:none!important;}[data-testid="stSidebar"] .st-key-cw_nav [role="radiogroup"] label:hover{transform:none!important;}}
"""

# Elite edition: restrained dynamic hierarchy, readable at presentation distance.
THEME_CSS += r"""
.cw-insight {padding:19px 24px;border-radius:18px;border:1px solid #4a938e;border-left:4px solid #5eead4;background:linear-gradient(110deg,#163c43,#202e52);margin:8px 0 14px;animation:cw-enter .5s ease-out backwards;}
.cw-insight.coral {border-color:#b96570;border-left-color:#FF8C85;background:linear-gradient(110deg,#492d49,#202e52);}
.cw-insight-label {color:#93f3e3;font-size:.73rem;letter-spacing:.11em;font-weight:750;margin-bottom:7px;}
.cw-insight.coral .cw-insight-label {color:#FFC0B9;}
.cw-insight-title {font-size:clamp(1.25rem,2.0vw,2rem);font-weight:800;color:white;line-height:1.25;letter-spacing:-.025em;}
.cw-insight-detail {color:#D1DCF0;font-size:.97rem;line-height:1.55;margin-top:8px;}
[data-testid="stMarkdownContainer"] .kpi .l {font-size:.95rem;line-height:1.35;color:#F1F5FF;}
[data-testid="stMarkdownContainer"] .kpi .s {font-size:.86rem;color:#BAC8E3;}
[data-testid="stCaptionContainer"] p {font-size:.87rem!important;line-height:1.5!important;color:#BBC9E3!important;}
.banner {animation:cw-enter .6s ease-out backwards,cw-orbit 14s ease-in-out 2;}
[data-testid="stPlotlyChart"] {animation:cw-enter .5s .06s backwards;}
@media(prefers-reduced-motion:reduce){.cw-insight,.banner,[data-testid="stPlotlyChart"]{animation:none!important;}}
"""
