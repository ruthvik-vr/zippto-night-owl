
import os
import pandas as pd
import streamlit as st

BASE = os.path.dirname(os.path.abspath(__file__))

@st.cache_data
def load_data():
    orders = pd.read_parquet(
        os.path.join(BASE, "dashboard_orders.parquet")
    )
    costs = pd.read_parquet(
        os.path.join(BASE, "dashboard_store_costs.parquet")
    )
    repeat = pd.read_parquet(
        os.path.join(BASE, "dashboard_repeat_overall.parquet")
    )
    return orders, costs, repeat
