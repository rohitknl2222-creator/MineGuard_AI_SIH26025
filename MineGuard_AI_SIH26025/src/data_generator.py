import numpy as np
import pandas as pd
from config import RANDOM_SEED

def generate_demo_data(days=45, frequency="1h", seed=RANDOM_SEED):
    """Create clearly synthetic displacement readings with drift, noise and an acceleration episode."""
    rng = np.random.default_rng(seed)
    ts = pd.date_range(end=pd.Timestamp.now().floor("h"), periods=days * 24, freq=frequency)
    n = len(ts)
    hours = np.arange(n)
    baseline = 2.0 + 0.002 * hours
    noise = rng.normal(0, 0.10, n)
    displacement = baseline + noise
    # Synthetic accelerating movement during the final portion.
    start = int(n * 0.78)
    ramp = np.maximum(0, hours - start)
    displacement += 0.0009 * ramp**2
    return pd.DataFrame({
        "timestamp": ts,
        "sensor_id": "SYNTHETIC-01",
        "displacement_mm": np.maximum(0, displacement),
        "latitude": 23.75,
        "longitude": 86.40,
        "groundwater_level_m": 120 + rng.normal(0, 0.4, n),
        "temperature_c": 28 + 3*np.sin(hours * 2*np.pi/24/30) + rng.normal(0, 0.2, n),
    })
