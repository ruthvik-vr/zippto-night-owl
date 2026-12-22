
import streamlit as st
import pandas as pd
import plotly.express as px
import os

st.set_page_config(
    page_title="Zippto Night Owl",
    page_icon="🌙",
    layout="wide"
)

BASE = os.path.dirname(__file__)
DATA = os.path.join(BASE, "data")

@st.cache_data
def load_data():
    orders = pd.read_parquet(
        f"{DATA}/dashboard_orders.parquet"
    )
    costs = pd.read_parquet(
        f"{DATA}/dashboard_store_costs.parquet"
    )
    repeat = pd.read_parquet(
        f"{DATA}/dashboard_repeat_overall.parquet"
    )

    orders["order_date"] = pd.to_datetime(
        orders["order_date"]
    )
    orders["week_start"] = pd.to_datetime(
        orders["week_start"]
    )
    costs["operating_date"] = pd.to_datetime(
        costs["operating_date"]
    )

    return orders, costs, repeat


orders, costs, repeat = load_data()

# -------------------------------
# HEADER
# -------------------------------

st.title("🌙 ZIPTTO | NIGHT OWL")
st.caption(
    "Executive Business Intelligence Dashboard "
    "| Night Delivery Performance"
)

st.divider()

# -------------------------------
# FILTERS
# -------------------------------

st.sidebar.header("Dashboard Filters")

cities = ["All"] + sorted(orders["city"].unique().tolist())
selected_city = st.sidebar.selectbox("City", cities)

bands = ["All", "Day", "Night"]
selected_band = st.sidebar.selectbox("Hour Band", bands)

weeks = sorted(orders["week_start"].unique())
week_labels = ["All"] + [
    pd.Timestamp(w).strftime("%d %b %Y") for w in weeks
]
selected_week = st.sidebar.selectbox("Week Starting", week_labels)

groups = ["All"] + sorted(orders["experiment_group"].unique().tolist())
selected_group = st.sidebar.selectbox(
    "Experiment Group", groups
)

# -------------------------------
# FILTER DATA
# -------------------------------

filtered = orders.copy()

if selected_city != "All":
    filtered = filtered[filtered["city"] == selected_city]

if selected_band != "All":
    filtered = filtered[filtered["hour_band"] == selected_band]

if selected_week != "All":
    week_date = pd.to_datetime(selected_week)
    filtered = filtered[
        filtered["week_start"] == week_date
    ]

if selected_group != "All":
    filtered = filtered[
        filtered["experiment_group"] == selected_group
    ]

if filtered.empty:
    st.warning("No data available for these filters.")
    st.stop()

# -------------------------------
# FIXED STORE COST ALLOCATION
# -------------------------------

# Start with every available operating date, including
# dates where a city may have had zero night orders.
selected_costs = costs.copy()

# Apply the selected city
if selected_city != "All":
    selected_costs = selected_costs[
        selected_costs["city"] == selected_city
    ]

# Apply the selected week using the full calendar week
if selected_week != "All":
    week_date = pd.to_datetime(selected_week)

    selected_costs = selected_costs[
        (selected_costs["operating_date"] >= week_date) &
        (selected_costs["operating_date"] < week_date + pd.Timedelta(days=7))
    ]

# Night-store costs apply to Night and All views,
# never to Day-only views.
fixed_night_cost = 0

if selected_band in ["All", "Night"]:
    fixed_night_cost = selected_costs["night_store_cost"].sum()

# Shared fixed costs cannot fairly be assigned to
# just one experiment group.
if selected_group != "All":
    fixed_night_cost = 0

night_orders = filtered[
    filtered["hour_band"] == "Night"
]["orders"].sum()

day_orders = filtered[
    filtered["hour_band"] == "Day"
]["orders"].sum()

total_orders = filtered["orders"].sum()
gross_gmv = filtered["gross_gmv"].sum()
net_gmv = filtered["net_gmv"].sum()

aov = gross_gmv / total_orders if total_orders else 0

on_time = (
    filtered["on_time_orders"].sum() / total_orders * 100
    if total_orders else 0
)

variable_contribution = filtered[
    "variable_contribution"
].sum()

fully_loaded_cm = (
    variable_contribution - fixed_night_cost
)

cm_per_order = (
    fully_loaded_cm / total_orders
    if total_orders else 0
)

# -------------------------------
# REPEAT RATE
# -------------------------------

repeat_filtered = repeat.copy()

if selected_city != "All":
    repeat_filtered = repeat_filtered[
        repeat_filtered["city"] == selected_city
    ]

if selected_group != "All":
    repeat_filtered = repeat_filtered[
        repeat_filtered["experiment_group"] == selected_group
    ]

repeat_customers = repeat_filtered["repeat_customers"].sum()
night_customers = repeat_filtered["night_customers"].sum()

repeat_rate = (
    repeat_customers / night_customers * 100
    if night_customers else 0
)

# -------------------------------
# KPI CARDS
# -------------------------------

st.subheader("Executive Overview")

c1, c2, c3 = st.columns(3)

c1.metric("Delivered Orders", f"{total_orders:,.0f}")
c2.metric("Gross GMV", f"₹{gross_gmv:,.0f}")
c3.metric("Net GMV", f"₹{net_gmv:,.0f}")

c4, c5, c6 = st.columns(3)

c4.metric("Average Order Value", f"₹{aov:,.2f}")
c5.metric("Contribution / Order", f"₹{cm_per_order:,.2f}")
c6.metric("On-Time Delivery", f"{on_time:.2f}%")

st.divider()

# -------------------------------
# DAY VS NIGHT
# -------------------------------

st.subheader("Day vs Night Performance")

band_summary = (
    filtered.groupby("hour_band", as_index=False)
    .agg(
        orders=("orders", "sum"),
        gross_gmv=("gross_gmv", "sum"),
        contribution=("variable_contribution", "sum"),
        on_time_orders=("on_time_orders", "sum")
    )
)

band_summary["AOV"] = (
    band_summary["gross_gmv"] / band_summary["orders"]
)

band_summary["On-Time %"] = (
    band_summary["on_time_orders"] /
    band_summary["orders"] * 100
)

left, right = st.columns(2)

with left:
    fig = px.bar(
        band_summary,
        x="hour_band",
        y="orders",
        color="hour_band",
        title="Delivered Orders: Day vs Night"
    )
    st.plotly_chart(fig, use_container_width=True)

with right:
    fig = px.bar(
        band_summary,
        x="hour_band",
        y="AOV",
        color="hour_band",
        title="Average Order Value"
    )
    st.plotly_chart(fig, use_container_width=True)

st.dataframe(
    band_summary,
    use_container_width=True,
    hide_index=True
)

st.divider()

# -------------------------------
# CITY PERFORMANCE
# -------------------------------

st.subheader("City Performance")

city_summary = (
    filtered.groupby("city", as_index=False)
    .agg(
        orders=("orders", "sum"),
        net_gmv=("net_gmv", "sum"),
        variable_contribution=(
            "variable_contribution", "sum"
        )
    )
)

city_summary["AOV"] = (
    filtered.groupby("city")["gross_gmv"].sum()
    .reindex(city_summary["city"]).to_numpy()
    / city_summary["orders"]
)

fig = px.bar(
    city_summary,
    x="city",
    y="net_gmv",
    color="city",
    title="Net GMV by City"
)

st.plotly_chart(fig, use_container_width=True)

st.dataframe(
    city_summary,
    use_container_width=True,
    hide_index=True
)

st.divider()

# -------------------------------
# UNIT ECONOMICS
# -------------------------------

st.subheader("Unit Economics")

st.write(
    f"Variable contribution: ₹{variable_contribution:,.2f}"
)

st.write(
    f"Allocated fixed night-store cost: ₹{fixed_night_cost:,.2f}"
)

if selected_group != "All":
    st.info(
        "Experiment group selected: showing variable contribution "
        "before shared night-store fixed costs. Fixed store costs "
        "are not attributed to an individual experiment group."
    )

st.metric(
    "Fully Loaded Contribution",
    f"₹{fully_loaded_cm:,.2f}"
)

st.metric(
    "Contribution per Delivered Order",
    f"₹{cm_per_order:,.2f}"
)

st.divider()

# -------------------------------
# CUSTOMER RETENTION
# -------------------------------

st.subheader("Night Customer Retention")

r1, r2 = st.columns(2)

r1.metric("Night Customers", f"{night_customers:,.0f}")
r2.metric("Full-Period Night Repeat Rate", f"{repeat_rate:.2f}%")

st.caption(
    "Repeat rate is calculated across the entire post-launch period. "
    "It changes with city and experiment-group filters, but not the "
    "selected week or hour-band filter."
)

st.divider()

# -------------------------------
# EXPERIMENT PERFORMANCE
# -------------------------------

st.subheader("Free Delivery Experiment")

experiment_data = (
    filtered.groupby("experiment_group", as_index=False)
    .agg(
        orders=("orders", "sum"),
        gross_gmv=("gross_gmv", "sum"),
        variable_contribution=(
            "variable_contribution", "sum"
        )
    )
)

experiment_data = experiment_data[
    experiment_data["experiment_group"].isin(
        ["control", "free_delivery"]
    )
]

if not experiment_data.empty:
    fig = px.bar(
        experiment_data,
        x="experiment_group",
        y="orders",
        color="experiment_group",
        title="Orders by Experiment Group"
    )
    st.plotly_chart(fig, use_container_width=True)

    st.dataframe(
        experiment_data,
        use_container_width=True,
        hide_index=True
    )

st.divider()

# -------------------------------
# WEEKLY TRENDS
# -------------------------------

st.subheader("Weekly Operating Trends")

weekly = (
    filtered.groupby("week_start", as_index=False)
    .agg(
        orders=("orders", "sum"),
        net_gmv=("net_gmv", "sum")
    )
    .sort_values("week_start")
)

fig = px.line(
    weekly,
    x="week_start",
    y="orders",
    markers=True,
    title="Weekly Delivered Orders"
)

st.plotly_chart(fig, use_container_width=True)

# -------------------------------
# DATA TABLE
# -------------------------------

with st.expander("View aggregated dashboard data"):
    st.dataframe(
        filtered,
        use_container_width=True,
        hide_index=True
    )

st.caption(
    "Zippto Night Owl | India AI Open Round 2 | "
    "Analysis based on cleaned delivered orders."
)
