
from pathlib import Path
import rasterio
import numpy as np
import csv

# Project location
PROJECT_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = (
    PROJECT_DIR
    / "data"
    / "real_insar"
    / "Vertical_deformation_dataset"
)

# Find all satellite images
tif_files = sorted(DATA_DIR.glob("*.tif"))

print("\n========== ALL INSAR IMAGE ANALYSIS ==========")
print("Total images:", len(tif_files))

results = []

for index, file in enumerate(tif_files, start=1):

    with rasterio.open(file) as src:

        band = src.read(1, masked=True)
        values = np.asarray(
            band.filled(np.nan), dtype=np.float64
        )

        valid = values[np.isfinite(values)]

        if valid.size == 0:
            print(f"{file.name}: No valid pixels")
            continue

        result = {
            "filename": file.name,
            "valid_pixels": valid.size,
            "invalid_pixels": values.size - valid.size,
            "minimum": float(np.min(valid)),
            "maximum": float(np.max(valid)),
            "mean": float(np.mean(valid)),
            "std": float(np.std(valid)),
            "median": float(np.median(valid))
        }

        results.append(result)

    print(
        f"[{index}/{len(tif_files)}] "
        f"{file.name} | "
        f"Mean: {result['mean']:.8g} | "
        f"Std: {result['std']:.8g}"
    )

# Save results
output_file = PROJECT_DIR / "data" / "real_insar" / "insar_raster_summary.csv"

with open(output_file, "w", newline="") as csvfile:

    writer = csv.DictWriter(
        csvfile,
        fieldnames=[
            "filename",
            "valid_pixels",
            "invalid_pixels",
            "minimum",
            "maximum",
            "mean",
            "std",
            "median"
        ]
    )

    writer.writeheader()
    writer.writerows(results)

print("\n========== ANALYSIS SUMMARY ==========")
print("Images analyzed:", len(results))
print("Images with variation:", sum(r["std"] > 0 for r in results))
print("Constant images:", sum(r["std"] == 0 for r in results))
print("Summary saved to:", output_file)

print("\n========== ANALYSIS COMPLETE ==========")

