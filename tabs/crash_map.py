# tabs/crash_map.py
# ==========================
# Crash Details Map tab — clustered markers with popup info.
# ==========================

from __future__ import annotations

import pandas as pd
import streamlit as st
import folium
from folium.plugins import MarkerCluster
from streamlit_folium import folium_static

from utils.filters import apply_filters


def render(df_main: pd.DataFrame | None, selected_country, selected_year, selected_phase):
    """Render the **Crash Details Map** tab."""
    st.subheader("Crash Details Map (clusters & filtered)")

    if df_main is None:
        st.warning("No dataset loaded. Upload a CSV in the sidebar.")
        return

    df_map = apply_filters(df_main, selected_country, selected_year, selected_phase)
    df_map = df_map.dropna(subset=["Latitude", "Longitude"])

    if df_map.empty:
        st.info("No coordinates available for the selected filters.")
        return

    center = [df_map["Latitude"].mean(), df_map["Longitude"].mean()]
    cluster_map = folium.Map(location=center, zoom_start=2, tiles="OpenStreetMap")
    marker_cluster = MarkerCluster().add_to(cluster_map)

    cols = list(df_map.columns)
    for _, r in df_map.iterrows():
        popup_html = "<b>Crash details</b><br>"
        for c in cols:
            if c in ["Latitude", "Longitude", "Coordinates"]:
                continue
            val = r.get(c)
            if pd.notna(val) and str(val).strip() != "":
                popup_html += f"<b>{c}:</b> {val}<br>"

        folium.CircleMarker(
            location=[r["Latitude"], r["Longitude"]],
            radius=4,
            popup=folium.Popup(popup_html, max_width=400),
            color="red",
            fill=True,
            fill_color="red",
            fill_opacity=0.7,
        ).add_to(marker_cluster)

    st.success(f"Loaded {len(df_map)} crash markers (clustered).")
    folium_static(cluster_map, width=1200, height=650)
