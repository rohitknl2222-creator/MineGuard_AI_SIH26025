
from pathlib import Path
import numpy as np
import pandas as pd
import rasterio

PROJECT_DIR = Path(__file__).resolve().parents[1]

DATA_DIR = (
    PROJECT_DIR
    / "data"
    / "real_insar"
    / "Vertical_deformation_dataset"
)

OUTPUT_DIR = PROJECT_DIR / "data" / "real_insar"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

files = sorted(DATA_DIR.glob("*.tif"))

print("\n===== MINEGUARD RASTER VALIDATION =====")
print("Total TIFF files:", len(files))

if not files:
    raise FileNotFoundError(
        f"No TIFF files found in {DATA_DIR}"
    )

records = []

for index, file in enumerate(files, start=1):

    with rasterio.open(file) as src:

        raster = src.read(1, masked=True)
        values = raster.compressed()
        values = values[np.isfinite(values)]

        if len(values) == 0:
            continue

        records.append({
            "filename": file.name,
            "timestamp": pd.to_datetime(
                file.stem, format="%Y%m%d"
            ),
            "valid_pixels": len(values),
            "minimum": np.min(values),
            "maximum": np.max(values),
            "mean": np.mean(values),
            "median": np.median(values),
            "p01": np.percentile(values, 1),
            "p99": np.percentile(values, 99),
            "std": np.std(values),
            "crs": str(src.crs),
            "dtype": str(src.dtypes[0])
        })

    if index % 10 == 0:
        print(f"Processed {index}/{len(files)}")

df = pd.DataFrame(records)
df = df.sort_values("timestamp")

output_file = OUTPUT_DIR / "original_tiff_statistics.csv"
df.to_csv(output_file, index=False)

print("\n===== FIRST FIVE OBSERVATIONS =====")
print(df.head().to_string(index=False))

print("\n===== LAST FIVE OBSERVATIONS =====")
print(df.tail().to_string(index=False))

print("\n===== OVERALL VALUE RANGE =====")
print("Minimum:", df["minimum"].min())
print("Maximum:", df["maximum"].max())
print("Mean of raster medians:", df["median"].mean())

print("\n===== VALIDATION COMPLETE =====")
print("Observations:", len(df))
print("Saved:", output_file)
