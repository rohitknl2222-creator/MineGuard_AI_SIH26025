
from pathlib import Path
import rasterio
import numpy as np
import pandas as pd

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

records = []

files = sorted(DATA_DIR.glob("*.tif"))

print("\n===== MINEGUARD REAL INSAR PROCESSING =====")
print("Total TIFF files:", len(files))

for index, file in enumerate(files, start=1):

    date = pd.to_datetime(file.stem, format="%Y%m%d")

    with rasterio.open(file) as src:
        raster = src.read(1, masked=True)

        values = raster.compressed()
        values = values[np.isfinite(values)]

        if len(values) == 0:
            print("Skipping empty raster:", file.name)
            continue

        records.append({
            "timestamp": date,
            "filename": file.name,
            "valid_pixels": len(values),
            "mean_native": np.mean(values),
            "median_native": np.median(values),
            "std_native": np.std(values),
            "min_native": np.min(values),
            "max_native": np.max(values),
            "p05_native": np.percentile(values, 5),
            "p95_native": np.percentile(values, 95)
        })

    print(
        f"[{index}/{len(files)}] "
        f"{file.name} processed"
    )

# Create chronological summary
df = pd.DataFrame(records)
df = df.sort_values("timestamp")

output_file = OUTPUT_DIR / "insar_spatial_summary.csv"

df.to_csv(output_file, index=False)

print("\n===== PROCESSING COMPLETE =====")
print("Images processed:", len(df))
print("Output saved:", output_file)

print("\nFirst five records:")
print(df.head())

print("\nLast five records:")
print(df.tail())
