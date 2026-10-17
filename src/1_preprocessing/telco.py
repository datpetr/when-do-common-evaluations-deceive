"""Telco loader shared by preprocessing checks and the simulation generator."""
import pandas as pd

RAW = "data/telco_raw.csv"


def load_telco(path=RAW):
    """Clean Telco. Returns (X, y). X: numerics + 0/1 dummies, all float."""
    d = pd.read_csv(path).drop(columns="customerID")
    d["TotalCharges"] = pd.to_numeric(d["TotalCharges"], errors="coerce").fillna(0)  # blanks = tenure 0
    d = d.replace({"No internet service": "No", "No phone service": "No"})
    y = (d.pop("Churn") == "Yes").astype(int).to_numpy()
    X = pd.get_dummies(d, drop_first=True, dtype=float)
    return X, y
