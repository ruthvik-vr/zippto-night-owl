
import os
import pandas as pd
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go

# ============================================================
# 1. PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="Zippto Night Owl | Business Intelligence",
    page_icon="🌙",
    layout="wide",
    initial_sidebar_state="expanded"
)

BASE = os.path.dirname(os.path.abspath(__file__))

# ============================================================
# 2. LOAD DATA
# ============================================================

@st.cache_data
def load_data():

    orders_path = os.path.join(BASE, "dashboard_orders.parquet")
    costs_path = os.path.join(BASE, "dashboard_store_costs.parquet")
    repeat_path = os.path.join(BASE, "dashboard_repeat_overall.parquet")

    required_files = [
        orders_path,
        costs_path,
        repeat_path
    ]

    for file_path in required_files:
        if not os.path.exists(file_path):
            raise FileNotFoundError(
                f"Required dashboard file not found: {file_path}"
            )

    orders = pd.read_parquet(orders_path)
    costs = pd.read_parquet(costs_path)
    repeat = pd.read_parquet(repeat_path)

    orders["order_date"] = pd.to_datetime(orders["order_date"])
    orders["week_start"] = pd.to_datetime(orders["week_start"])
    costs["operating_date"] = pd.to_datetime(costs["operating_date"])

    return orders, costs, repeat


try:
    orders, costs, repeat = load_data()

except Exception as error:
    st.error(f"Unable to load dashboard data: {error}")
    st.stop()


# ============================================================
# 3. TITLE AND INTRODUCTION
# ============================================================

st.title("🌙 Zippto Night Owl")
st.subheader("Night-Time Grocery Operations | Business Intelligence")

st.markdown(
    """
    **Business objective:** Evaluate the operational performance,
    customer behaviour, unit economics and free-delivery experiment
    of Zippto's midnight-to-4 AM grocery delivery service.

    Data covers the post-launch operating period beginning
    28 September 2026.
    """
)

st.divider()


# ============================================================
# 4. SIDEBAR FILTERS
# ============================================================

st.sidebar.title("Dashboard Filters")

cities = ["All"] + sorted(orders["city"].dropna().unique().tolist())

hour_bands = ["All"] + sorted(
    orders["hour_band"].dropna().unique().tolist()
)

weeks = sorted(
    orders["week_start"].dropna().unique()
)

week_options = ["All"] + [
    pd.Timestamp(w).strftime("%Y-%m-%d") for w in weeks
]

groups = ["All"] + sorted(
    orders["experiment_group"].dropna().unique().tolist()
)

selected_city = st.sidebar.selectbox("Select City", cities)

selected_band = st.sidebar.selectbox(
    "Select Hour Band", hour_bands
)

selected_week = st.sidebar.selectbox(
    "Select Week", week_options
)

selected_group = st.sidebar.selectbox(
    "Experiment Group", groups
)

st.sidebar.divider()

st.sidebar.caption(
    "Night = 00:00–03:59 IST. "
    "Day = all other hours."
)


# ============================================================
# 5. APPLY FILTERS
# ============================================================

filtered = orders.copy()

if selected_city != "All":
    filtered = filtered[
        filtered["city"] == selected_city
    ]

if selected_band != "All":
    filtered = filtered[
        filtered["hour_band"] == selected_band
    ]

if selected_week != "All":
    selected_week_date = pd.Timestamp(selected_week)

    filtered = filtered[
        filtered["week_start"] == selected_week_date
    ]

if selected_group != "All":
    filtered = filtered[
        filtered["experiment_group"] == selected_group
    ]


# ============================================================
# 6. FIXED NIGHT STORE COST
# ============================================================

# Store costs include every night-enabled store-night,
# including store-nights with zero orders.

selected_costs = costs.copy()

if selected_city != "All":
    selected_costs = selected_costs[
        selected_costs["city"] == selected_city
    ]

if selected_week != "All":
    week_date = pd.Timestamp(selected_week)

    selected_costs = selected_costs[
        (selected_costs["operating_date"] >= week_date)
        &
        (
            selected_costs["operating_date"]
            < week_date + pd.Timedelta(days=7)
        )
    ]

fixed_night_cost = 0.0

# Fixed night store cost is included in All and Night views.
# It is not allocated to Day-only views.
#
# It is also not allocated to an individual experiment arm,
# because the fixed cost is shared between both groups.

if selected_band in ["All", "Night"] and selected_group == "All":
    fixed_night_cost = selected_costs["night_store_cost"].sum()


# ============================================================
# 7. KPI CALCULATIONS
# ============================================================

total_orders = int(filtered["orders"].sum())

gross_gmv = filtered["gross_gmv"].sum()

net_gmv = filtered["net_gmv"].sum()

total_refunds = abs(filtered["refund_gmv"].sum())

total_revenue = filtered["net_revenue"].sum()

variable_contribution = filtered["variable_contribution"].sum()

fully_loaded_contribution = (
    variable_contribution - fixed_night_cost
)

aov = (
    gross_gmv / total_orders
    if total_orders > 0 else 0
)

cm_per_order = (
    fully_loaded_contribution / total_orders
    if total_orders > 0 else 0
)

on_time_orders = filtered["on_time_orders"].sum()

on_time_rate = (
    on_time_orders / total_orders * 100
    if total_orders > 0 else 0
)

refund_rate = (
    total_refunds / gross_gmv * 100
    if gross_gmv > 0 else 0
)


# ============================================================
# 8. MAIN KPI CARDS
# ============================================================

st.header("1. Business Performance Overview")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Delivered Orders",
    f"{total_orders:,}"
)

col2.metric(
    "Gross GMV",
    f"₹{gross_gmv:,.0f}"
)

col3.metric(
    "Net GMV",
    f"₹{net_gmv:,.0f}"
)

col4.metric(
    "Average Order Value",
    f"₹{aov:,.2f}"
)

col5, col6, col7, col8 = st.columns(4)

col5.metric(
    "Contribution / Order",
    f"₹{cm_per_order:,.2f}"
)

col6.metric(
    "On-Time Delivery",
    f"{on_time_rate:.2f}%"
)

col7.metric(
    "Refund Rate",
    f"{refund_rate:.2f}%"
)

col8.metric(
    "Night Store Cost",
    f"₹{fixed_night_cost:,.0f}"
)

st.caption(
    "Contribution per order includes shared night-store fixed costs "
    "only when the view includes Night orders and All experiment groups. "
    "Day-only views exclude night-store costs. Single experiment-arm "
    "views show variable contribution without shared fixed costs."
)

st.divider()


# ============================================================
# 9. DAY VS NIGHT PERFORMANCE
# ============================================================

st.header("2. Day vs Night Performance")

if not filtered.empty:

    band_summary = (
        filtered.groupby("hour_band", as_index=False)
        .agg(
            orders=("orders", "sum"),
            gross_gmv=("gross_gmv", "sum"),
            net_gmv=("net_gmv", "sum"),
            on_time_orders=("on_time_orders", "sum"),
            variable_contribution=("variable_contribution", "sum")
        )
    )

    band_summary["AOV"] = (
        band_summary["gross_gmv"] / band_summary["orders"]
    )

    band_summary["on_time_rate"] = (
        band_summary["on_time_orders"]
        / band_summary["orders"] * 100
    )

    c1, c2 = st.columns(2)

    with c1:
        fig = px.bar(
            band_summary,
            x="hour_band",
            y="orders",
            color="hour_band",
            title="Delivered Orders: Day vs Night",
            text_auto=True
        )

        st.plotly_chart(fig, use_container_width=True)

    with c2:
        fig = px.bar(
            band_summary,
            x="hour_band",
            y="AOV",
            color="hour_band",
            title="Average Order Value: Day vs Night",
            text_auto=".2f"
        )

        st.plotly_chart(fig, use_container_width=True)

    st.dataframe(
        band_summary,
        use_container_width=True,
        hide_index=True
    )

else:
    st.info("No data available for the selected filters.")


st.divider()


# ============================================================
# 10. CITY PERFORMANCE
# ============================================================

st.header("3. City-Level Performance")

if not filtered.empty:

    city_summary = (
        filtered.groupby("city", as_index=False)
        .agg(
            orders=("orders", "sum"),
            gross_gmv=("gross_gmv", "sum"),
            net_gmv=("net_gmv", "sum"),
            variable_contribution=("variable_contribution", "sum"),
            on_time_orders=("on_time_orders", "sum")
        )
    )

    city_summary["AOV"] = (
        city_summary["gross_gmv"] / city_summary["orders"]
    )

    city_summary["on_time_rate"] = (
        city_summary["on_time_orders"]
        / city_summary["orders"] * 100
    )

    # Allocate fixed cost to city for city-level Night/All views.
    # The underlying cost table includes zero-order store-nights.

    city_costs = selected_costs.groupby("city")[
        "night_store_cost"
    ].sum()

    city_summary["night_store_cost"] = 0.0

    if selected_band in ["All", "Night"] and selected_group == "All":
        city_summary["night_store_cost"] = (
            city_summary["city"].map(city_costs).fillna(0)
        )

    city_summary["total_contribution"] = (
        city_summary["variable_contribution"]
        - city_summary["night_store_cost"]
    )

    city_summary["contribution_per_order"] = (
        city_summary["total_contribution"]
        / city_summary["orders"]
    )

    c1, c2 = st.columns(2)

    with c1:
        fig = px.bar(
            city_summary.sort_values("net_gmv", ascending=False),
            x="city",
            y="net_gmv",
            color="city",
            title="Net GMV by City",
            text_auto=".2s"
        )

        st.plotly_chart(fig, use_container_width=True)

    with c2:
        fig = px.bar(
            city_summary.sort_values(
                "contribution_per_order"
            ),
            x="city",
            y="contribution_per_order",
            color="city",
            title="Contribution per Order by City",
            text_auto=".2f"
        )

        st.plotly_chart(fig, use_container_width=True)

    st.dataframe(
        city_summary,
        use_container_width=True,
        hide_index=True
    )

else:
    st.info("No city-level data available.")


st.divider()


# ============================================================
# 11. WEEKLY TREND
# ============================================================

st.header("4. Weekly Business Trend")

if not filtered.empty:

    weekly = (
        filtered.groupby("week_start", as_index=False)
        .agg(
            orders=("orders", "sum"),
            gross_gmv=("gross_gmv", "sum"),
            net_gmv=("net_gmv", "sum"),
            variable_contribution=("variable_contribution", "sum")
        )
    )

    weekly["AOV"] = weekly["gross_gmv"] / weekly["orders"]

    c1, c2 = st.columns(2)

    with c1:
        fig = px.line(
            weekly,
            x="week_start",
            y="orders",
            markers=True,
            title="Weekly Delivered Orders"
        )

        st.plotly_chart(fig, use_container_width=True)

    with c2:
        fig = px.line(
            weekly,
            x="week_start",
            y="AOV",
            markers=True,
            title="Weekly Average Order Value"
        )

        st.plotly_chart(fig, use_container_width=True)

    st.dataframe(
        weekly,
        use_container_width=True,
        hide_index=True
    )

else:
    st.info("No weekly data available.")


st.divider()


# ============================================================
# 12. UNIT ECONOMICS
# ============================================================

st.header("5. Unit Economics")

st.markdown(
    """
    Contribution margin is calculated using:

    **Net Revenue = 22% × (GMV − Discount) + Delivery Fee**

    **Variable Contribution = Net Revenue − Rider Cost − Packaging Cost**

    **Fully Loaded Night Contribution = Variable Contribution −
    Night Store Fixed Cost**
    """
)

if not filtered.empty:

    unit_summary = (
        filtered.groupby("hour_band", as_index=False)
        .agg(
            orders=("orders", "sum"),
            net_revenue=("net_revenue", "sum"),
            variable_contribution=("variable_contribution", "sum")
        )
    )

    unit_summary["fixed_store_cost"] = 0.0

    if selected_band in ["All", "Night"] and selected_group == "All":
        if "Night" in unit_summary["hour_band"].values:
            unit_summary.loc[
                unit_summary["hour_band"] == "Night",
                "fixed_store_cost"
            ] = fixed_night_cost

    unit_summary["total_contribution"] = (
        unit_summary["variable_contribution"]
        - unit_summary["fixed_store_cost"]
    )

    unit_summary["contribution_per_order"] = (
        unit_summary["total_contribution"]
        / unit_summary["orders"]
    )

    st.dataframe(
        unit_summary,
        use_container_width=True,
        hide_index=True
    )

    fig = px.bar(
        unit_summary,
        x="hour_band",
        y="contribution_per_order",
        color="hour_band",
        title="Contribution Margin per Order"
    )

    st.plotly_chart(fig, use_container_width=True)

st.divider()


# ============================================================
# 13. CUSTOMER REPEAT RATE
# ============================================================

st.header("6. Customer Retention and Repeat Rate")

repeat_filtered = repeat.copy()

if selected_city != "All":
    repeat_filtered = repeat_filtered[
        repeat_filtered["city"] == selected_city
    ]

if selected_group != "All":
    repeat_filtered = repeat_filtered[
        repeat_filtered["experiment_group"] == selected_group
    ]

total_night_customers = repeat_filtered["night_customers"].sum()

repeat_customers = repeat_filtered["repeat_customers"].sum()

repeat_rate = (
    repeat_customers / total_night_customers * 100
    if total_night_customers > 0 else 0
)

c1, c2, c3 = st.columns(3)

c1.metric(
    "Night Customers",
    f"{total_night_customers:,}"
)

c2.metric(
    "Repeat Night Customers",
    f"{repeat_customers:,}"
)

c3.metric(
    "Night Repeat Rate",
    f"{repeat_rate:.2f}%"
)

st.caption(
    "Repeat rate is calculated across the full post-launch period. "
    "It responds to city and experiment-group filters, but not week "
    "or hour-band filters."
)

if not repeat_filtered.empty:

    fig = px.bar(
        repeat_filtered,
        x="city",
        y="repeat_customers",
        color="experiment_group",
        barmode="group",
        title="Repeat Night Customers by City and Experiment Group"
    )

    st.plotly_chart(fig, use_container_width=True)

st.divider()


# ============================================================
# 14. EXPERIMENT PERFORMANCE
# ============================================================

st.header("7. Free Delivery Experiment")

experiment_data = filtered[
    filtered["experiment_group"].isin(
        ["control", "free_delivery"]
    )
]

if not experiment_data.empty:

    experiment_summary = (
        experiment_data.groupby(
            "experiment_group",
            as_index=False
        )
        .agg(
            night_and_day_orders=("orders", "sum"),
            gross_gmv=("gross_gmv", "sum"),
            net_gmv=("net_gmv", "sum"),
            variable_contribution=("variable_contribution", "sum")
        )
    )

    experiment_summary["AOV"] = (
        experiment_summary["gross_gmv"]
        / experiment_summary["night_and_day_orders"]
    )

    experiment_summary["variable_contribution_per_order"] = (
        experiment_summary["variable_contribution"]
        / experiment_summary["night_and_day_orders"]
    )

    c1, c2 = st.columns(2)

    with c1:
        fig = px.bar(
            experiment_summary,
            x="experiment_group",
            y="night_and_day_orders",
            color="experiment_group",
            title="Orders by Experiment Group",
            text_auto=True
        )

        st.plotly_chart(fig, use_container_width=True)

    with c2:
        fig = px.bar(
            experiment_summary,
            x="experiment_group",
            y="variable_contribution_per_order",
            color="experiment_group",
            title="Variable Contribution per Order",
            text_auto=".2f"
        )

        st.plotly_chart(fig, use_container_width=True)

    st.dataframe(
        experiment_summary,
        use_container_width=True,
        hide_index=True
    )

    st.caption(
        "These are aggregate order and variable-contribution metrics. "
        "They are not orders per assigned customer or contribution "
        "per assigned user. Shared night-store fixed costs are excluded "
        "from individual experiment-group comparisons."
    )

else:
    st.info(
        "Select All or an experiment group to view experiment metrics."
    )


st.divider()


# 14.5 NIGHT EXPERIMENT IMPACT

st.markdown("---")
st.header("Night Experiment Impact")

st.caption(
    "Full-period experiment results from 42,000 randomly assigned users. "
    "These metrics are independent of the dashboard filters. "
    "Contribution excludes shared night-store fixed costs."
)

# Experiment results
experiment_impact = pd.DataFrame({
    "Metric": [
        "Assigned users",
        "Night orders",
        "Night orders per assigned user",
        "Night customer conversion",
        "Variable contribution per assigned user"
    ],
    "Control": [
        "20,902",
        "13,589",
        "0.65013",
        "21.18%",
        "₹40.30"
    ],
    "Free delivery": [
        "21,098",
        "15,754",
        "0.74671",
        "21.53%",
        "₹27.82"
    ]
})

st.subheader("Control vs Free Delivery")
st.dataframe(
    experiment_impact,
    use_container_width=True,
    hide_index=True
)

# Night order lift
col1, col2, col3 = st.columns(3)

col1.metric(
    "Night orders/user lift",
    "+14.85%"
)

col2.metric(
    "95% Confidence Interval",
    "+10.04% to +19.80%"
)

col3.metric(
    "Statistical p-value",
    "1.66 × 10⁻¹⁰"
)

st.markdown("### Contribution impact")

col4, col5 = st.columns(2)

col4.metric(
    "Contribution/user — Control",
    "₹40.30"
)

col5.metric(
    "Contribution/user — Free delivery",
    "₹27.82",
    delta="-₹12.48",
    delta_color="inverse"
)

st.info(
    "Business interpretation: Free delivery increased night orders "
    "per assigned user by 14.85%, but reduced variable contribution "
    "per assigned user by ₹12.48. Higher order frequency did not "
    "translate into better contribution economics."
)

st.caption(
    "The weekly treatment lift declined from 36.57% in Week 1 "
    "to approximately 0% in Week 8. This suggests a fading "
    "novelty-effect pattern, but does not independently prove causation."
)

# ============================================================
# 15. FILTERED DATA DRILL-DOWN
# ============================================================

st.header("8. Detailed Data Exploration")

st.markdown(
    "Explore aggregated business performance using the active filters."
)

if not filtered.empty:

    drilldown = filtered.copy()

    drilldown["AOV"] = (
        drilldown["gross_gmv"] / drilldown["orders"]
    )

    drilldown["contribution_per_order"] = (
        drilldown["variable_contribution"]
        / drilldown["orders"]
    )

    st.dataframe(
        drilldown.sort_values(
            ["order_date", "city"],
            ascending=[False, True]
        ),
        use_container_width=True,
        hide_index=True
    )

    csv_data = drilldown.to_csv(index=False).encode("utf-8")

    st.download_button(
        label="Download Filtered Aggregate Data (CSV)",
        data=csv_data,
        file_name="zippto_filtered_dashboard_data.csv",
        mime="text/csv"
    )

else:
    st.warning("No records match the selected filters.")


# ============================================================
# 16. FOOTER
# ============================================================

st.divider()

st.caption(
    "Zippto Night Owl | Business Intelligence & Unit Economics "
    "| Built with Python, Pandas, Plotly and Streamlit"
)

st.caption(
    "All displayed operational metrics are based on cleaned, "
    "delivered, non-test orders. Financial calculations follow "
    "the supplied cost-sheet assumptions."
)
