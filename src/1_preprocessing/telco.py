"""Telco cleaning shared by the notebook, preprocessing checks and the simulation generator."""
from pathlib import Path

import numpy as np
import pandas as pd

RAW = Path(__file__).parents[2] / "data" / "telco" / "raw.csv"


def clean_telco(raw):
    """Deterministic cleaning (learns nothing). Returns (df with Yes/No labels, y 0/1)."""
    df = raw.drop(columns="customerID")
    tc = pd.to_numeric(df.TotalCharges.str.strip().replace("", np.nan))
    assert (df.loc[tc.isna(), "tenure"] == 0).all()  # blanks are exactly the tenure-0 customers
    df = df.assign(TotalCharges=tc.fillna(0))        # not billed yet -> 0
    df = df.replace({"No internet service": "No", "No phone service": "No"})
    df["SeniorCitizen"] = df.SeniorCitizen.map({0: "No", 1: "Yes"})
    y = (df.pop("Churn") == "Yes").astype(int)
    return df, y


def load_telco(path=RAW):
    """Clean Telco. Returns (X, y). X: raw-scale numerics + 0/1 dummies, all float."""
    df, y = clean_telco(pd.read_csv(path))
    return pd.get_dummies(df, drop_first=True, dtype=float), y.to_numpy()
