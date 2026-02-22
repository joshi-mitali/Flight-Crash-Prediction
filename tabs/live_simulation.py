# tabs/live_simulation.py
# ==========================
# Live Flight Risk Simulation tab — random or OpenSky API flights.
# ==========================

from __future__ import annotations

import random
import time

import folium
import numpy as np
import pandas as pd
import plotly.express as px
import requests
import streamlit as st
from streamlit_folium import folium_static

from utils.model_helpers import align_input_columns


def render(models: dict):
    """Render the **Live Simulation** tab."""
    st.subheader("🧑‍💻 Live Flight Risk Simulation (Enhanced)")
    st.write(
        "Simulate or fetch live flights and predict crash / engine-failure / fatality risk "
        "using trained models. View results interactively on chart & map."
    )

    mode = st.radio("Simulation Mode", ["🧪 Random Flights", "🌐 Live Flights (OpenSky API)"])
    model_select = st.selectbox(
        "Choose Model for Live Prediction",
        [
            "Model A — Severity Classifier",
            "Model B — Engine-Failure Risk (Future-Safe)",
            "Model C — Fatalities Regression",
        ],
    )
    n_flights = st.slider("Number of Flights to Predict", 1, 15, 5)
    predict_btn = st.button("🚀 Predict Live Risk")

    if not predict_btn:
        return

    st.info("Fetching and predicting…")
    progress = st.progress(0)

    # ── 1️⃣  Get flight data ──
    results = _fetch_flights(mode, n_flights)

    # ── 2️⃣  Run predictions ──
    preds = _run_predictions(results, model_select, models, progress)

    # ── 3️⃣  Display results ──
    st.success("✅ Live prediction complete.")
    results_df = pd.DataFrame(results)
    results_df["Predicted Risk"] = preds

    st.dataframe(results_df, use_container_width=True)

    # Risk vs Age scatter
    fig = px.scatter(
        results_df,
        x="aircraft_age",
        y="Predicted Risk",
        color="Country",
        hover_data=["Type", "Engine model", "Phase"],
        title="Predicted Risk vs Aircraft Age (Live Flights)",
    )
    st.plotly_chart(fig, use_container_width=True)

    # Map
    _render_map(results_df)


# ── Private helpers ───────────────────────────────────────────────────

def _fetch_flights(mode: str, n_flights: int) -> list[dict]:
    """Return a list of flight dicts from random generation or OpenSky API."""
    results: list[dict] = []

    if mode.startswith("🌐"):
        st.write("🔄 Getting real flight data from OpenSky Network…")
        try:
            resp = requests.get("https://opensky-network.org/api/states/all", timeout=10)
            if resp.status_code == 200:
                states = resp.json().get("states", [])[:n_flights]
                for s in states:
                    callsign = s[1] or "Unknown"
                    country = s[2] or "Unknown"
                    lat = s[6]
                    lon = s[5]
                    alt = s[7]
                    vel = s[9]
                    heading = s[10]
                    results.append(
                        {
                            "Type": random.choice(["Boeing 737-800", "Airbus A320", "Boeing 777", "ATR 72"]),
                            "Engine model": random.choice(["CFM56-7B", "IAE V2500", "GE90", "PW127M"]),
                            "Country": country,
                            "year": 2025,
                            "month": random.randint(1, 12),
                            "dow": random.randint(0, 6),
                            "aircraft_age": random.randint(1, 25),
                            "occupants_total": random.randint(50, 300),
                            "Phase": random.choice(["Take off", "Cruise", "Landing"]),
                            "Narrative": f"Live flight {callsign} at {alt}m altitude, heading {heading}°, velocity {vel:.1f} m/s.",
                            "Latitude": lat,
                            "Longitude": lon,
                        }
                    )
            else:
                st.error(f"OpenSky API response {resp.status_code}")
        except Exception as e:
            st.error(f"OpenSky API error: {e}")
    else:
        st.write("🧪 Generating simulated flights…")
        for _ in range(n_flights):
            results.append(
                {
                    "Type": random.choice(["Boeing 737-800", "Airbus A320", "ATR 72", "Boeing 777"]),
                    "Engine model": random.choice(["CFM56-7B", "IAE V2500", "PW127M", "GE90"]),
                    "Country": random.choice(["United States", "India", "Brazil", "France", "China"]),
                    "year": 2025,
                    "month": random.randint(1, 12),
                    "dow": random.randint(0, 6),
                    "aircraft_age": random.randint(1, 25),
                    "occupants_total": random.randint(50, 300),
                    "Phase": random.choice(["Take off", "Cruise", "Landing", "Taxi"]),
                    "Narrative": random.choice(
                        [
                            "Engine vibration during climb.",
                            "Minor hydraulic issue before landing.",
                            "Bird strike on takeoff.",
                            "Uncommanded engine shutdown mid-flight.",
                        ]
                    ),
                    "Latitude": random.uniform(-60, 60),
                    "Longitude": random.uniform(-150, 150),
                }
            )
    return results


def _run_predictions(results: list[dict], model_select: str, models: dict, progress) -> list:
    """Run the selected model on each flight and return a list of predicted values."""
    preds = []
    for i, flight in enumerate(results):
        row = pd.DataFrame([flight])
        if model_select.startswith("Model A"):
            mdl = models.get("A_severity")
        elif model_select.startswith("Model B"):
            mdl = models.get("B_future")
        else:
            mdl = models.get("C_fatal_reg")

        pred_val = np.nan
        if mdl is not None:
            row = align_input_columns(row, mdl)
            try:
                if hasattr(mdl, "predict_proba"):
                    pred_val = mdl.predict_proba(row)[:, 1][0]
                else:
                    pred_val = float(mdl.predict(row)[0])
            except Exception:
                pred_val = np.nan
        preds.append(pred_val)
        progress.progress(int((i + 1) / max(1, len(results)) * 100))
        time.sleep(0.4)
    return preds


def _render_map(results_df: pd.DataFrame):
    """Render a Folium map coloured by predicted risk."""
    if "Latitude" not in results_df or not results_df["Latitude"].notna().any():
        st.info("No coordinates available to show flight positions.")
        return

    st.markdown("### 🌍 Flight Locations (Predicted Risk by Color)")
    m_live = folium.Map(location=[0, 0], zoom_start=2, tiles="CartoDB positron")
    for _, row in results_df.iterrows():
        if pd.notna(row["Latitude"]) and pd.notna(row["Longitude"]):
            risk = row["Predicted Risk"]
            color = "green" if risk < 0.3 else "orange" if risk < 0.7 else "red"
            popup_text = f"<b>{row['Type']}</b><br>{row['Country']}<br>Risk: {risk:.2f}<br>{row['Narrative']}"
            folium.CircleMarker(
                location=[row["Latitude"], row["Longitude"]],
                radius=6,
                popup=popup_text,
                color=color,
                fill=True,
                fill_color=color,
                fill_opacity=0.8,
            ).add_to(m_live)
    folium_static(m_live, width=1200, height=600)
