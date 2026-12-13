import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import timedelta

# ── Page config ──────────────────────────────────────────────
st.set_page_config(
    page_title="CarryBee Express — Operations Dashboard",
    page_icon="🐝",
    layout="wide",
)

# ── Force light theme + Custom CSS ───────────────────────────
st.markdown("""
<style>
    /* Force light background */
    .stApp, .main, [data-testid="stAppViewContainer"] {
        background-color: #f8f9fa !important;
        color: #1a1a2e !important;
    }
    [data-testid="stHeader"] {
        background-color: #f8f9fa !important;
    }
    [data-testid="stSidebar"] {
        background-color: #ffffff !important;
    }
    /* KPI tiles */
    div[data-testid="stMetric"] {
        background: #ffffff !important;
        border-radius: 12px;
        padding: 16px 20px;
        box-shadow: 0 1px 4px rgba(0,0,0,0.08);
        border-left: 4px solid #0d6efd;
    }
    div[data-testid="stMetric"] label,
    div[data-testid="stMetric"] [data-testid="stMetricValue"],
    div[data-testid="stMetric"] [data-testid="stMetricLabel"] {
        color: #1a1a2e !important;
    }
    /* Headings */
    h1, h2, h3, .stMarkdown p, .stMarkdown span {
        color: #1a1a2e !important;
    }
    /* Dividers */
    hr { border-color: #dee2e6 !important; }
    /* Dataframe */
    [data-testid="stDataFrame"] {
        background: #ffffff !important;
    }
</style>
""", unsafe_allow_html=True)

# ── Load data ────────────────────────────────────────────────
@st.cache_data
def load_data():
    orders = pd.read_excel("orders.xlsx")
    order_logs = pd.read_excel("order_logs.xlsx")
    customers = pd.read_excel("customers.xlsx")
    delivery_men = pd.read_excel("delivery_men.xlsx")

    # Parse dates
    orders["order_pickup_date"] = pd.to_datetime(orders["order_pickup_date"])
    orders["order_delivery_date"] = pd.to_datetime(orders["order_delivery_date"])
    delivery_men["joining_date"] = pd.to_datetime(delivery_men["joining_date"])
    order_logs["log_creation_time"] = pd.to_datetime(order_logs["log_creation_time"])

    # Derived columns
    orders["delivery_hours"] = (
        orders["order_delivery_date"] - orders["order_pickup_date"]
    ).dt.total_seconds() / 3600

    orders["same_city"] = orders["pickup_city"] == orders["delivery_city"]
    orders["sla_limit_hours"] = orders["same_city"].map({True: 24, False: 48})
    orders["sla_breached"] = orders["delivery_hours"] > orders["sla_limit_hours"]

    # Customer city from address (after last comma)
    customers["registered_city"] = customers["address"].str.split(",").str[-1].str.strip()

    return orders, order_logs, customers, delivery_men


orders, order_logs, customers, delivery_men = load_data()

# ── Header ───────────────────────────────────────────────────
st.markdown("# 🐝 CarryBee Express — Operations Dashboard")
st.markdown("Real-time monitoring of delivery performance, SLA compliance, and city-level operations.")
st.divider()

# ── KPI Tiles ────────────────────────────────────────────────
total = len(orders)
delivered = len(orders[orders["order_status"] == "Delivery"])
returned = len(orders[orders["order_status"] == "Return"])
lost = len(orders[orders["order_status"] == "Lost"])
success_rate = delivered / total * 100
return_rate = returned / total * 100

# SLA breaches among delivered orders
delivered_orders = orders[orders["order_status"] == "Delivery"]
sla_breaches = delivered_orders["sla_breached"].sum()
sla_breach_pct = sla_breaches / len(delivered_orders) * 100

# City changes
city_changes = len(order_logs[order_logs["description"].str.contains("City Change", case=False, na=False)])

k1, k2, k3, k4, k5, k6 = st.columns(6)
k1.metric("Total Orders", f"{total:,}")
k2.metric("Success Rate", f"{success_rate:.1f}%")
k3.metric("Return Rate", f"{return_rate:.1f}%")
k4.metric("Lost Parcels", f"{lost:,}")
k5.metric("SLA Breaches", f"{int(sla_breaches):,}", help="Among delivered orders only")
k6.metric("City Changes", f"{city_changes:,}")

st.divider()

# ── Row 1: Order Status + Daily Volume ───────────────────────
col1, col2 = st.columns(2)

with col1:
    st.subheader("Order Status Breakdown")
    status_counts = orders["order_status"].value_counts().reset_index()
    status_counts.columns = ["Status", "Count"]
    color_map = {"Delivery": "#10b981", "Return": "#f59e0b", "Lost": "#ef4444"}
    fig = px.pie(
        status_counts, names="Status", values="Count",
        color="Status", color_discrete_map=color_map,
        hole=0.45,
    )
    fig.update_traces(textinfo="label+percent+value", textposition="outside")
    fig.update_layout(
        showlegend=False, margin=dict(t=20, b=20, l=20, r=20),
        height=380,
    )
    st.plotly_chart(fig, use_container_width=True)

with col2:
    st.subheader("Daily Order Volume")
    daily = orders.groupby(orders["order_pickup_date"].dt.date).size().reset_index()
    daily.columns = ["Date", "Orders"]
    fig = px.line(
        daily, x="Date", y="Orders",
        color_discrete_sequence=["#0d6efd"],
    )
    fig.update_layout(
        xaxis_title="", yaxis_title="Orders",
        margin=dict(t=20, b=40, l=40, r=20),
        height=380, hovermode="x unified",
    )
    fig.update_traces(line=dict(width=2), fill="tozeroy", fillcolor="rgba(13,111,253,0.08)")
    st.plotly_chart(fig, use_container_width=True)

# ── Row 2: Orders by City (stacked bar) ─────────────────────
st.subheader("Orders by Delivery City")

city_status = orders.groupby(["delivery_city", "order_status"]).size().unstack(fill_value=0)
# Sort by total descending
city_status["_total"] = city_status.sum(axis=1)
city_status = city_status.sort_values("_total", ascending=False).drop(columns="_total")
city_status = city_status.reset_index()

fig = go.Figure()
for status, color in [("Delivery", "#10b981"), ("Return", "#f59e0b"), ("Lost", "#ef4444")]:
    if status in city_status.columns:
        fig.add_trace(go.Bar(
            x=city_status["delivery_city"],
            y=city_status[status],
            name=status,
            marker_color=color,
        ))
fig.update_layout(
    barmode="stack",
    xaxis_title="", yaxis_title="Number of Orders",
    margin=dict(t=20, b=40, l=40, r=20),
    height=420, legend=dict(orientation="h", y=1.08),
)
st.plotly_chart(fig, use_container_width=True)

# ── Row 3: SLA Breaches by City + City Change Reasons ────────
col3, col4 = st.columns(2)

with col3:
    st.subheader("SLA Breaches by City (Delivered)")
    sla_city = delivered_orders.groupby("delivery_city")["sla_breached"].agg(
        breached="sum", total="count"
    ).reset_index()
    sla_city["on_time"] = sla_city["total"] - sla_city["breached"]
    sla_city = sla_city.sort_values("total", ascending=True)

    fig = go.Figure()
    fig.add_trace(go.Bar(
        y=sla_city["delivery_city"], x=sla_city["on_time"],
        name="On-time", marker_color="#10b981", orientation="h",
    ))
    fig.add_trace(go.Bar(
        y=sla_city["delivery_city"], x=sla_city["breached"],
        name="SLA Breached", marker_color="#ef4444", orientation="h",
    ))
    fig.update_layout(
        barmode="stack",
        xaxis_title="Number of Orders", yaxis_title="",
        margin=dict(t=20, b=40, l=100, r=20),
        height=420, legend=dict(orientation="h", y=1.08),
    )
    st.plotly_chart(fig, use_container_width=True)

with col4:
    st.subheader("City Change Reasons")
    cc_logs = order_logs[order_logs["description"].str.contains("City Change", case=False, na=False)].copy()

    def extract_reason(desc):
        desc = str(desc)
        if "Wrong Address" in desc:
            return "Wrong Address"
        elif "Customer Request" in desc:
            return "Customer Request"
        elif "Border Area" in desc:
            return "Border Area"
        else:
            return "Unknown"

    cc_logs["reason"] = cc_logs["description"].apply(extract_reason)
    reason_counts = cc_logs["reason"].value_counts().reset_index()
    reason_counts.columns = ["Reason", "Count"]

    color_seq = ["#0d6efd", "#8b5cf6", "#06b6d4", "#f59e0b"]
    fig = px.pie(
        reason_counts, names="Reason", values="Count",
        color_discrete_sequence=color_seq,
        hole=0.45,
    )
    fig.update_traces(textinfo="label+percent+value", textposition="outside")
    fig.update_layout(
        showlegend=False,
        margin=dict(t=20, b=20, l=20, r=20),
        height=420,
    )
    st.plotly_chart(fig, use_container_width=True)

# ── Row 4: Order Lifecycle Funnel ────────────────────────────
st.subheader("Order Lifecycle Funnel")

status_order = ["Created", "Picked", "In Transit", "On Way", "Hold", "Delivery", "Return", "Lost"]
funnel_data = []
for s in status_order:
    if s in ["Delivery", "Return", "Lost"]:
        count = len(orders[orders["order_status"] == s])
    elif s == "Hold":
        count = order_logs[order_logs["current_status"].str.contains("Hold", case=False, na=False)]["order_id"].nunique()
    else:
        count = total  # All orders pass through Created/Picked/In Transit/On Way

funnel_data.append({"Stage": s, "Count": count})

funnel_df = pd.DataFrame(funnel_data)
colors = ["#0d6efd", "#0d6efd", "#ef4444", "#0d6efd", "#f59e0b", "#10b981", "#f59e0b", "#ef4444"]

fig = go.Figure(go.Bar(
    y=funnel_df["Stage"],
    x=funnel_df["Count"],
    orientation="h",
    marker_color=colors,
    text=funnel_df["Count"],
    textposition="auto",
))
fig.update_layout(
    xaxis_title="Count", yaxis_title="",
    yaxis=dict(categoryorder="array", categoryarray=list(reversed(status_order))),
    margin=dict(t=20, b=40, l=100, r=20),
    height=380,
)
st.plotly_chart(fig, use_container_width=True)

# ── Row 5: Top 10 Delivery Men ───────────────────────────────
st.subheader("Top 10 Delivery Men by Successful Deliveries")

dm_stats = orders.merge(delivery_men, left_on="delivery_man_id", right_on="id", suffixes=("", "_dm"))
dm_delivered = dm_stats[dm_stats["order_status"] == "Delivery"].groupby(
    ["delivery_man_id", "name", "working_area"]
).size().reset_index(name="deliveries")

dm_returned = dm_stats[dm_stats["order_status"] == "Return"].groupby("delivery_man_id").size().reset_index(name="returns")
dm_total = dm_stats.groupby("delivery_man_id").size().reset_index(name="total_orders")

dm_table = dm_delivered.merge(dm_returned, on="delivery_man_id", how="left")
dm_table = dm_table.merge(dm_total, on="delivery_man_id", how="left")
dm_table["returns"] = dm_table["returns"].fillna(0).astype(int)
dm_table["success_rate"] = (dm_table["deliveries"] / dm_table["total_orders"] * 100).round(1)
dm_table = dm_table.sort_values("deliveries", ascending=False).head(10).reset_index(drop=True)
dm_table.index += 1
dm_table.index.name = "Rank"

display_df = dm_table[["delivery_man_id", "name", "working_area", "deliveries", "returns", "total_orders", "success_rate"]].copy()
display_df.columns = ["DM ID", "Name", "City", "Deliveries", "Returns", "Total", "Success Rate %"]

st.dataframe(display_df, use_container_width=True, height=420)

# ── Footer ───────────────────────────────────────────────────
st.divider()
st.markdown(
    "<p style='text-align:center; color:#888; font-size:13px;'>"
    "CarryBee Express Ltd. — Data Analyst Technical Assessment | "
    "Dashboard built with Streamlit &amp; Plotly"
    "</p>",
    unsafe_allow_html=True,
)
