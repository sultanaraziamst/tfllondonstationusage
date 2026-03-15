"""
TfL London Station Usage Dashboard
===================================
Main entry point for the Streamlit dashboard.
Run with: streamlit run app.py
"""

import streamlit as st

st.set_page_config(
    page_title="TfL Station Usage Dashboard",
    page_icon="🚇",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Import after page config
from utils.data_loader import load_and_prepare_data
from utils.model_utils import load_or_train_model
from components.sidebar import render_sidebar
from components.kpi_cards import render_kpi_cards
from components.historical_trend import render_historical_trend
from components.top_stations import render_top_stations
from components.zone_network import render_zone_network
from components.geo_map import render_geo_map
from components.feature_importance import render_feature_importance
from components.scenario_analysis import render_scenario_analysis
from assets.styles import inject_styles

inject_styles()

# ── Load data & model ──────────────────────────────────────────────────────────
@st.cache_resource(show_spinner="Loading data & model…")
def get_resources():
    df = load_and_prepare_data()
    model, feature_cols = load_or_train_model(df)
    return df, model, feature_cols

df, model, feature_cols = get_resources()

# ── Sidebar filters ────────────────────────────────────────────────────────────
filters = render_sidebar(df)

# ── Apply global filters ───────────────────────────────────────────────────────
filtered_df = df.copy()

if filters["networks"]:
    filtered_df = filtered_df[filtered_df["NETWORK"].isin(filters["networks"])]

zone_min, zone_max = filters["zone_range"]
filtered_df = filtered_df[
    (filtered_df["Zone"].astype(float) >= zone_min) &
    (filtered_df["Zone"].astype(float) <= zone_max)
]

if filters["night_tube"] != "All":
    nt_val = 1 if filters["night_tube"] == "Yes" else 0
    filtered_df = filtered_df[filtered_df["Night Tube"] == nt_val]

# ── Page title ─────────────────────────────────────────────────────────────────
st.markdown(
    """
    <div class="page-header">
        <span class="page-icon">🚇</span>
        <div>
            <h1>TfL London Station Dashboard</h1>
            <p>Ridership analysis & ML-powered predictions · 2007–2025</p>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# ── Section 1: KPI Cards ───────────────────────────────────────────────────────
render_kpi_cards(df, filtered_df, filters["station"], filters["pred_year"], model, feature_cols, filters["scenario"])

st.divider()

# ── Section 2: Historical Trend + Prediction ───────────────────────────────────
col_trend, col_scenario = st.columns([3, 1])
with col_trend:
    render_historical_trend(df, filters["station"], filters["pred_year"], model, feature_cols, filters["scenario"])
with col_scenario:
    render_scenario_analysis(filters)

st.divider()

# ── Section 3: Top Stations ────────────────────────────────────────────────────
render_top_stations(filtered_df)

st.divider()

# ── Section 4: Zone / Network Analysis ────────────────────────────────────────
render_zone_network(filtered_df)

st.divider()

# ── Section 5: Geospatial Map ──────────────────────────────────────────────────
render_geo_map(filtered_df, model, feature_cols)

st.divider()

# ── Section 6: Feature Importance ─────────────────────────────────────────────
render_feature_importance(model, feature_cols)

st.caption("Data source: Transport for London (TfL) · Model: Random Forest Regressor · Dashboard: Streamlit + Plotly")
