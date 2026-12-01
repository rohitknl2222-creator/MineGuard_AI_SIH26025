import pandas as pd
import numpy as np

def _episodes(mask):
    """Return inclusive start/end row positions for contiguous True runs."""
    values = np.asarray(mask, dtype=bool)
    starts = np.where(values & ~np.r_[False, values[:-1]])[0]
    ends = np.where(values & ~np.r_[values[1:], False])[0]
    return list(zip(starts, ends))

def evaluate_events(df, threshold_mm=25.0):
    """Evaluate alert lead time against threshold-crossing episodes as proxy events."""
    if df.empty:
        return {"detection_rate_pct": 0.0, "mean_lead_time_hours": None, "false_alarms_per_month": 0.0,
                "event_count": 0, "detected_events": 0}
    threshold_events = _episodes(df["displacement_mm"].to_numpy() >= threshold_mm)
    alert_mask = df["alert_level"].isin(["Yellow", "Orange", "Red"]).to_numpy()
    detected, leads = 0, []
    for start, end in threshold_events:
        prior_alerts = np.where(alert_mask[:start])[0]
        if len(prior_alerts):
            alert_idx = prior_alerts[-1]
            detected += 1
            delta = (df.iloc[start]["timestamp"] - df.iloc[alert_idx]["timestamp"]).total_seconds() / 3600
            leads.append(max(0.0, delta))
    # Count alert episodes that did not overlap any threshold event as false-alarm episodes.
    alert_episodes = _episodes(alert_mask)
    false_alarms = 0
    for a, b in alert_episodes:
        overlaps = any(not (b < s or a > e) for s, e in threshold_events)
        if not overlaps:
            false_alarms += 1
    span_days = max((df["timestamp"].iloc[-1] - df["timestamp"].iloc[0]).total_seconds() / 86400, 1/24)
    return {
        "detection_rate_pct": 100 * detected / len(threshold_events) if threshold_events else 0.0,
        "mean_lead_time_hours": float(np.mean(leads)) if leads else None,
        "false_alarms_per_month": false_alarms / span_days * 30.4375,
        "event_count": len(threshold_events),
        "detected_events": detected,
        "false_alarm_episodes": false_alarms,
        "period_days": span_days,
    }
