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

# ── Force light theme + professional styling ─────────────────
st.markdown("""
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
        border-radius: 14px; padding: 28px 36px; margin-bottom: 24px;
        color: white; display: flex; align-items: center; gap: 20px;
    }
    .hero-banner h1 { margin: 0; font-size: 2rem; font-weight: 700; color: white; }
    .hero-banner p { margin: 4px 0 0; font-size: 1rem; opacity: 0.9; color: #ffe8cc; }
    .hero-icon { font-size: 3rem; }

    /* Metric cards */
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
        margin: 28px 0 14px; padding-bottom: 8px;
        border-bottom: 2px solid #ffe8cc;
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

    /* Fix Streamlit defaults for light mode */
    .stMarkdown, .stCaption, p, span, label, .stTextInput label,
    [data-testid="stMetricLabel"], [data-testid="stMetricValue"] {
        color: #212529 !important;
    }
    .stSelectbox label, .stMultiSelect label, .stDateInput label { color: #495057 !important; }

    /* Responsive */
    @media (max-width: 768px) { .kpi-row { grid-template-columns: repeat(2, 1fr); } }
</style>
""", unsafe_allow_html=True)

from db import load_all, apply_filters

orders, order_logs, customers, delivery_men = load_all()

# ── Sidebar ──────────────────────────────────────────────────
st.sidebar.markdown("""
<div style="text-align:center; padding:10px 0 6px;">
    <span style="font-size:2.5rem;">📦</span>
    <h2 style="margin:4px 0 0; color:#e8590c;">CarryBee Express</h2>
    <p style="margin:0; color:#868e96; font-size:0.85rem;">Logistics Analytics Hub</p>
</div>
""", unsafe_allow_html=True)
st.sidebar.divider()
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
<div style="background:white; border-radius:10px; padding:12px 16px; font-size:0.82rem; color:#495057;">
    <strong>📊 Dataset Summary</strong><br>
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
COLORS = {"Delivery": "#2b9348", "Return": "#e8590c", "Lost": "#d00000"}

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
                      legend=dict(orientation="h", y=-0.1),
                      paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                      font=dict(color="#212529"))
    st.plotly_chart(fig, use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)

with col2:
    st.markdown('<div class="chart-container">', unsafe_allow_html=True)
    st.markdown("**Daily Order Trend**")
    daily = filt.groupby("date").size().reset_index(name="Orders")
    fig = px.area(daily, x="date", y="Orders", color_discrete_sequence=["#e8590c"])
    fig.update_layout(margin=dict(t=20, b=30, l=40, r=10), height=370,
                      xaxis_title="", yaxis_title="Orders", hovermode="x unified",
                      paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                      font=dict(color="#212529"))
    fig.update_xaxes(gridcolor="#e9ecef"); fig.update_yaxes(gridcolor="#e9ecef")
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
                      legend=dict(orientation="h", y=-0.15),
                      paper_bgcolor="rgba(0,0,0,0)", font=dict(color="#212529"))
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
                      legend=dict(orientation="h", y=1.08), xaxis_title="Orders",
                      paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                      font=dict(color="#212529"))
    fig.update_xaxes(gridcolor="#e9ecef"); fig.update_yaxes(gridcolor="#e9ecef")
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
                  yaxis_title="Orders", xaxis_title="",
                  paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                  font=dict(color="#212529"))
fig.update_xaxes(gridcolor="#e9ecef"); fig.update_yaxes(gridcolor="#e9ecef")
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
                  coloraxis_colorbar_title="Success %", xaxis_tickangle=-35,
                  paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                  font=dict(color="#212529"))
fig.update_xaxes(gridcolor="#e9ecef"); fig.update_yaxes(gridcolor="#e9ecef")
st.plotly_chart(fig, use_container_width=True)
st.markdown('</div>', unsafe_allow_html=True)

# ── Footer ───────────────────────────────────────────────────
st.markdown("""
<div class="footer-bar">
    <strong>CarryBee Express Ltd.</strong> — Data Analyst Technical Assessment<br>
    Built with Streamlit · Plotly · PostgreSQL &nbsp;|&nbsp; Student ID: 65696
</div>
""", unsafe_allow_html=True)
