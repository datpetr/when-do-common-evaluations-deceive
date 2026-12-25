# Conclusion {#sec:conclusion}

This study measured how far common estimates of classifier performance are from the exact truth, for logistic regression, XGBoost and TabPFN, in a simulation with real covariates and known churn probabilities. Whether a reported result can be trusted depends on what is meant: on average the estimates are close to the truth, with mean AUC gaps of 0.003 to 0.026, but a single estimate is often far from it. At $n=200$, the share of AUC estimates that were off by more than 0.05 was 36% for naive cross-validation, 40% for nested cross-validation and 56% for the hold-out. At $n=1000$ the share is still 5% to 14%.

Naive cross-validation, which tunes on the scoring folds, scored 0.017 to 0.018 AUC higher than nested cross-validation for LR and XGBoost; for the untuned TabPFN the two give the same value. This favors tuned models in comparisons, and naive cross-validation named the wrong best model in 39% of the replications, the hold-out in 36% and nested cross-validation in 25%; the advantage of nested CV did not extend to the choice between the two tuned models. Scoring the models actually trained showed that training on less data lowers the true AUC by 0.005 to 0.016. For LR and XGBoost, this loss is about as large as the whole gap of the hold-out, or larger, but only a quarter to a half of the gap of nested CV, and the hold-out shows no detectable estimator bias. PR-AUC was overstated under imbalance, mostly by the hold-out and at small samples. The main conclusions held under alternative weightings of the rule and under a truth based on a fitted logistic regression. On two real datasets the tuning effect, the large spread of single estimates and the advantage of nested CV in model choice reappeared, whereas the values of the mean gaps did not carry over.

\tref{tbl:hyp} compares the hypotheses of \sref{sec:hyp} with the results. One was supported and four only partly. The main reasons are that naive CV was not optimistic on average and that the tuning effect was not larger for XGBoost than for LR.

| | Result | Supported? |
|----|----------------------------------|----------|
| H1 | Naive CV was not optimistic on average: its mean gap was $-0.0033$ to $-0.0166$, and all nine mean gaps were negative. The hold-out was pessimistic ($-0.0105$ to $-0.0164$). Gaps were larger with smaller samples, more irrelevant columns and rarer positives, but the effect of sample size was not clear for naive CV. | Partly |
| H2 | The tuning effect was positive for LR ($+0.018$) and XGBoost ($+0.017$) and zero for TabPFN. It was not larger for XGBoost. | Partly |
| H3 | The hold-out overstated PR-AUC, by $+0.100$ at $n=200$ and a 5% positive rate, and ROC-AUC showed no such bias. The gaps of F1 and accuracy were small (below 0.015), and at $n=200$ and a 5% positive rate they varied less than ROC-AUC. The spread of PR-AUC was not compared with that of ROC-AUC. | Partly |
| H4 | At $n=200$, 36% (naive CV), 40% (nested CV) and 56% (hold-out) of the estimates were off by more than 0.05. The standard deviation of the gap was 0.10 for the hold-out and 0.07 for CV. Nested CV picked the wrong best model least often (25%, against 39% and 36%). | Yes |
| H5 | The tuning effect, the large spread of single estimates and the advantage of nested CV in model choice reappeared. The mean gaps did not: naive CV was optimistic for LR and XGBoost on the credit data. | Partly |

: The hypotheses of \sref{sec:hyp} and what the results show. {#tbl:hyp}

The study has clear limits: simulated rules, covariates from one dataset, sample sizes up to 1000, and a real-data check on two datasets with one reference split each. The next steps are to run the split of the gap for TabPFN on all seeds, to add more real datasets and reference splits, and to extend the range of rules and sample sizes.

# Data availability {-}

The simulation code, the configuration, the analysis scripts, the per-replication results with a manifest of hashes and provenance, and the figures are kept in the project repository, <https://github.com/datpetr/when-do-common-evaluations-deceive>. The repository is public, and an archive of the code and results, without the Telco data, is kept on Zenodo, <https://doi.org/10.5281/zenodo.25626401>. The simulation uses the Telco Customer Churn data from Kaggle (Telco Customer Churn, n.d.) under the licence of its provider, and the real-data check also uses the Taiwan credit default data from the UCI Machine Learning Repository (Default of Credit Card Clients, n.d.; licence CC BY 4.0).
