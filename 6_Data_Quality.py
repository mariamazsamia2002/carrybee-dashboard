import streamlit as st
st.set_page_config(page_title="CarryBee — Data Quality", page_icon="📦", layout="wide")
import pandas as pd

from styles import init_theme, get_plotly_layout, get_grid_color, COLORS, sidebar_footer
from db import load_all

theme = init_theme()
orders, order_logs, customers, delivery_men = load_all()

# ── Hero ─────────────────────────────────────────────────────
st.markdown("""
<div class="hero-banner">
    <span class="hero-icon">✅</span>
    <div>
        <h1>Data Quality & About</h1>
        <p>Dataset overview, completeness checks, and project information</p>
    </div>
</div>
""", unsafe_allow_html=True)

# ── KPIs ─────────────────────────────────────────────────────
total_records = len(orders) + len(order_logs) + len(customers) + len(delivery_men)
null_orders = orders.isnull().sum().sum()
null_logs = order_logs.isnull().sum().sum()
null_cust = customers.isnull().sum().sum()
null_dm = delivery_men.isnull().sum().sum()
total_nulls = null_orders + null_logs + null_cust + null_dm
total_cells = (orders.shape[0]*orders.shape[1] + order_logs.shape[0]*order_logs.shape[1]
               + customers.shape[0]*customers.shape[1] + delivery_men.shape[0]*delivery_men.shape[1])
completeness = ((total_cells - total_nulls) / total_cells * 100) if total_cells > 0 else 0

st.markdown(f"""
<div class="kpi-row">
    <div class="kpi-card green">
        <div class="kpi-label">Total Records</div>
        <div class="kpi-value">{total_records:,}</div>
        <div class="kpi-sub">Across 4 tables</div>
    </div>
    <div class="kpi-card blue">
        <div class="kpi-label">Total Fields</div>
        <div class="kpi-value">{total_cells:,}</div>
        <div class="kpi-sub">All columns × rows</div>
    </div>
    <div class="kpi-card">
        <div class="kpi-label">Null Values</div>
        <div class="kpi-value">{total_nulls:,}</div>
        <div class="kpi-sub">Missing data points</div>
    </div>
    <div class="kpi-card green">
        <div class="kpi-label">Completeness</div>
        <div class="kpi-value">{completeness:.1f}%</div>
        <div class="kpi-sub">Data quality score</div>
    </div>
</div>
""", unsafe_allow_html=True)

# ── Table profiles ───────────────────────────────────────────
st.markdown('<div class="section-header"><h3>📊 Table Profiles</h3></div>', unsafe_allow_html=True)

tables = {
    "orders": orders,
    "order_logs": order_logs,
    "customers": customers,
    "delivery_men": delivery_men,
}

for tname, df in tables.items():
    with st.expander(f"📋 **{tname}** — {len(df):,} rows × {len(df.columns)} columns", expanded=False):
        col1, col2 = st.columns(2)
        with col1:
            st.markdown(f"**Columns:** {', '.join(df.columns.tolist())}")
            st.markdown(f"**Memory:** {df.memory_usage(deep=True).sum() / 1024:.0f} KB")
        with col2:
            null_info = df.isnull().sum()
            null_cols = null_info[null_info > 0]
            if len(null_cols) > 0:
                st.markdown("**Null columns:**")
                for c, v in null_cols.items():
                    st.markdown(f"- `{c}`: {v} nulls ({v/len(df)*100:.1f}%)")
            else:
                st.markdown("✅ **No null values found**")
        st.dataframe(df.head(5), use_container_width=True, hide_index=True)

# ── Date range & key stats ───────────────────────────────────
st.markdown('<div class="section-header"><h3>📅 Data Coverage</h3></div>', unsafe_allow_html=True)
c1, c2, c3 = st.columns(3)
with c1:
    st.markdown(f"""
    <div class="chart-container">
        <strong>Orders Date Range</strong><br>
        <span style="color:{theme['text_muted']};">
        {orders['order_pickup_date'].min().strftime('%Y-%m-%d')} →
        {orders['order_delivery_date'].max().strftime('%Y-%m-%d')}
        </span><br><br>
        <strong>Unique Cities</strong><br>
        <span style="color:{theme['text_muted']};">
        Pickup: {orders['pickup_city'].nunique()} · Delivery: {orders['delivery_city'].nunique()}
        </span>
    </div>
    """, unsafe_allow_html=True)
with c2:
    st.markdown(f"""
    <div class="chart-container">
        <strong>Order Statuses</strong><br>
        <span style="color:{theme['text_muted']};">
        {', '.join(f"{s}: {c}" for s, c in orders['order_status'].value_counts().items())}
        </span><br><br>
        <strong>Log Events</strong><br>
        <span style="color:{theme['text_muted']};">
        {order_logs['current_status'].nunique()} unique statuses, {len(order_logs):,} total entries
        </span>
    </div>
    """, unsafe_allow_html=True)
with c3:
    st.markdown(f"""
    <div class="chart-container">
        <strong>Delivery Riders</strong><br>
        <span style="color:{theme['text_muted']};">
        {len(delivery_men)} riders across {delivery_men['working_area'].nunique()} areas
        </span><br><br>
        <strong>Customers</strong><br>
        <span style="color:{theme['text_muted']};">
        {len(customers)} registered, {customers['registered_city'].nunique()} cities
        </span>
    </div>
    """, unsafe_allow_html=True)

# ── Duplicate check ──────────────────────────────────────────
st.markdown('<div class="section-header"><h3>🔍 Duplicate Check</h3></div>', unsafe_allow_html=True)
dup_data = []
for tname, df in tables.items():
    n_dup = df.duplicated().sum()
    dup_data.append({"Table": tname, "Total Rows": len(df), "Duplicates": n_dup,
                     "Status": "✅ Clean" if n_dup == 0 else f"⚠️ {n_dup} duplicates"})
st.dataframe(pd.DataFrame(dup_data), use_container_width=True, hide_index=True)

# ── SLA Rules ────────────────────────────────────────────────
st.markdown('<div class="section-header"><h3>📏 SLA Rules Applied</h3></div>', unsafe_allow_html=True)
st.markdown(f"""
<div class="chart-container">
    <table style="width:100%; border-collapse:collapse;">
        <tr style="border-bottom:1px solid {theme['input_border']};">
            <th style="padding:10px; text-align:left;">Route Type</th>
            <th style="padding:10px; text-align:left;">SLA Limit</th>
            <th style="padding:10px; text-align:left;">Measurement</th>
        </tr>
        <tr style="border-bottom:1px solid {theme['input_border']};">
            <td style="padding:10px;">Same-city delivery</td>
            <td style="padding:10px; font-weight:700; color:#2b9348;">24 hours</td>
            <td style="padding:10px;">Pickup → Delivery timestamp</td>
        </tr>
        <tr>
            <td style="padding:10px;">Cross-city delivery</td>
            <td style="padding:10px; font-weight:700; color:#e8590c;">48 hours</td>
            <td style="padding:10px;">Pickup → Delivery timestamp</td>
        </tr>
    </table>
</div>
""", unsafe_allow_html=True)

# ── About ────────────────────────────────────────────────────
st.markdown('<div class="section-header"><h3>ℹ️ About This Project</h3></div>', unsafe_allow_html=True)
st.markdown(f"""
<div class="chart-container">
    <h4 style="color:#e8590c; margin-top:0;">CarryBee Express Ltd. — Data Analyst Technical Assessment</h4>
    <p><strong>University:</strong> Daffodil International University</p>
    <p><strong>Team Members:</strong></p>
    <ul>
        <li>Mariam Az Samia (0242310005101777)</li>
        <li>Sarifa Siddika (0242310005101838)</li>
        <li>Sabequn Nahar Santa (0242310005101518)</li>
    </ul>
    <p><strong>Tech Stack:</strong></p>
    <ul>
        <li>Frontend: Streamlit (Python)</li>
        <li>Database: PostgreSQL (Neon Cloud)</li>
        <li>Charts: Plotly</li>
        <li>Hosting: Streamlit Community Cloud</li>
    </ul>
    <p><strong>Data Sources:</strong> 4 Excel datasets (orders, order_logs, customers, delivery_men)
    loaded into PostgreSQL for production-grade querying.</p>
</div>
""", unsafe_allow_html=True)

# ── Footer ───────────────────────────────────────────────────
st.markdown("""
<div class="footer-bar">
    <strong>CarryBee Express Ltd.</strong> — Data Quality & About<br>
    Daffodil International University<br>
    Mariam Az Samia (0242310005101777) · Sarifa Siddika (0242310005101838) · Sabequn Nahar Santa (0242310005101518)
</div>
""", unsafe_allow_html=True)


sidebar_footer(theme)
