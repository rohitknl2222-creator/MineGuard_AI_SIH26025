
from pathlib import Path
import rasterio
import numpy as np

# Project directory
PROJECT_DIR = Path(__file__).resolve().parent.parent

# Real InSAR dataset location
DATA_DIR = (
    PROJECT_DIR
    / "data"
    / "real_insar"
    / "Vertical_deformation_dataset"
)

# Find TIFF images
tif_files = sorted(DATA_DIR.glob("*.tif"))

print("\n========== MINEGUARD INSAR INSPECTION ==========")
print("Dataset folder:", DATA_DIR)
print("Total TIFF files:", len(tif_files))

if not tif_files:
    raise FileNotFoundError("No TIFF files found!")

# Inspect first TIFF image
first_file = tif_files[0]

print("\nInspecting:", first_file.name)

# Open the satellite image
with rasterio.open(first_file) as src:

    print("\n--- IMAGE METADATA ---")
    print("Width:", src.width)
    print("Height:", src.height)
    print("Bands:", src.count)
    print("Data type:", src.dtypes)
    print("CRS:", src.crs)
    print("Transform:", src.transform)
    print("Bounds:", src.bounds)
    print("Resolution:", src.res)
    print("NoData:", src.nodata)

    print("\n--- DATASET TAGS ---")
    for key, value in src.tags().items():
        print(f"{key}: {value}")

    # Read raster while dataset is OPEN
    band = src.read(1, masked=True)

    # Copy pixel values into a normal NumPy array
    values = np.asarray(band.filled(np.nan), dtype=np.float64)

# Dataset is now closed, but values are safely in memory

# Remove NaN and infinite values
valid = values[np.isfinite(values)]

print("\n--- PIXEL VALUE STATISTICS ---")

print("Total pixels:", values.size)
print("Finite valid pixels:", valid.size)
print("Invalid pixels:", values.size - valid.size)

if valid.size > 0:

    print("Minimum:", np.min(valid))
    print("Maximum:", np.max(valid))
    print("Mean:", np.mean(valid))
    print("Standard deviation:", np.std(valid))
    print("Median:", np.median(valid))

    print("5th percentile:", np.percentile(valid, 5))
    print("95th percentile:", np.percentile(valid, 95))

else:
    print("No finite pixel values found.")

print("\n========== INSPECTION COMPLETE ==========")
