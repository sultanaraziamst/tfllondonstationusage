"""
Shared chart configuration and helpers.
"""

import plotly.graph_objects as go
import plotly.express as px

# Consistent colour palette
COLORS = {
    "pre_covid": "#2196F3",
    "covid": "#FF5252",
    "recovery": "#FF9800",
    "forecast": "#4CAF50",
    "LU": "#E32017",
    "DLR": "#00A4A7",
    "Overground": "#EE7C0E",
    "Elizabeth Line": "#9B59B6",
    "background": "#0E1117",
    "card": "#1E2130",
    "text": "#FAFAFA",
    "muted": "#A0A0B0",
}

NETWORK_COLORS = {
    "LU": COLORS["LU"],
    "DLR": COLORS["DLR"],
    "Overground": COLORS["Overground"],
    "Elizabeth Line": COLORS["Elizabeth Line"],
}

PLOTLY_LAYOUT = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(color=COLORS["text"], family="Inter, sans-serif"),
    margin=dict(l=40, r=20, t=50, b=40),
    legend=dict(
        bgcolor="rgba(30,33,48,0.8)",
        bordercolor="rgba(255,255,255,0.1)",
        borderwidth=1,
    ),
    xaxis=dict(gridcolor="rgba(255,255,255,0.07)", zeroline=False),
    yaxis=dict(gridcolor="rgba(255,255,255,0.07)", zeroline=False),
)


def apply_layout(fig, title: str = "", height: int = 400) -> go.Figure:
    layout = dict(**PLOTLY_LAYOUT, title=dict(text=title, font=dict(size=16)), height=height)
    fig.update_layout(**layout)
    return fig


def fmt_millions(val: float) -> str:
    if val >= 1_000_000:
        return f"{val/1_000_000:.1f}M"
    if val >= 1_000:
        return f"{val/1_000:.0f}K"
    return str(int(val))
