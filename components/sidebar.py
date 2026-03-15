"""
Sidebar: filters + scenario sliders.
"""

import streamlit as st


def render_sidebar(df) -> dict:
    with st.sidebar:
        st.markdown("""
        <div class="sidebar-logo">
            <div class="logo-icon">🚇</div>
            <div class="logo-title">TfL Dashboard</div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("### 🔍 Filters")

        # Station selector
        stations = sorted(df["Station"].unique().tolist())
        default_station = "King's Cross St. Pancras" if "King's Cross St. Pancras" in stations else stations[0]
        station = st.selectbox("📍 Select Station", stations, index=stations.index(default_station))

        # Prediction year
        pred_year = st.slider("📅 Prediction Year", 2022, 2025, 2023)

        # Network multi-select
        all_networks = sorted(df["NETWORK"].dropna().unique().tolist())
        networks = st.multiselect("🚉 Network", all_networks, default=all_networks)

        # Zone range
        zone_min_data = int(df["Zone_num"].min()) if "Zone_num" in df.columns else 1
        zone_max_data = int(df["Zone_num"].max()) if "Zone_num" in df.columns else 6
        zone_range = st.slider("🗺️ Zone Range", zone_min_data, zone_max_data, (zone_min_data, zone_max_data))

        # Night Tube
        night_tube = st.radio("🌙 Night Tube", ["All", "Yes", "No"], horizontal=True)

        st.markdown("---")
        st.markdown("### ⚙️ Scenario Analysis")

        covid_recovery = st.slider(
            "🔄 COVID Recovery 2021",
            min_value=0.0, max_value=2.0, value=1.0, step=0.05,
            help="1.0 = actual 2021 recovery level"
        )

        growth_rate = st.slider(
            "📈 Annual Growth Rate",
            min_value=-0.10, max_value=0.20, value=0.05, step=0.01,
            format="%.0f%%",
            help="Assumed annual ridership growth post-2021"
        )

        growth_2021 = st.slider(
            "📊 Growth 2021 Override",
            min_value=-0.50, max_value=0.50, value=0.0, step=0.01,
            format="%.2f",
        )

        st.markdown("---")
        st.caption("Data: TfL Entry & Exit Dataset (Kaggle)\nModel: Random Forest Regressor")

    return {
        "station": station,
        "pred_year": pred_year,
        "networks": networks,
        "zone_range": zone_range,
        "night_tube": night_tube,
        "scenario": {
            "covid_recovery_2021": covid_recovery,
            "future_growth": growth_rate,
            "growth_2021": growth_2021,
        },
    }
