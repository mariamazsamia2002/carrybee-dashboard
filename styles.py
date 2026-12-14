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

# ── Page definitions for custom nav ─────────────────────────
_PAGES = [
    ("",                       "📊 Overview"),
    ("City_Performance",       "🏙️ City Performance"),
    ("Delivery_Team",          "🚴 Delivery Team"),
    ("Order_Analysis",         "📦 Order Analysis"),
    ("City_Changes",           "🔄 City Changes"),
    ("SQL_Queries",            "💻 SQL Queries"),
    ("Data_Quality",           "✅ Data Quality"),
]


def _build_css(p: dict) -> str:
    return f"""<style>
    /* ============ HIDE DEFAULT NAV ============ */
    [data-testid="stSidebarNav"] {{ display: none !important; }}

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

    /* ============ SIDEBAR NAV LINKS ============ */
    [data-testid="stSidebar"] [data-testid="stPageLink-NavLink"] {{
        border-radius: 8px !important;
        padding: 6px 10px !important;
        margin-bottom: 2px !important;
        transition: background 0.15s !important;
    }}
    [data-testid="stSidebar"] [data-testid="stPageLink-NavLink"]:hover {{
        background: {p['hover_bg']} !important;
    }}
    [data-testid="stSidebar"] [data-testid="stPageLink-NavLink"] p {{
        font-size: 0.92rem !important;
        font-weight: 500 !important;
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
    )


def _grid_color() -> str:
    p = _DARK if st.session_state.get("dark_mode", False) else _LIGHT
    return p["grid_color"]


# ── Public API ──────────────────────────────────────────────

def init_theme():
    """Call once at top of every page, AFTER set_page_config.
    Renders branded sidebar with custom nav, theme toggle, and injects CSS."""
    if "dark_mode" not in st.session_state:
        st.session_state.dark_mode = False

    p = _DARK if st.session_state.dark_mode else _LIGHT

    # ── Branding ──
    st.sidebar.markdown("""
    <div style="text-align:center; padding:14px 0 4px;">
        <span style="font-size:2.8rem;">📦</span>
        <h2 style="margin:4px 0 0; color:#e8590c; font-weight:800; letter-spacing:-0.5px;">
            CarryBee
        </h2>
        <p style="margin:0; font-size:0.72rem; letter-spacing:3px; text-transform:uppercase;
                  opacity:0.6; font-weight:600;">Express Analytics</p>
    </div>
    """, unsafe_allow_html=True)
    st.sidebar.divider()

    # ── Custom page navigation ──
    nav_html = ""
    for slug, label in _PAGES:
        href = "/" + slug if slug else "/"
        nav_html += (
            f'<a href="{href}" target="_self" '
            f'style="display:block; padding:8px 12px; margin:2px 0; border-radius:8px; '
            f'text-decoration:none; color:{p["text"]}; font-size:0.92rem; font-weight:500; '
            f'transition:background 0.15s;"'
            f' onmouseover="this.style.background=\'{p["hover_bg"]}\'"'
            f' onmouseout="this.style.background=\'transparent\'"'
            f'>{label}</a>'
        )
    st.sidebar.markdown(nav_html, unsafe_allow_html=True)

    st.sidebar.divider()

    # ── Theme toggle — two buttons ──
    tc1, tc2 = st.sidebar.columns(2)
    with tc1:
        if st.button("☀️ Light", use_container_width=True,
                      type="primary" if not st.session_state.dark_mode else "secondary",
                      key="btn_light"):
            st.session_state.dark_mode = False
            st.rerun()
    with tc2:
        if st.button("🌙 Dark", use_container_width=True,
                      type="primary" if st.session_state.dark_mode else "secondary",
                      key="btn_dark"):
            st.session_state.dark_mode = True
            st.rerun()

    # ── Refresh data ──
    if st.sidebar.button("🔄 Refresh data", use_container_width=True, key="btn_refresh"):
        st.cache_data.clear()
        st.rerun()

    st.sidebar.divider()

    p = _DARK if st.session_state.dark_mode else _LIGHT  # refresh after toggle
    st.markdown(_build_css(p), unsafe_allow_html=True)
    return p


def sidebar_footer(theme: dict):
    """Call at end of each page (after page-specific sidebar items).
    Renders connection status badge at the bottom of the sidebar."""
    from db import get_connection_info
    info = get_connection_info()
    if info["connected"]:
        badge_bg = "#2b9348"
        badge_icon = "🟢"
        badge_text = "Connected"
        detail = f"{info['db_name']} &middot; PostgreSQL"
    else:
        badge_bg = "#868e96"
        badge_icon = "🟡"
        badge_text = "Local Mode"
        detail = "Using bundled Excel files"

    st.sidebar.markdown(f"""
    <div style="background:{theme['card_bg']}; border-radius:10px; padding:12px 14px;
                border:1px solid {theme['input_border']}; margin-top:8px;">
        <div style="display:flex; align-items:center; gap:6px; margin-bottom:4px;">
            <span style="font-size:0.7rem;">{badge_icon}</span>
            <span style="font-size:0.78rem; font-weight:700; color:{badge_bg};">{badge_text}</span>
        </div>
        <div style="font-size:0.72rem; color:{theme['text_muted']};">{detail}</div>
    </div>
    """, unsafe_allow_html=True)


def get_plotly_layout():
    """Returns Plotly layout dict matching the current theme."""
    p = _DARK if st.session_state.get("dark_mode", False) else _LIGHT
    return _build_plotly_layout(p)


def get_grid_color():
    """Returns axis grid colour matching the current theme."""
    return _grid_color()
