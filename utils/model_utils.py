"""
Model training, loading, and prediction utilities.
"""

import pickle
import numpy as np
import pandas as pd
from pathlib import Path
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline

MODEL_PATH = Path(__file__).parent.parent / "models" / "rf_model.pkl"
FEATURE_PATH = Path(__file__).parent.parent / "models" / "feature_cols.pkl"

# Features the Random Forest uses
BASE_FEATURE_COLS = [
    "Zone_num", "LINES_count", "is_hub", "Night Tube",
    "dist_center", "Zone_LU_interaction", "LINES_night_interaction",
    "pre_covid_slope", "pre_covid_cv",
    "covid_drop_2020", "covid_recovery_2021", "zone_avg_2019",
    "NET_LU", "NET_DLR", "NET_Overground", "NET_Elizabeth Line",
    "En 2019", "En 2020", "En 2021",
    "growth_2021", "rolling3_avg_2021",
]


def _build_feature_cols(df: pd.DataFrame) -> list[str]:
    """Return feature columns that actually exist in df."""
    return [c for c in BASE_FEATURE_COLS if c in df.columns]


def _train_model(df: pd.DataFrame, feature_cols: list[str]) -> Pipeline:
    """Train a RandomForestRegressor on 2021 entries as target."""
    target = "En 2021"
    train = df.dropna(subset=feature_cols + [target])

    X = train[feature_cols].fillna(0)
    y = train[target]

    pipe = Pipeline([
        ("rf", RandomForestRegressor(
            n_estimators=200,
            max_depth=12,
            min_samples_leaf=2,
            random_state=42,
            n_jobs=-1,
        ))
    ])
    pipe.fit(X, y)
    return pipe


def load_or_train_model(df: pd.DataFrame):
    """Load saved model or train from scratch."""
    feature_cols = _build_feature_cols(df)

    if MODEL_PATH.exists() and FEATURE_PATH.exists():
        with open(MODEL_PATH, "rb") as f:
            model = pickle.load(f)
        with open(FEATURE_PATH, "rb") as f:
            feature_cols = pickle.load(f)
        # Validate features still present
        feature_cols = [c for c in feature_cols if c in df.columns]
    else:
        model = _train_model(df, feature_cols)
        MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
        with open(MODEL_PATH, "wb") as f:
            pickle.dump(model, f)
        with open(FEATURE_PATH, "wb") as f:
            pickle.dump(feature_cols, f)

    return model, feature_cols


def predict_station(
    station_row: pd.Series,
    model,
    feature_cols: list[str],
    pred_year: int,
    scenario: dict,
) -> float:
    """
    Predict entries for a single station for pred_year.
    `scenario` can override covid_recovery_2021 and growth_2021.
    """
    row = station_row.copy()

    # Apply scenario overrides
    if "covid_recovery_2021" in scenario and "covid_recovery_2021" in feature_cols:
        row["covid_recovery_2021"] = scenario["covid_recovery_2021"]
    if "growth_2021" in scenario and "growth_2021" in feature_cols:
        row["growth_2021"] = scenario["growth_2021"]

    X = pd.DataFrame([row[feature_cols].fillna(0)])
    base_pred = model.predict(X)[0]

    # Extrapolate beyond 2021 using growth assumption
    growth_rate = scenario.get("future_growth", 0.05)
    years_ahead = pred_year - 2021
    return base_pred * ((1 + growth_rate) ** years_ahead)


def batch_predict(
    df: pd.DataFrame,
    model,
    feature_cols: list[str],
    pred_year: int,
    scenario: dict,
) -> pd.Series:
    """Predict entries for all stations."""
    X = df[feature_cols].fillna(0).copy()

    if "covid_recovery_2021" in scenario and "covid_recovery_2021" in X.columns:
        X["covid_recovery_2021"] = scenario.get("covid_recovery_2021", X["covid_recovery_2021"])
    if "growth_2021" in scenario and "growth_2021" in X.columns:
        X["growth_2021"] = scenario.get("growth_2021", X["growth_2021"])

    base_preds = model.predict(X)
    growth_rate = scenario.get("future_growth", 0.05)
    years_ahead = pred_year - 2021
    return pd.Series(base_preds * ((1 + growth_rate) ** years_ahead), index=df.index)
