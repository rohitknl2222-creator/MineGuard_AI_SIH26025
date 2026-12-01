
from pathlib import Path
import rasterio

# Locate the dataset folder
PROJECT_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = (
    PROJECT_DIR
    / "data"
    / "real_insar"
    / "Vertical_deformation_dataset"
)

files = sorted(DATA_DIR.glob("*.tif"))

if not files:
    print("ERROR: No TIFF files found!")
    raise SystemExit

# Check the first TIFF image
file = files[0]

print("\n===== MINEGUARD TIFF METADATA =====")
print("File:", file.name)

with rasterio.open(file) as src:

    print("Dimensions:", src.width, "x", src.height)
    print("Bands:", src.count)
    print("CRS:", src.crs)

    print("\n===== UNIT INFORMATION =====")
    print("Units:", src.units)
    print("Scales:", src.scales)
    print("Offsets:", src.offsets)
    print("Descriptions:", src.descriptions)

    print("\n===== DATASET TAGS =====")
    for key, value in src.tags().items():
        print(key, ":", value)

    print("\n===== BAND TAGS =====")
    for key, value in src.tags(1).items():
        print(key, ":", value)

print("\n===== METADATA CHECK COMPLETE =====")
