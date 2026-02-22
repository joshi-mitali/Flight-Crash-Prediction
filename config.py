# config.py
# ==========================
# Central configuration for paths, constants, and model mappings.
# ==========================

import os

# ── Paths ──────────────────────────────────────────────────────────────
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
MODELS_DIR = os.path.join(BASE_DIR, "models")

DEFAULT_CSV = os.path.join(DATA_DIR, "Scraped data.csv")

# ── Model key → file mapping ──────────────────────────────────────────
MODEL_MAPPING = {
    "A_severity": os.path.join(MODELS_DIR, "severity_clf.pkl"),
    "B_future": os.path.join(MODELS_DIR, "engine_clf_future_safe.pkl"),
    "B2_text": os.path.join(MODELS_DIR, "engine_clf.pkl"),
    "C_fatal_reg": os.path.join(MODELS_DIR, "fatalities_reg.pkl"),
}

# ── UI constants ──────────────────────────────────────────────────────
APP_TITLE = "✈️ Flight Crash Analysis"
APP_VERSION = "v3.2"
PAGE_TITLE = f"{APP_TITLE} {APP_VERSION}"
