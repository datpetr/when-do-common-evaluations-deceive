"""Taiwan credit default (OpenML 42477): download, clean, encode. Writes data/credit/{raw,clean,encoded}.csv."""
from pathlib import Path

import pandas as pd
from sklearn.datasets import fetch_openml

OUT = Path(__file__).parents[2] / "data" / "credit"
NAMES = ["LIMIT_BAL", "SEX", "EDUCATION", "MARRIAGE", "AGE",
         *[f"PAY_{i}" for i in range(1, 7)],
         *[f"BILL_AMT{i}" for i in range(1, 7)],
         *[f"PAY_AMT{i}" for i in range(1, 7)]]


def clean_credit(raw):
    """Deterministic cleaning. Returns (X with readable names, y 0/1). Keeps the 56 duplicate rows."""
    X = raw.drop(columns="y").set_axis(NAMES, axis=1)
    X["EDUCATION"] = X.EDUCATION.replace({0: 4, 5: 4, 6: 4})  # undocumented codes -> "others"
    X["MARRIAGE"] = X.MARRIAGE.replace({0: 3})                 # undocumented 0 -> "others"
    X["SEX"] = X.SEX - 1                                       # 0 male, 1 female
    return X, raw.y.astype(int)


def encode_credit(X):
    """EDUCATION and MARRIAGE are nominal -> dummies; everything else stays numeric (PAY_* are ordinal)."""
    return pd.get_dummies(X, columns=["EDUCATION", "MARRIAGE"], drop_first=True, dtype=float)


def load_credit(path=OUT / "raw.csv", encode=True):
    """encode=False keeps EDUCATION/MARRIAGE as codes, for pipelines that one-hot inside each fold."""
    X, y = clean_credit(pd.read_csv(path))
    return (encode_credit(X) if encode else X), y.to_numpy()


if __name__ == "__main__":
    d = fetch_openml(data_id=42477, as_frame=True, parser="auto")
    raw = d.data.assign(y=d.target.astype(int))
    raw.to_csv(OUT / "raw.csv", index=False)
    X, y = clean_credit(raw)
    X.assign(default=y).to_csv(OUT / "clean.csv", index=False)
    E = encode_credit(X)
    E.assign(default=y).to_csv(OUT / "encoded.csv", index=False)
    print(E.shape, y.mean().round(4), int(E.isna().sum().sum()), "NaNs")
