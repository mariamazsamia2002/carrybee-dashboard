"""Shared CSS for all pages — professional light theme with orange accents."""

COMMON_CSS = """
<style>
    /* ============ NUCLEAR LIGHT MODE — override ALL dark elements ============ */

    /* Root-level background & text */
    .stApp, [data-testid="stAppViewContainer"], [data-testid="stHeader"],
    .main, .main .block-container,
    section[data-testid="stSidebar"], [data-testid="stSidebarContent"],
    [data-testid="stToolbar"], [data-testid="stDecoration"],
    header, footer {
        background-color: #fafafa !important;
        color: #212529 !important;
    }
    section[data-testid="stSidebar"],
    [data-testid="stSidebarContent"] {
        background: #fff4e6 !important;
    }
    .block-container { padding-top: 1rem; max-width: 1200px; }

    /* ALL text everywhere — force dark text */
    *, *::before, *::after {
        color: inherit;
    }
    h1, h2, h3, h4, h5, h6, p, span, div, label, a,
    .stMarkdown, .stMarkdown p, .stMarkdown span,
    .stCaption, .stTextInput label,
    [data-testid="stMetricLabel"], [data-testid="stMetricValue"],
    [data-testid="stMetricDelta"],
    .stSelectbox label, .stMultiSelect label, .stDateInput label,
    [data-testid="stWidgetLabel"], [data-testid="stWidgetLabel"] p {
        color: #212529 !important;
    }

    /* ============ ALL INPUT WIDGETS — both sidebar AND main ============ */

    /* Every input, select, textarea across the app */
    input, select, textarea,
    [data-baseweb="input"], [data-baseweb="input"] input,
    [data-baseweb="base-input"], [data-baseweb="base-input"] input,
    [data-baseweb="select"] > div,
    [data-baseweb="select"] input,
    .stDateInput > div > div,
    .stDateInput input,
    .stTextInput > div > div > input,
    .stSelectbox > div > div,
    .stMultiSelect > div > div,
    .stNumberInput > div > div > input {
        background-color: #ffffff !important;
        color: #212529 !important;
        border-color: #dee2e6 !important;
        -webkit-text-fill-color: #212529 !important;
    }

    /* Placeholder text */
    input::placeholder, textarea::placeholder {
        color: #868e96 !important;
        -webkit-text-fill-color: #868e96 !important;
    }

    /* Dropdown / popover / calendar panels */
    [data-baseweb="popover"] > div,
    [data-baseweb="menu"],
    [data-baseweb="list"],
    [data-baseweb="calendar"],
    [data-baseweb="datepicker"],
    ul[role="listbox"],
    div[role="listbox"],
    [data-baseweb="select"] [role="listbox"] {
        background-color: #ffffff !important;
        color: #212529 !important;
    }
    ul[role="listbox"] li,
    div[role="option"],
    [data-baseweb="menu"] li {
        color: #212529 !important;
        background-color: #ffffff !important;
    }
    ul[role="listbox"] li:hover,
    div[role="option"]:hover,
    [data-baseweb="menu"] li:hover {
        background-color: #fff4e6 !important;
    }
    /* Calendar day cells */
    [data-baseweb="calendar"] div[role="gridcell"],
    [data-baseweb="calendar"] div[role="gridcell"] div {
        color: #212529 !important;
    }

    /* Tag chips in multiselect */
    span[data-baseweb="tag"] {
        background-color: #ffe8cc !important;
        color: #212529 !important;
    }
    span[data-baseweb="tag"] span { color: #212529 !important; }

    /* Sidebar button */
    [data-testid="stSidebar"] .stButton > button {
        background-color: #e8590c !important;
        color: white !important;
        border: none !important;
    }

    /* ============ PLOTLY LEGEND FIX ============ */
    /* Plotly renders SVG text — force dark via Plotly layout, but also CSS fallback */
    .js-plotly-plot .plotly text,
    .js-plotly-plot .legendtext,
    .js-plotly-plot .xtick text,
    .js-plotly-plot .ytick text,
    .js-plotly-plot .gtitle,
    .js-plotly-plot .g-xtitle text,
    .js-plotly-plot .g-ytitle text {
        fill: #212529 !important;
    }

    /* ============ DESIGN COMPONENTS ============ */

    /* Hero banner */
    .hero-banner {
        background: linear-gradient(135deg, #e8590c 0%, #d9480f 50%, #c92a2a 100%);
        border-radius: 14px; padding: 24px 32px; margin-bottom: 22px;
        color: white !important; display: flex; align-items: center; gap: 18px;
    }
    .hero-banner * { color: white !important; }
    .hero-banner h1 { margin: 0; font-size: 1.8rem; font-weight: 700; }
    .hero-banner p { margin: 4px 0 0; font-size: 0.95rem; opacity: 0.9; color: #ffe8cc !important; }
    .hero-icon { font-size: 2.5rem; }

    /* KPI cards */
    .kpi-row { display: grid; grid-template-columns: repeat(4, 1fr); gap: 14px; margin-bottom: 20px; }
    .kpi-card {
        background: white; border-radius: 12px; padding: 18px 20px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.06); border-left: 4px solid #e8590c;
        transition: transform 0.15s;
    }
    .kpi-card:hover { transform: translateY(-2px); box-shadow: 0 4px 14px rgba(0,0,0,0.1); }
    .kpi-card.green { border-left-color: #2b9348; }
    .kpi-card.red { border-left-color: #d00000; }
    .kpi-card.blue { border-left-color: #1971c2; }
    .kpi-label { font-size: 0.78rem; color: #868e96 !important; text-transform: uppercase;
                 letter-spacing: 0.5px; margin-bottom: 4px; }
    .kpi-value { font-size: 1.7rem; font-weight: 700; color: #212529 !important; }
    .kpi-sub { font-size: 0.8rem; color: #868e96 !important; margin-top: 2px; }

    /* Section headers */
    .section-header {
        display: flex; align-items: center; gap: 10px;
        margin: 24px 0 12px; padding-bottom: 8px; border-bottom: 2px solid #ffe8cc;
    }
    .section-header h3 { margin: 0; color: #212529 !important; font-weight: 600; }

    /* Chart containers */
    .chart-container {
        background: white; border-radius: 12px; padding: 20px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.05); margin-bottom: 16px;
    }

    /* Footer */
    .footer-bar {
        background: linear-gradient(135deg, #e8590c, #d9480f);
        border-radius: 10px; padding: 16px 24px; margin-top: 30px;
        text-align: center; color: white !important; font-size: 0.85rem;
    }
    .footer-bar * { color: white !important; }

    /* SQL code blocks — keep dark */
    pre { background: #1e1e1e !important; color: #d4d4d4 !important;
          padding: 16px !important; border-radius: 8px !important;
          font-size: 13px !important; }
    pre * { color: #d4d4d4 !important; }
    code { color: #d4d4d4 !important; }

    /* Table styling */
    [data-testid="stDataFrame"] { border-radius: 10px; overflow: hidden;
                                   box-shadow: 0 2px 8px rgba(0,0,0,0.05); }

    /* Responsive KPI cards */
    @media (max-width: 768px) { .kpi-row { grid-template-columns: repeat(2, 1fr); } }
</style>
"""

PLOTLY_LAYOUT = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(color="#212529"),
    legend=dict(font=dict(color="#212529")),
)

COLORS = {"Delivery": "#2b9348", "Return": "#e8590c", "Lost": "#d00000"}
