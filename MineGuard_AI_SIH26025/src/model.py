from sklearn.ensemble import IsolationForest
from sklearn.impute import SimpleImputer
from sklearn.pipeline import make_pipeline

FEATURES = [
    "displacement_mm", "velocity_mm_per_hour", "acceleration_mm_per_hour2",
    "rolling_mean_6", "rolling_std_6", "deviation_from_rolling_mean", "trend_slope"
]

def detect_anomalies(df, contamination=0.05):
    result = df.copy()
    features = result[FEATURES].replace([float("inf"), float("-inf")], float("nan"))
    pipeline = make_pipeline(
        SimpleImputer(strategy="median"),
        IsolationForest(n_estimators=200, contamination=contamination, random_state=42)
    )
    labels = pipeline.fit_predict(features)
    scores = pipeline[-1].decision_function(pipeline[0].transform(features))
    result["anomaly"] = labels == -1
    result["anomaly_score"] = scores
    return result
