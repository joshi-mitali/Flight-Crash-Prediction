# utils/data_processing.py
# ==========================
# CSV loading, date/coordinate/fatality parsing, and data preparation.
# ==========================

from __future__ import annotations

import re

import numpy as np
import pandas as pd
import streamlit as st


# ── CSV helpers ────────────────────────────────────────────────────────
def safe_read_csv(path_or_buffer):
    """Read a CSV robustly, falling back to the Python engine on errors."""
    try:
        return pd.read_csv(path_or_buffer, low_memory=False)
    except Exception:
        return pd.read_csv(path_or_buffer, engine="python", on_bad_lines="skip")


# ── Parsing helpers ────────────────────────────────────────────────────
def parse_date_flexible(col):
    """Convert a column to datetime, coercing errors to NaT."""
    return pd.to_datetime(col, errors="coerce", dayfirst=False, infer_datetime_format=True)


def parse_coords(coord):
    """Return (lat, lon) as floats or (np.nan, np.nan)."""
    try:
        s = str(coord)
        if "," in s:
            a, b = s.split(",", 1)
            return float(a.strip()), float(b.strip())
    except Exception:
        pass
    return (np.nan, np.nan)


def split_fatalities(cell):
    """Extract (fatalities, occupants) from a 'fatalities / occupants' string."""
    if pd.isna(cell):
        return (np.nan, np.nan)
    s = str(cell)
    m = re.search(r"(\d+)\s*/\s*(\d+)", s)
    if m:
        return float(m.group(1)), float(m.group(2))
    m = re.search(r"(\d+)", s)
    if m:
        return float(m.group(1)), np.nan
    return (np.nan, np.nan)


# ── Main data-preparation pipeline (cached) ───────────────────────────
@st.cache_data(ttl=3600)
def load_and_prepare(df_buffer):
    """Load a CSV buffer/path and return a cleaned DataFrame ready for the dashboard."""
    if df_buffer is None:
        return None
    df = safe_read_csv(df_buffer)

    # ── Date parsing & derived columns ──
    if "Date" in df.columns:
        df["Date_parsed"] = parse_date_flexible(df["Date"])
        df["year"] = df["Date_parsed"].dt.year
        df["month"] = df["Date_parsed"].dt.month
        df["dow"] = df["Date_parsed"].dt.dayofweek
    else:
        df["Date_parsed"] = pd.NaT
        df["year"] = np.nan
        df["month"] = np.nan
        df["dow"] = np.nan

    # ── Coordinates ──
    coords = df.get("Coordinates", pd.Series([np.nan] * len(df)))
    latlon = coords.apply(lambda x: pd.Series(parse_coords(x)))
    latlon.columns = ["Latitude", "Longitude"]
    df = pd.concat([df, latlon], axis=1)

    # ── Fatalities and occupants ──
    fats, occs = zip(
        *[split_fatalities(x) for x in df.get("Fatalities / Occupants", [np.nan] * len(df))]
    )
    df["fatalities_total"] = list(fats)
    df["occupants_total"] = list(occs)

    # ── Aircraft age ──
    if "Year of manufacture" in df.columns:
        yom = pd.to_numeric(df["Year of manufacture"], errors="coerce")
        df["aircraft_age"] = (df["year"] - yom).clip(lower=0, upper=120)
    else:
        df["aircraft_age"] = np.nan

    # ── Numeric fields from text columns ──
    if "Total airframe hrs" in df.columns:
        df["airframe_hrs_num"] = (
            df["Total airframe hrs"]
            .astype(str)
            .str.extract(r"([0-9\,\.]+)")[0]
            .str.replace(",", "")
        )
        df["airframe_hrs_num"] = pd.to_numeric(df["airframe_hrs_num"], errors="coerce")
    else:
        df["airframe_hrs_num"] = np.nan

    if "Cycles" in df.columns:
        df["cycles_num"] = df["Cycles"].astype(str).str.extract(r"([0-9]+)")[0]
        df["cycles_num"] = pd.to_numeric(df["cycles_num"], errors="coerce")
    else:
        df["cycles_num"] = np.nan

    # ── Ensure essential text columns exist ──
    for c in ["Type", "Engine model", "Country", "Phase", "Nature", "Category", "Narrative", "Aircraft damage"]:
        if c not in df.columns:
            df[c] = ""

    return df
