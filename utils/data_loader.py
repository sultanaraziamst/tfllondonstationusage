"""
Data loading and feature engineering pipeline.
"""

import pandas as pd
import numpy as np
from pathlib import Path

DATA_DIR = Path(__file__).parent.parent / "data"

# ── Year columns ───────────────────────────────────────────────────────────────
YEARS = list(range(2007, 2022))
EN_COLS = [f"En {y}" for y in YEARS]
EX_COLS = [f"Ex {y}" for y in YEARS]


def load_raw_data() -> tuple[pd.DataFrame, pd.DataFrame]:
    """Load TfL_stations.csv and Stations_20220221.csv from data/ directory."""
    tfl_path = DATA_DIR / "TfL_stations.csv"
    sta_path = DATA_DIR / "Stations_20220221.csv"

    if tfl_path.exists() and sta_path.exists():
        tfl = pd.read_csv(tfl_path, encoding="latin1")
        sta = pd.read_csv(sta_path, encoding="latin1")
    else:
        tfl, sta = _generate_synthetic_data()

    return tfl, sta


def _generate_synthetic_data():
    """
    Generate realistic synthetic data that mirrors the Kaggle dataset structure.
    Used when actual CSV files are not present.
    """
    np.random.seed(42)

    stations_info = [
        ("King's Cross St. Pancras", 1, "LU", "Circle, Hammersmith & City, Metropolitan, Northern, Piccadilly, Victoria", 1),
        ("Waterloo", 1, "LU", "Bakerloo, Jubilee, Northern, Waterloo & City", 1),
        ("Victoria", 1, "LU", "Circle, District, Victoria", 1),
        ("London Bridge", 1, "LU", "Jubilee, Northern", 1),
        ("Liverpool Street", 1, "LU", "Central, Circle, Hammersmith & City, Metropolitan", 1),
        ("Bank/Monument", 1, "LU", "Central, Northern, Waterloo & City", 0),
        ("Stratford", 3, "LU", "Central, Jubilee", 1),
        ("Canary Wharf", 2, "LU", "Jubilee", 1),
        ("Oxford Circus", 1, "LU", "Bakerloo, Central, Victoria", 1),
        ("Paddington", 1, "LU", "Bakerloo, Circle, District, Hammersmith & City", 1),
        ("Euston", 1, "LU", "Northern, Victoria", 1),
        ("Baker Street", 1, "LU", "Bakerloo, Circle, Hammersmith & City, Jubilee, Metropolitan", 0),
        ("Brixton", 2, "LU", "Victoria", 1),
        ("Clapham Junction", 2, "Overground", "Overground", 0),
        ("Shadwell", 2, "DLR", "DLR", 0),
        ("Shoreditch High Street", 1, "Overground", "Overground", 0),
        ("Hackney Central", 2, "Overground", "Overground", 0),
        ("Dalston Junction", 2, "Overground", "Overground", 0),
        ("Whitechapel", 2, "LU", "District, Hammersmith & City", 0),
        ("Woolwich", 4, "Elizabeth Line", "Elizabeth Line", 0),
        ("Custom House", 3, "DLR", "DLR", 0),
        ("Wembley Central", 4, "Overground", "Overground", 0),
        ("Ealing Broadway", 3, "LU", "Central, District", 0),
        ("Wimbledon", 3, "LU", "District", 0),
        ("Richmond", 4, "LU", "District, Overground", 0),
        ("Hammersmith", 2, "LU", "Circle, District, Hammersmith & City, Piccadilly", 0),
        ("Elephant & Castle", 2, "LU", "Bakerloo, Northern", 0),
        ("Seven Sisters", 3, "LU", "Victoria", 1),
        ("Mile End", 2, "LU", "Central, District, Hammersmith & City", 0),
        ("Finsbury Park", 2, "LU", "Piccadilly, Victoria", 0),
        ("Highbury & Islington", 2, "Overground", "Overground, Victoria", 0),
        ("Shepherd's Bush Market", 2, "LU", "Hammersmith & City", 0),
        ("Croydon", 5, "Overground", "Overground", 0),
        ("Barking", 4, "LU", "District, Hammersmith & City", 0),
        ("Lewisham", 3, "DLR", "DLR", 0),
        ("Greenwich", 3, "DLR", "DLR", 0),
        ("Cutty Sark", 3, "DLR", "DLR", 0),
        ("Canada Water", 2, "LU", "Jubilee, Overground", 0),
        ("Surrey Quays", 2, "Overground", "Overground", 0),
        ("Peckham Rye", 2, "Overground", "Overground", 0),
    ]

    n = len(stations_info)
    london_lat_center, london_lon_center = 51.509865, -0.118092

    tfl_rows = []
    for i, (name, zone, network, lines, night_tube) in enumerate(stations_info):
        base = np.random.randint(5_000_000, 80_000_000) if zone == 1 else np.random.randint(500_000, 20_000_000)
        row = {"Station": name, "Zone": zone, "NETWORK": network, "LINES": lines, "Night Tube": night_tube}
        for yr in YEARS:
            trend = 1 + 0.03 * (yr - 2007)
            if yr == 2020:
                factor = 0.3
            elif yr == 2021:
                factor = 0.55
            else:
                factor = 1.0
            noise = np.random.uniform(0.92, 1.08)
            val = int(base * trend * factor * noise)
            row[f"En {yr}"] = val
            row[f"Ex {yr}"] = int(val * np.random.uniform(0.95, 1.05))
        tfl_rows.append(row)

    tfl_df = pd.DataFrame(tfl_rows)

    # Stations_20220221.csv style (coordinates)
    sta_rows = []
    for i, (name, zone, network, lines, _) in enumerate(stations_info):
        angle = 2 * np.pi * i / n
        radius = (zone - 1) * 0.04
        sta_rows.append({
            "Station": name,
            "lat": london_lat_center + radius * np.cos(angle),
            "lon": london_lon_center + radius * np.sin(angle),
            "x": london_lon_center + radius * np.cos(angle),
            "y": london_lat_center + radius * np.sin(angle),
        })

    sta_df = pd.DataFrame(sta_rows)
    return tfl_df, sta_df


def _safe_numeric(series: pd.Series) -> pd.Series:
    return pd.to_numeric(series, errors="coerce").fillna(0)


def engineer_features(df: pd.DataFrame) -> pd.DataFrame:
    """Add all derived features used by the Random Forest model."""
    df = df.copy()

    # Ensure numeric ridership columns
    for col in EN_COLS + EX_COLS:
        if col in df.columns:
            df[col] = _safe_numeric(df[col])

    # Zone numeric
    df["Zone_num"] = _safe_numeric(df["Zone"].astype(str).str.extract(r"(\d+)")[0]).fillna(1)

    # Lines count
    df["LINES_count"] = df["LINES"].fillna("").apply(lambda x: len([s for s in x.split(",") if s.strip()]))

    # Hub: zone 1 with 3+ lines
    df["is_hub"] = ((df["Zone_num"] == 1) & (df["LINES_count"] >= 3)).astype(int)

    # Night Tube
    if "Night Tube" not in df.columns:
        df["Night Tube"] = 0
    df["Night Tube"] = _safe_numeric(df["Night Tube"])

    # Distance from center (lat/lon if available)
    if "lat" in df.columns and "lon" in df.columns:
        df["dist_center"] = np.sqrt((df["lat"] - 51.5074) ** 2 + (df["lon"] + 0.1278) ** 2)
    else:
        df["dist_center"] = df["Zone_num"] * 3.0

    # Zone × LU interaction
    df["Zone_LU_interaction"] = df["Zone_num"] * (df["NETWORK"] == "LU").astype(int)

    # Lines × Night Tube
    df["LINES_night_interaction"] = df["LINES_count"] * df["Night Tube"]

    # Pre-COVID slope (linear regression 2007–2019)
    pre_en = df[[f"En {y}" for y in range(2007, 2020)]].values
    x_years = np.arange(pre_en.shape[1], dtype=float)
    x_years -= x_years.mean()
    denom = (x_years ** 2).sum()
    df["pre_covid_slope"] = pre_en @ x_years / denom

    # Pre-COVID coefficient of variation
    df["pre_covid_cv"] = pre_en.std(axis=1) / (pre_en.mean(axis=1) + 1)

    # COVID drop 2020
    df["covid_drop_2020"] = (df["En 2019"] - df["En 2020"]) / (df["En 2019"] + 1)

    # COVID recovery 2021
    df["covid_recovery_2021"] = (df["En 2021"] - df["En 2020"]) / (df["En 2019"] - df["En 2020"] + 1)

    # Zone avg 2019
    zone_avg = df.groupby("Zone_num")["En 2019"].transform("mean")
    df["zone_avg_2019"] = zone_avg

    # Year-over-year growth
    for i, yr in enumerate(YEARS[1:], start=1):
        prev = YEARS[i - 1]
        col_g = f"growth_{yr}"
        df[col_g] = (df[f"En {yr}"] - df[f"En {prev}"]) / (df[f"En {prev}"] + 1)

    # Rolling 3-year average
    for i, yr in enumerate(YEARS[2:], start=2):
        col_r = f"rolling3_avg_{YEARS[i]}"
        df[col_r] = df[[f"En {YEARS[j]}" for j in range(i - 2, i + 1)]].mean(axis=1)

    # Network dummies
    df["NETWORK"] = df["NETWORK"].fillna("LU")
    for net in ["LU", "DLR", "Overground", "Elizabeth Line"]:
        df[f"NET_{net}"] = (df["NETWORK"] == net).astype(int)
    # df = pd.get_dummies(df, columns=["NETWORK"], prefix="NET", drop_first=False)
    # for net in ["LU", "DLR", "Overground", "Elizabeth Line"]:
    #     col = f"NET_{net}"
    #     if col not in df.columns:
    #         df[col] = 0

    return df


def load_and_prepare_data() -> pd.DataFrame:
    """Full pipeline: load → merge → engineer features."""
    tfl, sta = load_raw_data()

    # Normalise station names for merge
    tfl["Station"] = tfl["Station"].str.strip()
    sta["Station"] = sta["Station"].str.strip()

    # Bring in coordinates
    coord_cols = [c for c in ["lat", "lon", "x", "y"] if c in sta.columns]
    df = tfl.merge(sta[["Station"] + coord_cols], on="Station", how="left")

    # Fallback coordinates if merge failed
    if "lat" not in df.columns:
        df["lat"] = 51.5074
        df["lon"] = -0.1278

    # Ensure NETWORK column exists
    if "NETWORK" not in df.columns:
        df["NETWORK"] = "LU"

    # Engineer features
    df = engineer_features(df)

    # Drop fully-null ridership stations
    df = df.dropna(subset=["En 2019"]).reset_index(drop=True)

    return df
