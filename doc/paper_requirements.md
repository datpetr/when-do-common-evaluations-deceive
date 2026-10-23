# What the research paper needs

Status: 2026-10-23. A tick means it exists in `paper/` or in the results; an empty box means it is still open.

## Methods (generator and design)
- [x] How the data is generated, step by step (`paper/sections/methods/generator.md`)
- [x] Why a hand-written rule and not a fitted logistic regression
- [x] Design of the experiment, factors and levels (`paper/sections/methods/design.md`)
- [x] Computing environment
- [ ] Sensitivity check: rerun a few conditions with different weights and cut-offs, and show that the conclusions about the gaps do not change
- [ ] Citation for plasmode simulation (real covariates, simulated outcome)
- [ ] Decide the n=200, 5%-positive cell (about 55% of replications are kept, and the kept rate is about 6.2%)

## Results
- [ ] Full run of the new generator: 108 conditions × 80 replications, for LR, XGBoost and TabPFN (can be done on Kaggle)
- [ ] Table of mean gaps (observed minus true) by model, estimator and metric, with standard errors
- [ ] Regression of the gap on model, estimator, n, noise columns, rate and rule
- [ ] Paired contrasts: nested CV against CV tuned on its own folds, CV against hold-out, model against model
- [ ] How often the estimator picks the wrong model (RQ4), reported separately for each rule

## Real-data check (RQ5)
- [ ] Pick a second, independent real dataset (imbalanced binary), and keep Telco as a secondary check
- [ ] Same protocol: 30% reference test set, training draws of 200, 500 and 1000, estimates against the reference score
- [ ] State clearly that the reference score is itself noisy (standard error about 0.01 in AUC)

## Introduction and discussion
- [ ] Introduction using the proposal text and the references already listed
- [ ] Discussion: what the gaps mean in practice, limits of a simulation, what the real data adds
- [ ] Abstract

## Other
- [ ] Update the proposal-level documents (`doc/simulation_plan.md`, `doc/data_preparation_and_generation.md`) to the new generator
- [ ] Rotate the TabPFN key
