"""LR preprocessing as an unfitted pipeline: fit it inside every CV fold, on the training part only."""
import numpy as np
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import FunctionTransformer, StandardScaler


def _cbrt_total(X):
    return X.assign(TotalCharges=np.cbrt(X.TotalCharges)) if "TotalCharges" in X else X


def lr_preprocessor():
    """Cube root on TotalCharges, then z-score every column (dummies and noise too, so an L2 penalty treats them alike)."""
    return make_pipeline(FunctionTransformer(_cbrt_total, feature_names_out="one-to-one"), StandardScaler()).set_output(transform="pandas")


if __name__ == "__main__":
    from telco import load_telco
    X, _ = load_telco()
    assert X.shape[1] == 23, X.shape
    ref = {"InternetService_DSL", "PaymentMethod_Bank transfer (automatic)", "Contract_Month-to-month"}
    assert not ref & set(X.columns)  # reference levels dropped, as in the notebook
    Z = lr_preprocessor().fit_transform(X)
    assert np.allclose(Z.mean(), 0) and np.allclose(Z.std(ddof=0), 1)
    const = X.assign(Contract_Zero=0.0)  # constant column (thin small-n fold) must not give NaN
    assert not lr_preprocessor().fit_transform(const).isna().any().any()
    print("ok", Z.shape)
