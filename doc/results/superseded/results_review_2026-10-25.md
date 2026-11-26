# Simulation results review: LR, XGBoost and TabPFN
*First written 2026-10-25 for LR and XGBoost; updated 2026-10-26 with the TabPFN results.
Sources: `data/results/results_new_lrxgb.csv` and `data/results/results_new_tabpfn.csv`.*

How to read the numbers: **gap = observed minus true**, computed per replication, then averaged with equal weight per replication.
For AUC, PR-AUC, F1 and accuracy a **negative gap means the evaluation is pessimistic** (underestimates). For Brier score and log loss, lower is better, so a **positive gap means pessimistic**.
Standard errors, where given, treat replications as independent. The regression in section 8 uses errors clustered by seed.

---

## 1. Coverage and data checks

- **All three models are complete:** 8,220 replications each, all 108 conditions (3 rules × 3 rates × 3 n × 4 noise levels), seeds 0–79.
- **Rows:** 394,560 for LR + XGB (48 per replication), 197,280 for TabPFN (24 per replication). No duplicates and no missing values in either file.
- **Same replications in both files**, so models can be compared on identical data.
- **Skipped replications:** 8,640 − 8,220 = 420, all in the 12 cells with n = 200 and a 5% rate (about 45 of 80 kept per cell). The kept samples have a positive rate of **6.18%** instead of 5% (5.02% / 5.04% at n = 500 / 1000, so the shift is specific to the selection at n = 200).

---

## 2. Main findings

1. **TabPFN is the best model in truth.** Mean true AUC: TabPFN 0.832, XGBoost 0.806, LR 0.803 (ceiling 0.85). TabPFN has the highest true AUC in **90.1%** of replications (XGBoost 7.0%, LR 2.9%). Its true AUC does not fall with noise columns (0.832 at 0, 0.831 at 200), whereas LR falls from 0.822 to 0.772 and XGBoost from 0.822 to 0.793.
   LR is not favoured even under the *additive* rule (true AUC 0.807, against 0.831 for TabPFN), so the hand-written generator does not build in an advantage for LR.
2. **Observed AUC mostly underestimates true AUC on average**, for all three models. This is the opposite of the classic "CV is optimistic" story (section 3). The sign is not uniform across conditions: tuned XGBoost with naive CV is slightly *optimistic* at n = 200 (+0.0014), at a 5% rate (+0.0010), and on the small-n, low-rate subset used in the sensitivity check (+0.002 to +0.007; see `sensitivity_2026-11-03.md`).
3. **The gap has two parts that point in opposite directions:** a training-size effect (the true model is trained on all n rows, the evaluated models on 80% or 70%) and, for tuned models, an optimism from selecting hyperparameters on the same folds. Tuning on the scoring folds inflates AUC by **+0.014 (LR) and +0.015 (XGBoost)**; for TabPFN, which has nothing to tune, it is 0 (section 4).
4. **RQ2: tuned versus untuned is clear; "more tuning, more optimism" is not supported between LR and XGBoost.** Their selection optimism is almost identical in AUC (+0.0144 vs +0.0150) and smaller for XGBoost in PR-AUC (+0.0107 vs +0.0154). The two searches also have similar budgets (5 versus 8 candidates), so this is not a clean test of the number of hyperparameters.
5. **RQ4: evaluation often picks the wrong model, and naive CV does so most.** The observed best of the three models is not the true best in **36.9%** of replications with naive CV, **34.1%** with hold-out and **23.4%** with nested CV (always choosing TabPFN would be wrong only 9.9% of the time). The cause is that tuned models get a boost from selection optimism that TabPFN does not get (section 5).
6. **PR-AUC is optimistic under imbalance, mostly at small n.** At a 5% rate the hold-out PR-AUC gap is +0.151 at n = 200, +0.049 at n = 500 and +0.032 at n = 1000. The CV gap is +0.068 / +0.011 / +0.006 (section 6).
7. **Factors that matter** (section 8): more noise columns and lower positive rates make the AUC gap more negative; larger n makes it less negative (clearly for nested CV).

---

## 3. AUC gap (observed minus true)

### By model and estimator (mean, with SE)

| Model | naive CV | nested CV | hold-out |
|---|---|---|---|
| LR | −0.0104 (0.0005) | −0.0248 (0.0005) | −0.0112 (0.0007) |
| XGBoost | −0.0035 (0.0005) | −0.0186 (0.0005) | −0.0158 (0.0008) |
| TabPFN | −0.0141 (0.0004) | −0.0141 (0.0004) | −0.0080 (0.0006) |

"naive CV" here means the usual practice: the selected configuration is scored on the folds that selected it (for TabPFN it is plain 5-fold CV, so it equals nested CV).

### By sample size

| Model, n | naive CV | nested CV | hold-out |
|---|---|---|---|
| LR, 200 | −0.0137 | −0.0367 | −0.0100 |
| LR, 500 | −0.0136 | −0.0275 | −0.0157 |
| LR, 1000 | −0.0045 | −0.0120 | −0.0077 |
| XGBoost, 200 | +0.0014 | −0.0211 | −0.0185 |
| XGBoost, 500 | −0.0068 | −0.0224 | −0.0191 |
| XGBoost, 1000 | −0.0045 | −0.0126 | −0.0102 |
| TabPFN, 200 | −0.0162 | −0.0162 | −0.0074 |
| TabPFN, 500 | −0.0176 | −0.0176 | −0.0119 |
| TabPFN, 1000 | −0.0089 | −0.0089 | −0.0046 |

### By positive rate

| Model, rate | naive CV | nested CV | hold-out |
|---|---|---|---|
| LR, 5% | −0.0217 | −0.0450 | −0.0147 |
| LR, 25% | −0.0061 | −0.0179 | −0.0078 |
| LR, 50% | −0.0052 | −0.0146 | −0.0116 |
| XGBoost, 5% | +0.0010 | −0.0288 | −0.0207 |
| XGBoost, 25% | −0.0052 | −0.0156 | −0.0122 |
| XGBoost, 50% | −0.0057 | −0.0128 | −0.0152 |
| TabPFN, 5% | −0.0246 | −0.0246 | −0.0125 |
| TabPFN, 25% | −0.0109 | −0.0109 | −0.0048 |
| TabPFN, 50% | −0.0084 | −0.0084 | −0.0074 |

### By noise columns

| Model, noise | naive CV | nested CV | hold-out |
|---|---|---|---|
| LR, 0 | −0.0056 | −0.0217 | −0.0067 |
| LR, 10 | −0.0063 | −0.0246 | −0.0075 |
| LR, 50 | −0.0133 | −0.0285 | −0.0107 |
| LR, 200 | −0.0165 | −0.0245 | −0.0199 |
| XGBoost, 0 | −0.0043 | −0.0135 | −0.0082 |
| XGBoost, 10 | −0.0026 | −0.0161 | −0.0126 |
| XGBoost, 50 | −0.0030 | −0.0199 | −0.0174 |
| XGBoost, 200 | −0.0043 | −0.0248 | −0.0250 |
| TabPFN, 0 | −0.0125 | −0.0125 | −0.0060 |
| TabPFN, 10 | −0.0125 | −0.0125 | −0.0059 |
| TabPFN, 50 | −0.0142 | −0.0142 | −0.0074 |
| TabPFN, 200 | −0.0173 | −0.0173 | −0.0129 |

**Reading the tables**
- The gaps are small in absolute terms (mostly 1 to 3 AUC points) and shrink as n grows and as the rate rises.
- Nested CV is the most pessimistic estimator for LR and XGBoost (and, with TabPFN, CV is more pessimistic than the hold-out).
- The hold-out of TabPFN is *less* pessimistic than its 5-fold CV (−0.008 against −0.014), although the hold-out trains on only 70% of n and the CV on 80%. The training fraction alone cannot explain this. One hypothesis, **not tested**: the CV estimate pools predictions from five different fold models, which lowers the pooled AUC, while the hold-out has a single model. Checking it would need the per-fold AUCs, which are not stored.

---

## 4. Decomposing the gap and RQ2

Reasoning: the nested CV scores five models that were each refit on 80% of n after tuning inside the training part, with no selection effect on the scoring part. So its gap is mostly the **training-size effect**. The difference naive CV minus nested CV is then the **selection optimism** from tuning on the scoring folds.

| Model | Training-size effect (nested gap, AUC) | Selection optimism (naive − nested, AUC) | Selection optimism, PR-AUC |
|---|---|---|---|
| LR | −0.0248 | +0.0144 (SE 0.0003) | +0.0154 |
| XGBoost | −0.0186 | +0.0150 (SE 0.0002) | +0.0107 |
| TabPFN | −0.0141 (plain CV) | 0 (no tuning) | 0 |

The selection optimism is larger at small n and at low rates:

| Selection optimism, AUC | n = 200 | n = 500 | n = 1000 | rate 5% | rate 25% | rate 50% |
|---|---|---|---|---|---|---|
| LR | +0.0230 | +0.0139 | +0.0075 | +0.0233 | +0.0117 | +0.0094 |
| XGBoost | +0.0225 | +0.0156 | +0.0081 | +0.0298 | +0.0104 | +0.0071 |

Notes:
- The two effects partly cancel in the naive CV. That is why naive CV looks nearly unbiased for XGBoost (−0.0035) while nested CV looks pessimistic (−0.0186).
- TabPFN's training-size effect (−0.014) is smaller than LR's (−0.025). A plausible reading, not tested, is that TabPFN loses less when trained on 80% instead of 100% of the data.

---

## 5. RQ4: choosing the wrong model

Per replication, the three models are ranked by AUC under each estimator and by true AUC.

| | naive CV | nested CV | hold-out |
|---|---|---|---|
| Observed best of 3 is not the true best | 36.9% | 23.4% | 34.1% |

| Pair (truly better model in brackets) | naive CV wrong | nested CV wrong | hold-out wrong |
|---|---|---|---|
| TabPFN vs LR (TabPFN better in 96.8%) | 18.5% | 8.2% | 16.2% |
| TabPFN vs XGBoost (TabPFN better in 92.8%) | 26.3% | 17.8% | 23.9% |
| XGBoost vs LR (XGBoost better in 66.5%) | 31.3% | 31.4% | 34.4% |

- The wrong-choice rate of naive CV falls as the positive rate rises (46.9% at 5%, 34.5% at 25%, 30.8% at 50%). It is not monotone in n (41.9% at n = 200, 33.5% at n = 500, 36.0% at n = 1000).
- **Mechanism:** tuned models get +0.015 of selection optimism under naive CV that TabPFN does not get, which narrows (or reverses) its true lead of about 0.03. Nested CV removes that bias, so it makes about half as many wrong choices between TabPFN and LR.
- XGBoost against LR is close to a coin flip with every estimator: their true difference is small (about 0.004 AUC on average) compared with the noise of one estimate.

---

## 6. PR-AUC gap (observed minus true)

| Model | naive CV | nested CV | hold-out |
|---|---|---|---|
| LR | +0.0055 | −0.0099 | +0.0264 |
| XGBoost | +0.0103 | −0.0004 | +0.0222 |
| TabPFN | −0.0034 | −0.0034 | +0.0291 |

By rate and n (all models pooled), at a **5% positive rate**:

| n | naive CV | nested CV | hold-out |
|---|---|---|---|
| 200 | +0.0683 | +0.0568 | +0.1512 |
| 500 | +0.0109 | +0.0030 | +0.0490 |
| 1000 | +0.0062 | +0.0006 | +0.0315 |

Across rates (LR + XGBoost, from the earlier review, rechecked): at 5% the hold-out is +0.063, at 25% +0.020 and at 50% −0.004.

- **PR-AUC optimism is real but concentrated at small n and low rates.** It is largest for the hold-out at every n, because the hold-out scores very few positives (a 30% split of 10 to 50 positives).
- **Part of the n = 200 result is a selection artefact.** In the kept 5% samples the positive rate is 6.18%, not 5%, and PR-AUC rises with prevalence. But at n = 500 and 1000 the prevalence is unbiased (5.02% / 5.04%) and the hold-out is still optimistic by +0.049 / +0.032, so selection is not the whole story. One hypothesis, not tested: average precision computed on very few positives is biased upwards.
- All three models behave alike here, so this is a property of the metric and the estimator, not of the model.

---

## 7. Other metrics (mean gaps)

| Metric, model | naive CV | nested CV | hold-out |
|---|---|---|---|
| Brier, LR | +0.0013 | +0.0030 | +0.0049 |
| Brier, XGBoost | +0.0010 | +0.0033 | +0.0051 |
| Brier, TabPFN | +0.0016 | +0.0016 | +0.0028 |
| Log loss, LR | +0.0021 | +0.0089 | +0.0160 |
| Log loss, XGBoost | +0.0009 | +0.0117 | +0.0182 |
| Log loss, TabPFN | +0.0052 | +0.0052 | +0.0085 |
| F1, LR | −0.0025 | −0.0060 | −0.0083 |
| F1, XGBoost | +0.0009 | −0.0057 | −0.0124 |
| F1, TabPFN | −0.0020 | −0.0020 | −0.0053 |
| Accuracy, LR | −0.0072 | −0.0090 | −0.0113 |
| Accuracy, XGBoost | −0.0008 | −0.0028 | −0.0039 |
| Accuracy, TabPFN | −0.0062 | −0.0062 | −0.0108 |

Brier and log loss gaps are positive: the observed scores are worse than the true ones, as with AUC. The hold-out is the most pessimistic for the probability metrics. F1 and accuracy follow the AUC pattern, with small gaps (mostly under 0.01).

---

## 8. Which factors move the AUC gap (regression)

Ordinary least squares on all replications, with standard errors clustered by seed. Reference: LR, additive rule. n enters as log(n/500), noise as columns/100 and rate as log(rate/0.25). The response is the AUC gap, so a positive coefficient means a *less negative* (smaller) pessimism.

| Term | naive CV | nested CV | hold-out |
|---|---|---|---|
| Intercept | −0.0088 (0.0011) | −0.0216 (0.0012) | −0.0082 (0.0020) |
| TabPFN (vs LR) | −0.0037 (0.0007) | +0.0107 (0.0007) | +0.0032 (0.0008) |
| XGBoost (vs LR) | +0.0069 (0.0009) | +0.0062 (0.0009) | −0.0046 (0.0011) |
| Rule: interaction (vs additive) | +0.0032 (0.0007) | +0.0025 (0.0008) | +0.0019 (0.0018) |
| Rule: rules (vs additive) | +0.0003 (0.0011) | +0.0011 (0.0012) | +0.0027 (0.0022) |
| log(n/500) | +0.0026 (0.0020) | +0.0097 (0.0021) | +0.0030 (0.0026) |
| Noise columns / 100 | −0.0027 (0.0005) | −0.0026 (0.0005) | −0.0058 (0.0008) |
| log(rate/0.25) | +0.0041 (0.0013) | +0.0100 (0.0013) | +0.0026 (0.0019) |

- **Noise columns** deepen the pessimism for all three estimators; the effect is about twice as large for the hold-out.
- **Lower rates** deepen the pessimism, clearly for nested CV.
- **Larger n** helps nested CV clearly, but not naive CV or hold-out (not significant). For naive CV, the selection optimism and the training-size effect both shrink with n and offset each other.
- **The rule** changes the gap very little (at most 0.003, only the interaction rule differs from additive).

---

## 9. True performance of the models (AUC, ceiling 0.85)

| n | LR | XGBoost | TabPFN |
|---|---|---|---|
| 200 | 0.7848 | 0.7809 | 0.8183 |
| 500 | 0.8038 | 0.8073 | 0.8335 |
| 1000 | 0.8168 | 0.8274 | 0.8416 |

| Noise columns | LR | XGBoost | TabPFN |
|---|---|---|---|
| 0 | 0.8219 | 0.8215 | 0.8323 |
| 10 | 0.8155 | 0.8103 | 0.8319 |
| 50 | 0.8018 | 0.8010 | 0.8324 |
| 200 | 0.7715 | 0.7930 | 0.8306 |

By rule, TabPFN leads in all three (0.831 additive, 0.828 interaction, 0.837 rules); XGBoost is closest to TabPFN under the rules rule (0.816).

---

## 10. Corrections to the first version of this review

1. **"Nested CV sub-models are trained on about 64% of n" is wrong.** The tuning search refits the chosen configuration on the whole outer training part, which is 80% of n. The 64% is only the size of the *inner* tuning folds. Nested CV is more pessimistic than naive CV because it contains no selection optimism, not because it trains on less data (section 4).
2. **"More noise gives a larger negative gap, especially for hold-out, because the smaller test set is noisier" is not a valid reason.** A smaller test set adds variance, not a systematic shift. A more plausible explanation, not tested, is that with more noise columns the models need more data, so training on 70% to 80% instead of 100% costs more.
3. **"Naive CV overestimates PR-AUC by +0.026 at a 5% rate" is mostly the n = 200 cell.** At n ≥ 500 it is +0.006 to +0.011 (section 6).
4. **"XGBoost shows less pessimism than LR on naive CV because selection optimism offsets the training-size effect"** is only half right. The selection optimism is the same for both (+0.0150 against +0.0144). XGBoost's naive gap is smaller because its training-size effect is smaller (−0.019 against −0.025).
5. **"RQ2 is incomplete until TabPFN is run"** is now resolved: TabPFN's naive and nested estimates coincide, so tuned versus untuned is estimated directly (section 4).
6. **`paper_requirements.md`:** the full LR + XGBoost + TabPFN run is complete (108 conditions × 80 replications).

---

## 11. Caveats

- **One family of truths.** All three rules are small hand-written scores. The weights and cut-offs are our own choices, and the sensitivity check (swapping ingredients and weights) has not been done.
- **The "true" model is trained on all n rows**, the evaluated models on 80% (CV, nested) or 70% (hold-out). Part of every gap is this size difference, by design.
- **Standard errors:** the simple SEs in section 3 treat replications as independent, but the four noise levels of one seed share the same customers and labels. The clustered regression in section 8 accounts for this. The simple SEs are therefore somewhat too small.
- **Sample sizes are small to moderate** (n up to 1000), and the training pool has only 4,930 customers (n = 1000 is 20% of it).
- **Hypotheses marked "not tested"** (pooled-fold AUC, small-sample bias of average precision, sample-size sensitivity of noise columns) need an explicit check before they appear in the paper as conclusions.
- **Single hold-out per replication, 70/30.** The noise of the hold-out gap per replication was not analysed here.

---

## 12. What this means for the paper

1. **Frame the result in both directions.** Evaluation errs pessimistically on AUC on average (a training-size effect), and optimistically on PR-AUC under imbalance and when hyperparameters are tuned on the scoring folds. State that the sign of the AUC gap depends on the conditions (for tuned XGBoost with naive CV it changes sign at small n and low rates), so claims should refer to averages or to named conditions, not to every case.
2. **Nested CV is the best estimator for choosing a model**, even though it is the most pessimistic for AUC. Absolute level and ranking are different questions, and the paper should say so.
3. **Lead with two numbers:** the selection optimism of +0.015 AUC for tuned models, and the model-selection error of 37% (naive CV) against 23% (nested CV).
4. **Soften the proposal's hypothesis** that the gap is larger for XGBoost than for LR: with the search budgets used here they are the same.
5. **State the limits:** small hand-written truths, no sensitivity check yet, and n ≤ 1000.

**Suggested next steps:** (a) test the pooled-fold hypothesis by storing per-fold AUCs; (b) run the sensitivity check on the rule's weights; (c) add figures (gap by n and rate for each model); (d) run the real-data check on a second dataset.

*How the numbers were produced: the two result files were reshaped to one row per (model, condition, seed, metric) with the four estimators as columns; gaps are observed minus true per replication. The analysis script is currently in the session scratchpad and can be moved into `scripts/` on request.*
