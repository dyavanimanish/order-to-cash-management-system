from pathlib import Path
import joblib
import pandas as pd

MODEL_PATH = Path(__file__).resolve().parent / "model.pkl"

def predict_delay(distance_km, items, carrier="Standard"):
    if not MODEL_PATH.exists():
        raise FileNotFoundError("Model not found. Run: python -m machine_learning.train_model")
    model = joblib.load(MODEL_PATH)
    row = pd.DataFrame([{"distance_km": float(distance_km), "items": int(items), "carrier": carrier}])
    probability = float(model.predict_proba(row)[0][1])
    return {"delay_probability": probability, "likely_delayed": probability >= 0.5}
