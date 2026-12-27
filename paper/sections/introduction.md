# Introduction {#sec:intro}

Models for binary classification are developed in a competition for the best one. Companies and research groups compare candidate models, and claims that one of them is the best usually rest on a single estimate of its performance, computed from the data at hand. In practical situations, with small samples, imbalanced classes and hyperparameters tuned on the same data, it is rarely examined how reliable such a result is. This paper examines whether the results reported for binary classification can be trusted.

This study was motivated by an earlier course project, in which crashes reported for vehicles with automated driving systems were analyzed and the circumstances associated with reported injury were examined. Injury was rarely observed: it was recorded in 178 of 1,716 modelling rows, or about 10%. With so few positive cases, it was unclear how far results obtained from such data could be relied on. A more general question was thereby raised: under which conditions is a reliable result given by the evaluation of a binary classifier on imbalanced data? Because the true performance cannot be observed for real outcomes such as these, the question is examined here with simulated labels.

A classifier is evaluated before it is used. The number that is reported, whether the accuracy, the area under the ROC curve (AUC) or another metric, is not the performance of the model on future data but an estimate of it, computed from the data at hand. The most common estimators are a single hold-out split, $k$-fold cross-validation (CV) and, when hyperparameters are tuned, CV in which the same folds select the settings and score the result. How far such an estimate can be from the truth, and under which conditions, matters well beyond the report: it decides which model is deployed and whether a reported improvement is real.

Several features of practical problems make the estimate unreliable. Samples are often small, classes are imbalanced, many candidate variables carry no signal, and models differ in how many settings the analyst must choose: one for regularized logistic regression (LR), several for gradient-boosted trees such as XGBoost (Chen and Guestrin, 2016), and none for TabPFN, a pretrained transformer that predicts directly from the training table (Hollmann et al., 2025). Every chosen setting is a place where an estimate can become optimistic (higher than the true value), because scoring a model on the folds that selected its hyperparameters gives a biased estimate (Varma and Simon, 2006; Cawley and Talbot, 2010). Under class imbalance, accuracy and the ROC curve can look favorable while the minority class is poorly predicted (Saito and Rehmsmeier, 2015).

These errors are hard to study on real data, because the true performance of a model is unknown there: a hold-out score is only another variable estimate. They can be measured when the data-generating process is known. In a simulation, the exact performance of a fitted model on new data can be computed from the known probabilities, and the distance between an estimate and that value can be studied directly, for each estimator and each condition. Existing work does not cover this setting (\sref{sec:bg-gap}).

This is studied here in a semi-synthetic simulation. The covariates are the 7043 real customers of the Telco churn data, and the outcome is simulated from a hand-written probability rule, so that the true probability of churn is known for every customer. True performance is computed on customers that the model never saw. The sample size, the number of irrelevant columns, the positive rate and the shape of the rule are varied, each model is evaluated with cross-validation, nested CV and a hold-out split, and each estimate is compared with the exact true value. A check on two real datasets, where the truth is replaced by a large reference set, shows which patterns survive outside the simulation. Five research questions are addressed:

- **RQ1** How large is the gap (observed minus true performance) for each model and estimator, and how does it depend on the sample size, the number of irrelevant columns, the positive rate and the shape of the true rule?
- **RQ2** How much of the gap is due to tuning on the scoring folds, and does it differ between a model with one tuned hyperparameter (LR), several (XGBoost) and none (TabPFN)?
- **RQ3** How do the gaps differ between metrics, in particular ROC-AUC, PR-AUC and the probability metrics under imbalance?
- **RQ4** How far is a single estimate typically from the truth, and how often does an estimator pick the wrong model?
- **RQ5** Do the main patterns appear on real data, where the truth is replaced by the score on a large reference set?

## Hypotheses {#sec:hyp}

The literature suggests the following expectations, one for each research question. The study is descriptive: it reports the size and direction of each effect and does not test the hypotheses with significance tests (\sref{sec:analysis}).

- **H1** Naive CV is optimistic for the tuned models, so its gap is positive. The hold-out is pessimistic, because it trains on only 70% of the sample. Gaps are larger with smaller samples, more irrelevant columns and fewer positives.
- **H2** The tuning effect is positive for LR and XGBoost, larger for XGBoost because it has more settings to tune, and zero for TabPFN.
- **H3** PR-AUC and the threshold-based metrics are biased more and vary more than ROC-AUC when positives are rare.
- **H4** At small sample sizes a single estimate is often far from the truth, the hold-out varies the most, and nested CV picks the wrong model least often.
- **H5** The same patterns appear on real data, in the same direction.

## Scope {#sec:scope}

The study covers binary classification with three models (LR, XGBoost, TabPFN), three estimators (naive CV, nested CV, hold-out) and six metrics. The sample sizes are 200, 500 and 1000 customers, the positive rates 50%, 25% and 5%, and all simulated customers come from one dataset (Telco churn). The real-data check adds the Taiwan credit default data. It does not cover other kinds of data, other tuning or splitting schemes (for example repeated CV), regression or more than two classes, and sample sizes beyond 1000.

## Contributions and outline

The study makes the following contributions:

1. A simulation design with exactly known true performance: real covariates, hand-written churn rules with a fixed best possible AUC of 0.85, a truth pool (customers set aside to compute true performance) disjoint from the training customers, and 8640 replications for each of the three models (\sref{sec:methods}).
2. A measurement of the gap for three estimators and six metrics, including the tuning effect (naive CV minus nested CV): about $+0.017$ to $+0.018$ AUC for LR and XGBoost and none for TabPFN, and a split of the gap into a training-size effect (the loss from training on less than all the data) and an estimator bias (the average error that remains), on all 108 conditions (Sections \ref{sec:gap} and \ref{sec:decomp}).
3. Evidence that a single estimate misses by much more than the average bias, that the hold-out varies the most, and that nested CV picks the wrong model least often among the estimators compared (Sections \ref{sec:spread} and \ref{sec:choice}).
4. Robustness checks against three alternative weightings of the rule, a weaker signal (best possible AUC 0.75) and a truth based on a fitted logistic regression (\sref{sec:robust}).
5. A check of the main patterns on two real datasets, Taiwan credit default and Telco churn, against a held-out reference set (\sref{sec:real}).

The remainder of the paper is organized as follows. \sref{sec:background} introduces the estimators, the metrics and the related work. \sref{sec:methods} describes the data, the design and the analysis. \sref{sec:results} presents the results, \sref{sec:discussion} discusses their implications, and \sref{sec:validity} examines threats to validity. \sref{sec:conclusion} concludes.
