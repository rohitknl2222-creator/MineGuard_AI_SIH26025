# MineGuard AI — SIH26025

A Python + Streamlit prototype for a Mine Subsidence Early Warning System.

## Features
- Synthetic demonstration monitoring data and CSV upload
- Data validation, sorting, missing-value handling and feature engineering
- Isolation Forest unsupervised anomaly detection
- Fixed displacement threshold and staged Green / Yellow / Orange / Red alerts
- Event-proxy evaluation: detection rate, warning lead time and false alarms per month
- Seven-day linear trend projection
- Interactive Plotly dashboard, CSV export and PDF report
- Example ESP32 JSON payload in `hardware/`

## Setup (Windows)
1. Extract the ZIP file.
2. Open the extracted `MineGuard_AI_SIH26025` folder in VS Code.
3. Open Terminal in that folder.
4. Create a virtual environment:
   ```powershell
   py -m venv .venv
   ```
5. Install packages:
   ```powershell
   .venv\Scripts\python.exe -m pip install -r requirements.txt
   ```
6. Run:
   ```powershell
   .venv\Scripts\python.exe -m streamlit run app.py
   ```
7. Open the local URL printed in the terminal (normally http://localhost:8501).

Using the environment's Python executable avoids PowerShell activation-policy issues.

## CSV input
Required columns: `timestamp`, `displacement_mm`.
Optional columns: `sensor_id`, `latitude`, `longitude`, `groundwater_level_m`, `temperature_c`.
See `docs/DATA_FORMAT.md`.

## Important limitations
This is a student/research prototype. The bundled dataset is synthetic, not field evidence. The Isolation Forest identifies statistical anomalies, while the fixed threshold creates interpretable warning bands. The evaluation treats threshold-crossing episodes as proxy events unless verified event labels are supplied. Do not use this prototype as a certified safety system or as the sole basis for evacuation or operational decisions. Real deployment requires calibrated sensors, site-specific geotechnical thresholds, validated ground truth, field trials, human review and approval by qualified professionals.

---

## 10. Real Dataset and Research Basis

MineGuard AI uses a publicly available InSAR vertical-deformation dataset from the Hunchun coal-mining area, Jilin Province, China.

- Dataset: Vertical Deformation Dataset
- Source: Zenodo
- DOI: https://doi.org/10.5281/zenodo.14864957
- Observation period in the extracted dataset: July 2017 – December 2021
- Data format: GeoTIFF
- Coordinate reference system: EPSG:4326

The dataset is used as a research demonstration. It is not Indian coalfield data.

## 11. Warning Evaluation Results

The current prototype evaluation produced the following preliminary results:

| Metric | Result |
|---|---:|
| Demonstration threshold | 0.02 native units |
| Early-warning matching window | 90 days |
| Threshold events | 4 |
| Detected events | 1 |
| Detection rate | 25% |
| Average lead time | 156 days |
| False alarm episodes | 9 |
| False alarms per month | 0.17 |

**Important:** These are preliminary prototype results, not independently validated field-performance results. The threshold is expressed in native raster units because the TIFF metadata does not specify physical units.

## 12. Project Limitations and Future Scope

- Verify the physical deformation units against authoritative dataset documentation.
- Calibrate warning thresholds using site-specific ground measurements.
- Validate detection performance on independently labelled subsidence events.
- Integrate additional monitoring sources such as GNSS and ground sensors.
- Evaluate the system using real Indian coalfield datasets.
- Improve spatial and temporal correlation between AI anomaly detections and warning alerts.

## 13. Expected Impact

MineGuard AI demonstrates how satellite-based deformation monitoring and unsupervised machine learning can support the identification of potentially abnormal ground movement.

The long-term objective is to support mining authorities and local communities with interpretable monitoring information and earlier risk assessment.
