# Draft ideas (not part of the current design)

Ideas that may be worth doing later. Nothing here is decided or implemented.

## LR with stepwise backward elimination as a fourth model

*Idea.* Add a logistic regression that picks its variables by backward elimination: start with all variables, drop the least significant one by a hypothesis test, refit, and repeat until all that remain are significant (for example at the 5% level).

*Why it might fit the paper.* Selecting variables by significance is a very common applied practice, and it is a classic source of over-optimistic evaluation, which is the theme of the study ("when do common evaluations deceive?"). It would show a gap that the three current models do not show.

*Why it is not in the main design.*
- It cannot be fitted when there are more columns than rows (n=200 with 200 noise columns), so it would have to run on a reduced grid, for example n=500 and n=1000 only.
- The selection has to be repeated inside every fold of CV and of nested CV, otherwise the estimate is biased. This is slower and needs care.
- It would blur the comparison of tuned and untuned models in RQ2, because it adds a selection procedure and a significance level as extra settings.
- Stepwise selection has well-known statistical problems (biased coefficients, unstable choice of variables). These criticisms are from memory; check a statistics text before citing.

*If pursued.* Run it only as a labelled extension on a reduced grid. A more robust alternative to p-value elimination would be L1 penalty or `SelectFromModel`, but it should be tested before any results are promised. The current LR (L2 penalty, only C tuned) stays as the benchmark.

## Classification with entropy (decision tree with information gain)

*Meaning to confirm:* this note assumes "classify with entropy" means a classifier that chooses its splits by entropy, i.e. a decision tree (or a random forest) with the entropy / information-gain criterion. Two other readings are covered at the end of this section.

*Idea.* Add a decision tree that picks each split by information gain, the reduction of the entropy of the churn label, where the entropy of a node with churn share p is `H = −p·log2(p) − (1−p)·log2(1−p)`. In scikit-learn this is `DecisionTreeClassifier(criterion="entropy")`, or `RandomForestClassifier(criterion="entropy")`. Its tuning settings would be, for example, `max_depth` and `min_samples_leaf`.

*Why it might fit the paper.*
- It is a different model family from LR, XGBoost and TabPFN: a single tree overfits easily, so it should show large gaps between observed and true performance, and shows how tuning (depth, leaf size) changes them.
- One of the three churn rules (`rules`) is itself a small if-then table, which a tree can represent exactly.

*Why it is not in the main design.*
- XGBoost already covers tree models, and more models mean more compute and one more tuning space to explain.
- Single trees and forests give coarse or poorly calibrated probabilities, which affects Brier score and log loss.
- Whether the entropy criterion differs much from the default Gini criterion is a minor point, and not related to the research question.

*Note on XGBoost (from memory, to verify):* its splits are chosen by a gain computed from the gradient of the log loss (cross-entropy objective), not by classical information gain.

*Two other readings of "entropy", for completeness*
1. **Entropy as a metric.** Cross-entropy is the log loss, which the study already computes. Nothing to add.
2. **Entropy as a measure of imbalance.** The entropy of the positive rate describes how imbalanced the labels are: 5% positives gives 0.29 bits, 25% gives 0.81 bits and 50% gives 1 bit (the maximum). It could be used in the paper as an alternative way to describe the three rates.
