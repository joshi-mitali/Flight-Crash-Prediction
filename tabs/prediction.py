# tabs/prediction.py
# ==========================
# Prediction tab — single-flight risk prediction using trained models.
# ==========================

from __future__ import annotations

import numpy as np
import pandas as pd
import streamlit as st

from utils.model_helpers import align_input_columns


def render(models: dict):
    """Render the **Prediction** tab UI."""
    st.subheader("Single prediction")
    st.info("Select model from the sidebar, fill the fields and click 'Run Prediction'")

    # Model selector (placed in the sidebar for consistency)
    model_choice = st.sidebar.selectbox(
        "Select Model for single prediction",
        [
            "Model A — Severity Classifier",
            "Model B — Engine-Failure Risk (Future-Safe)",
            "Model B(2) — Engine Event Detector (Text-Rich)",
            "Model C — Fatalities Regression",
        ],
        index=1,
    )

    # ── Input fields ──
    c1, c2, c3 = st.columns(3)
    with c1:
        aircraft_type = st.text_input("Aircraft Type", "Boeing 737-800")
        engine_model = st.text_input("Engine Model", "CFM56-7B")
        country_in = st.text_input("Country", "United States of America")
    with c2:
        yom = st.number_input("Year of Manufacture", 1900, 2025, 2008)
        context_year = st.number_input("Context Year (for age calc)", 1970, 2030, 2025)
        occupants = st.number_input("Occupants Total", 1, 1000, 160)
    with c3:
        month = st.slider("Month", 1, 12, 11)
        dow = st.slider("Day of week (0=Mon..6=Sun)", 0, 6, 1)
        phase_in = st.text_input("Phase (optional)", "Take off")
        narrative = st.text_area(
            "Narrative (optional)", "During takeoff, engine power loss was reported."
        )

    aircraft_age = int(np.clip(context_year - yom, 0, 120))

    if st.button("Run Prediction"):
        row = pd.DataFrame(
            [
                {
                    "Type": aircraft_type,
                    "Engine model": engine_model,
                    "Country": country_in,
                    "year": context_year,
                    "month": month,
                    "dow": dow,
                    "aircraft_age": aircraft_age,
                    "occupants_total": occupants,
                    "Phase": phase_in,
                    "Narrative": narrative,
                    "Category": "",
                    "Nature": "",
                    "Aircraft damage": "",
                }
            ]
        )

        if model_choice.startswith("Model A"):
            _predict_proba(models, "A_severity", row, "Predicted fatal-crash probability")
        elif model_choice.startswith("Model B — Engine-Failure"):
            _predict_proba(models, "B_future", row, "Predicted engine-failure risk (future-safe)")
        elif model_choice.startswith("Model B(2)"):
            _predict_proba(models, "B2_text", row, "Engine-related (text-rich) probability")
        elif model_choice.startswith("Model C"):
            _predict_regression(models, "C_fatal_reg", row)


# ── Private helpers ───────────────────────────────────────────────────
def _predict_proba(models: dict, key: str, row: pd.DataFrame, label: str):
    mdl = models.get(key)
    if mdl is None:
        st.error(f"Model {key} not loaded.")
        return
    try:
        row = align_input_columns(row, mdl)
        p = mdl.predict_proba(row)[:, 1][0]
        st.success(f"{label}: {p:.3f}")
    except Exception as e:
        st.error(f"Prediction failed: {e}")


def _predict_regression(models: dict, key: str, row: pd.DataFrame):
    mdl = models.get(key)
    if mdl is None:
        st.error(f"Model {key} not loaded.")
        return
    try:
        row = align_input_columns(row, mdl)
        yhat = float(mdl.predict(row)[0])
        st.success(f"Predicted fatalities: {yhat:.1f}")
    except Exception as e:
        st.error(f"Prediction failed: {e}")
