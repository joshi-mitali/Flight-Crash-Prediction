# app.py
# ==========================
# Flight Crash Analysis Dashboard — Entry Point
# ==========================

from __future__ import annotations

import os
import streamlit as st

from config import APP_TITLE, APP_VERSION, PAGE_TITLE, DEFAULT_CSV
from utils.data_processing import load_and_prepare
from utils.model_helpers import load_models
from utils.filters import build_sidebar_filters

from tabs import prediction, insights, heatmap, crash_map, live_simulation

# ── Page config ───────────────────────────────────────────────────────
st.set_page_config(page_title=PAGE_TITLE, layout="wide", initial_sidebar_state="expanded")

# ── Header ────────────────────────────────────────────────────────────
st.markdown(
    f"<h1 style='text-align:center'>{APP_TITLE} — {APP_VERSION}</h1>",
    unsafe_allow_html=True,
)
st.markdown(
    "<p style='text-align:center; color: gray; margin-top:-10px;'>"
    "Prediction • Data Insights • Heat Map • Crash Details Map</p>",
    unsafe_allow_html=True,
)

# ── Load models ───────────────────────────────────────────────────────
models = load_models()

# ── Sidebar: data source ─────────────────────────────────────────────
st.sidebar.header("Data & Filters")
upload = st.sidebar.file_uploader("Upload CSV (optional)", type=["csv"])

if upload is not None:
    data_buffer = upload
elif os.path.exists(DEFAULT_CSV):
    data_buffer = DEFAULT_CSV
else:
    data_buffer = None

df_main = load_and_prepare(data_buffer)

# ── Sidebar: filters ─────────────────────────────────────────────────
selected_country, selected_year, selected_phase = build_sidebar_filters(df_main)

# ── Tabs ──────────────────────────────────────────────────────────────
tab_pred, tab_insights, tab_heat, tab_map, tab_live = st.tabs(
    ["🔮 Prediction", "📊 Data Insights", "🌍 Heat Map", "🗺️ Crash Details Map", "🧑‍💻 Live Simulation"]
)

with tab_pred:
    prediction.render(models)

with tab_insights:
    insights.render(df_main, selected_country, selected_year, selected_phase)

with tab_heat:
    heatmap.render(df_main, selected_country, selected_year, selected_phase)

with tab_map:
    crash_map.render(df_main, selected_country, selected_year, selected_phase)

with tab_live:
    live_simulation.render(models)

# ── Footer ────────────────────────────────────────────────────────────
st.markdown("---")
st.caption(
    "Tips: Upload a CSV with columns similar to your dataset "
    "(Date, Coordinates, Country, Phase, Narrative, Fatalities / Occupants, "
    "Year of manufacture, Total airframe hrs, Cycles)."
)
