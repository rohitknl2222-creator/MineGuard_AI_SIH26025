import pandas as pd
import numpy as np

REQUIRED = {"timestamp", "displacement_mm"}

def prepare_features(data):
    df = data.copy()
    missing = REQUIRED - set(df.columns)
    if missing:
        raise ValueError("Missing required column(s): " + ", ".join(sorted(missing)))
    df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce")
    df["displacement_mm"] = pd.to_numeric(df["displacement_mm"], errors="coerce")
    df = df.dropna(subset=["timestamp", "displacement_mm"]).sort_values("timestamp")
    df = df.drop_duplicates(subset=["timestamp"], keep="last").reset_index(drop=True)
    if len(df) < 8:
        raise ValueError("At least 8 valid timestamp/displacement rows are required.")
    df["velocity_mm_per_hour"] = df["displacement_mm"].diff() / df["timestamp"].diff().dt.total_seconds().div(3600)
    df["velocity_mm_per_hour"] = df["velocity_mm_per_hour"].replace([np.inf, -np.inf], np.nan).fillna(0)
    df["acceleration_mm_per_hour2"] = df["velocity_mm_per_hour"].diff().fillna(0)
    df["rolling_mean_6"] = df["displacement_mm"].rolling(6, min_periods=1).mean()
    df["rolling_std_6"] = df["displacement_mm"].rolling(6, min_periods=2).std().fillna(0)
    df["deviation_from_rolling_mean"] = df["displacement_mm"] - df["rolling_mean_6"]
    # A rolling slope proxy based on the change in rolling mean.
    df["trend_slope"] = df["rolling_mean_6"].diff().fillna(0)
    for col in ["groundwater_level_m", "temperature_c"]:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce").interpolate().ffill().bfill()
    return df
