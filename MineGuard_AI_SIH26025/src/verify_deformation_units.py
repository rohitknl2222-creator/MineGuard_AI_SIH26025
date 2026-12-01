
from pathlib import Path
import re
import numpy as np
import pandas as pd
import rasterio

# Project directory
PROJECT_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_DIR / "data" / "real_insar"

OUTPUT_FILE = DATA_DIR / "unit_verification_report.csv"

# Find only date-named TIFF files
files = sorted([
    p for p in DATA_DIR.rglob("*.tif")
    if re.fullmatch(r"\d{8}", p.stem)
])

print("\n===== MINEGUARD UNIT VERIFICATION =====")
print("TIFF files found:", len(files))

if not files:
    raise FileNotFoundError("No date-named TIFF files found.")

records = []

for i, file in enumerate(files, start=1):

    with rasterio.open(file) as src:

        arr = src.read(1, masked=True).astype("float32").filled(np.nan)
        values = arr[np.isfinite(arr)]

        if values.size == 0:
            continue

        records.append({
            "date": file.stem,
            "filename": file.name,
            "width": src.width,
            "height": src.height,
            "CRS": str(src.crs),
            "units": str(src.units),
            "nodata": src.nodata,
            "minimum": float(np.min(values)),
            "maximum": float(np.max(values)),
            "mean": float(np.mean(values)),
            "std": float(np.std(values)),
            "p05": float(np.percentile(values, 5)),
            "median": float(np.median(values)),
            "p95": float(np.percentile(values, 95)),
            "valid_pixels": int(values.size),
            "band_description": str(src.descriptions)
        })

    print(f"[{i}/{len(files)}] Checked {file.name}")

df = pd.DataFrame(records)

df.to_csv(OUTPUT_FILE, index=False)

print("\n===== VERIFICATION COMPLETE =====")
print("Images checked:", len(df))
print("Units reported:", df["units"].unique())
print("\nFirst five records:")
print(df.head().to_string(index=False))

print("\n===== AGGREGATE STATISTICS =====")
print("Minimum:", df["minimum"].min())
print("Maximum:", df["maximum"].max())
print("Mean:", df["mean"].mean())
print("Median of image medians:", df["median"].median())

print("\nReport saved:", OUTPUT_FILE)
