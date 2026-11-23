"""LR preprocessing as an unfitted pipeline: fit it inside every CV fold, on the training part only."""
import numpy as np
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import FunctionTransformer, MinMaxScaler, OneHotEncoder, PowerTransformer, StandardScaler


def _cbrt_total(X):
    return X.assign(TotalCharges=np.cbrt(X.TotalCharges)) if "TotalCharges" in X else X


def lr_preprocessor():
    """Cube root on TotalCharges, then z-score every column (dummies and noise too, so an L2 penalty treats them alike)."""
    return make_pipeline(FunctionTransformer(_cbrt_total, feature_names_out="one-to-one"), StandardScaler()).set_output(transform="pandas")


CREDIT_MONEY = ["LIMIT_BAL", *[f"BILL_AMT{i}" for i in range(1, 7)], *[f"PAY_AMT{i}" for i in range(1, 7)]]
CREDIT_BILL = CREDIT_MONEY[1:7]
CREDIT_REST = [c for c in CREDIT_MONEY if c not in CREDIT_BILL]
CREDIT_CAT = ["EDUCATION", "MARRIAGE"]


def credit_preprocessor(money="mixed", encoded=False):
    """Unfitted LR pipeline for load_credit(encode=False); everything is fitted inside the training fold.
    Money columns (skewed, BILL_AMT < 0 and PAY_AMT = 0 occur): 'none' | 'cbrt' | 'yj' | 'boxcox' for all of them,
    or 'mixed' = cube root on BILL_AMT (YJ's lambda ~0.85 barely bends it) and Yeo-Johnson on LIMIT_BAL and PAY_AMT.
    Box-Cox needs x > 0, so the training min/max are mapped to [1, 2] first (clip: unseen values stay inside).
    encoded=True is for load_credit(encode=True) (EDUCATION and MARRIAGE already dummies): the dummies are z-scored like the one-hot
    columns of the default, so the same pipeline can sit on the frame XGBoost and TabPFN get."""
    t = {"mixed": None, "none": StandardScaler(),
         "cbrt": make_pipeline(FunctionTransformer(np.cbrt), StandardScaler()),
         "yj": PowerTransformer("yeo-johnson"),
         "boxcox": make_pipeline(MinMaxScaler((1, 2), clip=True), PowerTransformer("box-cox"))}[money]
    cbrt = make_pipeline(FunctionTransformer(np.cbrt), StandardScaler())
    money_t = ([("bill", cbrt, CREDIT_BILL), ("yj", PowerTransformer("yeo-johnson"), CREDIT_REST)] if money == "mixed"
               else [("money", t, CREDIT_MONEY)])
    cat = [] if encoded else [("cat", make_pipeline(OneHotEncoder(drop="first", handle_unknown="ignore", sparse_output=False),
                                                     StandardScaler()), CREDIT_CAT)]
    return ColumnTransformer([*money_t, *cat], remainder=StandardScaler(), verbose_feature_names_out=False).set_output(transform="pandas")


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
    from credit import load_credit
    C, _ = load_credit(encode=False)
    for m in ("none", "cbrt", "yj", "boxcox", "mixed"):
        Zc = credit_preprocessor(m).fit_transform(C)
        assert Zc.shape[1] == 26 and np.allclose(Zc.mean(), 0, atol=1e-6) and not Zc.isna().any().any(), m
    print("ok credit", Zc.shape)
