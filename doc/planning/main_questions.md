# Main Scope and Research Questions

Project: *When Do Common Evaluations Deceive?* (STAT499).

**Main question:** When does the performance we measure for a classifier (CV or hold-out) differ from its true performance, and by how much? Compared for LR, XGBoost and TabPFN on imbalanced binary data.

| Sub-question | Asks | Covers | Data must provide |
|---|---|---|---|
| **Sub-Q1: size and drivers** | How big is observed minus true per model, and which factors drive it (n, noise columns, imbalance, boundary shape, number of tuned hyperparameters)? | RQ1, RQ2 (one regression, tuning as one more factor) | Exact truth; the four factors varied |
| **Sub-Q2: consequences** | Which metric (accuracy, ROC-AUC, PR-AUC, F1, Brier, calibration) tracks truth under imbalance? How often does the observed winner differ from the true winner? | RQ3, RQ4 | All metrics observed and true; true model ranking per condition |
| **Sub-Q3: real-data check** | Do the simulation patterns hold on Telco? | RQ5 | Same pipeline on Telco; hold-out stands in for truth |

Build order follows the list: size, then consequences, then validation. Priority if time runs short: RQ1, RQ2, RQ4 are core; RQ3 is nearly free once metrics exist; RQ5 is the first to shrink.

The simulation generator (see simulation_plan.md) includes only what these sub-questions need.
