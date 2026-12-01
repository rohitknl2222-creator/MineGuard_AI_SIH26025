import streamlit as st
import pandas as pd
import plotly.express as px
from config import APP_TITLE, DEFAULT_DISPLACEMENT_THRESHOLD_MM
from src.data_generator import generate_demo_data
from src.preprocess import prepare_features
from src.model import detect_anomalies
from src.alerts import classify_alerts
from src.evaluation import evaluate_events
from src.forecast import project_trend
from src.reporting import build_pdf_report

st.set_page_config(page_title=APP_TITLE, page_icon="⛏️", layout="wide")
st.title("⛏️ MineGuard AI")
st.caption("Mine Subsidence Early Warning System | SIH26025")
st.warning("Demonstration prototype: synthetic/demo results are not a substitute for certified geotechnical monitoring or emergency procedures.")

with st.sidebar:
    st.header("Monitoring settings")
    threshold = st.number_input("Fixed displacement threshold (mm)", min_value=0.1, value=float(DEFAULT_DISPLACEMENT_THRESHOLD_MM), step=0.5)
    contamination = st.slider("Isolation Forest contamination", 0.01, 0.20, 0.05, 0.01)
    st.caption("The fixed threshold is used for the baseline event evaluation. Tune it only with domain experts.")

uploaded = st.file_uploader("Upload monitoring CSV (or use demo data)", type=["csv"])
if uploaded:
    raw = pd.read_csv(uploaded)
    source_name = uploaded.name
else:
    raw = generate_demo_data()
    source_name = "Built-in synthetic demonstration data"

try:
    features = prepare_features(raw)
    scored = detect_anomalies(features, contamination=contamination)
    scored = classify_alerts(scored, threshold_mm=threshold)
except Exception as exc:
    st.error(f"Could not process this dataset: {exc}")
    st.info("Check docs/DATA_FORMAT.md for required columns and formats.")
    st.stop()

st.success(f"Loaded: {source_name} · {len(scored):,} observations")
latest = scored.iloc[-1]
c1, c2, c3, c4 = st.columns(4)
c1.metric("Latest displacement", f"{latest['displacement_mm']:.2f} mm")
c2.metric("Current alert", latest["alert_level"])
c3.metric("Anomaly detected", "Yes" if bool(latest["anomaly"]) else "No")
c4.metric("Fixed threshold", f"{threshold:.1f} mm")

fig = px.line(scored, x="timestamp", y="displacement_mm", title="Ground displacement over time", markers=False)
fig.add_hline(y=threshold, line_dash="dash", annotation_text="Fixed threshold")
st.plotly_chart(fig, use_container_width=True)

fig2 = px.scatter(scored, x="timestamp", y="displacement_mm", color="alert_level",
                  color_discrete_map={"Green":"green","Yellow":"gold","Orange":"darkorange","Red":"red"},
                  title="Staged warning classification")
st.plotly_chart(fig2, use_container_width=True)

left, right = st.columns(2)
with left:
    st.subheader("Alert distribution")
    st.plotly_chart(px.histogram(scored, x="alert_level", category_orders={"alert_level":["Green","Yellow","Orange","Red"]}), use_container_width=True)
with right:
    st.subheader("Seven-day trend projection")
    forecast = project_trend(scored, days=7)
    st.plotly_chart(px.line(forecast, x="timestamp", y="projected_displacement_mm", title="Linear trend projection (illustrative)"), use_container_width=True)

metrics = evaluate_events(scored, threshold_mm=threshold)
st.subheader("Evaluation against fixed displacement threshold")
m1, m2, m3 = st.columns(3)
m1.metric("Detection rate", f"{metrics['detection_rate_pct']:.1f}%")
m2.metric("Mean warning lead time", f"{metrics['mean_lead_time_hours']:.1f} hours" if metrics["mean_lead_time_hours"] is not None else "N/A")
m3.metric("False alarms", f"{metrics['false_alarms_per_month']:.2f} / month")
st.caption("Evaluation uses threshold-crossing episodes as proxy events. For a real deployment, provide independently verified ground-truth event labels.")

st.subheader("Processed monitoring data")
st.dataframe(scored.tail(100), use_container_width=True)
st.download_button("Download processed CSV", scored.to_csv(index=False).encode("utf-8"), "mineguard_processed.csv", "text/csv")

pdf = build_pdf_report(scored, metrics, threshold)
st.download_button("Download PDF monitoring report", pdf, "MineGuard_AI_Report.pdf", "application/pdf")

with st.expander("About this prototype"):
    st.write("MineGuard combines an unsupervised Isolation Forest anomaly detector with transparent displacement-based warning bands. It computes velocity, acceleration and rolling statistics, then presents the results for operator review. The model flags unusual patterns; it does not predict mine failure with certainty.")
