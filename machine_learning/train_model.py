"""Train a demonstration delay classifier on synthetic example data.
Replace this synthetic dataset with historical shipment records before business use.
"""
from pathlib import Path
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report
import joblib

BASE = Path(__file__).resolve().parent
MODEL_PATH = BASE / "model.pkl"

def train():
    # Synthetic teaching data only; not a real operational prediction model.
    data = pd.DataFrame({
        "distance_km": [20, 80, 120, 300, 450, 60, 200, 520, 30, 380, 150, 600, 90, 260, 700, 40, 330, 180, 560, 110],
        "items": [1, 4, 2, 8, 6, 2, 5, 9, 1, 7, 3, 10, 2, 5, 11, 1, 6, 4, 9, 3],
        "carrier": ["Local", "Express", "Standard", "Standard", "Standard", "Express", "Standard", "Standard", "Local", "Standard", "Express", "Standard", "Local", "Express", "Standard", "Local", "Standard", "Express", "Standard", "Express"],
        "delayed": [0, 0, 0, 1, 1, 0, 1, 1, 0, 1, 0, 1, 0, 0, 1, 0, 1, 0, 1, 0],
    })
    X, y = data.drop(columns="delayed"), data["delayed"]
    pre = ColumnTransformer([
        ("numeric", StandardScaler(), ["distance_km", "items"]),
        ("carrier", OneHotEncoder(handle_unknown="ignore"), ["carrier"])
    ])
    model = Pipeline([("prep", pre), ("classifier", LogisticRegression(max_iter=1000))])
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.25, random_state=42, stratify=y)
    model.fit(X_train, y_train)
    print(classification_report(y_test, model.predict(X_test), zero_division=0))
    joblib.dump(model, MODEL_PATH)
    print(f"Saved model to {MODEL_PATH}")

if __name__ == "__main__":
    train()
