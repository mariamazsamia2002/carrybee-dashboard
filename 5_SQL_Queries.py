import streamlit as st
st.set_page_config(page_title="SQL Assessment — CarryBee", page_icon="🗃️", layout="wide")
import pandas as pd
from db import load_all
from styles import init_theme, get_plotly_layout, get_grid_color, COLORS, sidebar_footer

theme = init_theme()

orders, order_logs, customers, delivery_men = load_all()

# ── Hero ─────────────────────────────────────────────────────
st.markdown("""
<div class="hero-banner">
    <div class="hero-icon">🗃️</div>
    <div>
        <h1>SQL Assessment</h1>
        <p>Task 1 — All six SQL queries with PostgreSQL syntax, results & assumptions</p>
    </div>
</div>
""", unsafe_allow_html=True)

# ── Q1 ───────────────────────────────────────────────────────
st.markdown('<div class="section-header"><h3>Q1(a): Overall Success Rate</h3></div>', unsafe_allow_html=True)
st.markdown('<div class="chart-container">', unsafe_allow_html=True)
st.code("""
SELECT
    COUNT(*) AS total_orders,
    SUM(CASE WHEN order_status = 'Delivery' THEN 1 ELSE 0 END) AS delivered,
    ROUND(
        SUM(CASE WHEN order_status = 'Delivery' THEN 1 ELSE 0 END)::NUMERIC
        / COUNT(*) * 100, 2
    ) AS success_rate_pct
FROM orders;
""", language="sql")
total = len(orders)
delivered = (orders["order_status"]=="Delivery").sum()
st.markdown(f"**Result:** {delivered}/{total} = **{delivered/total*100:.2f}%** success rate")
st.caption("Assumption: 'Success' = order_status = 'Delivery'. All 700 orders included.")
st.markdown('</div>', unsafe_allow_html=True)

st.markdown('<div class="section-header"><h3>Q1(b): Average Daily Return Ratio</h3></div>', unsafe_allow_html=True)
st.markdown('<div class="chart-container">', unsafe_allow_html=True)
st.code("""
WITH daily AS (
    SELECT
        order_delivery_date::DATE AS day,
        COUNT(*) AS total,
        SUM(CASE WHEN order_status = 'Return' THEN 1 ELSE 0 END) AS returns
    FROM orders
    WHERE order_delivery_date IS NOT NULL
    GROUP BY order_delivery_date::DATE
)
SELECT ROUND(AVG(returns::NUMERIC / total * 100), 2) AS avg_daily_return_ratio
FROM daily
WHERE total > 0;
""", language="sql")
daily = orders.dropna(subset=["order_delivery_date"]).copy()
daily["day"] = pd.to_datetime(daily["order_delivery_date"]).dt.date
grp = daily.groupby("day").agg(total=("order_id","count"),
    returns=("order_status", lambda x: (x=="Return").sum())).reset_index()
grp["ratio"] = grp["returns"] / grp["total"] * 100
st.markdown(f"**Result:** Average daily return ratio = **{grp['ratio'].mean():.2f}%**")
st.caption("Assumption: Computed per day with deliveries, then averaged. Days with 0 orders excluded.")
st.markdown('</div>', unsafe_allow_html=True)

st.markdown('<div class="section-header"><h3>Q1(c): SLA Breached Orders</h3></div>', unsafe_allow_html=True)
st.markdown('<div class="chart-container">', unsafe_allow_html=True)
st.code("""
WITH sla AS (
    SELECT
        o.order_id,
        o.order_status,
        o.pickup_city,
        o.delivery_city,
        EXTRACT(EPOCH FROM (o.order_delivery_date - o.order_pickup_date)) / 3600 AS aging_hours,
        CASE WHEN o.pickup_city = o.delivery_city THEN 24 ELSE 48 END AS sla_limit
    FROM orders o
    WHERE o.order_delivery_date IS NOT NULL
      AND o.order_pickup_date IS NOT NULL
)
SELECT
    COUNT(*) AS breached_orders,
    ROUND(COUNT(*)::NUMERIC /
          (SELECT COUNT(*) FROM orders) * 100, 2) AS breach_pct
FROM sla
WHERE aging_hours > sla_limit;
""", language="sql")
breached = orders[(orders["aging_hours"] > orders["sla_limit"]) & orders["aging_hours"].notna()]
st.markdown(f"**Result:** {len(breached)} orders breached SLA (**{len(breached)/len(orders)*100:.2f}%**)")
st.caption("SLA: Same-city = 24 hours, Cross-city = 48 hours. Measured from pickup to delivery.")
st.markdown('</div>', unsafe_allow_html=True)

# ── Q2 ───────────────────────────────────────────────────────
st.markdown('<div class="section-header"><h3>Q2: Customers with &gt;1 Delivered Order in Last 7 Days</h3></div>', unsafe_allow_html=True)
st.markdown('<div class="chart-container">', unsafe_allow_html=True)
st.code("""
WITH max_dt AS (
    SELECT MAX(order_delivery_date) AS latest FROM orders
)
SELECT
    o.customer_id,
    c.name,
    COUNT(*) AS delivered_orders
FROM orders o
JOIN customers c ON c.id = o.customer_id
CROSS JOIN max_dt m
WHERE o.order_status = 'Delivery'
  AND o.order_delivery_date >= m.latest - INTERVAL '7 days'
GROUP BY o.customer_id, c.name
HAVING COUNT(*) > 1
ORDER BY delivered_orders DESC;
""", language="sql")
max_dt = orders["order_delivery_date"].max()
last7 = orders[(orders["order_status"]=="Delivery") &
               (orders["order_delivery_date"] >= max_dt - pd.Timedelta(days=7))]
cust_counts = last7.groupby("customer_id").size().reset_index(name="orders")
repeat = cust_counts[cust_counts["orders"] > 1]
st.markdown(f"**Result:** **{len(repeat)}** customers with more than 1 delivered order in last 7 days")
st.caption(f"'Last 7 days' = relative to MAX(order_delivery_date) = {max_dt.strftime('%Y-%m-%d') if pd.notna(max_dt) else 'N/A'}")
st.markdown('</div>', unsafe_allow_html=True)

# ── Q3 ───────────────────────────────────────────────────────
st.markdown('<div class="section-header"><h3>Q3: Address Mismatch Customers</h3></div>', unsafe_allow_html=True)
st.markdown('<div class="chart-container">', unsafe_allow_html=True)
st.code("""
SELECT DISTINCT
    c.id AS customer_id,
    c.name,
    TRIM(SPLIT_PART(c.address, ',', ARRAY_LENGTH(STRING_TO_ARRAY(c.address, ','), 1))) AS registered_city,
    o.delivery_city
FROM customers c
JOIN orders o ON o.customer_id = c.id
WHERE TRIM(SPLIT_PART(c.address, ',', ARRAY_LENGTH(STRING_TO_ARRAY(c.address, ','), 1)))
      <> o.delivery_city;
""", language="sql")
customers_addr = customers.copy()
customers_addr["registered_city"] = customers_addr["address"].str.split(",").str[-1].str.strip()
merged = orders.merge(customers_addr[["id","registered_city"]], left_on="customer_id", right_on="id", how="left")
mismatch = merged[merged["registered_city"] != merged["delivery_city"]]
st.markdown(f"**Result:** **{mismatch['customer_id'].nunique()}** distinct customers with city mismatch")
st.caption("Address format: 'area, zone, city' — city extracted after last comma.")
st.markdown('</div>', unsafe_allow_html=True)

# ── Q4 ───────────────────────────────────────────────────────
st.markdown('<div class="section-header"><h3>Q4: Top 3 Delivery Men per City</h3></div>', unsafe_allow_html=True)
st.markdown('<div class="chart-container">', unsafe_allow_html=True)
st.code("""
WITH rider_city AS (
    SELECT
        o.delivery_city,
        o.delivery_man_id,
        d.name,
        COUNT(*) AS total_orders,
        SUM(CASE WHEN o.order_status = 'Delivery' THEN 1 ELSE 0 END) AS delivered,
        ROUND(
            SUM(CASE WHEN o.order_status = 'Delivery' THEN 1 ELSE 0 END)::NUMERIC
            / COUNT(*) * 100, 2
        ) AS success_rate
    FROM orders o
    JOIN delivery_men d ON d.id = o.delivery_man_id
    GROUP BY o.delivery_city, o.delivery_man_id, d.name
),
ranked AS (
    SELECT *,
           ROW_NUMBER() OVER (PARTITION BY delivery_city ORDER BY success_rate DESC, total_orders DESC) AS rn
    FROM rider_city
)
SELECT delivery_city, name, total_orders, delivered, success_rate
FROM ranked
WHERE rn <= 3
ORDER BY delivery_city, rn;
""", language="sql")
rc = orders.groupby(["delivery_city","delivery_man_id"]).agg(
    total=("order_id","count"),
    delivered=("order_status", lambda x: (x=="Delivery").sum())
).reset_index()
rc["success_rate"] = (rc["delivered"]/rc["total"]*100).round(2)
rc = rc.merge(delivery_men[["id","name"]], left_on="delivery_man_id", right_on="id", how="left")
rc["rn"] = rc.groupby("delivery_city")["success_rate"].rank(method="first", ascending=False)
top3 = rc[rc["rn"]<=3].sort_values(["delivery_city","rn"])
st.markdown(f"**Result:** Top 3 riders per city — **{len(top3)}** rows")
display_q4 = top3[["delivery_city","name","total","delivered","success_rate"]].copy()
display_q4.columns = ["City","Rider","Total","Delivered","Success %"]
st.dataframe(display_q4, use_container_width=True, hide_index=True)
st.caption("Ranked by success_rate DESC, total_orders DESC using ROW_NUMBER().")
st.markdown('</div>', unsafe_allow_html=True)

# ── Q5 ───────────────────────────────────────────────────────
st.markdown('<div class="section-header"><h3>Q5: Flagged Delivery Men (Tenure &gt; 30 days & Return Ratio &gt; 20%)</h3></div>', unsafe_allow_html=True)
st.markdown('<div class="chart-container">', unsafe_allow_html=True)
st.code("""
WITH rider_perf AS (
    SELECT
        d.id,
        d.name,
        d.working_area,
        (MAX(o.order_delivery_date)::DATE - d.joining_date) AS tenure_days,
        COUNT(*) AS total_orders,
        SUM(CASE WHEN o.order_status = 'Return' THEN 1 ELSE 0 END) AS returns,
        ROUND(
            SUM(CASE WHEN o.order_status = 'Return' THEN 1 ELSE 0 END)::NUMERIC
            / COUNT(*) * 100, 2
        ) AS return_ratio
    FROM delivery_men d
    JOIN orders o ON o.delivery_man_id = d.id
    GROUP BY d.id, d.name, d.working_area, d.joining_date
)
SELECT *
FROM rider_perf
WHERE tenure_days > 30
  AND return_ratio > 20
ORDER BY return_ratio DESC;
""", language="sql")
rp = orders.groupby("delivery_man_id").agg(
    total=("order_id","count"),
    returns=("order_status", lambda x: (x=="Return").sum()),
    max_del=("order_delivery_date","max")
).reset_index()
rp = rp.merge(delivery_men, left_on="delivery_man_id", right_on="id", how="left")
rp["tenure_days"] = (rp["max_del"] - pd.to_datetime(rp["joining_date"])).dt.days
rp["return_ratio"] = (rp["returns"]/rp["total"]*100).round(2)
flagged = rp[(rp["tenure_days"]>30)&(rp["return_ratio"]>20)]
st.markdown(f"**Result:** **{len(flagged)}** delivery men flagged")
display_q5 = flagged[["name","working_area","tenure_days","total","returns","return_ratio"]].copy()
display_q5.columns = ["Name","Area","Tenure (days)","Total","Returns","Return %"]
st.dataframe(display_q5.sort_values("Return %", ascending=False), use_container_width=True, hide_index=True)
st.caption("Tenure = MAX(order_delivery_date) − joining_date.")
st.markdown('</div>', unsafe_allow_html=True)

# ── Q6 ───────────────────────────────────────────────────────
st.markdown('<div class="section-header"><h3>Q6: City Change Records</h3></div>', unsafe_allow_html=True)
st.markdown('<div class="chart-container">', unsafe_allow_html=True)
st.code("""
SELECT
    ol.order_id,
    ol.description,
    ol.city,
    ol.log_creation_time,
    o.order_status
FROM order_logs ol
JOIN orders o ON o.order_id = ol.order_id
WHERE LOWER(ol.description) LIKE '%city changed%'
ORDER BY ol.log_creation_time;
""", language="sql")
cc = order_logs[order_logs["description"].str.contains("city changed", case=False, na=False)]
cc_merged = cc.merge(orders[["order_id","order_status"]], on="order_id", how="left")
st.markdown(f"**Result:** **{len(cc_merged)}** city change records across **{cc_merged['order_id'].nunique()}** orders")
display_q6 = cc_merged[["order_id","description","city","log_creation_time","order_status"]].head(30)
display_q6.columns = ["Order ID","Description","City","Log Time","Order Status"]
st.dataframe(display_q6, use_container_width=True, hide_index=True)
if len(cc_merged) > 30:
    st.caption(f"Showing 30 of {len(cc_merged)} records")
st.caption("Filter: description ILIKE '%city changed%' in order_logs.")
st.markdown('</div>', unsafe_allow_html=True)

st.markdown('<div class="footer-bar">CarryBee Express Ltd. — SQL Assessment (PostgreSQL) · Daffodil International University<br>Mariam Az Samia (0242310005101777) · Sarifa Siddika (0242310005101838) · Sabequn Nahar Santa (0242310005101518)</div>', unsafe_allow_html=True)


sidebar_footer(theme)
