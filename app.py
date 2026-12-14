import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(
    page_title="CarryBee Express — Logistics Analytics",
    page_icon="📦",
    layout="wide",
    initial_sidebar_state="expanded",
)

from styles import init_theme, get_plotly_layout, get_grid_color, COLORS, sidebar_footer
from db import load_all, apply_filters

theme = init_theme()

orders, order_logs, customers, delivery_men = load_all()

# ── Sidebar filters ─────────────────────────────────────────
st.sidebar.markdown("##### 🔍 Filters")

min_date = orders["date"].min()
max_date = orders["date"].max()
date_range = st.sidebar.date_input("📅 Date range", value=(min_date, max_date),
                                    min_value=min_date, max_value=max_date)

all_cities = sorted(orders["delivery_city"].unique())
sel_cities = st.sidebar.multiselect("🏙️ Delivery city", all_cities, default=[])

all_statuses = sorted(orders["order_status"].unique())
sel_statuses = st.sidebar.multiselect("📋 Order status", all_statuses, default=[])

if st.sidebar.button("🔄 Reset filters", use_container_width=True):
    st.rerun()

st.sidebar.divider()
st.sidebar.markdown(f"""
<div style="background:{theme['card_bg']}; border-radius:10px; padding:12px 16px;
            font-size:0.82rem; color:{theme['text_muted']};">
    <strong style="color:{theme['text']};">📊 Dataset Summary</strong><br>
    📅 {min_date} → {max_date}<br>
    📦 {len(orders):,} orders<br>
    🚴 {len(delivery_men)} delivery riders<br>
    👥 {len(customers)} customers<br>
    🏙️ {len(all_cities)} cities served
</div>
""", unsafe_allow_html=True)

# ── Apply filters ────────────────────────────────────────────
filt = apply_filters(orders, sel_cities, sel_statuses, date_range)
showing = len(filt)

# ── Hero Banner ──────────────────────────────────────────────
st.markdown(f"""
<div class="hero-banner">
    <div class="hero-icon">📦</div>
    <div>
        <h1>Operations Overview</h1>
        <p>Real-time logistics performance dashboard · Showing {showing:,} of {len(orders):,} orders</p>
    </div>
</div>
""", unsafe_allow_html=True)

# ── KPI Row 1 ────────────────────────────────────────────────
delivered = len(filt[filt["order_status"] == "Delivery"])
returned = len(filt[filt["order_status"] == "Return"])
lost = len(filt[filt["order_status"] == "Lost"])
success_rate = (delivered / showing * 100) if showing else 0
return_rate = (returned / showing * 100) if showing else 0
lost_rate = (lost / showing * 100) if showing else 0

st.markdown(f"""
<div class="kpi-row">
    <div class="kpi-card">
        <div class="kpi-label">📦 Total Orders</div>
        <div class="kpi-value">{showing:,}</div>
        <div class="kpi-sub">After filters applied</div>
    </div>
    <div class="kpi-card green">
        <div class="kpi-label">✅ Delivered</div>
        <div class="kpi-value">{delivered:,}</div>
        <div class="kpi-sub">{success_rate:.1f}% success rate</div>
    </div>
    <div class="kpi-card red">
        <div class="kpi-label">↩️ Returned</div>
        <div class="kpi-value">{returned:,}</div>
        <div class="kpi-sub">{return_rate:.1f}% return rate</div>
    </div>
    <div class="kpi-card red">
        <div class="kpi-label">❌ Lost</div>
        <div class="kpi-value">{lost:,}</div>
        <div class="kpi-sub">{lost_rate:.1f}% of total</div>
    </div>
</div>
""", unsafe_allow_html=True)

# ── KPI Row 2 ────────────────────────────────────────────────
sla_breach_count = int(filt["sla_breached"].sum())
sla_rate = (sla_breach_count / showing * 100) if showing else 0
sla_on_time = showing - sla_breach_count
avg_aging = filt["aging_hours"].mean() if showing else 0
cc_count = len(order_logs[order_logs["description"].str.contains("City Change", case=False, na=False)])
daily_avg = filt.groupby("date").size().mean() if showing else 0

st.markdown(f"""
<div class="kpi-row">
    <div class="kpi-card blue">
        <div class="kpi-label">⏱️ Avg Aging Time</div>
        <div class="kpi-value">{avg_aging:.1f} hrs</div>
        <div class="kpi-sub">Pickup → Delivery</div>
    </div>
    <div class="kpi-card {'green' if sla_rate < 30 else 'red'}">
        <div class="kpi-label">🚨 SLA Breaches</div>
        <div class="kpi-value">{sla_breach_count:,}</div>
        <div class="kpi-sub">{sla_rate:.1f}% breach rate</div>
    </div>
    <div class="kpi-card">
        <div class="kpi-label">🔄 City Changes</div>
        <div class="kpi-value">{cc_count:,}</div>
        <div class="kpi-sub">Mid-delivery redirections</div>
    </div>
    <div class="kpi-card blue">
        <div class="kpi-label">📊 Daily Avg Orders</div>
        <div class="kpi-value">{daily_avg:.0f}</div>
        <div class="kpi-sub">Orders per day average</div>
    </div>
</div>
""", unsafe_allow_html=True)

# ── Charts ───────────────────────────────────────────────────
PL = get_plotly_layout()
GC = get_grid_color()

st.markdown('<div class="section-header"><h3>📈 Performance Analytics</h3></div>', unsafe_allow_html=True)

col1, col2 = st.columns(2)

with col1:
    st.markdown('<div class="chart-container">', unsafe_allow_html=True)
    st.markdown("**Outcome Distribution**")
    status_df = filt["order_status"].value_counts().reset_index()
    status_df.columns = ["Status", "Count"]
    fig = px.pie(status_df, names="Status", values="Count",
                 color="Status", color_discrete_map=COLORS, hole=0.55)
    fig.update_traces(textinfo="percent+value", textposition="inside", textfont_size=14)
    fig.update_layout(margin=dict(t=20, b=20, l=10, r=10), height=370,
                      legend=dict(orientation="h", y=-0.1), **PL)
    st.plotly_chart(fig, use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)

with col2:
    st.markdown('<div class="chart-container">', unsafe_allow_html=True)
    st.markdown("**Daily Order Trend**")
    daily = filt.groupby("date").size().reset_index(name="Orders")
    fig = px.area(daily, x="date", y="Orders", color_discrete_sequence=["#e8590c"])
    fig.update_layout(margin=dict(t=20, b=30, l=40, r=10), height=370,
                      xaxis_title="", yaxis_title="Orders", hovermode="x unified", **PL)
    fig.update_xaxes(gridcolor=GC); fig.update_yaxes(gridcolor=GC)
    st.plotly_chart(fig, use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)

# ── SLA Compliance ───────────────────────────────────────────
st.markdown('<div class="section-header"><h3>🚨 SLA Compliance</h3></div>', unsafe_allow_html=True)
st.caption("Same-city SLA = 24 hours · Outside-city SLA = 48 hours (from pickup to delivery)")

col3, col4 = st.columns([1, 2])

with col3:
    st.markdown('<div class="chart-container">', unsafe_allow_html=True)
    st.markdown("**SLA Overview**")
    sla_df = pd.DataFrame({"Status": ["Within SLA", "Breached"],
                            "Count": [sla_on_time, sla_breach_count]})
    fig = px.pie(sla_df, names="Status", values="Count", hole=0.6,
                 color="Status", color_discrete_map={"Within SLA":"#2b9348","Breached":"#d00000"})
    fig.update_traces(textinfo="percent+value", textfont_size=14)
    fig.update_layout(margin=dict(t=20, b=20, l=10, r=10), height=350,
                      legend=dict(orientation="h", y=-0.15), **PL)
    st.plotly_chart(fig, use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)

with col4:
    st.markdown('<div class="chart-container">', unsafe_allow_html=True)
    st.markdown("**SLA Compliance by City**")
    sla_city = filt.groupby("delivery_city").agg(
        total=("order_id", "count"), breached=("sla_breached", "sum"),
    ).reset_index()
    sla_city["on_time"] = sla_city["total"] - sla_city["breached"]
    sla_city = sla_city.sort_values("total", ascending=True)

    fig = go.Figure()
    fig.add_trace(go.Bar(y=sla_city["delivery_city"], x=sla_city["on_time"],
                         name="Within SLA", marker_color="#2b9348", orientation="h"))
    fig.add_trace(go.Bar(y=sla_city["delivery_city"], x=sla_city["breached"],
                         name="Breached", marker_color="#d00000", orientation="h"))
    fig.update_layout(barmode="stack", height=350,
                      margin=dict(t=20, b=30, l=100, r=10),
                      legend=dict(orientation="h", y=1.08), xaxis_title="Orders", **PL)
    fig.update_xaxes(gridcolor=GC); fig.update_yaxes(gridcolor=GC)
    st.plotly_chart(fig, use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)

# ── City Volume ──────────────────────────────────────────────
st.markdown('<div class="section-header"><h3>🏙️ City-wise Volume</h3></div>', unsafe_allow_html=True)

st.markdown('<div class="chart-container">', unsafe_allow_html=True)
city_st = filt.groupby(["delivery_city", "order_status"]).size().unstack(fill_value=0)
city_st["_tot"] = city_st.sum(axis=1)
city_st = city_st.sort_values("_tot", ascending=False).drop(columns="_tot").reset_index()

fig = go.Figure()
for status, color in COLORS.items():
    if status in city_st.columns:
        fig.add_trace(go.Bar(x=city_st["delivery_city"], y=city_st[status],
                             name=status, marker_color=color))
fig.update_layout(barmode="stack", height=400,
                  margin=dict(t=20, b=50, l=40, r=10),
                  legend=dict(orientation="h", y=1.06),
                  yaxis_title="Orders", xaxis_title="", **PL)
fig.update_xaxes(gridcolor=GC); fig.update_yaxes(gridcolor=GC)
st.plotly_chart(fig, use_container_width=True)
st.markdown('</div>', unsafe_allow_html=True)

# ── Top Delivery Men ─────────────────────────────────────────
st.markdown('<div class="section-header"><h3>🏆 Top Performing Riders</h3></div>', unsafe_allow_html=True)

rider_stats = filt.groupby("delivery_man_id").agg(
    total=("order_id","count"),
    delivered=("order_status", lambda x: (x=="Delivery").sum()),
).reset_index()
rider_stats["success_rate"] = (rider_stats["delivered"] / rider_stats["total"] * 100).round(1)
rider_stats = rider_stats.merge(delivery_men[["id","name","working_area"]],
                                 left_on="delivery_man_id", right_on="id", how="left")
top10 = rider_stats.nlargest(10, "total")

st.markdown('<div class="chart-container">', unsafe_allow_html=True)
fig = px.bar(top10, x="name", y="total", color="success_rate",
             color_continuous_scale=["#d00000","#f76707","#2b9348"],
             range_color=[0, 100], text="total",
             hover_data=["working_area","delivered","success_rate"])
fig.update_traces(textposition="outside")
fig.update_layout(margin=dict(t=20, b=60, l=40, r=10), height=380,
                  xaxis_title="", yaxis_title="Total Orders",
                  coloraxis_colorbar_title="Success %", xaxis_tickangle=-35, **PL)
fig.update_xaxes(gridcolor=GC); fig.update_yaxes(gridcolor=GC)
st.plotly_chart(fig, use_container_width=True)
st.markdown('</div>', unsafe_allow_html=True)

# ── Footer ───────────────────────────────────────────────────
st.markdown("""
<div class="footer-bar">
    <strong>CarryBee Express Ltd.</strong> — Data Analyst Technical Assessment<br>
    Daffodil International University<br>
    Mariam Az Samia (0242310005101777) · Sarifa Siddika (0242310005101838) · Sabequn Nahar Santa (0242310005101518)
</div>
""", unsafe_allow_html=True)

sidebar_footer(theme)
