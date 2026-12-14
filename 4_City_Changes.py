import streamlit as st
st.set_page_config(page_title="City Changes — CarryBee", page_icon="🔄", layout="wide")
import pandas as pd
import plotly.express as px
from db import load_all
from styles import init_theme, get_plotly_layout, get_grid_color, COLORS, sidebar_footer

theme = init_theme()

orders, order_logs, customers, delivery_men = load_all()

PL = get_plotly_layout()
GC = get_grid_color()

# ── Hero ─────────────────────────────────────────────────────
st.markdown("""
<div class="hero-banner">
    <div class="hero-icon">🔄</div>
    <div>
        <h1>City Changes</h1>
        <p>Q3 & Q6 — Track mid-delivery city changes, address mismatches & route analysis</p>
    </div>
</div>
""", unsafe_allow_html=True)

# City change logs
city_changes = order_logs[order_logs["description"].str.contains("city changed", case=False, na=False)].copy()

# Parse from→to cities
import re
def parse_route(desc):
    m = re.search(r"from\s+(.+?)\s+to\s+(.+?)(?:\s*$|\s*\.)", str(desc), re.IGNORECASE)
    if m:
        return m.group(1).strip(), m.group(2).strip()
    return None, None

city_changes[["from_city","to_city"]] = city_changes["description"].apply(
    lambda x: pd.Series(parse_route(x))
)
city_changes = city_changes.dropna(subset=["from_city","to_city"])
city_changes["route"] = city_changes["from_city"] + " → " + city_changes["to_city"]
city_changes["change_date"] = pd.to_datetime(city_changes["log_creation_time"]).dt.date

# Customer address mismatch (Q3)
customers_addr = customers.copy()
customers_addr["registered_city"] = customers_addr["address"].str.split(",").str[-1].str.strip()
order_cust = orders.merge(customers_addr[["id","registered_city"]], left_on="customer_id", right_on="id", how="left")
mismatch = order_cust[order_cust["registered_city"] != order_cust["delivery_city"]]
distinct_mismatch = mismatch["customer_id"].nunique()

# KPIs
st.markdown(f"""
<div class="kpi-row">
    <div class="kpi-card blue">
        <div class="kpi-label">🔄 Total City Changes</div>
        <div class="kpi-value">{len(city_changes)}</div>
        <div class="kpi-sub">From order logs (Q6)</div>
    </div>
    <div class="kpi-card">
        <div class="kpi-label">🗺️ Unique Routes</div>
        <div class="kpi-value">{city_changes["route"].nunique()}</div>
        <div class="kpi-sub">Distinct from→to pairs</div>
    </div>
    <div class="kpi-card red">
        <div class="kpi-label">⚠️ Address Mismatches</div>
        <div class="kpi-value">{distinct_mismatch}</div>
        <div class="kpi-sub">Customers (Q3)</div>
    </div>
    <div class="kpi-card green">
        <div class="kpi-label">📦 Orders Affected</div>
        <div class="kpi-value">{city_changes["order_id"].nunique()}</div>
        <div class="kpi-sub">With city changes</div>
    </div>
</div>
""", unsafe_allow_html=True)

# ── Charts row 1 ─────────────────────────────────────────────
st.markdown('<div class="section-header"><h3>📊 City Change Patterns</h3></div>', unsafe_allow_html=True)
c1, c2 = st.columns(2)

with c1:
    st.markdown('<div class="chart-container">', unsafe_allow_html=True)
    st.markdown("**Top City Change Routes**")
    route_counts = city_changes["route"].value_counts().head(12).reset_index()
    route_counts.columns = ["route","count"]
    fig = px.bar(route_counts, y="route", x="count", orientation="h",
                 color_discrete_sequence=["#e8590c"], text="count")
    fig.update_traces(textposition="outside")
    fig.update_layout(height=420, margin=dict(t=20, b=30, l=160, r=40),
                      xaxis_title="Occurrences", yaxis_title="", **PL)
    fig.update_xaxes(gridcolor=GC); fig.update_yaxes(gridcolor=GC)
    st.plotly_chart(fig, use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)

with c2:
    st.markdown('<div class="chart-container">', unsafe_allow_html=True)
    st.markdown("**City Changes Over Time**")
    daily = city_changes.groupby("change_date").size().reset_index(name="count")
    fig = px.area(daily, x="change_date", y="count",
                  color_discrete_sequence=["#f76707"])
    fig.update_layout(height=420, margin=dict(t=20, b=50, l=40, r=10),
                      xaxis_title="", yaxis_title="Changes", **PL)
    fig.update_xaxes(gridcolor=GC); fig.update_yaxes(gridcolor=GC)
    st.plotly_chart(fig, use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)

# ── Charts row 2 ─────────────────────────────────────────────
st.markdown('<div class="section-header"><h3>🔍 Outcome & Mismatch Analysis</h3></div>', unsafe_allow_html=True)
c3, c4 = st.columns(2)

with c3:
    st.markdown('<div class="chart-container">', unsafe_allow_html=True)
    st.markdown("**Outcome After City Change**")
    cc_orders = city_changes.merge(orders[["order_id","order_status"]], on="order_id", how="left")
    outcome = cc_orders["order_status"].value_counts().reset_index()
    outcome.columns = ["status","count"]
    color_map = {"Delivery":"#2b9348","Return":"#e8590c","Lost":"#d00000",
                 "Pending":"#868e96","Cancelled":"#495057"}
    fig = px.pie(outcome, values="count", names="status",
                 color="status", color_discrete_map=color_map, hole=0.4)
    fig.update_layout(height=400, margin=dict(t=20, b=30, l=10, r=10), **PL)
    st.plotly_chart(fig, use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)

with c4:
    st.markdown('<div class="chart-container">', unsafe_allow_html=True)
    st.markdown("**Q3: Address Mismatch — Top Cities**")
    mismatch_cities = mismatch.groupby("delivery_city")["customer_id"].nunique().reset_index()
    mismatch_cities.columns = ["city","customers"]
    mismatch_cities = mismatch_cities.sort_values("customers", ascending=True).tail(10)
    fig = px.bar(mismatch_cities, y="city", x="customers", orientation="h",
                 color_discrete_sequence=["#d00000"], text="customers")
    fig.update_traces(textposition="outside")
    fig.update_layout(height=400, margin=dict(t=20, b=30, l=100, r=40),
                      xaxis_title="# Mismatched Customers", yaxis_title="", **PL)
    fig.update_xaxes(gridcolor=GC); fig.update_yaxes(gridcolor=GC)
    st.plotly_chart(fig, use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)

# ── Tables ───────────────────────────────────────────────────
st.markdown('<div class="section-header"><h3>📋 Q3: Customer Address Mismatch Table</h3></div>', unsafe_allow_html=True)
mismatch_detail = mismatch[["customer_id","delivery_city"]].drop_duplicates().merge(
    customers_addr[["id","name","registered_city"]], left_on="customer_id", right_on="id", how="left"
)
display_mm = mismatch_detail[["name","registered_city","delivery_city"]].copy()
display_mm.columns = ["Customer","Registered City","Delivery City"]
st.dataframe(display_mm.head(50), use_container_width=True, hide_index=True)
if distinct_mismatch > 50:
    st.caption(f"Showing 50 of {distinct_mismatch} mismatched customers")

st.markdown('<div class="section-header"><h3>📋 Q6: City Change Log</h3></div>', unsafe_allow_html=True)
display_cc = city_changes[["order_id","from_city","to_city","change_date","description"]].copy()
display_cc.columns = ["Order ID","From","To","Date","Description"]
st.dataframe(display_cc.sort_values("Date", ascending=False).head(50),
             use_container_width=True, hide_index=True)
if len(city_changes) > 50:
    st.caption(f"Showing 50 of {len(city_changes)} city change records")

st.markdown('<div class="footer-bar">CarryBee Express Ltd. — City Change Analysis · Daffodil International University<br>Mariam Az Samia (0242310005101777) · Sarifa Siddika (0242310005101838) · Sabequn Nahar Santa (0242310005101518)</div>', unsafe_allow_html=True)


sidebar_footer(theme)
