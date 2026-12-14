"""
CarryBee Express — Data layer.
Loads from PostgreSQL (Neon) if DATABASE_URL is set, otherwise falls back to local Excel files.
"""

import os
import pandas as pd
import streamlit as st

@st.cache_data(ttl=600)
def load_all():
    """Return (orders, order_logs, customers, delivery_men) as DataFrames."""
    db_url = os.getenv("DATABASE_URL")
    if not db_url:
        try:
            db_url = st.secrets.get("DATABASE_URL", None)
        except Exception:
            db_url = None

    if db_url:
        import sqlalchemy
        # Force psycopg2 driver (available via psycopg2-binary)
        if db_url.startswith("postgresql://"):
            db_url = db_url.replace("postgresql://", "postgresql+psycopg2://", 1)
        engine = sqlalchemy.create_engine(db_url)
        orders = pd.read_sql("SELECT * FROM orders", engine)
        order_logs = pd.read_sql("SELECT * FROM order_logs", engine)
        customers = pd.read_sql("SELECT * FROM customers", engine)
        delivery_men = pd.read_sql("SELECT * FROM delivery_men", engine)
        engine.dispose()
    else:
        orders = pd.read_excel("orders.xlsx")
        order_logs = pd.read_excel("order_logs.xlsx")
        customers = pd.read_excel("customers.xlsx")
        delivery_men = pd.read_excel("delivery_men.xlsx")

    # ── Parse dates ──
    orders["order_pickup_date"] = pd.to_datetime(orders["order_pickup_date"])
    orders["order_delivery_date"] = pd.to_datetime(orders["order_delivery_date"])
    delivery_men["joining_date"] = pd.to_datetime(delivery_men["joining_date"])
    order_logs["log_creation_time"] = pd.to_datetime(order_logs["log_creation_time"])

    # ── Derived columns ──
    orders["aging_hours"] = (
        orders["order_delivery_date"] - orders["order_pickup_date"]
    ).dt.total_seconds() / 3600
    orders["same_city"] = orders["pickup_city"] == orders["delivery_city"]
    orders["sla_limit"] = orders["same_city"].map({True: 24, False: 48})
    orders["sla_breached"] = orders["aging_hours"] > orders["sla_limit"]
    orders["date"] = orders["order_delivery_date"].dt.date

    # Customer registered city
    customers["registered_city"] = (
        customers["address"].str.split(",").str[-1].str.strip()
    )

    return orders, order_logs, customers, delivery_men


def apply_filters(orders, cities, statuses, date_range):
    """Apply sidebar filters to orders DataFrame."""
    df = orders.copy()
    if cities:
        df = df[df["delivery_city"].isin(cities)]
    if statuses:
        df = df[df["order_status"].isin(statuses)]
    if date_range and len(date_range) == 2:
        df = df[(df["date"] >= date_range[0]) & (df["date"] <= date_range[1])]
    return df


@st.cache_data(ttl=600)
def get_connection_info():
    """Return connection status info for the sidebar badge."""
    db_url = os.getenv("DATABASE_URL")
    if not db_url:
        try:
            db_url = st.secrets.get("DATABASE_URL", None)
        except Exception:
            db_url = None

    if not db_url:
        return {"connected": False, "db_name": None, "version": None}

    try:
        import sqlalchemy
        if db_url.startswith("postgresql://"):
            db_url = db_url.replace("postgresql://", "postgresql+psycopg2://", 1)
        engine = sqlalchemy.create_engine(db_url)
        with engine.connect() as conn:
            db_name = conn.execute(sqlalchemy.text("SELECT current_database()")).scalar()
        engine.dispose()
        return {"connected": True, "db_name": db_name, "version": "PostgreSQL"}
    except Exception:
        return {"connected": False, "db_name": None, "version": None}
