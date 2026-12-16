# Abstract

A model's observed performance is only an estimate from limited data. We ask how far it is from the true performance (the performance on new data) for logistic regression (LR), XGBoost and TabPFN (a pretrained model that needs no tuning). We simulate churn labels for real customers, so the true performance is known exactly. Over 108 conditions, with samples of 200 to 1000 customers, we compare three estimators: naive cross-validation (CV), which tunes and scores on the same folds; nested CV, which repeats the tuning inside each training part; and a 70/30 hold-out.

Three findings stand out. First, the average error is small: observed AUC was 0.003 to 0.026 below the true AUC, although naive CV scored 0.017 to 0.018 higher than nested CV for the tuned models. Second, a single estimate is often far off: at a sample size of 200, the share of estimates wrong by more than 0.05 AUC was 36% to 56%. Third, nested CV picked the wrong best model least often (25% of replications, against 39% for naive CV and 36% for the hold-out). For PR-AUC the error can go the other way: with 5% positives, the hold-out overstated it by 0.03 to 0.10.

These patterns reappeared on two real datasets, but the average errors did not all have the same sign. The results rest on simulated rules and a limited real-data check.
