"""
Feature importance bar chart from Random Forest.
"""

import streamlit as st
import plotly.graph_objects as go
import pandas as pd
import numpy as np
from utils.chart_helpers import apply_layout, COLORS


def render_feature_importance(model, feature_cols):
    st.markdown('<div class="section-title">🔬 Feature Importance <span>— Random Forest</span></div>', unsafe_allow_html=True)

    try:
        rf = model.named_steps["rf"] if hasattr(model, "named_steps") else model
        importances = rf.feature_importances_
    except Exception:
        st.info("Feature importances unavailable.")
        return

    fi = pd.Series(importances, index=feature_cols).sort_values(ascending=False).head(15)

    # Colour gradient
    norm = (fi.values - fi.values.min()) / (fi.values.max() - fi.values.min() + 1e-9)
    colors = [f"rgba(33,{int(150*n + 100*(1-n))},{int(243*n + 80*(1-n))},0.85)" for n in norm]

    fig = go.Figure(go.Bar(
        x=fi.values[::-1],
        y=fi.index[::-1],
        orientation="h",
        marker_color=colors[::-1],
        text=[f"{v:.3f}" for v in fi.values[::-1]],
        textposition="outside",
        hovertemplate="<b>%{y}</b><br>Importance: %{x:.4f}<extra></extra>",
    ))

    apply_layout(fig, "Top 15 Feature Importances", height=460)
    fig.update_layout(xaxis_title="Importance", yaxis_title="")
    st.plotly_chart(fig, use_container_width=True)

    # Insight text
    top3 = fi.head(3)
    st.markdown(
        f"**Top drivers:** `{top3.index[0]}` ({top3.iloc[0]:.3f}), "
        f"`{top3.index[1]}` ({top3.iloc[1]:.3f}), "
        f"`{top3.index[2]}` ({top3.iloc[2]:.3f})"
    )
