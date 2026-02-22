# tabs/heatmap.py
# ==========================
# Heat Map tab — Folium heat-map of crash locations.
# ==========================

from __future__ import annotations

import pandas as pd
import streamlit as st
import folium
from folium.plugins import HeatMap
from streamlit_folium import folium_static

from utils.filters import apply_filters


def render(df_main: pd.DataFrame | None, selected_country, selected_year, selected_phase):
    """Render the **Heat Map** tab."""
    st.subheader("Heat Map (filtered)")

    if df_main is None:
        st.warning("No dataset loaded. Upload a CSV in the sidebar.")
        return

    df_map = apply_filters(df_main, selected_country, selected_year, selected_phase)
    df_map = df_map.dropna(subset=["Latitude", "Longitude"])

    if df_map.empty:
        st.info("No coordinates available for the selected filters.")
        return

    m = folium.Map(
        location=[df_map["Latitude"].mean(), df_map["Longitude"].mean()],
        zoom_start=2,
        tiles="OpenStreetMap",
    )
    heat_points = df_map[["Latitude", "Longitude"]].values.tolist()
    HeatMap(heat_points, radius=6, blur=8, min_opacity=0.3).add_to(m)

    st.success(f"Showing {len(df_map)} points (filtered).")
    folium_static(m, width=1200, height=650)
