"""
Top 10 stations by ridership bar chart.
"""

import streamlit as st
import plotly.express as px
import pandas as pd
from utils.chart_helpers import NETWORK_COLORS, apply_layout


def render_top_stations(filtered_df: pd.DataFrame):
    st.markdown('<div class="section-title">🏆 Top Stations by Ridership</div>', unsafe_allow_html=True)

    col_metric, col_year = st.columns([1, 1])
    with col_metric:
        metric = st.selectbox("Metric", ["Entries", "Exits"], key="top_metric")
    with col_year:
        year = st.selectbox("Year", list(range(2021, 2006, -1)), key="top_year")

    col_prefix = "En" if metric == "Entries" else "Ex"
    col = f"{col_prefix} {year}"

    if col not in filtered_df.columns:
        st.info(f"Column {col} not in data.")
        return

    top = (
        filtered_df[["Station", "NETWORK", col]]
        .dropna()
        .nlargest(10, col)
        .sort_values(col)
    )

    fig = px.bar(
        top, x=col, y="Station", orientation="h",
        color="NETWORK",
        color_discrete_map=NETWORK_COLORS,
        text=top[col].apply(lambda v: f"{v/1e6:.1f}M" if v >= 1e6 else f"{v/1e3:.0f}K"),
        labels={col: f"Annual {metric}", "Station": ""},
    )
    fig.update_traces(textposition="outside")
    apply_layout(fig, title=f"Top 10 Stations · {metric} {year}", height=420)
    st.plotly_chart(fig, use_container_width=True)
