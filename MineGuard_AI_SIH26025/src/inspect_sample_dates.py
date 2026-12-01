
from pathlib import Path
import rasterio
import numpy as np

PROJECT_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = (
    PROJECT_DIR / "data" / "real_insar"
    / "Vertical_deformation_dataset"
)

files = sorted(DATA_DIR.glob("*.tif"))

# Inspect three dates across the dataset
selected = [
    files[0],
    files[len(files) // 2],
    files[-1]
]

for file in selected:

    with rasterio.open(file) as src:

        data = src.read(1, masked=True)
        values = data.compressed()
        values = values[np.isfinite(values)]

        print("\n==========================")
        print("FILE:", file.name)
        print("VALID PIXELS:", values.size)

        if values.size:

            print("MIN:", np.min(values))
            print("MAX:", np.max(values))
            print("MEAN:", np.mean(values))
            print("MEDIAN:", np.median(values))
            print("STD:", np.std(values))
            print("PERCENTILES:",
                  np.percentile(values, [5, 25, 50, 75, 95]))

print("\nSAMPLE INSPECTION COMPLETE")
