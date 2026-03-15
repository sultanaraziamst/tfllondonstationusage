"""
KPI Cards section.
"""

import streamlit as st
from utils.chart_helpers import fmt_millions
from utils.model_utils import predict_station


def render_kpi_cards(df, filtered_df, station, pred_year, model, feature_cols, scenario):
    st.markdown('<div class="section-title">📊 Station Overview <span>— KPIs</span></div>', unsafe_allow_html=True)

    row = df[df["Station"] == station]
    if row.empty:
        st.warning("Station data not found.")
        return
    row = row.iloc[0]

    last_year_entries = int(row.get("En 2021", 0))
    last_year_exits   = int(row.get("Ex 2021", 0))
    pre_covid         = float(row.get("En 2019", 1))
    covid_drop        = float(row.get("covid_drop_2020", 0)) * 100
    recovery          = float(row.get("covid_recovery_2021", 0)) * 100
    zone_val          = row.get("Zone", row.get("Zone_num", "—"))
    lines_count       = int(row.get("LINES_count", 0))
    is_hub            = bool(row.get("is_hub", 0))
    night_tube        = bool(row.get("Night Tube", 0))
    network           = row.get("NETWORK", "—")

    predicted = predict_station(row, model, feature_cols, pred_year, scenario)

    # Network badge colour
    net_colors = {"LU": "red", "DLR": "blue", "Overground": "orange", "Elizabeth Line": "purple"}
    net_badge_class = f"badge-{net_colors.get(network, 'blue')}"

    def badge(text, cls):
        return f'<span class="badge {cls}">{text}</span>'

    network_colors_hex = {
        "LU": "#E32017", "DLR": "#00A4A7",
        "Overground": "#EE7C0E", "Elizabeth Line": "#9B59B6"
    }
    accent = network_colors_hex.get(network, "#2196F3")

    kpis = [
        {
            "label": "Entries 2021",
            "value": fmt_millions(last_year_entries),
            "sub": f"Exits: {fmt_millions(last_year_exits)}",
            "badge": badge(network, net_badge_class),
            "accent": accent,
        },
        {
            "label": f"Predicted {pred_year}",
            "value": fmt_millions(predicted),
            "sub": f"vs {fmt_millions(last_year_entries)} in 2021",
            "badge": badge("Forecast", "badge-green"),
            "accent": "#4CAF50",
        },
        {
            "label": "COVID Drop 2020",
            "value": f"{abs(covid_drop):.1f}%",
            "sub": f"Pre-COVID 2019: {fmt_millions(pre_covid)}",
            "badge": badge("Impact", "badge-red"),
            "accent": "#FF5252",
        },
        {
            "label": "COVID Recovery 2021",
            "value": f"{recovery:.0f}%",
            "sub": "of pre-COVID baseline",
            "badge": badge("↗ Recovery", "badge-orange") if recovery > 0 else badge("↘ Decline", "badge-red"),
            "accent": "#FF9800",
        },
        {
            "label": "Zone",
            "value": str(zone_val),
            "sub": f"Lines: {lines_count}",
            "badge": badge("Hub Station", "badge-blue") if is_hub else badge("Standard", "badge-blue"),
            "accent": "#2196F3",
        },
        {
            "label": "Night Tube",
            "value": "✅ Yes" if night_tube else "❌ No",
            "sub": f"Lines count: {lines_count}",
            "badge": badge("Night Service", "badge-purple") if night_tube else badge("Day Only", "badge-blue"),
            "accent": "#9B59B6" if night_tube else "#2196F3",
        },
    ]

    cards_html = '<div class="kpi-grid">'
    for k in kpis:
        cards_html += f"""
        <div class="kpi-card">
            <div class="accent" style="background:{k['accent']};"></div>
            <div class="label">{k['label']}</div>
            <div class="value">{k['value']}</div>
            <div class="sub">{k['sub']}</div>
            {k['badge']}
        </div>"""
    cards_html += "</div>"

    st.markdown(cards_html, unsafe_allow_html=True)
