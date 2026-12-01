
from pathlib import Path

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

# =====================================
# PROJECT CONFIGURATION
# =====================================

PROJECT_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_DIR / "data" / "real_insar"

WARNING_FILE = DATA_DIR / "warning_alerts.csv"
EVALUATION_FILE = DATA_DIR / "warning_evaluation_report.csv"
ANOMALY_FILE = DATA_DIR / "top_100_anomalous_pixels.csv"
TIME_FILE = DATA_DIR / "deformation_timeseries.csv"

st.set_page_config(
    page_title="MineGuard AI",
    page_icon="🌍",
    layout="wide"
)

# =====================================
# DASHBOARD DESIGN
# =====================================

st.markdown("""
<style>
.main {
    background-color: #101827;
}
h1, h2, h3 {
    color: #38bdf8;
}
[data-testid="stMetric"] {
    background-color: #1e293b;
    padding: 18px;
    border-radius: 12px;
}
</style>
""", unsafe_allow_html=True)

# =====================================
# TITLE + EARTH PHOTO
# =====================================

title_col, earth_col = st.columns([2, 1])

with title_col:
    st.title("🌍 MINEGUARD AI")
    st.subheader("Mine Subsidence Early Warning & Monitoring System")

    st.caption(
        "Smart India Hackathon | SIH26025 | "
        "Real InSAR + Isolation Forest + Early Warning"
    )

with earth_col:
    st.image(
        "https://images.unsplash.com/photo-1614730321146-b6fa6a46bcb4",
        use_container_width=True
    )

st.divider()

# =====================================
# LOAD PROJECT DATA
# =====================================

@st.cache_data
def load_csv(path, modified):
    return pd.read_csv(path)

required_files = [
    WARNING_FILE,
    EVALUATION_FILE,
    TIME_FILE
]

missing = [f.name for f in required_files if not f.exists()]

if missing:
    st.error("Missing project files: " + ", ".join(missing))
    st.info("Run the corresponding processing scripts first.")
    st.stop()

warnings = load_csv(str(WARNING_FILE), WARNING_FILE.stat().st_mtime)
evaluation = load_csv(str(EVALUATION_FILE), EVALUATION_FILE.stat().st_mtime)
timeseries = load_csv(str(TIME_FILE), TIME_FILE.stat().st_mtime)

warnings["timestamp"] = pd.to_datetime(warnings["timestamp"])
timeseries["timestamp"] = pd.to_datetime(timeseries["timestamp"])

# =====================================
# SIDEBAR
# =====================================

st.sidebar.title("MineGuard Controls")

st.sidebar.success("Real InSAR dataset loaded")

st.sidebar.write("Monitoring observations:", len(timeseries))
st.sidebar.write("Warning records:", len(warnings))

selected_levels = st.sidebar.multiselect(
    "Filter warning levels",
    ["GREEN", "YELLOW", "ORANGE", "RED"],
    default=["GREEN", "YELLOW", "ORANGE", "RED"]
)

filtered = warnings[
    warnings["warning_level"].isin(selected_levels)
].copy()

# =====================================
# EVALUATION METRICS
# =====================================

metrics = dict(
    zip(evaluation["Metric"], evaluation["Value"])
)

def metric_value(name):
    return metrics.get(name, 0)

st.header("📊 System Performance")

c1, c2, c3, c4 = st.columns(4)

c1.metric("Observations", len(timeseries))

c2.metric(
    "Detection Rate",
    f"{float(metric_value('Detection rate (%)')):.2f}%"
)

c3.metric(
    "Average Lead Time",
    f"{float(metric_value('Average lead time (days)')):.2f} days"
)

c4.metric(
    "False Alarms / Month",
    f"{float(metric_value('False alarms per month')):.2f}"
)

st.divider()

# =====================================
# WARNING DISTRIBUTION
# =====================================

st.header("🚨 Early Warning Status")

counts = (
    warnings["warning_level"]
    .value_counts()
    .reindex(["GREEN", "YELLOW", "ORANGE", "RED"], fill_value=0)
)

a, b = st.columns([1, 1])

with a:
    fig = px.pie(
        values=counts.values,
        names=counts.index,
        hole=0.55,
        title="Warning Level Distribution",
        color=counts.index,
        color_discrete_map={
            "GREEN": "#16a34a",
            "YELLOW": "#eab308",
            "ORANGE": "#f97316",
            "RED": "#dc2626"
        }
    )

    st.plotly_chart(fig, use_container_width=True)

with b:
    st.subheader("Warning Summary")

    for level, value in counts.items():
        st.write(f"**{level}:** {value} observations")

    st.metric(
        "Total Threshold Events",
        int(metric_value("Total threshold events"))
    )

    st.metric(
        "Detected Events",
        int(metric_value("Detected events"))
    )

# =====================================
# DISPLACEMENT TREND
# =====================================

st.divider()

st.header("📈 Ground Deformation Monitoring")

fig = go.Figure()

fig.add_trace(
    go.Scatter(
        x=timeseries["timestamp"],
        y=timeseries["median_change_native"],
        mode="lines+markers",
        name="Median displacement",
        line=dict(color="#38bdf8", width=2)
    )
)

fig.update_layout(
    title="Ground Displacement Over Time",
    xaxis_title="Date",
    yaxis_title="Median displacement (native units)",
    template="plotly_dark",
    hovermode="x unified"
)

st.plotly_chart(fig, use_container_width=True)

# =====================================
# WARNING TIMELINE
# =====================================

st.header("⚠️ Warning Timeline")

fig = px.scatter(
    warnings,
    x="timestamp",
    y="displacement",
    color="warning_level",
    color_discrete_map={
        "GREEN": "#16a34a",
        "YELLOW": "#eab308",
        "ORANGE": "#f97316",
        "RED": "#dc2626"
    },
    title="Warning Level vs Displacement",
    hover_data=["threshold_ratio"]
)

fig.update_layout(
    template="plotly_dark",
    xaxis_title="Date",
    yaxis_title="Absolute displacement (native units)"
)

st.plotly_chart(fig, use_container_width=True)

# =====================================
# AI ANOMALY DETECTION
# =====================================

st.divider()

st.header("🤖 AI Anomaly Detection")

if ANOMALY_FILE.exists():

    anomaly = load_csv(
        str(ANOMALY_FILE),
        ANOMALY_FILE.stat().st_mtime
    )

    st.metric("Top Anomalous Pixels Listed", len(anomaly))

    if {"longitude", "latitude"}.issubset(anomaly.columns):

        fig = px.scatter_geo(
            anomaly,
            lat="latitude",
            lon="longitude",
            color="anomaly_score",
            hover_data=["anomaly_score"],
            title="Geographical AI Anomaly Locations",
            color_continuous_scale="Turbo"
        )

        fig.update_geos(
            showcountries=True,
            showland=True,
            landcolor="#263445"
        )

        fig.update_layout(template="plotly_dark")

        st.plotly_chart(fig, use_container_width=True)

    st.subheader("Top Anomalous Pixels")

    st.dataframe(
        anomaly.head(100),
        use_container_width=True
    )

else:
    st.warning("Anomaly CSV not found. Run the AI analysis first.")

# =====================================
# EVALUATION REPORT
# =====================================

st.divider()

st.header("📋 Model Evaluation Report")

st.dataframe(
    evaluation,
    use_container_width=True,
    hide_index=True
)

# =====================================
# WARNING DATA TABLE
# =====================================

st.header("📁 Monitoring Records")
st.dataframe(
    timeseries,
    use_container_width=True,
    hide_index=True,
    height=450
)

# =====================================
# DOWNLOAD REPORTS
# =====================================

st.header("⬇️ Download Reports")

col1, col2 = st.columns(2)

with col1:
    st.download_button(
        "Download Warning Data",
        warnings.to_csv(index=False),
        "mineguard_warning_alerts.csv",
        "text/csv"
    )

with col2:
    st.download_button(
        "Download Evaluation Report",
        evaluation.to_csv(index=False),
        "mineguard_evaluation.csv",
        "text/csv"
    )

st.divider()

st.success("MineGuard AI Dashboard Loaded Successfully")

st.caption(
    "Prototype for research and demonstration. "
    "Alerts are not independently validated safety determinations."
)
