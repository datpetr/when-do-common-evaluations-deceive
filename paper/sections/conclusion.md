# Conclusion {#sec:conclusion}

We measured how far common estimates of classifier performance are from the exact truth, for logistic regression, XGBoost and TabPFN, in a simulation with real covariates and known churn probabilities. The answer to whether reported results can be trusted is conditional: on average the estimates are close to the truth, with gaps of mostly one to three AUC points, but a single estimate often is not. At $n=200$, 36% of the cross-validation, 40% of the nested cross-validation and 56% of the hold-out AUC estimates were off by more than 0.05, and the share is still 5% to 14% at $n=1000$.

Tuning on the scoring folds inflated AUC by about 0.017 to 0.018 for LR and XGBoost, and by nothing for the untuned TabPFN. This favors tuned models in comparisons, and naive cross-validation named the wrong best model in 39% of the replications, the hold-out in 36% and nested cross-validation in 25%. Scoring the models actually trained showed that the training-size effect explains only about 0.005 to 0.009 AUC of the pessimism of CV, whereas the gap of the hold-out is almost entirely a training-size effect, with an estimator error of about zero. PR-AUC was optimistic under imbalance, mostly at small samples and for the hold-out. The main conclusions held under alternative weightings of the rule and under a truth based on a fitted logistic regression.

The study has clear limits: simulated rules, covariates from one dataset, sample sizes up to 1,000, and no check on real data in this version. The next steps are to extend the split of the gap into training-size effect and estimator error to the whole grid, to repeat the study on an independent real dataset, and to extend the range of rules and sample sizes.

# Data availability {-}

The simulation code, the configuration, the analysis scripts, the per-replication results with a manifest of hashes and provenance, and the figures are kept in the project repository [repository address and archive DOI to be added]. The source dataset is publicly available from Kaggle (Telco Customer Churn, n.d.) under the licence of its provider.
