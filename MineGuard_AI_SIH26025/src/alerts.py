def classify_alerts(df, threshold_mm=25.0):
    result = df.copy()
    d = result["displacement_mm"]
    v = result["velocity_mm_per_hour"]
    # Risk bands are demonstration defaults only; calibrate for each mine/site.
    result["alert_level"] = "Green"
    result.loc[(d >= threshold_mm * 0.40) | (v >= 0.15) | result["anomaly"], "alert_level"] = "Yellow"
    result.loc[(d >= threshold_mm * 0.70) | (v >= 0.40), "alert_level"] = "Orange"
    result.loc[d >= threshold_mm, "alert_level"] = "Red"
    result["threshold_exceeded"] = d >= threshold_mm
    return result
