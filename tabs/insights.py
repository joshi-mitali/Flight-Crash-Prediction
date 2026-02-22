# tabs/insights.py
# ==========================
# Data Insights tab — 7 interactive Plotly charts.
# ==========================

from __future__ import annotations

import pandas as pd
import plotly.express as px
import streamlit as st

from utils.filters import apply_filters


def render(df_main: pd.DataFrame | None, selected_country, selected_year, selected_phase):
    """Render the **Data Insights** tab."""
    st.subheader("Data Insights — interactive charts")

    if df_main is None:
        st.warning("No dataset loaded. Upload CSV in the sidebar or place Scraped data.csv in the app folder.")
        return

    df_vis = apply_filters(df_main, selected_country, selected_year, selected_phase)

    # ── Overview metrics ──
    st.markdown("**Overview**")
    col_a, col_b, col_c = st.columns(3)
    col_a.metric("Total rows", len(df_main))
    col_b.metric("Filtered rows", len(df_vis))
    col_c.metric("Date parse NaT %", f"{df_main['Date_parsed'].isna().mean()*100:.2f}%")

    # ── Chart 1: Yearly trend ──
    st.markdown("### 1) Yearly crash trend")
    yearly = df_vis.groupby("year").size().reset_index(name="count").dropna().sort_values("year")
    if not yearly.empty:
        fig = px.line(yearly, x="year", y="count", markers=True, title="Crashes per Year")
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No yearly data for selected filters.")

    # ── Chart 2: Top 10 countries ──
    st.markdown("### 2) Top 10 countries by crash count")
    country_counts = df_vis["Country"].value_counts().reset_index()
    country_counts.columns = ["Country", "count"]
    top_countries = country_counts.head(10)
    if not top_countries.empty:
        fig = px.bar(top_countries.sort_values("count"), x="count", y="Country", orientation="h", title="Top 10 Countries")
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No country data for selected filters.")

    # ── Chart 3: Phase distribution ──
    st.markdown("### 3) Phase distribution")
    if "Phase" in df_vis.columns:
        phase_counts = df_vis["Phase"].fillna("Unknown").value_counts().reset_index()
        phase_counts.columns = ["Phase", "count"]
        fig = px.pie(phase_counts, names="Phase", values="count", title="Phase Distribution")
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No Phase column available.")

    # ── Chart 4: Month-wise ──
    st.markdown("### 4) Month-wise crash frequency")
    if df_vis["month"].notna().any():
        months = df_vis["month"].value_counts().sort_index().reset_index()
        months.columns = ["month", "count"]
        fig = px.bar(months, x="month", y="count", title="Crashes by Month")
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No month info available.")

    # ── Chart 5: Fatalities distribution ──
    st.markdown("### 5) Fatalities distribution")
    if df_vis["fatalities_total"].notna().any():
        fig = px.histogram(df_vis, x="fatalities_total", nbins=30, title="Fatalities distribution (on events)")
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No fatalities info available.")

    # ── Chart 6: Avg fatalities per country ──
    st.markdown("### 6) Average fatalities per country (top 10 by events)")
    avg_fat = (
        df_vis.groupby("Country")["fatalities_total"]
        .mean()
        .reset_index()
        .dropna()
        .sort_values("fatalities_total", ascending=False)
        .head(10)
    )
    if not avg_fat.empty:
        fig = px.bar(avg_fat.sort_values("fatalities_total"), x="fatalities_total", y="Country", orientation="h", title="Avg fatalities per country (top 10)")
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Not enough fatalities data to compute averages.")

    # ── Chart 7: Top aircraft types ──
    st.markdown("### 7) Crashes by aircraft type (top 10)")
    type_counts = df_vis["Type"].value_counts().reset_index().head(10)
    type_counts.columns = ["Type", "count"]
    if not type_counts.empty:
        fig = px.bar(type_counts.sort_values("count"), x="count", y="Type", orientation="h", title="Top 10 Aircraft Types by Crash Count")
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No Type data available.")
