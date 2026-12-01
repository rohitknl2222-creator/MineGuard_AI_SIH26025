
from pathlib import Path

import numpy as np
import rasterio
import matplotlib.pyplot as plt

# Project paths
PROJECT_DIR = Path(__file__).resolve().parents[1]

DATA_DIR = PROJECT_DIR / "data" / "real_insar"
OUTPUT_DIR = DATA_DIR / "visualizations"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

SCORE_FILE = DATA_DIR / "ai_anomaly_score.tif"
ANOMALY_FILE = DATA_DIR / "ai_anomaly_map.tif"

print("\n===== MINEGUARD AI ANOMALY MAP =====")

# Load anomaly score map
with rasterio.open(SCORE_FILE) as src:
    scores = src.read(1).astype(float)
    transform = src.transform
    crs = src.crs
    nodata = src.nodata

# Load binary anomaly map
with rasterio.open(ANOMALY_FILE) as src:
    anomalies = src.read(1)

valid = (anomalies != 255) & np.isfinite(scores)

if nodata is not None:
    valid &= scores != nodata

# Mask invalid pixels
score_display = np.where(valid, scores, np.nan)

anomaly_pixels = np.sum(
    valid & (anomalies == 1)
)

valid_pixels = np.sum(valid)

print("CRS:", crs)
print("Valid pixels:", valid_pixels)
print("Anomalous pixels:", anomaly_pixels)

# Geographic extent
height, width = scores.shape

left = transform.c
right = left + width * transform.a
top = transform.f
bottom = top + height * transform.e

extent = [left, right, bottom, top]

# Figure 1: Anomaly score heatmap
plt.figure(figsize=(11, 9))

plt.imshow(
    score_display,
    extent=extent,
    origin="upper",
    cmap="inferno",
    interpolation="nearest"
)

plt.colorbar(
    label="Isolation Forest anomaly score"
)

plt.title("MineGuard - AI Anomaly Score Map")
plt.xlabel("Longitude")
plt.ylabel("Latitude")

plt.tight_layout()

plt.savefig(
    OUTPUT_DIR / "ai_anomaly_score_map.png",
    dpi=300
)

plt.show()

# Figure 2: Binary anomaly locations
plt.figure(figsize=(11, 9))

plt.imshow(
    np.where(valid, anomalies, np.nan),
    extent=extent,
    origin="upper",
    cmap="RdYlBu_r",
    vmin=0,
    vmax=1,
    interpolation="nearest"
)

plt.colorbar(
    ticks=[0, 1],
    label="Detection (0 = Normal, 1 = Anomaly)"
)

plt.title("MineGuard - AI Detected Anomalous Pixels")
plt.xlabel("Longitude")
plt.ylabel("Latitude")

plt.tight_layout()

plt.savefig(
    OUTPUT_DIR / "ai_anomaly_detection_map.png",
    dpi=300
)

plt.show()

print("\n===== VISUALIZATION COMPLETE =====")
print("Anomalies:", anomaly_pixels)
print("Output:", OUTPUT_DIR)
