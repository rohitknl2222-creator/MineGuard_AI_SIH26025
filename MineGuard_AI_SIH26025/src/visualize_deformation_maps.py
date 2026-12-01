
import rasterio
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

# Project directories
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "real_insar"

MEAN_FILE = DATA_DIR / "temporal_mean_native.tif"
STD_FILE = DATA_DIR / "temporal_std_native.tif"

# Output directory
OUTPUT_DIR = DATA_DIR / "visualizations"
OUTPUT_DIR.mkdir(exist_ok=True)

print("\n===== MINEGUARD SPATIAL VISUALIZATION =====")

def load_raster(file_path):
    with rasterio.open(file_path) as src:
        data = src.read(1, masked=True).astype("float64")
        bounds = src.bounds
        crs = src.crs

    data = np.ma.masked_invalid(data)

    print("Loaded:", file_path.name)
    print("CRS:", crs)
    print("Shape:", data.shape)
    print("Valid pixels:", data.count())

    return data, bounds


# =====================================
# MAP 1: MEAN DEFORMATION
# =====================================

mean_data, mean_bounds = load_raster(MEAN_FILE)

valid_mean = mean_data.compressed()

limit = np.percentile(np.abs(valid_mean), 98)

plt.figure(figsize=(11, 8))

plt.imshow(
    mean_data,
    cmap="RdBu_r",
    vmin=-limit,
    vmax=limit,
    extent=[
        mean_bounds.left,
        mean_bounds.right,
        mean_bounds.bottom,
        mean_bounds.top
    ],
    origin="upper"
)

plt.colorbar(label="Mean InSAR raster value")
plt.title("MineGuard - Mean Ground Deformation Map")
plt.xlabel("Longitude")
plt.ylabel("Latitude")
plt.tight_layout()

plt.savefig(
    OUTPUT_DIR / "mean_deformation_map.png",
    dpi=300
)

plt.show()
plt.close()

print("Mean deformation map saved.")


# =====================================
# MAP 2: SPATIAL VARIABILITY
# =====================================

std_data, std_bounds = load_raster(STD_FILE)

valid_std = std_data.compressed()

upper_limit = np.percentile(valid_std, 98)

plt.figure(figsize=(11, 8))

plt.imshow(
    std_data,
    cmap="magma",
    vmin=0,
    vmax=upper_limit,
    extent=[
        std_bounds.left,
        std_bounds.right,
        std_bounds.bottom,
        std_bounds.top
    ],
    origin="upper"
)

plt.colorbar(label="Temporal standard deviation")
plt.title("MineGuard - Deformation Variability Map")
plt.xlabel("Longitude")
plt.ylabel("Latitude")
plt.tight_layout()

plt.savefig(
    OUTPUT_DIR / "deformation_variability_map.png",
    dpi=300
)

plt.show()
plt.close()

print("Variability map saved.")

print("\n===== VISUALIZATION COMPLETE =====")
print("Output folder:", OUTPUT_DIR)
