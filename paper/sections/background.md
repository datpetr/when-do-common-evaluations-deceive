# Background and related work {#sec:background}

This section introduces the estimators of performance (\sref{sec:bg-est}), the metrics and why imbalance matters for them (\sref{sec:bg-metrics}), the three models (\sref{sec:bg-models}), the use of simulation with known truth (\sref{sec:bg-sim}), and the gap in related work that the study addresses (\sref{sec:bg-gap}).

## Estimating performance {#sec:bg-est}

The performance of a fitted model on new data can be estimated by holding out part of the data (hold-out), or by cross-validation, which rotates the held-out part so that every observation is predicted by a model that did not see it (Arlot and Celisse, 2010; Raschka, 2020). Each fold model is trained on a fraction of the data, so CV estimates the performance of models trained on that fraction rather than of the final model fitted to all the data; what exactly cross-validation estimates is itself subtle (Bates et al., 2024). The fraction makes CV pessimistic when the final model uses all the data.

When hyperparameters are tuned on the same folds that score the result, the best of several noisy scores is reported, and the estimate is optimistic. Varma and Simon (2006) showed that this bias can be large, and Cawley and Talbot (2010) described it as over-fitting in model selection. Nested CV, in which the whole tuning step is repeated inside each outer training part, is the recommended remedy (Varma and Simon, 2006; Raschka, 2020; scikit-learn developers, n.d.). Wainer and Cawley (2021) qualify this on 115 binary datasets: nested CV is often overly conservative, and cheaper flat CV usually selects an algorithm of similar quality when the algorithms have few hyperparameters. The two effects work in opposite directions: training on a fraction of the data makes CV pessimistic, and selection makes it optimistic.

Variability is a separate problem. Dietterich (1998) and Nadeau and Bengio (2003) showed that naive tests on CV results are over-confident, because folds overlap and estimates are correlated. Kapoor and Narayanan (2023) document how leakage, for example preprocessing fitted before the split, produces unreliable results in machine-learning-based science; we therefore fit all preprocessing inside the training folds.

## Metrics under imbalance {#sec:bg-metrics}

Under class imbalance, accuracy and ROC curves can look favorable while the minority class is poorly predicted; Saito and Rehmsmeier (2015) argue that the precision-recall plot is more informative than the ROC plot in this case. Metrics that need a threshold, such as accuracy and F1, are also very noisy when positives are few. The Brier score and the log loss measure the quality of the predicted probabilities and need no threshold. We therefore report ROC-AUC and PR-AUC as ranking metrics, the Brier score and the log loss as probability metrics, and F1 and accuracy as threshold metrics.

## The models {#sec:bg-models}

Logistic regression is the standard linear baseline for binary classification; with an L2 penalty it has one setting to choose, the penalty strength. Gradient-boosted trees such as XGBoost (Chen and Guestrin, 2016) are usually regarded as the strongest models for tabular data (Grinsztajn et al., 2022) and have several settings to choose. TabPFN is a pretrained transformer that predicts directly from the training table and needs no tuning (Hollmann et al., 2025). The three models therefore differ mainly in how many settings the analyst must choose, which matters for evaluation, because every chosen setting is a place where an estimate can become optimistic.

They also differ in what they assume. Logistic regression assumes that the log-odds are linear in the features; the assumption is strong but explicit and can be checked. XGBoost assumes almost nothing about the shape of the relation and can learn interactions, but it needs enough data and tuning to avoid overfitting. TabPFN assumes no functional form either, but its predictions approximate a Bayesian posterior under the synthetic prior it was pretrained on, which favors small tables with few relevant and many irrelevant features and simple structure. Its assumption is therefore implicit: it holds when the data resemble that prior, and it cannot be tested directly. In computation, TabPFN keeps the whole training table as context, so a single fit is more expensive than for the other two and grows with the table, and it needs a GPU for larger tables; but it requires no tuning, which removes the repeated fits of a search.

## Simulation with known truth {#sec:bg-sim}

Exact true performance is available only when the data-generating process is known. Morris et al. (2019) give the ADEMP framework for planning and reporting simulation studies, which this study follows. A common way to keep realistic covariates is to resample real covariates and simulate only the outcome, often called plasmode simulation; Stolte et al. (2025) compare it with fully parametric simulation for comparing classification methods.

## Related work and gap {#sec:bg-gap}

The studies above examine estimators on real datasets, where true performance is unknown, or in narrow settings. To our knowledge, and after a limited search, none has measured the distance between observed and exact true performance for LR, XGBoost and TabPFN together, across several estimators (CV, nested CV, hold-out) and controlled conditions (sample size, irrelevant variables, imbalance, shape of the true rule). This is the gap the present study addresses.
