"""
Scenario analysis panel — shows how predictions change with scenario sliders.
"""

import streamlit as st
import plotly.graph_objects as go
import pandas as pd
from utils.chart_helpers import COLORS, apply_layout


def render_scenario_analysis(filters: dict):
    st.markdown('<div class="section-title">⚙️ Scenario Preview</div>', unsafe_allow_html=True)

    scenario = filters["scenario"]
    base_growth = 0.05
    pred_year = filters["pred_year"]

    # Simple comparison: base vs scenario for 2022–pred_year
    years = list(range(2022, pred_year + 1))
    base_idx = [(1 + base_growth) ** (y - 2021) for y in years]
    scenario_idx = [(1 + scenario["future_growth"]) ** (y - 2021) for y in years]

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=years, y=base_idx, mode="lines+markers",
        name="Base (5% growth)",
        line=dict(color=COLORS["pre_covid"], width=2, dash="dash"),
        marker=dict(size=5),
    ))
    fig.add_trace(go.Scatter(
        x=years, y=scenario_idx, mode="lines+markers",
        name=f"Scenario ({scenario['future_growth']*100:.0f}%)",
        line=dict(color=COLORS["forecast"], width=2.5),
        marker=dict(size=6),
    ))

    apply_layout(fig, "Growth Index (2021=1.0)", height=280)
    fig.update_layout(legend=dict(orientation="v", x=0, y=1))
    st.plotly_chart(fig, use_container_width=True)

    # Summary callout
    diff_pct = (scenario["future_growth"] - base_growth) * 100
    arrow = "🟢 +" if diff_pct > 0 else "🔴 "
    st.markdown(
        f"**Scenario vs Base:** {arrow}{diff_pct:+.1f}pp growth rate  \n"
        f"COVID Recovery: **{scenario['covid_recovery_2021']:.2f}x**"
    )
