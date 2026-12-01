
from pathlib import Path
import re

import numpy as np
import pandas as pd
import rasterio

# Project directories
PROJECT_DIR = Path(__file__).resolve().parents[1]

DATA_DIR = (
    PROJECT_DIR
    / "data"
    / "real_insar"
    / "Vertical_deformation_dataset"
)

OUTPUT_DIR = PROJECT_DIR / "data" / "real_insar"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

print("\n===== MINEGUARD TEMPORAL ANALYSIS =====")

# Find chronological TIFF files
files = sorted([
    p for p in DATA_DIR.glob("*.tif")
    if re.fullmatch(r"\d{8}", p.stem)
])

if len(files) < 10:
    raise ValueError("Insufficient TIFF files.")

dates = pd.to_datetime(
    [f.stem for f in files],
    format="%Y%m%d"
)

print("Images found:", len(files))

# Read raster dimensions
with rasterio.open(files[0]) as src:
    height = src.height
    width = src.width

# Create common valid pixel mask
valid_mask = np.ones(
    (height, width),
    dtype=bool
)

for i, file in enumerate(files, start=1):

    with rasterio.open(file) as src:

        arr = src.read(1, masked=True)
        arr = arr.astype("float32").filled(np.nan)

        valid_mask &= np.isfinite(arr)

    print(f"Validating {i}/{len(files)}")

rows, cols = np.where(valid_mask)

if len(rows) == 0:
    raise ValueError("No common valid pixels.")

print("Common valid pixels:", len(rows))

# Load top 100 anomalous pixel locations
top_file = OUTPUT_DIR / "top_100_anomalous_pixels.csv"

if top_file.exists():
    top_pixels = pd.read_csv(top_file)
    top_rows = top_pixels["row"].to_numpy(dtype=int)
    top_cols = top_pixels["column"].to_numpy(dtype=int)
else:
    print("Top 100 file missing. Using first 100 valid pixels.")
    top_rows = rows[:100]
    top_cols = cols[:100]

# Store chronological statistics
records = []

# Store temporal values for selected pixels
pixel_history = []

# Process each date
for i, file in enumerate(files, start=1):

    with rasterio.open(file) as src:

        arr = src.read(1, masked=True)
        arr = arr.astype("float32").filled(np.nan)

    values = arr[valid_mask]

    # Spatial statistics for this date
    records.append({
        "timestamp": dates[i - 1],
        "filename": file.name,
        "mean_native": float(np.mean(values)),
        "median_native": float(np.median(values)),
        "std_native": float(np.std(values)),
        "p05_native": float(np.percentile(values, 5)),
        "p95_native": float(np.percentile(values, 95)),
        "min_native": float(np.min(values)),
        "max_native": float(np.max(values)),
        "subsidence_fraction": float(np.mean(values < 0)),
        "uplift_fraction": float(np.mean(values > 0))
    })

    # Extract selected pixel values
    pixel_history.append(
        arr[top_rows, top_cols].copy()
    )

    print(f"[{i}/{len(files)}] Processed {file.name}")

# Create chronological summary
df = pd.DataFrame(records)

# Calculate changes relative to first observation
baseline = df["median_native"].iloc[0]

df["median_change_native"] = (
    df["median_native"] - baseline
)

df["mean_change_native"] = (
    df["mean_native"] - df["mean_native"].iloc[0]
)

# Calculate time in days
df["days_from_start"] = (
    df["timestamp"] - df["timestamp"].iloc[0]
).dt.days

# Save spatial time series
summary_file = OUTPUT_DIR / "deformation_timeseries.csv"

df.to_csv(summary_file, index=False)

# Save individual pixel time series
history = np.asarray(pixel_history)

pixel_df = pd.DataFrame(
    history,
    columns=[
        f"pixel_{i+1}"
        for i in range(len(top_rows))
    ]
)

pixel_df.insert(
    0,
    "timestamp",
    dates
)

pixel_file = OUTPUT_DIR / "top_pixels_timeseries.csv"

pixel_df.to_csv(pixel_file, index=False)

# Completion report
print("\n===== TEMPORAL ANALYSIS COMPLETE =====")
print("Dates processed:", len(df))
print("Pixels tracked:", len(top_rows))

print("\nFirst five records:")
print(df.head().to_string(index=False))

print("\nSaved files:")
print(summary_file)
print(pixel_file)
