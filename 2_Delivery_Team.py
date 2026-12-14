import streamlit as st
st.set_page_config(page_title="Delivery Team — CarryBee", page_icon="🚴", layout="wide")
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
all_areas = sorted(delivery_men["working_area"].dropna().unique())
sel_areas = st.sidebar.multiselect("🗺️ Working area", all_areas, default=[])

filt = orders.copy()
if sel_areas:
    rider_ids = delivery_men[delivery_men["working_area"].isin(sel_areas)]["id"]
    filt = filt[filt["delivery_man_id"].isin(rider_ids)]

# ── Hero ─────────────────────────────────────────────────────
st.markdown("""
<div class="hero-banner">
    <div class="hero-icon">🚴</div>
    <div>
        <h1>Delivery Team</h1>
        <p>Rider performance, tenure analysis & return-ratio breakdown</p>
    </div>
</div>
""", unsafe_allow_html=True)

# Rider stats
rider_stats = filt.groupby("delivery_man_id").agg(
    total=("order_id", "count"),
    delivered=("order_status", lambda x: (x == "Delivery").sum()),
    returned=("order_status", lambda x: (x == "Return").sum()),
).reset_index()
rider_stats["return_ratio"] = (rider_stats["returned"] / rider_stats["total"] * 100).round(1)
rider_stats["success_rate"] = (rider_stats["delivered"] / rider_stats["total"] * 100).round(1)
rider_stats = rider_stats.merge(delivery_men, left_on="delivery_man_id", right_on="id", how="left")

max_date = orders["order_delivery_date"].dropna().max()
if pd.notna(max_date):
    rider_stats["tenure_days"] = (max_date - pd.to_datetime(rider_stats["joining_date"])).dt.days
else:
    rider_stats["tenure_days"] = 0

# KPIs
avg_return = rider_stats["return_ratio"].mean() if len(rider_stats) else 0
flagged = rider_stats[(rider_stats["tenure_days"] > 30) & (rider_stats["return_ratio"] > 20)]
top_rider = rider_stats.loc[rider_stats["success_rate"].idxmax()] if len(rider_stats) else None

st.markdown(f"""
<div class="kpi-row">
    <div class="kpi-card blue">
        <div class="kpi-label">🚴 Active Riders</div>
        <div class="kpi-value">{len(rider_stats)}</div>
        <div class="kpi-sub">With assigned orders</div>
    </div>
    <div class="kpi-card">
        <div class="kpi-label">📊 Avg Return Ratio</div>
        <div class="kpi-value">{avg_return:.1f}%</div>
        <div class="kpi-sub">Across all riders</div>
    </div>
    <div class="kpi-card red">
        <div class="kpi-label">🚨 Flagged Riders</div>
        <div class="kpi-value">{len(flagged)}</div>
        <div class="kpi-sub">&gt;30d tenure & &gt;20% returns</div>
    </div>
    <div class="kpi-card green">
        <div class="kpi-label">🏆 Top Performer</div>
        <div class="kpi-value">{top_rider["name_x"] if top_rider is not None else "—"}</div>
        <div class="kpi-sub">{top_rider["success_rate"]:.1f}% success</div>
    </div>
</div>
""", unsafe_allow_html=True)

# ── Charts row 1 ─────────────────────────────────────────────
st.markdown('<div class="section-header"><h3>📊 Top Performers</h3></div>', unsafe_allow_html=True)
c1, c2 = st.columns(2)

with c1:
    st.markdown('<div class="chart-container">', unsafe_allow_html=True)
    st.markdown("**Top 15 Riders by Success Rate**")
    top15 = rider_stats.nlargest(15, "success_rate")
    colors = ["#2b9348" if v >= 80 else "#f76707" if v >= 60 else "#d00000" for v in top15["success_rate"]]
    fig = px.bar(top15, x="name_x", y="success_rate",
                 text=top15["success_rate"].apply(lambda x: f"{x:.0f}%"))
    fig.update_traces(textposition="outside", marker_color=colors)
    fig.update_layout(height=420, margin=dict(t=20, b=80, l=40, r=10),
                      xaxis_title="", yaxis_title="Success Rate %",
                      xaxis_tickangle=-45, **PL)
    fig.update_xaxes(gridcolor=GC); fig.update_yaxes(gridcolor=GC)
    st.plotly_chart(fig, use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)

with c2:
    st.markdown('<div class="chart-container">', unsafe_allow_html=True)
    st.markdown("**Return Ratio Distribution**")
    fig = px.histogram(rider_stats, x="return_ratio", nbins=20,
                       color_discrete_sequence=["#e8590c"])
    fig.add_vline(x=20, line_dash="dash", line_color="#d00000",
                  annotation_text="20% threshold", annotation_position="top right")
    fig.update_layout(height=420, margin=dict(t=20, b=50, l=40, r=10),
                      xaxis_title="Return Ratio %", yaxis_title="# Riders", **PL)
    fig.update_xaxes(gridcolor=GC); fig.update_yaxes(gridcolor=GC)
    st.plotly_chart(fig, use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)

# ── Charts row 2 ─────────────────────────────────────────────
st.markdown('<div class="section-header"><h3>⏱️ Tenure & Area Analysis</h3></div>', unsafe_allow_html=True)
c3, c4 = st.columns(2)

with c3:
    st.markdown('<div class="chart-container">', unsafe_allow_html=True)
    st.markdown("**Tenure vs Return Ratio**")
    fig = px.scatter(rider_stats, x="tenure_days", y="return_ratio",
                     size="total", color="success_rate",
                     color_continuous_scale=["#d00000","#f76707","#2b9348"],
                     hover_data=["name_x","total"],
                     labels={"tenure_days":"Tenure (days)","return_ratio":"Return Ratio %"})
    fig.add_hline(y=20, line_dash="dash", line_color="#d00000", opacity=0.5)
    fig.add_vline(x=30, line_dash="dash", line_color="#868e96", opacity=0.5)
    fig.update_layout(height=420, margin=dict(t=20, b=50, l=40, r=10), **PL)
    fig.update_xaxes(gridcolor=GC); fig.update_yaxes(gridcolor=GC)
    st.plotly_chart(fig, use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)

with c4:
    st.markdown('<div class="chart-container">', unsafe_allow_html=True)
    st.markdown("**Riders by Working Area**")
    area_counts = delivery_men["working_area"].value_counts().reset_index()
    area_counts.columns = ["area", "count"]
    fig = px.bar(area_counts, x="area", y="count",
                 color_discrete_sequence=["#f76707"], text="count")
    fig.update_traces(textposition="outside")
    fig.update_layout(height=420, margin=dict(t=20, b=80, l=40, r=10),
                      xaxis_title="", yaxis_title="# Riders",
                      xaxis_tickangle=-45, **PL)
    fig.update_xaxes(gridcolor=GC); fig.update_yaxes(gridcolor=GC)
    st.plotly_chart(fig, use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)

# ── Flagged riders table ─────────────────────────────────────
st.markdown('<div class="section-header"><h3>🚨 Flagged Riders (Q5: Tenure &gt; 30 days & Return Ratio &gt; 20%)</h3></div>', unsafe_allow_html=True)
if len(flagged):
    display_flagged = flagged[["name_x","working_area","tenure_days","total",
                                "delivered","returned","return_ratio","success_rate"]].copy()
    display_flagged.columns = ["Name","Area","Tenure (days)","Total","Delivered",
                                "Returned","Return %","Success %"]
    st.dataframe(display_flagged.sort_values("Return %", ascending=False),
                 use_container_width=True, hide_index=True)
else:
    st.info("No riders match the flagged criteria with current filters.")

# ── Full table ───────────────────────────────────────────────
st.markdown('<div class="section-header"><h3>📋 Full Rider Performance Table</h3></div>', unsafe_allow_html=True)
display_all = rider_stats[["name_x","working_area","tenure_days","total",
                            "delivered","returned","return_ratio","success_rate"]].copy()
display_all.columns = ["Name","Area","Tenure (days)","Total","Delivered",
                        "Returned","Return %","Success %"]
st.dataframe(display_all.sort_values("Total", ascending=False),
             use_container_width=True, hide_index=True)

st.markdown('<div class="footer-bar">CarryBee Express Ltd. — Delivery Team Analysis · Daffodil International University<br>Mariam Az Samia (0242310005101777) · Sarifa Siddika (0242310005101838) · Sabequn Nahar Santa (0242310005101518)</div>', unsafe_allow_html=True)


sidebar_footer(theme)
