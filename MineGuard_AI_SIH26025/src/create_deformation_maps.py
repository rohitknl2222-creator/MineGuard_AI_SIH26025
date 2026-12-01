
from pathlib import Path
import rasterio
import numpy as np

PROJECT_DIR = Path(__file__).resolve().parents[1]

DATA_DIR = (
    PROJECT_DIR / "data" / "real_insar"
    / "Vertical_deformation_dataset"
)

OUTPUT_DIR = PROJECT_DIR / "data" / "real_insar"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

files = sorted(DATA_DIR.glob("*.tif"))

if not files:
    raise FileNotFoundError("No TIFF files found.")

# Reference raster
with rasterio.open(files[0]) as src:
    profile = src.profile.copy()
    height, width = src.height, src.width

# Online per-pixel statistics
count = np.zeros((height, width), dtype=np.uint16)
mean = np.zeros((height, width), dtype=np.float64)
m2 = np.zeros((height, width), dtype=np.float64)

print("\n===== CREATING DEFORMATION MAPS =====")

for i, file in enumerate(files, start=1):

    with rasterio.open(file) as src:
        values = src.read(1, masked=True).filled(np.nan)
        values = values.astype(np.float64)

    valid = np.isfinite(values)

    old_count = count[valid]
    new_count = old_count + 1

    delta = values[valid] - mean[valid]

    mean[valid] += delta / new_count

    delta2 = values[valid] - mean[valid]

    m2[valid] += delta * delta2
    count[valid] = new_count

    print(f"[{i}/{len(files)}] {file.name}")

# Population standard deviation
std = np.full((height, width), np.nan)

valid_pixels = count > 0
mean[~valid_pixels] = np.nan

std[valid_pixels] = np.sqrt(
    m2[valid_pixels] / count[valid_pixels]
)

# Save GeoTIFF maps
profile.update(
    count=1,
    dtype="float32",
    nodata=-9999,
    compress="lzw"
)

for name, array in [
    ("temporal_mean_native.tif", mean),
    ("temporal_std_native.tif", std)
]:

    output = OUTPUT_DIR / name

    with rasterio.open(output, "w", **profile) as dst:
        dst.write(
            np.where(
                np.isfinite(array),
                array,
                -9999
            ).astype("float32"),
            1
        )

    print("Saved:", output)

print("\n===== DEFORMATION MAPS CREATED =====")
