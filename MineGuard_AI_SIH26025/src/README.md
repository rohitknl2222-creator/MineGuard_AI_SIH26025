# MineGuard AI
## Mine Subsidence Early Warning System for Coalfield Communities

### 1. Project Overview
MineGuard AI is an InSAR-based monitoring and early-warning prototype designed to identify unusual ground deformation associated with underground mining activities.

The system processes satellite-derived deformation observations, identifies potential warning conditions and visualizes results through an interactive dashboard.

### 2. Problem Statement
Ground subsidence can damage homes, infrastructure and land above underground mines. Periodic manual monitoring may not provide sufficiently timely information for identifying emerging deformation patterns.

### 3. Proposed Solution
MineGuard AI combines:
- InSAR deformation time-series processing.
- Threshold-based warning levels.
- Isolation Forest unsupervised anomaly detection.
- Warning evaluation metrics.
- An interactive Streamlit dashboard.

### 4. Dataset
The prototype uses a publicly available vertical-deformation dataset from the Hunchun coal-mining area, Jilin Province, China.

Dataset DOI: 10.5281/zenodo.14864957

The dataset is used as a demonstration dataset. Deployment in Indian coalfields would require local data and site-specific calibration.

### 5. AI and Warning Methodology
**Threshold-based monitoring:** Compares baseline-relative deformation magnitude against a configurable demonstration threshold.

**Anomaly detection:** Uses Isolation Forest to identify spatial pixels with unusual temporal deformation features.

**Evaluation:** Reports threshold events, detected events, detection rate, warning lead time and false alarms per month.

### 6. Dashboard
The Streamlit dashboard presents:
- Ground deformation trends.
- Warning-level distribution.
- Warning timeline.
- Spatial AI anomaly results.
- Evaluation metrics.
- Monitoring records and downloadable outputs.

### 7. Technology Stack
- Python
- Pandas and NumPy
- Rasterio
- Scikit-learn
- Streamlit
- Plotly

### 8. Important Limitations
- The physical unit of the extracted TIFF values must be verified before interpreting the demonstration threshold in millimetres.
- Current warning evaluation results are preliminary and require validation.
- The prototype has not yet been validated for operational deployment or real-world emergency warnings.

### 9. Project Objective
To develop a prototype that demonstrates how satellite-based deformation monitoring and unsupervised anomaly detection can support earlier identification and assessment of potential mine-subsidence risks.
---

## 14. System Architecture

```mermaid
flowchart TD
    A[Original InSAR GeoTIFF Dataset] --> B[Data Preprocessing]
    B --> C[Deformation Time-Series Extraction]
    C --> D[Feature Engineering]

    D --> E[Threshold-Based Warning Engine]
    D --> F[Isolation Forest Anomaly Detection]

    E --> G[Warning Evaluation]
    F --> H[Spatial Anomaly Analysis]

    G --> I[MineGuard AI Dashboard]
    H --> I

    I --> J[Visualizations and Warning Levels]
    I --> K[Evaluation Metrics]
    I --> L[CSV and PDF Reports]
```

### Architecture Explanation

1. **Data Input:** Satellite-derived InSAR GeoTIFF images are loaded.
2. **Preprocessing:** Raster data is inspected and processed.
3. **Time-Series Extraction:** Ground deformation statistics are calculated over time.
4. **Feature Engineering:** Temporal features are generated for anomaly detection.
5. **Warning Engine:** Fixed displacement thresholds generate GREEN, YELLOW, ORANGE and RED warning levels.
6. **AI Detection:** Isolation Forest identifies unusual spatial deformation patterns.
7. **Evaluation:** Detection rate, lead time and false alarm frequency are calculated.
8. **Dashboard:** Results are presented through an interactive Streamlit interface.
9. **Reports:** Monitoring results can be exported for further analysis.
```
