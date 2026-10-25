# Simulation results review — LR & XGB
*2026-10-25. Source: `data/results/results_new_lrxgb.csv`.*

---

## Coverage

- **Models present:** LR, XGB only. TabPFN not yet run.
- **Shape:** 394,560 rows — 2 models × 4 estimators × 6 metrics × 108 conditions × ~80 seeds.
- **All 108 conditions present** for both models (3 boundaries × 3 rates × 3 n × 4 noise levels).
- **n=200, 5% rate cells:** only ~44–46 of 80 replications pass the min_pos=10 filter (expected ~55% keep rate, as noted in design.md).

---

## Main finding: direction of the gap

**The AUC gaps are mostly negative — observed performance UNDERESTIMATES true performance.**
This is the opposite of the classic "CV is optimistic" story.

**Why:** The final model (scored for "true" performance) trains on all n rows. CV sub-models train on
80% of n; nested CV sub-models on ~64% of n. The "true" model is simply better-trained, so observed
estimates look worse by comparison. This is the training-size effect already noted in design.md
("The CV and nested CV models are trained on 80% of n, while the true model is trained on all n").

**Exception:** PR-AUC under imbalance (5% rate, small n) is optimistic — observed overestimates true.
That is where the classic concern actually lives in this design.

---

## AUC gaps (observed − true)

### By model and estimator

| Model | naive_cv mean | nested_cv mean | holdout mean |
|-------|--------------|----------------|--------------|
| LR    | −0.0104      | −0.0248        | −0.0112      |
| XGB   | −0.0035      | −0.0186        | −0.0158      |

Nested CV is the most pessimistic (largest negative gap) for both models.

### By sample size n (pooled across models)

| n    | naive_cv | nested_cv | holdout |
|------|----------|-----------|---------|
| 200  | −0.0062  | −0.0289   | −0.0143 |
| 500  | −0.0102  | −0.0250   | −0.0174 |
| 1000 | −0.0045  | −0.0123   | −0.0089 |

Gap shrinks (less pessimistic) as n grows — consistent with the training-size story.

### By positive rate (pooled)

| Rate | naive_cv | nested_cv | holdout |
|------|----------|-----------|---------|
| 5%   | −0.0104  | −0.0369   | −0.0177 |
| 25%  | −0.0057  | −0.0167   | −0.0100 |
| 50%  | −0.0055  | −0.0137   | −0.0134 |

Imbalance makes the pessimism worse, especially for nested CV.

### By noise columns (pooled)

| n_noise | naive_cv | nested_cv | holdout |
|---------|----------|-----------|---------|
| 0       | −0.0049  | −0.0176   | −0.0074 |
| 10      | −0.0045  | −0.0203   | −0.0101 |
| 50      | −0.0082  | −0.0242   | −0.0141 |
| 200     | −0.0104  | −0.0246   | −0.0225 |

More noise → larger negative gap, especially for holdout (smaller test set is noisier).

---

## PR-AUC gaps (observed − true)

PR-AUC tells the opposite story from AUC — naive_cv and holdout are **optimistic** under imbalance.

### By positive rate

| Rate | naive_cv | nested_cv | holdout |
|------|----------|-----------|---------|
| 5%   | +0.0264  | +0.0147   | +0.0632 |
| 25%  | +0.0029  | −0.0133   | +0.0197 |
| 50%  | −0.0030  | −0.0140   | −0.0043 |

At 5% rate: naive_cv overestimates by +0.026; holdout by +0.063. **This is the main finding
the paper should highlight** — PR-AUC is where the classic CV optimism actually appears,
and it is worst under the most severe imbalance.

### By n

| n    | naive_cv | nested_cv | holdout |
|------|----------|-----------|---------|
| 200  | +0.0187  | −0.0048   | +0.0431 |
| 500  | +0.0037  | −0.0073   | +0.0195 |
| 1000 | +0.0028  | −0.0034   | +0.0131 |

Small n amplifies the optimism. Hold-out is worse than CV here because it uses only 30% of
the already-small n for testing.

---

## Other metrics (mean gaps, pooled)

| Metric   | naive_cv | nested_cv | holdout |
|----------|----------|-----------|---------|
| auc      | −0.0070  | −0.0217   | −0.0135 |
| prauc    | +0.0079  | −0.0052   | +0.0243 |
| brier    | +0.0012  | +0.0032   | +0.0050 |
| logloss  | +0.0015  | +0.0103   | +0.0171 |
| f1       | −0.0008  | −0.0058   | −0.0103 |
| acc      | −0.0040  | −0.0059   | −0.0076 |

Brier and log loss: positive gap means observed score is worse than true
(higher = worse for both). Hold-out shows the largest pessimism for probability metrics.
F1 and accuracy mirror the AUC pattern (pessimistic).

---

## XGB vs LR — AUC gap by rate

| Model | Rate | naive_cv gap | holdout gap |
|-------|------|-------------|-------------|
| LR    | 5%   | −0.0217     | −0.0147     |
| LR    | 25%  | −0.0061     | −0.0078     |
| LR    | 50%  | −0.0052     | −0.0116     |
| XGB   | 5%   | +0.0010     | −0.0207     |
| XGB   | 25%  | −0.0052     | −0.0122     |
| XGB   | 50%  | −0.0057     | −0.0152     |

XGB naive_cv at 5% rate is slightly positive (+0.001) while LR is −0.022.
XGB shows slightly less pessimism than LR on naive_cv, which could reflect selection
optimism from tuning partially offsetting the training-size effect.
The difference is small and TabPFN (no tuning) is needed to close the RQ2 story.

---

## What needs correction / attention in the paper

1. **Proposal expected results (hypothesis i):** States "difference significant for XGBoost,
   smallest for LR." The data shows both models are similar in magnitude, and the dominant
   direction for AUC is pessimistic, not optimistic. This hypothesis needs softening.

2. **Framing:** The paper's title "When Do Common Evaluations Deceive?" is still apt,
   but the results section must open by explaining that the deception runs in both directions:
   pessimistic for AUC (training-size effect), optimistic for PR-AUC under imbalance.
   A reader expecting the classic over-optimism story will be confused without this upfront.

3. **Nested CV narrative:** Standard literature frames nested CV as the "honest" correction
   that reduces optimism. Here nested CV is the MOST pessimistic estimator. That is correct
   and explainable (it trains on less data), but the paper must address it head-on or a
   reviewer will flag it as wrong.

4. **PR-AUC under imbalance is the headline.** The +0.063 holdout gap at 5% rate is the
   clearest example of evaluation misleading a practitioner. Lead with this.

5. **RQ2 incomplete:** Cannot answer "does more tuning = more optimism" until TabPFN is run.
   The XGB vs LR difference is there but small, and the direction is mixed across metrics.

6. **paper_requirements.md:** Mark LR + XGB full run as complete (108 × 80, all conditions).
   TabPFN remains the only open item for the simulation arm.
