
from pathlib import Path
import rasterio

PROJECT_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = (
    PROJECT_DIR
    / "data"
    / "real_insar"
    / "Vertical_deformation_dataset"
)

files = sorted(DATA_DIR.glob("*.tif"))

print("\n========== INSAR VALIDATION ==========")

reference = None
consistent = True

for file in files:

    with rasterio.open(file) as src:

        current = {
            "width": src.width,
            "height": src.height,
            "crs": str(src.crs),
            "transform": src.transform,
            "bounds": src.bounds,
            "dtype": src.dtypes,
            "bands": src.count
        }

        if reference is None:
            reference = current
            print("\nReference image:", file.name)
            print("Dimensions:", src.width, src.height)
            print("CRS:", src.crs)
            print("Bounds:", src.bounds)

        else:
            if (
                current["width"] != reference["width"]
                or current["height"] != reference["height"]
                or current["crs"] != reference["crs"]
                or current["transform"] != reference["transform"]
            ):
                print("Mismatch:", file.name)
                consistent = False

print("\nTotal images:", len(files))
print("Spatially consistent:", consistent)

print("\n========== VALIDATION COMPLETE ==========")
