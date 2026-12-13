"""Shared CSS for all pages — professional light theme with orange accents."""

COMMON_CSS = """
<style>
    /* Force light background everywhere */
    .stApp, [data-testid="stAppViewContainer"], [data-testid="stHeader"],
    section[data-testid="stSidebar"], [data-testid="stSidebarContent"] {
        background-color: #fafafa !important; color: #212529 !important;
    }
    section[data-testid="stSidebar"] { background: #fff4e6 !important; }
    [data-testid="stSidebarContent"] { background: #fff4e6 !important; }
    .block-container { padding-top: 1rem; max-width: 1200px; }

    /* Hero banner */
    .hero-banner {
        background: linear-gradient(135deg, #e8590c 0%, #d9480f 50%, #c92a2a 100%);
        border-radius: 14px; padding: 24px 32px; margin-bottom: 22px;
        color: white; display: flex; align-items: center; gap: 18px;
    }
    .hero-banner h1 { margin: 0; font-size: 1.8rem; font-weight: 700; color: white; }
    .hero-banner p { margin: 4px 0 0; font-size: 0.95rem; opacity: 0.9; color: #ffe8cc; }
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
    .kpi-label { font-size: 0.78rem; color: #868e96; text-transform: uppercase;
                 letter-spacing: 0.5px; margin-bottom: 4px; }
    .kpi-value { font-size: 1.7rem; font-weight: 700; color: #212529; }
    .kpi-sub { font-size: 0.8rem; color: #868e96; margin-top: 2px; }

    /* Section headers */
    .section-header {
        display: flex; align-items: center; gap: 10px;
        margin: 24px 0 12px; padding-bottom: 8px; border-bottom: 2px solid #ffe8cc;
    }
    .section-header h3 { margin: 0; color: #212529; font-weight: 600; }

    /* Chart containers */
    .chart-container {
        background: white; border-radius: 12px; padding: 20px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.05); margin-bottom: 16px;
    }

    /* Footer */
    .footer-bar {
        background: linear-gradient(135deg, #e8590c, #d9480f);
        border-radius: 10px; padding: 16px 24px; margin-top: 30px;
        text-align: center; color: white; font-size: 0.85rem;
    }

    /* Fix text colors for light mode */
    .stMarkdown, .stCaption, p, span, label, .stTextInput label,
    [data-testid="stMetricLabel"], [data-testid="stMetricValue"] {
        color: #212529 !important;
    }
    .stSelectbox label, .stMultiSelect label, .stDateInput label { color: #495057 !important; }

    /* Force light inputs in sidebar — date pickers, selectboxes, multiselects */
    section[data-testid="stSidebar"] [data-baseweb="input"],
    section[data-testid="stSidebar"] [data-baseweb="select"],
    section[data-testid="stSidebar"] [data-baseweb="popover"],
    section[data-testid="stSidebar"] .stDateInput > div,
    section[data-testid="stSidebar"] .stDateInput input,
    section[data-testid="stSidebar"] .stSelectbox > div > div,
    section[data-testid="stSidebar"] .stMultiSelect > div > div,
    section[data-testid="stSidebar"] [data-baseweb="input"] input,
    [data-testid="stSidebar"] div[data-baseweb="base-input"],
    [data-testid="stSidebar"] div[data-baseweb="input"],
    [data-testid="stSidebar"] input {
        background-color: #ffffff !important;
        color: #212529 !important;
        border-color: #dee2e6 !important;
    }
    /* Dropdown menu panels */
    [data-testid="stSidebar"] [data-baseweb="menu"],
    [data-testid="stSidebar"] [data-baseweb="list"],
    [data-testid="stSidebar"] ul[role="listbox"],
    div[data-baseweb="popover"] > div,
    div[data-baseweb="menu"],
    ul[role="listbox"] {
        background-color: #ffffff !important;
        color: #212529 !important;
    }
    ul[role="listbox"] li { color: #212529 !important; }
    ul[role="listbox"] li:hover { background-color: #fff4e6 !important; }
    /* Date picker calendar popup */
    div[data-baseweb="calendar"], div[data-baseweb="datepicker"] {
        background-color: #ffffff !important; color: #212529 !important;
    }
    /* Clear/tag chips in multiselect */
    [data-testid="stSidebar"] span[data-baseweb="tag"] {
        background-color: #ffe8cc !important; color: #212529 !important;
    }
    /* Sidebar button (if any) */
    [data-testid="stSidebar"] .stButton > button {
        background-color: #e8590c !important; color: white !important;
        border: none !important;
    }

    /* SQL code blocks */
    pre { background: #1e1e1e !important; color: #d4d4d4 !important;
          padding: 16px !important; border-radius: 8px !important;
          font-size: 13px !important; }

    /* Table styling */
    [data-testid="stDataFrame"] { border-radius: 10px; overflow: hidden;
                                   box-shadow: 0 2px 8px rgba(0,0,0,0.05); }

    @media (max-width: 768px) { .kpi-row { grid-template-columns: repeat(2, 1fr); } }
</style>
"""

PLOTLY_LAYOUT = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(color="#212529"),
)

COLORS = {"Delivery": "#2b9348", "Return": "#e8590c", "Lost": "#d00000"}
