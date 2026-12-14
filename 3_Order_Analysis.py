import streamlit as st
st.set_page_config(page_title="Order Analysis — CarryBee", page_icon="📦", layout="wide")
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
    <div class="hero-icon">📦</div>
    <div>
        <h1>Order Analysis</h1>
        <p>Deep dive into order patterns, aging, SLA compliance & delivery routes</p>
    </div>
</div>
""", unsafe_allow_html=True)

# KPIs
total = len(filt)
avg_aging = filt["aging_hours"].mean() if total else 0
sla_breach_pct = (filt["sla_breached"].sum() / total * 100) if total else 0
same_city_pct = (filt["same_city"].sum() / total * 100) if total else 0

st.markdown(f"""
<div class="kpi-row">
    <div class="kpi-card blue">
        <div class="kpi-label">📦 Total Orders</div>
        <div class="kpi-value">{total:,}</div>
        <div class="kpi-sub">In selected range</div>
    </div>
    <div class="kpi-card">
        <div class="kpi-label">⏱️ Avg Aging</div>
        <div class="kpi-value">{avg_aging:.1f}h</div>
        <div class="kpi-sub">Pickup to delivery</div>
    </div>
    <div class="kpi-card red">
        <div class="kpi-label">🚨 SLA Breaches</div>
        <div class="kpi-value">{sla_breach_pct:.1f}%</div>
        <div class="kpi-sub">{int(filt["sla_breached"].sum())} orders</div>
    </div>
    <div class="kpi-card green">
        <div class="kpi-label">🏙️ Same-City</div>
        <div class="kpi-value">{same_city_pct:.1f}%</div>
        <div class="kpi-sub">Intra-city deliveries</div>
    </div>
</div>
""", unsafe_allow_html=True)

# ── Charts row 1 ─────────────────────────────────────────────
st.markdown('<div class="section-header"><h3>📈 Order Trends</h3></div>', unsafe_allow_html=True)
c1, c2 = st.columns(2)

with c1:
    st.markdown('<div class="chart-container">', unsafe_allow_html=True)
    st.markdown("**Order Status Over Time**")
    daily = filt.groupby(["date","order_status"]).size().reset_index(name="count")
    color_map = {"Delivery":"#2b9348","Return":"#e8590c","Lost":"#d00000",
                 "Pending":"#868e96","Cancelled":"#495057"}
    fig = px.line(daily, x="date", y="count", color="order_status",
                  color_discrete_map=color_map, markers=True)
    fig.update_layout(height=400, margin=dict(t=20, b=50, l=40, r=10),
                      xaxis_title="", yaxis_title="Orders",
                      legend=dict(orientation="h", y=1.08), **PL)
    fig.update_xaxes(gridcolor=GC); fig.update_yaxes(gridcolor=GC)
    st.plotly_chart(fig, use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)

with c2:
    st.markdown('<div class="chart-container">', unsafe_allow_html=True)
    st.markdown("**Aging Hours Distribution**")
    fig = px.histogram(filt, x="aging_hours", nbins=40,
                       color_discrete_sequence=["#f76707"])
    fig.add_vline(x=24, line_dash="dash", line_color="#2b9348",
                  annotation_text="24h (same-city SLA)")
    fig.add_vline(x=48, line_dash="dash", line_color="#d00000",
                  annotation_text="48h (cross-city SLA)")
    fig.update_layout(height=400, margin=dict(t=20, b=50, l=40, r=10),
                      xaxis_title="Aging Hours", yaxis_title="# Orders", **PL)
    fig.update_xaxes(gridcolor=GC); fig.update_yaxes(gridcolor=GC)
    st.plotly_chart(fig, use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)

# ── Charts row 2 ─────────────────────────────────────────────
st.markdown('<div class="section-header"><h3>🗺️ Routes & Patterns</h3></div>', unsafe_allow_html=True)
c3, c4 = st.columns(2)

with c3:
    st.markdown('<div class="chart-container">', unsafe_allow_html=True)
    st.markdown("**Top 15 Pickup → Delivery Routes**")
    filt_copy = filt.copy()
    filt_copy["route"] = filt_copy["pickup_city"] + " → " + filt_copy["delivery_city"]
    route_counts = filt_copy["route"].value_counts().head(15).reset_index()
    route_counts.columns = ["route","count"]
    fig = px.bar(route_counts, y="route", x="count", orientation="h",
                 color_discrete_sequence=["#e8590c"], text="count")
    fig.update_traces(textposition="outside")
    fig.update_layout(height=450, margin=dict(t=20, b=30, l=140, r=40),
                      xaxis_title="Orders", yaxis_title="", **PL)
    fig.update_xaxes(gridcolor=GC); fig.update_yaxes(gridcolor=GC)
    st.plotly_chart(fig, use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)

with c4:
    st.markdown('<div class="chart-container">', unsafe_allow_html=True)
    st.markdown("**Hourly Pickup Pattern**")
    filt_copy2 = filt.copy()
    filt_copy2["hour"] = pd.to_datetime(filt_copy2["order_pickup_date"]).dt.hour
    hourly = filt_copy2["hour"].value_counts().sort_index().reset_index()
    hourly.columns = ["hour","count"]
    fig = px.area(hourly, x="hour", y="count",
                  color_discrete_sequence=["#f76707"])
    fig.update_layout(height=450, margin=dict(t=20, b=50, l=40, r=10),
                      xaxis_title="Hour of Day", yaxis_title="Orders",
                      xaxis=dict(dtick=2), **PL)
    fig.update_xaxes(gridcolor=GC); fig.update_yaxes(gridcolor=GC)
    st.plotly_chart(fig, use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)

# ── SLA Breach table ─────────────────────────────────────────
st.markdown('<div class="section-header"><h3>📋 SLA Breach Details</h3></div>', unsafe_allow_html=True)
breached = filt[filt["sla_breached"] == True].copy()
if len(breached):
    display_breach = breached[["order_id","order_status","pickup_city","delivery_city",
                                "same_city","aging_hours","sla_limit"]].copy()
    display_breach.columns = ["Order ID","Status","Pickup","Delivery","Same City",
                              "Aging (hrs)","SLA Limit (hrs)"]
    display_breach["Aging (hrs)"] = display_breach["Aging (hrs)"].round(1)
    display_breach = display_breach.sort_values("Aging (hrs)", ascending=False)
    st.dataframe(display_breach.head(50), use_container_width=True, hide_index=True)
    if len(breached) > 50:
        st.caption(f"Showing top 50 of {len(breached)} breached orders")
else:
    st.info("No SLA breaches in the selected range.")

st.markdown('<div class="footer-bar">CarryBee Express Ltd. — Order Analysis · Daffodil International University<br>Mariam Az Samia (0242310005101777) · Sarifa Siddika (0242310005101838) · Sabequn Nahar Santa (0242310005101518)</div>', unsafe_allow_html=True)


sidebar_footer(theme)
