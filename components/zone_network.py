"""
Zone / Network ridership analysis charts.
"""

import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
from utils.chart_helpers import NETWORK_COLORS, apply_layout, COLORS


def render_zone_network(filtered_df: pd.DataFrame):
    st.markdown('<div class="section-title">🗺️ Zone & Network Analysis</div>', unsafe_allow_html=True)

    year = st.selectbox("Year", list(range(2021, 2006, -1)), key="zn_year")
    col = f"En {year}"

    if col not in filtered_df.columns:
        st.info("Data not available.")
        return

    col_zone, col_net = st.columns(2)

    # ── Zone bar chart ────────────────────────────────────────────────────────
    with col_zone:
        zone_agg = (
            filtered_df.groupby("Zone_num")[col].sum()
            .reset_index()
            .rename(columns={"Zone_num": "Zone", col: "Entries"})
            .sort_values("Zone")
        )
        zone_agg["Zone"] = zone_agg["Zone"].astype(int).astype(str)

        fig_zone = px.bar(
            zone_agg, x="Zone", y="Entries",
            color="Entries",
            color_continuous_scale=["#1565C0", "#42A5F5", "#81D4FA"],
            text=zone_agg["Entries"].apply(lambda v: f"{v/1e6:.1f}M"),
        )
        fig_zone.update_traces(textposition="outside")
        fig_zone.update_coloraxes(showscale=False)
        apply_layout(fig_zone, f"Ridership by Zone ({year})", height=360)
        st.plotly_chart(fig_zone, use_container_width=True)

    # ── Network pie / donut ───────────────────────────────────────────────────
    with col_net:
        net_agg = (
            filtered_df.groupby("NETWORK")[col].sum()
            .reset_index()
            .rename(columns={"NETWORK": "Network", col: "Entries"})
        )

        fig_net = go.Figure(go.Pie(
            labels=net_agg["Network"],
            values=net_agg["Entries"],
            hole=0.5,
            marker_colors=[NETWORK_COLORS.get(n, "#888") for n in net_agg["Network"]],
            textinfo="label+percent",
            hovertemplate="<b>%{label}</b><br>%{value:,.0f} entries<br>%{percent}<extra></extra>",
        ))
        apply_layout(fig_net, f"Ridership by Network ({year})", height=360)
        st.plotly_chart(fig_net, use_container_width=True)

    # ── Year-on-year stacked bar by network ───────────────────────────────────
    st.markdown('<div class="section-title">📊 Year-on-Year by Network</div>', unsafe_allow_html=True)
    years_range = st.slider("Year Range", 2007, 2021, (2015, 2021), key="zn_years_range")

    net_yearly = []
    for yr in range(years_range[0], years_range[1] + 1):
        c = f"En {yr}"
        if c in filtered_df.columns:
            agg = filtered_df.groupby("NETWORK")[c].sum().reset_index()
            agg["Year"] = yr
            agg = agg.rename(columns={c: "Entries"})
            net_yearly.append(agg)

    if net_yearly:
        ny_df = pd.concat(net_yearly)
        fig_stack = px.bar(
            ny_df, x="Year", y="Entries", color="NETWORK",
            color_discrete_map=NETWORK_COLORS,
            barmode="stack",
        )
        apply_layout(fig_stack, "Annual Entries by Network", height=340)
        st.plotly_chart(fig_stack, use_container_width=True)
