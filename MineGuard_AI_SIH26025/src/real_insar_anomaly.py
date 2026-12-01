
from pathlib import Path

import numpy as np
import pandas as pd
import rasterio

from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
import joblib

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

print("\n===== MINEGUARD REAL INSAR AI =====")

# Find all TIFF files
files = sorted(DATA_DIR.glob("*.tif"))

if len(files) < 10:
    raise ValueError("Insufficient TIFF files found.")

print("Images found:", len(files))

# Read dates
dates = pd.to_datetime(
    [f.stem for f in files],
    format="%Y%m%d"
)

# Check spatial consistency
with rasterio.open(files[0]) as src:
    profile = src.profile.copy()
    height = src.height
    width = src.width
    transform = src.transform
    crs = src.crs

# Build common valid pixel mask
valid_mask = np.ones((height, width), dtype=bool)

for file in files:
    with rasterio.open(file) as src:
        if src.shape != (height, width):
            raise ValueError("Raster dimensions do not match.")

        arr = src.read(1, masked=True).filled(np.nan)

        valid_mask &= np.isfinite(arr)

rows, cols = np.where(valid_mask)
pixel_count = len(rows)

print("Common valid pixels:", pixel_count)

if pixel_count == 0:
    raise ValueError("No common valid pixels found.")

# Extract temporal values for each pixel
stack = np.empty(
    (len(files), pixel_count),
    dtype=np.float32
)

for i, file in enumerate(files):

    with rasterio.open(file) as src:
        arr = src.read(1, masked=True).filled(np.nan)

    stack[i] = arr[rows, cols]

    print(f"[{i+1}/{len(files)}] Loaded {file.name}")

# Time in days
days = (
    (dates - dates[0]).days.to_numpy()
    .astype(float)
)

# Calculate temporal features
mean = np.mean(stack, axis=0)
std = np.std(stack, axis=0)

minimum = np.min(stack, axis=0)
maximum = np.max(stack, axis=0)

time_centered = days - days.mean()

slope = (
    np.sum(
        time_centered[:, None]
        * (stack - mean),
        axis=0
    )
    / np.sum(time_centered ** 2)
)

# Velocity
day_intervals = np.diff(days)

velocity = (
    np.diff(stack, axis=0)
    / day_intervals[:, None]
)

max_velocity = np.max(np.abs(velocity), axis=0)
velocity_std = np.std(velocity, axis=0)

# Acceleration
mid_days = (days[:-1] + days[1:]) / 2
acceleration = (
    np.diff(velocity, axis=0)
    / np.diff(mid_days)[:, None]
)

max_acceleration = np.max(
    np.abs(acceleration), axis=0
)

# Feature matrix
X = np.column_stack([
    mean,
    std,
    slope,
    max_velocity,
    velocity_std,
    max_acceleration,
    maximum - minimum
])

feature_names = [
    "mean",
    "std",
    "slope",
    "max_velocity",
    "velocity_std",
    "max_acceleration",
    "temporal_range"
]

print("\nFeature matrix:", X.shape)

# Scale features
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

# Train Isolation Forest on a reproducible sample
rng = np.random.default_rng(42)

sample_size = min(50000, pixel_count)

sample_indices = rng.choice(
    pixel_count,
    size=sample_size,
    replace=False
)

model = IsolationForest(
    n_estimators=200,
    contamination=0.02,
    random_state=42,
    n_jobs=-1
)

model.fit(X_scaled[sample_indices])

print("\nIsolation Forest training complete.")

# Predict all pixels in batches
scores = np.empty(pixel_count, dtype=np.float32)
labels = np.empty(pixel_count, dtype=np.int8)

batch_size = 30000

for start in range(0, pixel_count, batch_size):

    end = min(start + batch_size, pixel_count)

    batch = X_scaled[start:end]

    scores[start:end] = (
        -model.decision_function(batch)
    )

    labels[start:end] = model.predict(batch)

    print(f"Scored {end}/{pixel_count} pixels")

# Create spatial output maps
score_map = np.full(
    (height, width),
    -9999,
    dtype=np.float32
)

anomaly_map = np.full(
    (height, width),
    255,
    dtype=np.uint8
)

score_map[rows, cols] = scores
anomaly_map[rows, cols] = (
    labels == -1
).astype(np.uint8)

# Save GeoTIFF files
profile.update(
    count=1,
    dtype="float32",
    nodata=-9999,
    compress="lzw"
)

with rasterio.open(
    OUTPUT_DIR / "ai_anomaly_score.tif",
    "w",
    **profile
) as dst:
    dst.write(score_map, 1)

profile.update(
    dtype="uint8",
    nodata=255
)

with rasterio.open(
    OUTPUT_DIR / "ai_anomaly_map.tif",
    "w",
    **profile
) as dst:
    dst.write(anomaly_map, 1)

# Save model and scaler
joblib.dump(
    model,
    OUTPUT_DIR / "isolation_forest.joblib"
)

joblib.dump(
    scaler,
    OUTPUT_DIR / "feature_scaler.joblib"
)

# Save most anomalous pixels
result = pd.DataFrame({
    "row": rows,
    "column": cols,
    "mean": mean,
    "std": std,
    "slope": slope,
    "max_velocity": max_velocity,
    "velocity_std": velocity_std,
    "max_acceleration": max_acceleration,
    "temporal_range": maximum - minimum,
    "anomaly_score": scores,
    "is_anomaly": labels == -1
})

result["longitude"] = [
    rasterio.transform.xy(transform, r, c)[0]
    for r, c in zip(rows, cols)
]

result["latitude"] = [
    rasterio.transform.xy(transform, r, c)[1]
    for r, c in zip(rows, cols)
]

result.sort_values(
    "anomaly_score",
    ascending=False
).head(100).to_csv(
    OUTPUT_DIR / "top_100_anomalous_pixels.csv",
    index=False
)

print("\n===== AI ANALYSIS COMPLETE =====")
print("Total valid pixels:", pixel_count)
print("Detected anomalies:", np.sum(labels == -1))
print("Anomaly percentage:", round(
    100 * np.mean(labels == -1), 2
))

print("Output folder:", OUTPUT_DIR)
