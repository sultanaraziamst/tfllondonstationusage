"""
Geospatial scatter map of London stations.
"""

import streamlit as st
import plotly.express as px
import pandas as pd
import numpy as np
from utils.model_utils import batch_predict
from utils.chart_helpers import apply_layout, NETWORK_COLORS


def render_geo_map(filtered_df: pd.DataFrame, model, feature_cols):
    st.markdown('<div class="section-title">🗺️ Station Map — London</div>', unsafe_allow_html=True)

    col_color_by, col_size_by = st.columns(2)
    with col_color_by:
        color_by = st.selectbox("Color by", ["Network", "COVID Recovery", "Zone"], key="map_color")
    with col_size_by:
        size_year = st.selectbox("Size by ridership year", list(range(2021, 2006, -1)), key="map_size")

    map_df = filtered_df.copy()

    # Ensure lat/lon
    if "lat" not in map_df.columns:
        if "y" in map_df.columns:
            map_df["lat"] = map_df["y"]
        else:
            map_df["lat"] = 51.5074
    if "lon" not in map_df.columns:
        if "x" in map_df.columns:
            map_df["lon"] = map_df["x"]
        else:
            map_df["lon"] = -0.1278

    size_col = f"En {size_year}"
    if size_col not in map_df.columns:
        size_col = "En 2021"

    map_df["_size"] = map_df[size_col].fillna(0).clip(lower=0)
    map_df["_size_norm"] = (np.sqrt(map_df["_size"]) / np.sqrt(map_df["_size"].max() + 1) * 30 + 5).clip(5, 35)

    # Colour column
    if color_by == "Network":
        map_df["_color"] = map_df["NETWORK"]
        color_map = NETWORK_COLORS
        color_col = "_color"
        color_continuous = False
    elif color_by == "COVID Recovery":
        map_df["_color"] = (map_df.get("covid_recovery_2021", 0) * 100).clip(0, 200)
        color_col = "_color"
        color_map = None
        color_continuous = True
    else:
        map_df["_color"] = map_df["Zone_num"].astype(str)
        color_map = None
        color_col = "_color"
        color_continuous = False

    # Tooltip columns
    hover_cols = ["Station", "NETWORK", "Zone_num", "LINES_count"]
    if size_col in map_df.columns:
        hover_cols.append(size_col)
    if "covid_recovery_2021" in map_df.columns:
        hover_cols.append("covid_recovery_2021")

    map_clean = map_df.dropna(subset=["lat", "lon"])

    kwargs = dict(
        data_frame=map_clean,
        lat="lat", lon="lon",
        size="_size_norm",
        size_max=35,
        hover_name="Station",
        hover_data={c: True for c in hover_cols if c in map_clean.columns and c != "Station"},
        zoom=10,
        center={"lat": 51.507, "lon": -0.128},
        opacity=0.85,
        mapbox_style="carto-darkmatter",
    )

    if color_continuous:
        kwargs["color"] = color_col
        kwargs["color_continuous_scale"] = "RdYlGn"
    else:
        kwargs["color"] = color_col
        if color_map:
            kwargs["color_discrete_map"] = color_map

    fig = px.scatter_mapbox(**kwargs)
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=0, r=0, t=40, b=0),
        height=520,
        title=dict(text=f"Station Ridership Map · {size_year}", font=dict(color="#FAFAFA", size=16)),
    )
    st.plotly_chart(fig, use_container_width=True)
