# Abstract

A model's observed performance is only an estimate. This study asks how far it is from the true performance (on new data) for logistic regression (LR), XGBoost and TabPFN (a pretrained model that needs no tuning). Churn labels are simulated for real customers, so the true performance is known exactly. Over 108 conditions with 200 to 1000 customers per sample, three estimators are compared: naive cross-validation (CV), which tunes and scores on the same folds; nested CV, which repeats the tuning inside each training part; and a 70/30 hold-out.

First, the average error is small: observed AUC was 0.003 to 0.026 below the true AUC, although naive CV scored 0.017 to 0.018 higher than nested CV for the tuned models. A large part of the shortfall of nested CV came from pooling the predictions of the folds before the AUC was computed. Second, a single estimate is often far off: with 200 customers, 36% to 56% of the estimates were wrong by more than 0.05 AUC. Third, nested CV picked the wrong best model least often (25%, against 39% for naive CV and 36% for the hold-out), mainly in comparisons with the untuned TabPFN. With 5% positives, the hold-out overstated PR-AUC by 0.03 to 0.10.

These patterns reappeared on two real datasets, with some sign differences. The results rest on simulated rules and a limited real-data check.
