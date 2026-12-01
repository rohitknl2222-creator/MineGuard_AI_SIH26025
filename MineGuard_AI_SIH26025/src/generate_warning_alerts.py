
from pathlib import Path
import numpy as np
import pandas as pd

# ==========================================
# MINEGUARD AI - WARNING AND EVALUATION
# ==========================================

PROJECT_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_DIR / "data" / "real_insar"

INPUT_FILE = DATA_DIR / "deformation_timeseries.csv"
RATE_FILE = DATA_DIR / "deformation_rate_timeseries.csv"

# Demonstration threshold in native raster units.
# Do not interpret this as metres or millimetres
# until the dataset's physical units are verified.
FIXED_THRESHOLD = 0.02

# Early-warning matching window
MATCH_WINDOW_DAYS = 90


# ==========================================
# 1. CHECK AND LOAD DATA
# ==========================================

if not INPUT_FILE.exists():
    raise FileNotFoundError(
        f"Missing input file: {INPUT_FILE}"
    )

df = pd.read_csv(INPUT_FILE)

required_columns = [
    "timestamp",
    "median_change_native"
]

for column in required_columns:
    if column not in df.columns:
        raise ValueError(
            f"Required column '{column}' is missing "
            "from deformation_timeseries.csv"
        )

df["timestamp"] = pd.to_datetime(
    df["timestamp"], errors="coerce"
)

df["median_change_native"] = pd.to_numeric(
    df["median_change_native"], errors="coerce"
)

df = df.dropna(
    subset=["timestamp", "median_change_native"]
)

df = df.sort_values("timestamp").reset_index(drop=True)

if df.empty:
    raise ValueError("No valid time-series records found.")

if df["timestamp"].duplicated().any():
    raise ValueError(
        "Duplicate timestamps found in the input data."
    )

# Load velocity data if available.
if RATE_FILE.exists():

    rates = pd.read_csv(RATE_FILE)

    if {
        "timestamp",
        "velocity_native_per_day"
    }.issubset(rates.columns):

        rates["timestamp"] = pd.to_datetime(
            rates["timestamp"], errors="coerce"
        )

        rates["velocity_native_per_day"] = pd.to_numeric(
            rates["velocity_native_per_day"],
            errors="coerce"
        )

        rates = rates.dropna(subset=["timestamp"])

        df = df.merge(
            rates[
                ["timestamp", "velocity_native_per_day"]
            ],
            on="timestamp",
            how="left"
        )

    else:
        df["velocity_native_per_day"] = np.nan

else:
    df["velocity_native_per_day"] = np.nan


# ==========================================
# 2. CALCULATE DISPLACEMENT
# ==========================================

df["displacement"] = (
    df["median_change_native"].abs()
)

df["threshold_ratio"] = (
    df["displacement"] / FIXED_THRESHOLD
)


# ==========================================
# 3. ASSIGN WARNING LEVELS
# ==========================================

conditions = [
    df["threshold_ratio"] >= 0.75,
    df["threshold_ratio"] >= 0.50,
    df["threshold_ratio"] >= 0.25
]

levels = [
    "RED",
    "ORANGE",
    "YELLOW"
]

df["warning_level"] = np.select(
    conditions,
    levels,
    default="GREEN"
)

df["threshold_crossed"] = (
    df["displacement"] >= FIXED_THRESHOLD
)


# ==========================================
# 4. IDENTIFY CONTIGUOUS EPISODES
# ==========================================

def get_episodes(mask):

    mask = np.asarray(mask, dtype=bool)

    changes = np.diff(
        np.r_[False, mask, False].astype(int)
    )

    starts = np.where(changes == 1)[0]
    ends = np.where(changes == -1)[0] - 1

    return list(zip(starts, ends))


event_episodes = get_episodes(
    df["threshold_crossed"]
)

alert_episodes = get_episodes(
    df["warning_level"] != "GREEN"
)


# ==========================================
# 5. EVALUATE EARLY WARNING DETECTION
# ==========================================


# ==========================================
# 5. EVALUATE EARLY WARNING DETECTION
# ==========================================

detected_events = 0
lead_times = []
matched_alerts = set()

for event_start, event_end in event_episodes:

    event_date = df.loc[event_start, "timestamp"]

    best_alert = None
    best_lead = None

    for alert_index, (alert_start, alert_end) in enumerate(alert_episodes):

        if alert_index in matched_alerts:
            continue

        # An alert must start before the threshold event.
        if alert_start >= event_start:
            continue

        # If the alert continues into the event,
        # use its last observation before the event.
        effective_end = min(alert_end, event_start - 1)

        alert_end_date = df.loc[
            effective_end, "timestamp"
        ]

        gap_days = (
            event_date - alert_end_date
        ).total_seconds() / 86400

        # The alert must be active within 90 days
        # before the threshold event.
        if gap_days < 0 or gap_days > MATCH_WINDOW_DAYS:
            continue

        lead_days = (
            event_date - df.loc[
                alert_start, "timestamp"
            ]
        ).total_seconds() / 86400

        if best_lead is None or lead_days > best_lead:
            best_lead = lead_days
            best_alert = alert_index

    if best_alert is not None:
        detected_events += 1
        lead_times.append(best_lead)
        matched_alerts.add(best_alert)



# ==========================================
# 6. CALCULATE FALSE ALARMS
# ==========================================

false_alarms = (
    len(alert_episodes) - len(matched_alerts)
)


# ==========================================
# 7. CALCULATE PERFORMANCE METRICS
# ==========================================

total_events = len(event_episodes)

detection_rate = (
    detected_events / total_events * 100
    if total_events > 0 else 0
)

duration_days = (
    df["timestamp"].iloc[-1]
    - df["timestamp"].iloc[0]
).total_seconds() / 86400

months = duration_days / 30.4375

false_alarms_per_month = (
    false_alarms / months
    if months > 0 else 0
)

average_lead_time = (
    float(np.mean(lead_times))
    if lead_times else 0
)


# ==========================================
# 8. SAVE WARNING DATA
# ==========================================

ALERT_FILE = DATA_DIR / "warning_alerts.csv"

df.to_csv(
    ALERT_FILE,
    index=False
)


# ==========================================
# 9. SAVE EVALUATION REPORT
# ==========================================

metrics = pd.DataFrame({
    "Metric": [
        "Fixed displacement threshold (native units)",
        "Early-warning matching window (days)",
        "Total threshold events",
        "Detected events",
        "Detection rate (%)",
        "Average lead time (days)",
        "False alarm episodes",
        "False alarms per month"
    ],

    "Value": [
        FIXED_THRESHOLD,
        MATCH_WINDOW_DAYS,
        total_events,
        detected_events,
        round(detection_rate, 2),
        round(average_lead_time, 2),
        false_alarms,
        round(false_alarms_per_month, 2)
    ]
})

REPORT_FILE = DATA_DIR / "warning_evaluation_report.csv"

metrics.to_csv(
    REPORT_FILE,
    index=False
)


# ==========================================
# 10. DISPLAY RESULTS
# ==========================================

print("\n====================================")
print("       MINEGUARD AI WARNING SYSTEM")
print("====================================")

print("\nWARNING LEVEL DISTRIBUTION")
print(df["warning_level"].value_counts())

print("\nEVALUATION RESULTS")
print(metrics.to_string(index=False))

print("\nGENERATED FILES")
print("1. warning_alerts.csv")
print("2. warning_evaluation_report.csv")

print("\n====================================")
print("          STEP 4 COMPLETE")
print("====================================")
