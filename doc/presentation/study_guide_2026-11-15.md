# Study guide for the 16 November 2026 meeting

Everything below is taken from `paper/sections/*.md`, `src/2_simulation/run.py` and `config.example.toml`.

---

## 0. The idea in one paragraph

When you train a classifier on a small sample and report a cross-validation (CV) or hold-out score, that number is only an **estimate** of how good the model is on new customers. On real data you can never check the estimate, because the true performance is unknown. So we build a **simulated world where the truth is known exactly**. We draw small samples from it, estimate the performance the way a practitioner would, and compare each estimate with the exact truth. The difference is the **gap = observed − true**. We study how large the gap is, what drives it, and whether it leads to choosing the wrong model.

---

## 1. How the simulated world is built

### 1.1 Real customers, simulated churn ("plasmode")
- Covariates X = the 7,043 customers of the Telco churn dataset (19 predictors, 23 numeric columns after encoding).
- The real churn labels are **not used** (only to stratify the pool split). Churn is simulated.
- Why: real X gives realistic correlations and data types. Simulated y gives an exactly known probability for every customer.

### 1.2 Two pools
- One split, stratified, seed 0: **training pool 70% (4,930 customers)** and **truth pool 30% (2,113 customers)**.
- Training samples are drawn only from the training pool. The truth is computed only on the truth pool.
- So the true performance is always on customers the model has never seen.

### 1.3 The churn rule (hand-written)
A score from five real columns:

| Fact | Points |
|---|---|
| Month-to-month contract | 1.0 |
| Tenure under 12 months | 0.8 |
| Fiber optic internet | 0.5 |
| No tech support | 0.4 |
| Monthly charges above the median | 0.3 |

- Probability: `p(x) = expit(s · score(x) + b)`, and the label is `y ~ Bernoulli(p(x))`. Here `expit` is the **logistic (sigmoid) function**, `expit(z) = 1 / (1 + e^(−z))`, not `exp`. It turns any number into a probability between 0 and 1: a high score gives p near 1, a low score gives p near 0.
- Two constants are set per condition by bisection on the whole Telco pool:
  - **shift b**: makes the mean of p(x) equal the target positive rate (50%, 25% or 5%);
  - **strength s**: multiplies all points until the **best possible AUC** (the AUC of p(x) itself) equals **0.85**.
- Result: the ceiling is 0.85 in every cell, so differences between conditions do not come from different signal strength. The code raises an error if the targets are missed by more than 0.001.
- **Three versions** of the rule:
  - *additive*: the points just add;
  - *interaction*: +0.8 for (month-to-month AND short tenure) and +0.8 for (fiber AND high charges);
  - *rules*: a small if-then table (2.0 / 1.0 / 0.5 / 0.5 / 0).
- Why three: no model family is the "correct" model everywhere. Additive is close to LR, rules are tree-like.
- Why hand-written and not a fitted LR: if the truth were a fitted logistic regression, LR would be the correct model by construction and the comparison would be tilted before any data are drawn. That version is kept as a robustness check ("alternative truth").
- The other 17 real columns carry no signal. Extra **noise columns** (k independent N(0,1)) are appended: k ∈ {0, 10, 50, 200}.

### 1.4 The design
- n (training sample size): 200, 500, 1000
- noise columns k: 0, 10, 50, 200
- positive rate: 50%, 25%, 5%
- rule: additive, interaction, rules
- 3 × 4 × 3 × 3 = **108 conditions**, each repeated **80 times** (seeds 0 to 79). One replication = one fresh random sample of n customers, their labels, and a run of all models and estimators.
- The number of positives is random, except at n = 200 and a 5% rate (mean about 10, SD about 3), where 45% of draws would fall below the 10 that five-fold CV needs. Skipping them would keep samples with 12.4 positives on average (6.2%), selected by their outcome. There the number is fixed at 10 by redrawing, and the cell was re-run. All **8,640** planned replications are available per model.
- In one replication all models see the same data, the same folds and the same hold-out split, so model comparisons are paired.

---

## 2. The three models

| Model | Tuned settings | How tuned |
|---|---|---|
| Logistic regression (L2) | C ∈ {0.001, 0.01, 0.1, 1, 10} | all 5 values, 5-fold CV, ROC-AUC |
| XGBoost | max_depth, learning_rate, n_estimators, subsample, colsample_bytree (96 combinations) | random search, 8 draws, 5-fold CV, ROC-AUC |
| TabPFN | none | none (pretrained transformer, default settings) |

**What the penalty does.** Plain LR picks the weights that best fit the sample. With n = 200 and up to 200 noise columns it overfits. The L2 penalty adds a cost for large weights: it minimizes `log loss + (1/C) · ½ · Σw²`. Small C = strong shrinkage (flat model, can underfit). Large C = nearly plain LR. C is chosen by 5-fold CV AUC. Inputs are standardized (after a cube root of TotalCharges) *inside* the training folds, so there is no leakage.

**Why these models.** The number of tuned settings (1, 5, 0) is a "tuning gradient": do models that are tuned more get more misleading scores? LR = linear, XGBoost = trees, TabPFN = pretrained model with nothing to tune.

---

## 3. The three estimators (what a practitioner would compute)

All use 5 stratified folds. For both CV estimators, the out-of-fold predictions of all n customers are **pooled** and the metric is computed **once**, not averaged per fold.

**Naive CV.** The search picks the best setting using 5-fold CV. Then the chosen model is scored by 5-fold CV on the *same folds*. The reported score is the maximum over the candidates, so it is optimistic ("tuning on the scoring folds"). Models are trained on 80% of n. For TabPFN there is no selection, so it is plain CV.

**Nested CV.** Outer 5 folds. In each outer training part (80% of n) a full inner 5-fold search picks the setting. The model is refit and predicts the held-out outer fold, which never influenced the choice. Pool the 5 outer folds and compute the metric once. Honest about tuning, but each model sees less data. For TabPFN it equals naive CV.

**Hold-out.** One stratified 70/30 split. Tune with 5-fold CV on the 70% and fit there. Score once on the 30%. Honest, but uses only 70% of the data and a small test set, so it is the noisiest.

---

## 4. How the truth is measured

- The **true performance** of a model is that of the **final model**: fit on all n customers with the same tuning, then scored on the truth pool.
- Each truth customer enters **twice**: as a positive with weight p(x) and as a negative with weight 1 − p(x). Any metric computed with these weights is the **exact expectation** under the known p(x). No sampled labels are involved, so the truth has no noise.
- **Gap = observed − true.** For AUC, PR-AUC, F1 and accuracy a negative gap means the estimate is *pessimistic*. For Brier score and log loss (lower is better) a positive gap is pessimistic.

---

## 5. The metrics

- **ROC-AUC**: probability that a random churner is ranked above a random non-churner. 0.5 = random, 0.85 = ceiling here. Primary.
- **PR-AUC (average precision)**: precision vs recall. Very sensitive to how many positives there are. Primary.
- **Brier score**: mean squared error of predicted probabilities. Primary.
- **Log loss**: punishes confident wrong probabilities. Primary.
- **F1, accuracy**: need a threshold (we use the training prevalence) and are noisy with few positives. Secondary.

---

## 6. How the results are analysed

- Mean gap per model and estimator, equal weight per replication, with standard errors.
- **Regression** of the AUC gap on model, log(n/500), noise columns/100, log(rate/0.25) and rule (OLS, standard errors clustered by seed).
- **Spread**: SD of the gap, and the share of estimates with |gap| > 0.05.
- **Model choice**: rank the three models by AUC under each estimator and by true AUC in each replication. Report how often the observed best model is not the truly best one (ties broken at random).
- **Same-size experiment** (8 conditions, 20 seeds): also score the models that each estimator actually trained (five fold models, the hold-out model) on the truth pool. This separates the *training-size effect* (the evaluated model sees less data than the final model) from the *estimator error*.
- **Robustness**: (a) alternative truth = logistic regression fitted to the Telco labels (72 conditions); (b) three reweighted rules: equal, reversed, sparse (24 conditions, seeds 0 to 39).
- Everything is descriptive: no significance tests.

---

## 7. What we found

### 7.1 True performance
- TabPFN 0.828, XGBoost 0.800, LR 0.798 (ceiling 0.85). TabPFN is the truly best of the three in 89% of replications.
- TabPFN is flat in the number of noise columns (0.829 → 0.824). LR falls 0.819 → 0.765, XGBoost 0.818 → 0.784.

### 7.2 Bias (mean AUC gap)
| | Naive CV | Nested CV | Hold-out |
|---|---|---|---|
| LR | −0.008 | −0.026 | −0.013 |
| XGBoost | −0.003 | −0.021 | −0.016 |
| TabPFN | −0.017 | −0.017 | −0.011 |
- Always negative on average: estimates are pessimistic by 1 to 3 AUC points. Nested CV is most pessimistic for LR and XGBoost.
- Gaps shrink with larger n and higher rate. Noise columns deepen them (about two and a half times as much for the hold-out). The rule changes them by at most 0.002.

### 7.3 By condition (new Table 7)
- LR nested CV: −0.063 at n = 200, 5%; −0.005 at n = 1000, 50%.
- At n = 1000 all 27 gaps are between −0.001 and −0.026.
- **XGBoost naive CV is +0.014 at n = 200, 5%**: the one clearly optimistic cell. Tuning inflation exceeds the estimator's pessimism there.

### 7.4 Tuning effect (RQ2)
- Naive − nested: LR +0.0181, XGBoost +0.0172, TabPFN 0. One tuned setting and five give almost the same inflation.
- Larger at small n (LR +0.033 at n = 200, +0.0075 at n = 1000) and at low rates.
- It cancels part of the CV pessimism, so naive CV looks almost unbiased for XGBoost (−0.0033) while nested looks pessimistic (−0.0205).

### 7.5 Training size vs estimator error (same-size experiment, whole grid)
- Whole grid: 108 conditions, seeds 0-19 for LR and XGBoost (2,160 replications per model). TabPFN only seeds 0-2 (324), reported pooled and indicative only, because it filled the memory and a full run would take days.
- Training-size effect: always negative, −0.005 (LR naive) to −0.016 (XGBoost hold-out model). Larger for the hold-out model, at small n (−0.018 at n = 200, −0.007 at n = 1000), at 5% positives (−0.021 vs −0.009 at 50%) and with many noise columns.
- It explains almost all of the hold-out gap (−0.011 of −0.011 LR; −0.016 of −0.015 XGBoost) and most of naive CV for LR (−0.005 of −0.006), but only a quarter (LR, −0.006 of −0.024) to a half (XGBoost, −0.009 of −0.018) of the nested-CV gap. Nested CV's rest is estimator error (−0.019 LR, −0.009 XGBoost), concentrated at low rates. No tested reason.
- Naive CV error: LR −0.001, XGBoost +0.007 (tuning bonus), pooled by n: +0.013 at 200, −0.006 at 500, +0.002 at 1000, hence the sign change of naive XGBoost.
- Hold-out estimator error about zero (−0.0005 LR, +0.001 XGBoost; +0.005 at n = 200, SE 0.003). Unbiased for the model it scores but noisy. The earlier +0.022 was a skip-rule artefact.
- PR-AUC hold-out error: +0.032 LR, +0.035 XGBoost, +0.043 TabPFN (upward bias of average precision on few positives, untested).
- TabPFN (3 seeds): CV error −0.002, hold-out +0.006, neither clearly different from zero.
- Consistency: naive − nested error = +0.018 (LR), +0.015 (XGBoost), the tuning effect of 7.4.

### 7.6 Spread of one estimate
- n = 200: SD of the AUC gap 0.072 (naive), 0.074 (nested), 0.102 (hold-out). Share off by more than 0.05: **36%, 40%, 56%**.
- n = 500: 14%, 18%, 29%. n = 1000: 5%, 7%, 14%.
- At a 5% rate and n = 200: 62 to 75% miss by more than 0.05.
- Hold-out spread is 1.5 to 1.7 times that of naive CV. It is replication noise, not a difference between conditions.

### 7.7 Wrong model choice (RQ4)
- Best of three is not the true best: **naive CV 38.9%, hold-out 35.7%, nested CV 25.3%**. Always choosing TabPFN would be wrong 10.9%.
- Nested CV wins because it removes the tuning advantage that naive CV gives LR and XGBoost, which narrows TabPFN's true lead (about 0.03).
- TabPFN vs LR: 20.7% (naive) vs 10.1% (nested). XGBoost vs LR: about 31 to 35% for every estimator, a coin flip, because their true difference is only about 0.001.

### 7.8 PR-AUC and other metrics (RQ3)
- PR-AUC hold-out gap is positive for all models (+0.023 to +0.029). At a 5% rate: +0.100 (n = 200), +0.049 (n = 500), +0.032 (n = 1000). Naive CV: +0.036, +0.011, +0.006.
- Every sample has a 5.0% positive rate (n = 200: count fixed at 10). An earlier skipping rule kept samples with 6.2% positives and gave +0.151, because PR-AUC rises with prevalence. The hold-out is optimistic at all three sizes.
- Brier and log loss behave like ROC-AUC (observed worse than true). F1 and accuracy gaps are below 0.013.

### 7.9 Robustness
- Fitted-LR truth (re-run with the fixed count, 5,760 replications per model): same findings (gaps −0.002 to −0.026, tuning +0.018 / +0.019, nested wrong 24.4%, naive 35.5%, hold-out 37.7%; main design 25.3 / 38.9 / 35.7). LR becomes truly best in 12.7% instead of 3.9%, as expected.
- Reweighted rules (960 replications per model and variant, re-run with the fixed count): TabPFN truly best in 83 to 86% (main 83%), tuning effect +0.025 to +0.026 for LR and +0.020 to +0.021 for XGBoost (main +0.026 / +0.021), best of three wrong in 31 to 37% with nested CV, 48 to 52% naive, 41 to 44% hold-out (main 35 / 50 / 44). The hold-out AUC gap at n = 200, 5% is negative in every variant (−0.011 to −0.037). Differences below about 0.005 are noise (24 conditions, 40 seeds). These are small-n, low-rate conditions, so the rates are higher than in the full grid.

---

### 7.10 Real data (RQ5)
- Taiwan credit default (30,000 clients, 22.1% defaults), Telco secondary. Stratified 30% reference set (9,000 / 2,113 rows), 80 seeds, three disjoint samples of n = 200, 500, 1000 per seed, 240 replications per model.
- Carries over: tuning bonus positive and shrinking with n (credit +0.019 / +0.024 at 200, +0.004 / +0.006 at 1000; Telco +0.027 / +0.015, +0.007 / +0.002); SD of the AUC gap at n = 200 0.06 (CV) and 0.09 (hold-out) on credit, 39-53% off by more than 0.05; nested CV wrong least often (credit 32% vs naive 46%, hold-out 48%; Telco 34% vs 65% and 57%); hold-out PR-AUC optimistic and falling with n (credit +0.038 at 200, +0.011 at 1000).
- Differs: credit mean gaps are not negative (naive LR +0.011, nested within 0.007 of zero); Telco signs agree with the simulation. Wrong choices are more frequent on real data.

## 8. Limits to say yourself
- Simulation results depend on the simulated rules and on one covariate set (Telco).
- n = 200 at 5%: the number of positives is fixed at 10 (no draws skipped). The sensitivity check, the same-size experiment and the alternative truth were all re-run with it (2026-11-22); no analysis uses the skip rule any more.
- XGBoost part of the main results was run on a second machine (small differences replication by replication).
- Real-data check (RQ5): two datasets, one reference split each; the reference score is noisy (SE 0.007 credit, 0.011 Telco), samples overlap across seeds, so SEs are too small; it shows the direction, not the size.
- No tested explanation for the PR-AUC hypothesis (average precision biased upwards on few positives). The positive hold-out error is gone after the re-run.
- Descriptive analysis only; no significance tests.

## 9. Questions you may get
- *Why simulation?* The truth is unknown on real data.
- *Why 80 replications?* One replication swings AUC by about 0.05 at small n.
- *Why this rule / is it artificial?* Weights are design values, not estimates; three shapes and two robustness checks.
- *Why these models?* Tuning gradient 1 / 5 / 0; linear, trees, pretrained.
- *Why 0.05?* A round threshold; could show 0.02 and 0.10 too.
- *Why is nested CV pessimistic but best at choosing?* The level of an estimate and the ranking of models are different questions. An estimator that is pessimistic by a similar amount for every candidate ranks them better than one that favours tuned models.
- *Is the +0.018 purely tuning?* Naive − nested also differs in training size (nested models see less data), so it is a mix, mostly tuning.
