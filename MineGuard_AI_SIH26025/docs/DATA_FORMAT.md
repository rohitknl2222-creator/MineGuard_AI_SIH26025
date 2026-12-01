# Monitoring CSV data format

## Required columns
| Column | Type | Meaning |
|---|---|---|
| `timestamp` | datetime | Measurement time; parseable by pandas |
| `displacement_mm` | number | Ground displacement in millimetres |

## Optional columns
- `sensor_id`: sensor identifier
- `latitude`, `longitude`: sensor coordinates
- `groundwater_level_m`: groundwater level in metres
- `temperature_c`: temperature in Celsius

## Example
```csv
timestamp,sensor_id,displacement_mm
2026-01-01 00:00:00,SENSOR-01,2.1
2026-01-01 01:00:00,SENSOR-01,2.2
```

Rows with invalid timestamps or displacement values are removed. Duplicate timestamps are reduced to the last reading. Use consistent units and sampling intervals where possible. For multiple sensors, process each sensor separately before combining results; this starter app currently treats the uploaded series as one monitoring stream.

## Important
The sample data shipped with this project is synthetic. Do not interpret the default alert bands or threshold as engineering standards. Set site-specific thresholds with qualified geotechnical professionals.
