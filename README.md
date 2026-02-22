# Flight Crash Prediction ✈️

An interactive Streamlit dashboard for analysing and predicting aviation crash risk. The application uses machine-learning models trained on historical crash data to estimate severity, engine-failure probability, and fatality counts.

## Features

| Tab | Description |
|-----|-------------|
| 🔮 **Prediction** | Single-flight risk prediction using four trained ML models |
| 📊 **Data Insights** | 7 interactive Plotly charts (yearly trends, top countries, phase distribution, etc.) |
| 🌍 **Heat Map** | Folium heat-map of crash locations worldwide |
| 🗺️ **Crash Details Map** | Clustered markers with per-crash popup details |
| 🧑‍💻 **Live Simulation** | Random or OpenSky-API-based flight simulation with real-time predictions |

## Project Structure

```
Flight-Crash-Prediction/
├── app.py                      # Entry point (Streamlit)
├── config.py                   # Paths, constants, model mapping
├── utils/
│   ├── data_processing.py      # CSV loading & data preparation
│   ├── model_helpers.py        # Model loading & column alignment
│   └── filters.py              # Sidebar filter logic
├── tabs/
│   ├── prediction.py           # Prediction tab
│   ├── insights.py             # Data Insights tab (7 charts)
│   ├── heatmap.py              # Heat Map tab
│   ├── crash_map.py            # Crash Details Map tab
│   └── live_simulation.py      # Live Simulation tab
├── notebooks/
│   ├── BDA_END_SEM_PROCESSING_&_EDA.ipynb
│   └── BDA_END_TERM_FILE_MODELS.ipynb
├── data/
│   └── Scraped data.csv
├── models/
│   ├── severity_clf.pkl
│   ├── engine_clf.pkl
│   ├── engine_clf_future_safe.pkl
│   ├── engine_clf_future_safe.meta.pkl
│   └── fatalities_reg.pkl
├── requirements.txt
└── README.md
```

## Models

| Key | File | Task |
|-----|------|------|
| **Model A** | `severity_clf.pkl` | Binary severity classifier (fatal vs non-fatal) |
| **Model B** | `engine_clf_future_safe.pkl` | Engine-failure risk classifier (future-safe features) |
| **Model B(2)** | `engine_clf.pkl` | Engine-event detector (text-rich features) |
| **Model C** | `fatalities_reg.pkl` | Fatalities regression |

## Setup

### Prerequisites

- Python 3.9+

### Installation

```bash
# Clone the repository
git clone https://github.com/joshi-mitali/Flight-Crash-Prediction.git
cd Flight-Crash-Prediction

# Install dependencies
pip install -r requirements.txt
```

### Running the Dashboard

```bash
streamlit run app.py
```

The app will open in your browser at `http://localhost:8501`.

## Data

Place your crash-data CSV inside the `data/` directory (default name: `Scraped data.csv`), or upload one via the sidebar at runtime. Expected columns include:

`Date`, `Coordinates`, `Country`, `Phase`, `Narrative`, `Fatalities / Occupants`, `Year of manufacture`, `Total airframe hrs`, `Cycles`, `Type`, `Engine model`, `Aircraft damage`, etc.

## Data Source

The dataset was collected by scraping the [Aviation Safety Network (ASN)](https://aviation-safety.net/), a comprehensive database of aviation accidents and incidents worldwide.

> CSE3 — Big Data Analytics End-Semester Project
