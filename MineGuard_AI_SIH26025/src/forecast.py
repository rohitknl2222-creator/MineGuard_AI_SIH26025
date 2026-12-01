import pandas as pd
import numpy as np

def project_trend(df, days=7, points_per_day=24):
    if df.empty:
        return pd.DataFrame(columns=["timestamp", "projected_displacement_mm"])
    recent = df.tail(min(len(df), 24 * 14)).copy()
    x = (recent["timestamp"] - recent["timestamp"].min()).dt.total_seconds().to_numpy() / 3600
    y = recent["displacement_mm"].to_numpy()
    if len(recent) < 2 or np.allclose(x, x[0]):
        slope, intercept = 0.0, float(y[-1])
    else:
        slope, intercept = np.polyfit(x, y, 1)
    last = df["timestamp"].iloc[-1]
    future = pd.date_range(last, periods=days * points_per_day + 1, freq=f"{int(24/points_per_day*60)}min")[1:]
    future_x = (future - recent["timestamp"].min()).total_seconds().to_numpy() / 3600
    return pd.DataFrame({"timestamp": future, "projected_displacement_mm": np.maximum(0, slope * future_x + intercept)})
