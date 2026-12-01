# Model and evaluation notes

## Isolation Forest
The model uses displacement, velocity, acceleration, rolling mean and variability, deviation from rolling mean, and a short trend proxy. Isolation Forest is unsupervised: it learns patterns in the supplied series and flags observations that are easier to isolate. An anomaly is not automatically a subsidence failure.

## Staged alerts
The app combines a configurable fixed displacement threshold with velocity and anomaly indicators. Green/Yellow/Orange/Red bands are illustrative. Tune them with site experts and sensor calibration data.

## Evaluation definitions
- A proxy event is a contiguous run where displacement is at or above the fixed threshold.
- An event is counted as detected when at least one Yellow/Orange/Red alert occurred before its threshold-crossing start.
- Lead time is the elapsed time from the last pre-event alert to threshold crossing.
- A false-alarm episode is a contiguous alert run that does not overlap any threshold-crossing episode.
- False alarms/month scales the observed count by the duration of the dataset.

These are transparent prototype definitions, not a validated operational evaluation protocol. For meaningful evaluation, supply independently verified event labels and a held-out test period.
