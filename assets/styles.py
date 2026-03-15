"""
Custom CSS styles for the dashboard.
"""

import streamlit as st


def inject_styles():
    st.markdown("""
    <style>
    /* ── Google Font ── */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

    html, body, [class*="css"] { font-family: 'Inter', sans-serif; }

    /* ── Page background ── */
    .stApp { background: #0E1117; }

    /* ── Page header ── */
    .page-header {
        display: flex;
        align-items: center;
        gap: 18px;
        padding: 24px 8px 8px;
        border-bottom: 1px solid rgba(255,255,255,0.08);
        margin-bottom: 28px;
    }
    .page-icon { font-size: 48px; line-height: 1; }
    .page-header h1 { margin: 0; font-size: 2rem; font-weight: 700; color: #FAFAFA; }
    .page-header p  { margin: 0; font-size: 0.9rem; color: #8B8FA8; }

    /* ── KPI Cards ── */
    .kpi-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
        gap: 16px;
        margin-bottom: 8px;
    }
    .kpi-card {
        background: linear-gradient(135deg, #1E2130 0%, #252838 100%);
        border: 1px solid rgba(255,255,255,0.08);
        border-radius: 14px;
        padding: 20px 22px;
        position: relative;
        overflow: hidden;
        transition: transform 0.15s ease;
    }
    .kpi-card:hover { transform: translateY(-2px); }
    .kpi-card .accent {
        position: absolute; top: 0; left: 0; width: 4px; height: 100%;
        border-radius: 14px 0 0 14px;
    }
    .kpi-card .label { font-size: 0.75rem; color: #8B8FA8; text-transform: uppercase; letter-spacing: 0.08em; margin-bottom: 6px; }
    .kpi-card .value { font-size: 1.65rem; font-weight: 700; color: #FAFAFA; }
    .kpi-card .sub   { font-size: 0.78rem; color: #A0A0B0; margin-top: 4px; }
    .kpi-card .badge {
        display: inline-block;
        padding: 2px 10px;
        border-radius: 20px;
        font-size: 0.7rem;
        font-weight: 600;
        margin-top: 6px;
    }
    .badge-green  { background: rgba(76,175,80,0.2);  color: #4CAF50; }
    .badge-red    { background: rgba(255,82,82,0.2);   color: #FF5252; }
    .badge-blue   { background: rgba(33,150,243,0.2);  color: #2196F3; }
    .badge-orange { background: rgba(255,152,0,0.2);   color: #FF9800; }
    .badge-purple { background: rgba(155,89,182,0.2);  color: #9B59B6; }

    /* ── Section titles ── */
    .section-title {
        font-size: 1.1rem;
        font-weight: 600;
        color: #FAFAFA;
        margin: 0 0 16px;
        display: flex;
        align-items: center;
        gap: 8px;
    }
    .section-title span { opacity: 0.5; font-weight: 300; }

    /* ── Sidebar tweaks ── */
    section[data-testid="stSidebar"] {
        background: #141624;
        border-right: 1px solid rgba(255,255,255,0.06);
    }
    .sidebar-logo {
        text-align: center;
        padding: 16px 0 24px;
        border-bottom: 1px solid rgba(255,255,255,0.08);
        margin-bottom: 20px;
    }
    .sidebar-logo .logo-icon { font-size: 40px; }
    .sidebar-logo .logo-title { font-size: 1rem; font-weight: 600; color: #FAFAFA; margin-top: 6px; }

    /* ── Divider ── */
    hr { border-color: rgba(255,255,255,0.07) !important; }

    /* ── Plotly charts ── */
    .stPlotlyChart { border-radius: 12px; overflow: hidden; }
    </style>
    """, unsafe_allow_html=True)
