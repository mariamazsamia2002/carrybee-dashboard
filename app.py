import streamlit as st

st.set_page_config(
    page_title="CarryBee Express — Logistics Analytics",
    page_icon="📦",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Shared CSS ───────────────────────────────────────────────
st.markdown("""
<style>
    div[data-testid="stMetric"] {
        background: #ffffff;
        border-radius: 10px;
        padding: 14px 18px;
        box-shadow: 0 2px 6px rgba(0,0,0,0.06);
        border-top: 3px solid #e8590c;
    }
    .block-container { padding-top: 1.5rem; }
</style>
""", unsafe_allow_html=True)

from db import load_all, apply_filters
import pandas as pd

orders, order_logs, customers, delivery_men = load_all()

# ── Sidebar filters ──────────────────────────────────────────
st.sidebar.image("https://em-content.zobj.net/source/twitter/408/package_1f4e6.png", width=50)
st.sidebar.title("CarryBee Express")
st.sidebar.caption("Logistics Analytics Hub")
st.sidebar.divider()

min_date = orders["date"].min()
max_date = orders["date"].max()

date_range = st.sidebar.date_input(
    "Date range", value=(min_date, max_date), min_value=min_date, max_value=max_date
)

all_cities = sorted(orders["delivery_city"].unique())
sel_cities = st.sidebar.multiselect("Delivery city", all_cities, default=[])

all_statuses = sorted(orders["order_status"].unique())
sel_statuses = st.sidebar.multiselect("Order status", all_statuses, default=[])

if st.sidebar.button("Reset filters", use_container_width=True):
    st.rerun()

st.sidebar.divider()
st.sidebar.caption(f"Data: {min_date} → {max_date}")
st.sidebar.caption(f"{len(orders):,} orders · {len(delivery_men)} riders · {len(customers)} customers")

# ── Apply filters ────────────────────────────────────────────
filt = apply_filters(orders, sel_cities, sel_statuses, date_range)
showing = len(filt)
total_all = len(orders)

# ── Main content ─────────────────────────────────────────────
st.markdown("## 📦 Operations Overview")
st.caption(f"Showing **{showing:,}** of {total_all:,} orders")

# ── KPI Row 1 ────────────────────────────────────────────────
delivered = len(filt[filt["order_status"] == "Delivery"])
returned = len(filt[filt["order_status"] == "Return"])
lost = len(filt[filt["order_status"] == "Lost"])
success_rate = (delivered / showing * 100) if showing else 0
return_rate = (returned / showing * 100) if showing else 0
avg_aging = filt["aging_hours"].mean() if showing else 0

k1, k2, k3, k4 = st.columns(4)
k1.metric("Total Orders", f"{showing:,}", help="After filters applied")
k2.metric("Delivered", f"{delivered:,}", f"{success_rate:.1f}% success")
k3.metric("Returned", f"{returned:,}", f"{return_rate:.1f}% rate")
k4.metric("Lost", f"{lost:,}", f"{lost/showing*100:.1f}% of total" if showing else "—")

# ── KPI Row 2 ────────────────────────────────────────────────
sla_breach_count = filt["sla_breached"].sum()
sla_rate = (sla_breach_count / showing * 100) if showing else 0
cc_count = len(order_logs[order_logs["description"].str.contains("City Change", case=False, na=False)])
daily_avg = filt.groupby("date").size().mean() if showing else 0

k5, k6, k7, k8 = st.columns(4)
k5.metric("Avg Aging", f"{avg_aging:.1f} hrs", help="Pickup → Delivery")
k6.metric("SLA Breaches", f"{int(sla_breach_count):,}", f"{sla_rate:.1f}% breach rate")
k7.metric("City Changes", f"{cc_count:,}")
k8.metric("Daily Avg Orders", f"{daily_avg:.0f}", help="Average orders per day")

st.divider()

# ── Charts ───────────────────────────────────────────────────
import plotly.express as px
import plotly.graph_objects as go

COLORS = {"Delivery": "#2b9348", "Return": "#e8590c", "Lost": "#d00000"}

col1, col2 = st.columns(2)

with col1:
    st.markdown("#### Outcome Mix")
    status_df = filt["order_status"].value_counts().reset_index()
    status_df.columns = ["Status", "Count"]
    fig = px.pie(status_df, names="Status", values="Count",
                 color="Status", color_discrete_map=COLORS,
                 hole=0.5)
    fig.update_traces(textinfo="percent+value", textposition="inside",
                      textfont_size=13)
    fig.update_layout(margin=dict(t=10, b=10, l=10, r=10), height=350,
                      legend=dict(orientation="h", y=-0.1))
    st.plotly_chart(fig, use_container_width=True)

with col2:
    st.markdown("#### Daily Order Trend")
    daily = filt.groupby("date").size().reset_index(name="Orders")
    fig = px.area(daily, x="date", y="Orders",
                  color_discrete_sequence=["#e8590c"])
    fig.update_layout(margin=dict(t=10, b=30, l=40, r=10), height=350,
                      xaxis_title="", yaxis_title="Orders", hovermode="x unified")
    st.plotly_chart(fig, use_container_width=True)

# ── SLA Breach breakdown ─────────────────────────────────────
st.markdown("#### SLA Compliance by Delivery City")
st.caption("Same-city SLA = 24 hrs · Outside-city SLA = 48 hrs")

sla_city = filt.groupby("delivery_city").agg(
    total=("order_id", "count"),
    breached=("sla_breached", "sum"),
).reset_index()
sla_city["on_time"] = sla_city["total"] - sla_city["breached"]
sla_city["breach_pct"] = (sla_city["breached"] / sla_city["total"] * 100).round(1)
sla_city = sla_city.sort_values("total", ascending=True)

fig = go.Figure()
fig.add_trace(go.Bar(y=sla_city["delivery_city"], x=sla_city["on_time"],
                     name="Within SLA", marker_color="#2b9348", orientation="h"))
fig.add_trace(go.Bar(y=sla_city["delivery_city"], x=sla_city["breached"],
                     name="Breached", marker_color="#d00000", orientation="h"))
fig.update_layout(barmode="stack", height=400,
                  margin=dict(t=10, b=30, l=100, r=10),
                  legend=dict(orientation="h", y=1.06),
                  xaxis_title="Number of Orders")
st.plotly_chart(fig, use_container_width=True)

# ── Orders by City stacked ───────────────────────────────────
st.markdown("#### Volume by Delivery City")
city_st = filt.groupby(["delivery_city", "order_status"]).size().unstack(fill_value=0)
city_st["_tot"] = city_st.sum(axis=1)
city_st = city_st.sort_values("_tot", ascending=False).drop(columns="_tot").reset_index()

fig = go.Figure()
for status, color in COLORS.items():
    if status in city_st.columns:
        fig.add_trace(go.Bar(x=city_st["delivery_city"], y=city_st[status],
                             name=status, marker_color=color))
fig.update_layout(barmode="stack", height=400,
                  margin=dict(t=10, b=40, l=40, r=10),
                  legend=dict(orientation="h", y=1.06),
                  yaxis_title="Orders")
st.plotly_chart(fig, use_container_width=True)

# ── Footer ───────────────────────────────────────────────────
st.divider()
st.caption("CarryBee Express Ltd. — Data Analyst Assessment · Built with Streamlit & Plotly")
