"""Shared theme system — dark / light toggle with orange accents."""
import streamlit as st

# ── Colour palettes ─────────────────────────────────────────
COLORS = {"Delivery": "#2b9348", "Return": "#e8590c", "Lost": "#d00000"}

_LIGHT = dict(
    bg="#fafafa", sidebar_bg="#fff4e6", card_bg="white",
    text="#212529", text_muted="#868e96", input_bg="#ffffff",
    input_border="#dee2e6", hover_bg="#fff4e6", tag_bg="#ffe8cc",
    section_border="#ffe8cc", shadow="rgba(0,0,0,0.06)",
    grid_color="#e9ecef", code_bg="#1e1e1e", code_fg="#d4d4d4",
)
_DARK = dict(
    bg="#0e1117", sidebar_bg="#1a1c23", card_bg="#1e2029",
    text="#e6e6e6", text_muted="#9ca3af", input_bg="#262730",
    input_border="#3b3f4a", hover_bg="#262730", tag_bg="#3b2a1a",
    section_border="#3b2a1a", shadow="rgba(0,0,0,0.3)",
    grid_color="#2d3139", code_bg="#1e1e1e", code_fg="#d4d4d4",
)


def _build_css(p: dict) -> str:
    return f"""<style>
    /* ============ BACKGROUND & TEXT ============ */
    .stApp, [data-testid="stAppViewContainer"], [data-testid="stHeader"],
    .main, .main .block-container,
    [data-testid="stToolbar"], [data-testid="stDecoration"],
    header, footer {{
        background-color: {p['bg']} !important;
        color: {p['text']} !important;
    }}
    section[data-testid="stSidebar"],
    [data-testid="stSidebarContent"] {{
        background: {p['sidebar_bg']} !important;
        color: {p['text']} !important;
    }}
    .block-container {{ padding-top: 1rem; max-width: 1200px; }}

    /* ALL text */
    *, *::before, *::after {{ color: inherit; }}
    h1, h2, h3, h4, h5, h6, p, span, div, label, a,
    .stMarkdown, .stMarkdown p, .stMarkdown span,
    .stCaption, .stTextInput label,
    [data-testid="stMetricLabel"], [data-testid="stMetricValue"],
    [data-testid="stMetricDelta"],
    .stSelectbox label, .stMultiSelect label, .stDateInput label,
    [data-testid="stWidgetLabel"], [data-testid="stWidgetLabel"] p {{
        color: {p['text']} !important;
    }}

    /* ============ INPUT WIDGETS ============ */
    input, select, textarea,
    [data-baseweb="input"], [data-baseweb="input"] input,
    [data-baseweb="base-input"], [data-baseweb="base-input"] input,
    [data-baseweb="select"] > div,
    [data-baseweb="select"] input,
    .stDateInput > div > div, .stDateInput input,
    .stTextInput > div > div > input,
    .stSelectbox > div > div,
    .stMultiSelect > div > div,
    .stNumberInput > div > div > input {{
        background-color: {p['input_bg']} !important;
        color: {p['text']} !important;
        border-color: {p['input_border']} !important;
        -webkit-text-fill-color: {p['text']} !important;
    }}
    input::placeholder, textarea::placeholder {{
        color: {p['text_muted']} !important;
        -webkit-text-fill-color: {p['text_muted']} !important;
    }}

    /* Dropdowns / calendar */
    [data-baseweb="popover"] > div,
    [data-baseweb="menu"], [data-baseweb="list"],
    [data-baseweb="calendar"], [data-baseweb="datepicker"],
    ul[role="listbox"], div[role="listbox"],
    [data-baseweb="select"] [role="listbox"] {{
        background-color: {p['input_bg']} !important;
        color: {p['text']} !important;
    }}
    ul[role="listbox"] li, div[role="option"],
    [data-baseweb="menu"] li {{
        color: {p['text']} !important;
        background-color: {p['input_bg']} !important;
    }}
    ul[role="listbox"] li:hover, div[role="option"]:hover,
    [data-baseweb="menu"] li:hover {{
        background-color: {p['hover_bg']} !important;
    }}
    [data-baseweb="calendar"] div[role="gridcell"],
    [data-baseweb="calendar"] div[role="gridcell"] div {{
        color: {p['text']} !important;
    }}

    /* Tag chips */
    span[data-baseweb="tag"] {{
        background-color: {p['tag_bg']} !important;
        color: {p['text']} !important;
    }}
    span[data-baseweb="tag"] span {{ color: {p['text']} !important; }}

    /* Sidebar button */
    [data-testid="stSidebar"] .stButton > button {{
        background-color: #e8590c !important;
        color: white !important;
        border: none !important;
    }}

    /* Toggle switch styling */
    [data-testid="stSidebar"] .stToggle label span {{
        color: {p['text']} !important;
    }}

    /* ============ PLOTLY SVG ============ */
    .js-plotly-plot .plotly text,
    .js-plotly-plot .legendtext,
    .js-plotly-plot .xtick text, .js-plotly-plot .ytick text,
    .js-plotly-plot .gtitle,
    .js-plotly-plot .g-xtitle text, .js-plotly-plot .g-ytitle text {{
        fill: {p['text']} !important;
    }}

    /* ============ DESIGN COMPONENTS ============ */

    .hero-banner {{
        background: linear-gradient(135deg, #e8590c 0%, #d9480f 50%, #c92a2a 100%);
        border-radius: 14px; padding: 24px 32px; margin-bottom: 22px;
        color: white !important; display: flex; align-items: center; gap: 18px;
    }}
    .hero-banner * {{ color: white !important; }}
    .hero-banner h1 {{ margin: 0; font-size: 1.8rem; font-weight: 700; }}
    .hero-banner p {{ margin: 4px 0 0; font-size: 0.95rem; opacity: 0.9; color: #ffe8cc !important; }}
    .hero-icon {{ font-size: 2.5rem; }}

    .kpi-row {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 14px; margin-bottom: 20px; }}
    .kpi-card {{
        background: {p['card_bg']}; border-radius: 12px; padding: 18px 20px;
        box-shadow: 0 2px 8px {p['shadow']}; border-left: 4px solid #e8590c;
        transition: transform 0.15s;
    }}
    .kpi-card:hover {{ transform: translateY(-2px); box-shadow: 0 4px 14px {p['shadow']}; }}
    .kpi-card.green {{ border-left-color: #2b9348; }}
    .kpi-card.red {{ border-left-color: #d00000; }}
    .kpi-card.blue {{ border-left-color: #1971c2; }}
    .kpi-label {{ font-size: 0.78rem; color: {p['text_muted']} !important; text-transform: uppercase;
                 letter-spacing: 0.5px; margin-bottom: 4px; }}
    .kpi-value {{ font-size: 1.7rem; font-weight: 700; color: {p['text']} !important; }}
    .kpi-sub {{ font-size: 0.8rem; color: {p['text_muted']} !important; margin-top: 2px; }}

    .section-header {{
        display: flex; align-items: center; gap: 10px;
        margin: 24px 0 12px; padding-bottom: 8px; border-bottom: 2px solid {p['section_border']};
    }}
    .section-header h3 {{ margin: 0; color: {p['text']} !important; font-weight: 600; }}

    .chart-container {{
        background: {p['card_bg']}; border-radius: 12px; padding: 20px;
        box-shadow: 0 2px 8px {p['shadow']}; margin-bottom: 16px;
    }}

    .footer-bar {{
        background: linear-gradient(135deg, #e8590c, #d9480f);
        border-radius: 10px; padding: 16px 24px; margin-top: 30px;
        text-align: center; color: white !important; font-size: 0.85rem;
    }}
    .footer-bar * {{ color: white !important; }}

    /* SQL code blocks — always dark */
    pre {{ background: {p['code_bg']} !important; color: {p['code_fg']} !important;
          padding: 16px !important; border-radius: 8px !important; font-size: 13px !important; }}
    pre * {{ color: {p['code_fg']} !important; }}
    code {{ color: {p['code_fg']} !important; }}

    /* Tables */
    [data-testid="stDataFrame"] {{ border-radius: 10px; overflow: hidden;
                                   box-shadow: 0 2px 8px {p['shadow']}; }}

    /* Responsive */
    @media (max-width: 768px) {{ .kpi-row {{ grid-template-columns: repeat(2, 1fr); }} }}
</style>"""


def _build_plotly_layout(p: dict) -> dict:
    return dict(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color=p["text"]),
        legend=dict(font=dict(color=p["text"])),
    )


def _grid_color() -> str:
    p = _DARK if st.session_state.get("dark_mode", False) else _LIGHT
    return p["grid_color"]


# ── Public API ──────────────────────────────────────────────

def init_theme():
    """Call once at top of every page, AFTER set_page_config.
    Adds the toggle to the sidebar and injects CSS."""
    if "dark_mode" not in st.session_state:
        st.session_state.dark_mode = False

    st.sidebar.markdown("""
    <div style="text-align:center; padding:10px 0 6px;">
        <span style="font-size:2.5rem;">📦</span>
        <h2 style="margin:4px 0 0; color:#e8590c;">CarryBee Express</h2>
        <p style="margin:0; font-size:0.85rem; opacity:0.65;">Logistics Analytics Hub</p>
    </div>
    """, unsafe_allow_html=True)
    st.sidebar.divider()

    dark = st.sidebar.toggle("🌙 Dark mode", value=st.session_state.dark_mode, key="dark_toggle")
    st.session_state.dark_mode = dark

    p = _DARK if dark else _LIGHT
    st.markdown(_build_css(p), unsafe_allow_html=True)
    return p


def get_plotly_layout():
    """Returns Plotly layout dict matching the current theme."""
    p = _DARK if st.session_state.get("dark_mode", False) else _LIGHT
    return _build_plotly_layout(p)


def get_grid_color():
    """Returns axis grid colour matching the current theme."""
    return _grid_color()
