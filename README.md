# 🚇 TfL London Station Usage Dashboard

An interactive Streamlit dashboard for analysing and predicting ridership across the Transport for London (TfL) network (2007–2025), powered by a Random Forest Regressor.

---

## 📁 Project Structure

```
tfl_dashboard/
├── app.py                  # Main Streamlit entry point
├── requirements.txt
├── data/                   # ← Place your CSV files here
│   ├── TfL_stations.csv
│   └── Stations_20220221.csv
├── models/                 # Auto-generated: rf_model.pkl, feature_cols.pkl
├── utils/
│   ├── data_loader.py      # Data loading + feature engineering
│   ├── model_utils.py      # RF training, loading, prediction
│   └── chart_helpers.py    # Shared colours, layout helpers
├── components/
│   ├── sidebar.py          # Filters + scenario sliders
│   ├── kpi_cards.py        # Station KPI cards
│   ├── historical_trend.py # Line chart: 2007–2021 + forecast
│   ├── top_stations.py     # Top 10 bar chart
│   ├── zone_network.py     # Zone & network breakdowns
│   ├── geo_map.py          # Plotly Mapbox scatter map
│   ├── feature_importance.py # RF feature importance chart
│   └── scenario_analysis.py  # Scenario growth comparison
└── assets/
    └── styles.py           # Custom CSS injection
```

---

## ⚡ Quick Start

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Add your data files (optional but recommended)

Download from Kaggle:  
👉 https://www.kaggle.com/datasets/olisao/transport-for-london-tfl-entry-and-exit-dataset

Place in the `data/` directory:
- `TfL_stations.csv`
- `Stations_20220221.csv`

> **No data?** The app auto-generates realistic synthetic data so you can explore the dashboard immediately.

### 3. Run the dashboard

```bash
streamlit run app.py
```

The app opens at **http://localhost:8501**

---

## 🎛️ Dashboard Features

| Section | Description |
|---------|-------------|
| **KPI Cards** | Entries/Exits 2021, predicted ridership, COVID drop & recovery, Zone, Night Tube |
| **Historical Trend** | 2007–2021 actuals (colour-coded pre-COVID / COVID) + dashed forecast line |
| **Top Stations** | Top 10 bar chart, filterable by network, year, and metric |
| **Zone/Network Analysis** | Zone bar chart, network donut chart, YoY stacked bar |
| **Geospatial Map** | Mapbox scatter map — size = ridership, colour = network/COVID recovery/zone |
| **Feature Importance** | Top 15 RF features horizontal bar chart |
| **Scenario Analysis** | Compare base vs custom growth rate trajectories |

### Sidebar Controls
- 📍 Station selector
- 📅 Prediction year slider (2022–2025)
- 🚉 Network multi-select (LU, DLR, Overground, Elizabeth Line)
- 🗺️ Zone range slider (1–6)
- 🌙 Night Tube radio filter
- ⚙️ Scenario sliders (COVID recovery, future growth rate)

---

## 🤖 Model Details

- **Algorithm:** Random Forest Regressor (scikit-learn)
- **Target:** Annual station entries (En 2021)
- **Features:** Zone, line count, hub/night tube flags, distance from centre, pre-COVID slope/CV, COVID drop/recovery, zone averages, YoY growth, rolling averages, network dummies
- **Extrapolation:** Compound annual growth applied to RF base prediction for 2022–2025

The model is trained on first launch and cached to `models/rf_model.pkl`. Drop a pre-trained model there to skip retraining.

---

## 🔧 Extending the Dashboard

- **New years:** Add `En 20XX` / `Ex 20XX` columns to your CSV and update `YEARS` in `data_loader.py`
- **New stations:** Add rows to `TfL_stations.csv` and coordinate rows to `Stations_20220221.csv`
- **New features:** Add engineering logic to `engineer_features()` in `data_loader.py` and retrain the model
- **Different model:** Replace `rf_model.pkl` with any sklearn-compatible pipeline

---

## 📄 Data Source

Transport for London (TfL) Entry & Exit Dataset  
https://www.kaggle.com/datasets/olisao/transport-for-london-tfl-entry-and-exit-dataset
