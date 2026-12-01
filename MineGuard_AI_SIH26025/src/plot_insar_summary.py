
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

# Project directory
PROJECT_DIR = Path(__file__).resolve().parent.parent

CSV_FILE = (
    PROJECT_DIR
    / "data"
    / "real_insar"
    / "insar_raster_summary.csv"
)

OUTPUT_DIR = PROJECT_DIR / "data" / "real_insar"

# Read summary CSV
df = pd.read_csv(CSV_FILE)

# Extract dates from filenames
df["date"] = pd.to_datetime(
    df["filename"].str.replace(".tif", "", regex=False),
    format="%Y%m%d"
)

df = df.sort_values("date")

# Plot temporal mean
plt.figure(figsize=(13, 5))

plt.plot(
    df["date"],
    df["mean"],
    marker=".",
    markersize=4,
    label="Mean raster value"
)

plt.title("InSAR Mean Value Over Time")
plt.xlabel("Observation Date")
plt.ylabel("Mean raster value")
plt.grid(True)
plt.legend()
plt.tight_layout()

plt.savefig(
    OUTPUT_DIR / "insar_mean_timeseries.png",
    dpi=200
)

plt.show()

# Plot spatial standard deviation
plt.figure(figsize=(13, 5))

plt.plot(
    df["date"],
    df["std"],
    marker=".",
    markersize=4,
    label="Spatial standard deviation"
)

plt.title("InSAR Spatial Variation Over Time")
plt.xlabel("Observation Date")
plt.ylabel("Standard deviation")
plt.grid(True)
plt.legend()
plt.tight_layout()

plt.savefig(
    OUTPUT_DIR / "insar_std_timeseries.png",
    dpi=200
)

plt.show()

print("Both graphs generated successfully!")
print("Output folder:", OUTPUT_DIR)
