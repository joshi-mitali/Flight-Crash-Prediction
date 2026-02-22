# utils/model_helpers.py
# ==========================
# Model loading, column alignment, and prediction utilities.
# ==========================

from __future__ import annotations

import os

import joblib
import numpy as np
import pandas as pd
import streamlit as st

from config import MODEL_MAPPING


# ── Column alignment ──────────────────────────────────────────────────
def align_input_columns(row: pd.DataFrame, pipe) -> pd.DataFrame:
    """Ensure *row* has every column expected by the sklearn pipeline's preprocessor."""
    try:
        pre = pipe.named_steps.get("pre") or pipe.named_steps.get("preprocessor")
        if hasattr(pre, "transformers_"):
            expected = []
            for _, _, feats in pre.transformers_:
                if isinstance(feats, (list, tuple)):
                    expected += list(feats)
                elif isinstance(feats, str):
                    expected.append(feats)
            for c in expected:
                if c not in row.columns:
                    row[c] = np.nan
    except Exception:
        # Fallback: add a set of typical columns
        common_defaults = {
            "latitude": np.nan, "longitude": np.nan,
            "Latitude": np.nan, "Longitude": np.nan,
            "time_mins": np.nan, "Aircraft damage": "",
            "airframe_hrs_num": np.nan, "cycles_num": np.nan,
        }
        for k, v in common_defaults.items():
            if k not in row.columns:
                row[k] = v
    return row


# ── Model loading (cached) ───────────────────────────────────────────
@st.cache_resource
def load_models() -> dict:
    """Load all pickled models listed in *MODEL_MAPPING*."""
    models: dict = {}
    for key, path in MODEL_MAPPING.items():
        if os.path.exists(path):
            try:
                models[key] = joblib.load(path)
            except Exception as e:
                st.warning(f"Could not load {key} from {path}: {e}")
        else:
            st.info(f"Model file missing: {path}")
    return models
