import streamlit as st
st.set_page_config(page_title="City Performance — CarryBee", page_icon="🏙️", layout="wide")
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from db import load_all, apply_filters
from styles import init_theme, get_plotly_layout, get_grid_color, COLORS, sidebar_footer

theme = init_theme()

orders, order_logs, customers, delivery_men = load_all()

PL = get_plotly_layout()
GC = get_grid_color()

# ── Sidebar ──────────────────────────────────────────────────
st.sidebar.markdown("##### 🔍 Filters")
min_date, max_date = orders["date"].min(), orders["date"].max()
date_range = st.sidebar.date_input("📅 Date range", value=(min_date, max_date),
                                    min_value=min_date, max_value=max_date)
all_statuses = sorted(orders["order_status"].unique())
sel_statuses = st.sidebar.multiselect("📋 Order status", all_statuses, default=[])
filt = apply_filters(orders, [], sel_statuses, date_range)

# ── Hero ─────────────────────────────────────────────────────
st.markdown("""
<div class="hero-banner">
    <div class="hero-icon">🏙️</div>
    <div>
        <h1>City Performance</h1>
        <p>Delivery metrics breakdown by city · Identify high & low performing regions</p>
    </div>
</div>
""", unsafe_allow_html=True)

# City summary
city_summary = filt.groupby("delivery_city").agg(
    total=("order_id", "count"),
    delivered=("order_status", lambda x: (x == "Delivery").sum()),
    returned=("order_status", lambda x: (x == "Return").sum()),
    lost=("order_status", lambda x: (x == "Lost").sum()),
    sla_breach=("sla_breached", "sum"),
    avg_aging=("aging_hours", "mean"),
).reset_index()
city_summary["success_rate"] = (city_summary["delivered"] / city_summary["total"] * 100).round(1)
city_summary["breach_rate"] = (city_summary["sla_breach"] / city_summary["total"] * 100).round(1)
city_summary = city_summary.sort_values("total", ascending=False)

# KPIs
top = city_summary.iloc[0] if len(city_summary) else None
best = city_summary.loc[city_summary["success_rate"].idxmax()] if len(city_summary) else None
worst = city_summary.loc[city_summary["breach_rate"].idxmax()] if len(city_summary) else None

st.markdown(f"""
<div class="kpi-row">
    <div class="kpi-card blue">
        <div class="kpi-label">🏙️ Cities Served</div>
        <div class="kpi-value">{len(city_summary)}</div>
        <div class="kpi-sub">Active delivery cities</div>
    </div>
    <div class="kpi-card">
        <div class="kpi-label">📦 Busiest City</div>
        <div class="kpi-value">{top["delivery_city"] if top is not None else "—"}</div>
        <div class="kpi-sub">{int(top["total"]):,} orders</div>
    </div>
    <div class="kpi-card green">
        <div class="kpi-label">✅ Best Success Rate</div>
        <div class="kpi-value">{best["delivery_city"] if best is not None else "—"}</div>
        <div class="kpi-sub">{best["success_rate"]:.1f}% delivered</div>
    </div>
    <div class="kpi-card red">
        <div class="kpi-label">🚨 Highest Breach Rate</div>
        <div class="kpi-value">{worst["delivery_city"] if worst is not None else "—"}</div>
        <div class="kpi-sub">{worst["breach_rate"]:.1f}% breached SLA</div>
    </div>
</div>
""", unsafe_allow_html=True)

# ── Charts row 1 ─────────────────────────────────────────────
st.markdown('<div class="section-header"><h3>📊 Volume & Outcomes</h3></div>', unsafe_allow_html=True)
c1, c2 = st.columns(2)

with c1:
    st.markdown('<div class="chart-container">', unsafe_allow_html=True)
    st.markdown("**Orders by City**")
    fig = px.bar(city_summary, x="delivery_city", y="total",
                 color_discrete_sequence=["#e8590c"], text="total")
    fig.update_traces(textposition="outside")
    fig.update_layout(height=380, margin=dict(t=20, b=50, l=40, r=10),
                      xaxis_title="", yaxis_title="Total Orders", **PL)
    fig.update_xaxes(gridcolor=GC); fig.update_yaxes(gridcolor=GC)
    st.plotly_chart(fig, use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)

with c2:
    st.markdown('<div class="chart-container">', unsafe_allow_html=True)
    st.markdown("**Delivery vs Return vs Lost**")
    fig = go.Figure()
    for status, color in [("delivered","#2b9348"),("returned","#e8590c"),("lost","#d00000")]:
        fig.add_trace(go.Bar(x=city_summary["delivery_city"], y=city_summary[status],
                             name=status.title(), marker_color=color))
    fig.update_layout(barmode="group", height=380, margin=dict(t=20, b=50, l=40, r=10),
                      legend=dict(orientation="h", y=1.06), yaxis_title="Orders", **PL)
    fig.update_xaxes(gridcolor=GC); fig.update_yaxes(gridcolor=GC)
    st.plotly_chart(fig, use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)

# ── Charts row 2 ─────────────────────────────────────────────
st.markdown('<div class="section-header"><h3>⏱️ Efficiency Metrics</h3></div>', unsafe_allow_html=True)
c3, c4 = st.columns(2)

with c3:
    st.markdown('<div class="chart-container">', unsafe_allow_html=True)
    st.markdown("**Average Aging Hours by City**")
    aging_sorted = city_summary.sort_values("avg_aging", ascending=True)
    fig = px.bar(aging_sorted, y="delivery_city", x="avg_aging", orientation="h",
                 color_discrete_sequence=["#f76707"],
                 text=aging_sorted["avg_aging"].round(1))
    fig.update_traces(textposition="outside")
    fig.update_layout(height=400, margin=dict(t=20, b=30, l=100, r=40),
                      xaxis_title="Avg Hours", yaxis_title="", **PL)
    fig.update_xaxes(gridcolor=GC); fig.update_yaxes(gridcolor=GC)
    st.plotly_chart(fig, use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)

with c4:
    st.markdown('<div class="chart-container">', unsafe_allow_html=True)
    st.markdown("**SLA Breach Rate by City**")
    breach_sorted = city_summary.sort_values("breach_rate", ascending=True)
    colors = ["#d00000" if v > 50 else "#f76707" if v > 30 else "#2b9348"
              for v in breach_sorted["breach_rate"]]
    fig = px.bar(breach_sorted, y="delivery_city", x="breach_rate", orientation="h",
                 text=breach_sorted["breach_rate"].apply(lambda x: f"{x:.1f}%"))
    fig.update_traces(textposition="outside", marker_color=colors)
    fig.update_layout(height=400, margin=dict(t=20, b=30, l=100, r=40),
                      xaxis_title="Breach Rate %", yaxis_title="", **PL)
    fig.update_xaxes(gridcolor=GC); fig.update_yaxes(gridcolor=GC)
    st.plotly_chart(fig, use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)

# ── Detailed table ───────────────────────────────────────────
st.markdown('<div class="section-header"><h3>📋 City Summary Table</h3></div>', unsafe_allow_html=True)
display_df = city_summary[["delivery_city","total","delivered","returned","lost",
                            "success_rate","breach_rate","avg_aging"]].copy()
display_df.columns = ["City","Total","Delivered","Returned","Lost",
                       "Success %","Breach %","Avg Aging (hrs)"]
display_df["Avg Aging (hrs)"] = display_df["Avg Aging (hrs)"].round(1)
st.dataframe(display_df, use_container_width=True, hide_index=True)

st.markdown('<div class="footer-bar">CarryBee Express Ltd. — City Performance Analysis · Daffodil International University<br>Mariam Az Samia (0242310005101777) · Sarifa Siddika (0242310005101838) · Sabequn Nahar Santa (0242310005101518)</div>', unsafe_allow_html=True)


sidebar_footer(theme)
