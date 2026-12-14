import streamlit as st

st.set_page_config(
    page_title="CarryBee Express — Logistics Analytics",
    page_icon="📦",
    layout="wide",
    initial_sidebar_state="expanded",
)

from styles import init_theme, sidebar_footer

# ── Define all pages using st.Page (modern API) ─────────────
ALL_PAGES = [
    st.Page("overview.py",                    title="Overview",         icon="📊", default=True),
    st.Page("pages/1_City_Performance.py",    title="City Performance", icon="🏙️"),
    st.Page("pages/2_Delivery_Team.py",       title="Delivery Team",    icon="🚴"),
    st.Page("pages/3_Order_Analysis.py",      title="Order Analysis",   icon="📦"),
    st.Page("pages/4_City_Changes.py",        title="City Changes",     icon="🔄"),
    st.Page("pages/5_SQL_Queries.py",         title="SQL Queries",      icon="💻"),
    st.Page("pages/6_Data_Quality.py",        title="Data Quality",     icon="✅"),
]

# Hide default nav — we build our own in init_theme
pg = st.navigation(ALL_PAGES, position="hidden")

# ── Render sidebar (logo, nav, theme toggle) & inject CSS ───
theme = init_theme(ALL_PAGES)

# ── Run the selected page ────────────────────────────────────
pg.run()

# ── Connection badge at sidebar bottom (after page content) ─
sidebar_footer(theme)
