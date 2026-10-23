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
