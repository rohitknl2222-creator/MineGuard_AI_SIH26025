
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

# Project directories
PROJECT_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_DIR / "data" / "real_insar"

INPUT_FILE = DATA_DIR / "deformation_timeseries.csv"
PIXEL_FILE = DATA_DIR / "top_pixels_timeseries.csv"

OUTPUT_DIR = DATA_DIR
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

print("\n===== MINEGUARD VELOCITY ANALYSIS =====")

# Load chronological data
df = pd.read_csv(INPUT_FILE, parse_dates=["timestamp"])
pixels = pd.read_csv(PIXEL_FILE, parse_dates=["timestamp"])

dates = df["timestamp"]
days = (
    (dates - dates.iloc[0]).dt.total_seconds() / 86400
).to_numpy()

intervals = np.diff(days)

if np.any(intervals <= 0):
    raise ValueError("Dates must be strictly increasing.")

# Calculate spatial median velocity
displacement = df["median_change_native"].to_numpy()

median_velocity = np.diff(displacement) / intervals

# Calculate acceleration using interval midpoints
mid_days = (days[:-1] + days[1:]) / 2

median_acceleration = (
    np.diff(median_velocity) / np.diff(mid_days)
)

# Save spatial velocity results
velocity_df = pd.DataFrame({
    "timestamp": dates.iloc[1:].to_numpy(),
    "interval_days": intervals,
    "median_change_native": displacement[1:],
    "velocity_native_per_day": median_velocity
})

velocity_df["velocity_native_per_year"] = (
    median_velocity * 365.25
)

velocity_df.to_csv(
    OUTPUT_DIR / "deformation_rate_timeseries.csv",
    index=False
)

# Extract individual pixel histories
pixel_columns = [
    c for c in pixels.columns
    if c.startswith("pixel_")
]

pixel_values = pixels[pixel_columns].to_numpy(dtype=float)

if not np.isfinite(pixel_values).all():
    raise ValueError("Pixel history contains invalid values.")

# Calculate relative pixel displacement
pixel_change = pixel_values - pixel_values[0:1, :]

# Calculate velocity for every selected pixel
pixel_velocity = np.diff(
    pixel_change,
    axis=0
) / intervals[:, None]

velocity_pixel_df = pd.DataFrame(
    pixel_velocity,
    columns=pixel_columns
)

velocity_pixel_df.insert(
    0,
    "timestamp",
    dates.iloc[1:].to_numpy()
)

velocity_pixel_df.to_csv(
    OUTPUT_DIR / "top_pixels_velocity_timeseries.csv",
    index=False
)

# Calculate acceleration for every selected pixel
pixel_acceleration = (
    np.diff(pixel_velocity, axis=0)
    / np.diff(mid_days)[:, None]
)

acceleration_pixel_df = pd.DataFrame(
    pixel_acceleration,
    columns=pixel_columns
)

acceleration_pixel_df.insert(
    0,
    "timestamp",
    dates.iloc[2:].to_numpy()
)

acceleration_pixel_df.to_csv(
    OUTPUT_DIR / "top_pixels_acceleration_timeseries.csv",
    index=False
)

# Summary statistics
summary = pd.DataFrame({
    "metric": [
        "Maximum subsidence velocity",
        "Maximum uplift velocity",
        "Maximum absolute velocity",
        "Maximum absolute acceleration",
        "Mean velocity",
        "Mean acceleration"
    ],
    "value_native": [
        np.min(pixel_velocity),
        np.max(pixel_velocity),
        np.max(np.abs(pixel_velocity)),
        np.max(np.abs(pixel_acceleration)),
        np.mean(pixel_velocity),
        np.mean(pixel_acceleration)
    ]
})

summary.to_csv(
    OUTPUT_DIR / "deformation_rate_summary.csv",
    index=False
)

# Plot spatial median deformation and velocity
fig, axes = plt.subplots(2, 1, figsize=(12, 9))

axes[0].plot(dates, displacement)
axes[0].set_title("MineGuard - Median Relative Deformation")
axes[0].set_ylabel("Deformation (native units)")
axes[0].grid(True)

axes[1].plot(
    dates.iloc[1:],
    median_velocity
)
axes[1].set_title("MineGuard - Deformation Velocity")
axes[1].set_ylabel("Native units per day")
axes[1].set_xlabel("Date")
axes[1].grid(True)

plt.tight_layout()

plt.savefig(
    OUTPUT_DIR / "deformation_velocity_analysis.png",
    dpi=300
)

plt.close()

# Completion report
print("\n===== RATE ANALYSIS COMPLETE =====")
print("Observations:", len(df))
print("Pixels analyzed:", len(pixel_columns))
print("Velocity intervals:", len(median_velocity))
print("Acceleration intervals:", len(median_acceleration))

print("\nRate summary:")
print(summary.to_string(index=False))

print("\nGenerated files:")
print("deformation_rate_timeseries.csv")
print("top_pixels_velocity_timeseries.csv")
print("top_pixels_acceleration_timeseries.csv")
print("deformation_rate_summary.csv")
print("deformation_velocity_analysis.png")

print("\n===== MINEGUARD STEP 3 COMPLETE =====")
