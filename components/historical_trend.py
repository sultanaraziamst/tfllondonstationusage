"""
Historical ridership trend + prediction line chart.
"""

import streamlit as st
import plotly.graph_objects as go
import pandas as pd
from utils.chart_helpers import COLORS, apply_layout, fmt_millions
from utils.model_utils import predict_station

YEARS = list(range(2007, 2022))


def render_historical_trend(df, station, pred_year, model, feature_cols, scenario):
    st.markdown('<div class="section-title">📈 Historical Trend + Forecast</div>', unsafe_allow_html=True)

    row = df[df["Station"] == station]
    if row.empty:
        st.info("No data for selected station.")
        return
    row = row.iloc[0]

    entries = [float(row.get(f"En {y}", 0)) for y in YEARS]
    exits   = [float(row.get(f"Ex {y}", 0)) for y in YEARS]

    # Build prediction points (2022 → pred_year)
    pred_years = list(range(2022, pred_year + 1))
    preds = []
    for py in pred_years:
        preds.append(predict_station(row, model, feature_cols, py, scenario))

    fig = go.Figure()

    # Pre-COVID (2007–2019)
    fig.add_trace(go.Scatter(
        x=list(range(2007, 2020)), y=entries[:13],
        mode="lines+markers", name="Pre-COVID Entries",
        line=dict(color=COLORS["pre_covid"], width=2.5),
        marker=dict(size=5),
        hovertemplate="%{x}: %{y:,.0f}<extra>Pre-COVID</extra>",
    ))

    # COVID period (2019–2021) — dashed red
    fig.add_trace(go.Scatter(
        x=[2019, 2020, 2021], y=entries[12:],
        mode="lines+markers", name="COVID Period",
        line=dict(color=COLORS["covid"], width=2.5, dash="dot"),
        marker=dict(size=7, symbol="diamond"),
        hovertemplate="%{x}: %{y:,.0f}<extra>COVID</extra>",
    ))

    # Exits trace
    fig.add_trace(go.Scatter(
        x=YEARS, y=exits,
        mode="lines", name="Exits",
        line=dict(color="#78909C", width=1.5, dash="dot"),
        opacity=0.6,
        hovertemplate="%{x}: %{y:,.0f}<extra>Exits</extra>",
    ))

    # Forecast
    if preds:
        fig.add_trace(go.Scatter(
            x=[2021] + pred_years, y=[entries[-1]] + preds,
            mode="lines+markers", name=f"Forecast (to {pred_year})",
            line=dict(color=COLORS["forecast"], width=2.5, dash="dash"),
            marker=dict(size=8, symbol="star"),
            hovertemplate="%{x}: %{y:,.0f}<extra>Forecast</extra>",
        ))

    # Shaded COVID region
    fig.add_vrect(x0=2019.5, x1=2021.5, fillcolor="rgba(255,82,82,0.08)",
                  line_width=0, annotation_text="COVID", annotation_position="top left",
                  annotation=dict(font_color=COLORS["covid"], font_size=11))

    apply_layout(fig, title=f"Annual Ridership — {station}", height=380)
    fig.update_layout(legend=dict(orientation="h", y=-0.18))
    st.plotly_chart(fig, use_container_width=True)
