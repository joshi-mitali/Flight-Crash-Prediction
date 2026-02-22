# utils/filters.py
# ==========================
# Sidebar filter construction and DataFrame filtering.
# ==========================

from __future__ import annotations

import streamlit as st
import pandas as pd


def build_sidebar_filters(df_main: pd.DataFrame | None):
    """Render sidebar filters and return (selected_country, selected_year, selected_phase).

    Returns a tuple of (str, tuple|None, list).
    """
    country_options = ["All"]
    phase_options = ["All"]
    year_min = None
    year_max = None

    if df_main is not None:
        # Countries
        unique_countries = df_main["Country"].dropna().unique().tolist()
        unique_countries = sorted([c for c in unique_countries if str(c).strip() != ""])
        country_options = ["All"] + unique_countries

        # Phases
        unique_phases = df_main["Phase"].dropna().unique().tolist()
        unique_phases = sorted([p for p in unique_phases if str(p).strip() != ""])
        phase_options = ["All"] + unique_phases

        # Year range
        years = df_main["year"].dropna().astype(int).unique().tolist()
        if len(years) > 0:
            year_min, year_max = int(min(years)), int(max(years))

    selected_country = st.sidebar.selectbox("Country filter", country_options)

    if year_min is not None:
        selected_year = st.sidebar.slider(
            "Year range", min_value=year_min, max_value=year_max, value=(year_min, year_max)
        )
    else:
        selected_year = None

    selected_phase = st.sidebar.multiselect("Phase filter", options=phase_options, default=["All"])

    return selected_country, selected_year, selected_phase


def apply_filters(
    df: pd.DataFrame,
    selected_country: str,
    selected_year: tuple | None,
    selected_phase: list,
) -> pd.DataFrame:
    """Return a filtered copy of *df* based on the sidebar selections."""
    df_out = df.copy()
    if selected_country and selected_country != "All":
        df_out = df_out[df_out["Country"] == selected_country]
    if selected_year is not None and isinstance(selected_year, tuple):
        df_out = df_out[df_out["year"].between(selected_year[0], selected_year[1])]
    if selected_phase and "All" not in selected_phase:
        df_out = df_out[df_out["Phase"].isin(selected_phase)]
    return df_out
