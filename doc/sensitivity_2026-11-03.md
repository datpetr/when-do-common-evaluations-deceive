# Sensitivity check: do the conclusions depend on the weights of the churn rule? (2026-11-03)

> **Superseded on 2026-11-22 by `sensitivity_2026-11-22.md`** (the n = 200, 5% cell re-run with a fixed count of 10 positives). This file records the skip-rule run; its tables are reproduced by `uv run manage.py sensitivity old`.

**Question.** The true churn rule is hand-written: its weights and cut-offs are our own choices. Do the main conclusions change if the weights change?

**Setup**

- **Variants** (defined in `config.toml`, section `[sensitivity]`, run with `grid.py --variant NAME`). Each overrides some `[truth]` values and is recalibrated to the same positive rates and the same best possible AUC (0.85):
  - `equal`: all five weights and the interaction weight set to 1.0, `leaf_scores = [1.5, 1.0, 0.5, 0.5]`.
  - `reversed`: the importance order is reversed (`w_contract = 0.3`, `w_tenure = 0.4`, `w_fiber = 0.5`, `w_nosupport = 0.8`, `w_charges = 1.0`), `leaf_scores = [2.0, 0.5, 0.0, 1.0]`.
  - `sparse`: `w_nosupport = 0` and `w_charges = 0` (three ingredients instead of five), `leaf_scores = [2.0, 1.0, 1.0, 0.5]`.
- **Grid:** a subset of the main design: 3 rules × 2 rates (5%, 25%) × 2 n (200, 1000) × 2 noise levels (0, 50) = 24 conditions, seeds 0–39. Kept replications: 882 (`equal`), 892 (`reversed`), 874 (`sparse`), the same for LR+XGB and TabPFN.
- **Baseline ("base"):** the main design (`results_new_*`) restricted to the same 24 conditions and seeds 0–39 (878 replications).
- **Files:** `data/results/sensitivity_{equal,reversed,sparse}_{lrxgb,tabpfn}.csv`. The header of the three TabPFN files was missing its first four column names (`model,estimator,metric,value`); it was repaired on 2026-11-03, and the originals were kept outside the repository.
- Gap = observed minus true, as in `results_review_2026-10-25.md`. The tables were first produced with an ad-hoc script; `scripts/sensitivity.py` now reproduces them (`uv run manage.py sensitivity old`, differences of 0.1-0.3 points in the hold-out wrong-choice rate from tie handling).

## Verdict

**The main conclusions hold under all three variants.** Every finding below has the same direction and a similar size in each variant. The conclusions about the gaps do not depend on the particular weights, within the range tested here.

## Results

### True performance

| True AUC | base | equal | reversed | sparse |
|---|---|---|---|---|
| LR | 0.8080 | 0.8079 | 0.7943 | 0.8040 |
| XGBoost | 0.8051 | 0.8020 | 0.7989 | 0.8060 |
| TabPFN | 0.8294 | 0.8279 | 0.8205 | 0.8298 |

| Share of replications where the model is truly best | base | equal | reversed | sparse |
|---|---|---|---|---|
| LR | 6.5% | 7.7% | 4.1% | 4.6% |
| XGBoost | 8.3% | 8.0% | 13.6% | 9.3% |
| TabPFN | 85.2% | 84.2% | 82.3% | 86.2% |

TabPFN is clearly the best model in every variant. `reversed` is the hardest variant (lowest true AUCs) and gives XGBoost its best showing.

### AUC gap (observed minus true), mean

| Model, estimator | base | equal | reversed | sparse |
|---|---|---|---|---|
| LR, naive CV | −0.0113 | −0.0103 | −0.0091 | −0.0136 |
| LR, nested CV | −0.0279 | −0.0287 | −0.0255 | −0.0307 |
| LR, hold-out | −0.0033 | −0.0055 | −0.0037 | −0.0091 |
| XGBoost, naive CV | +0.0026 | +0.0058 | +0.0067 | +0.0016 |
| XGBoost, nested CV | −0.0143 | −0.0095 | −0.0094 | −0.0150 |
| XGBoost, hold-out | −0.0035 | −0.0039 | −0.0047 | −0.0058 |
| TabPFN, naive = nested CV | −0.0119 | −0.0092 | −0.0088 | −0.0134 |
| TabPFN, hold-out | +0.0006 | +0.0003 | −0.0005 | −0.0056 |

Share of replications that underestimate AUC: nested CV 58–74% (LR 67–74%, XGBoost 58–65%, TabPFN 59–65%); naive CV 46–65% (XGBoost 46–54%); hold-out 49–55%.

### Selection optimism (naive CV minus nested CV)

| | base | equal | reversed | sparse |
|---|---|---|---|---|
| AUC, LR | +0.0166 | +0.0185 | +0.0163 | +0.0171 |
| AUC, XGBoost | +0.0169 | +0.0153 | +0.0161 | +0.0167 |
| PR-AUC, LR | +0.0190 | +0.0185 | +0.0155 | +0.0193 |
| PR-AUC, XGBoost | +0.0113 | +0.0121 | +0.0112 | +0.0125 |

TabPFN has no tuning, so its selection optimism is 0. For LR and XGBoost it is about +0.015 to +0.019 in AUC in every variant.

### Choosing the wrong model (observed best of 3, by AUC, is not the true best)

| Estimator | base | equal | reversed | sparse |
|---|---|---|---|---|
| naive CV | 46.4% | 47.4% | 51.8% | 44.2% |
| hold-out | 40.9% | 40.7% | 42.5% | 39.2% |
| nested CV | **32.3%** | **32.7%** | **38.0%** | **30.0%** |

Nested CV is wrong least often in every variant, and naive CV most often. These rates are higher than in the full grid (nested CV 23%, naive CV 37%), because the subset contains more small-n and low-rate cells.

### PR-AUC gap, hold-out

| | base | equal | reversed | sparse |
|---|---|---|---|---|
| all conditions | +0.052 | +0.050 | +0.047 | +0.046 |
| 5% positives | +0.097 | +0.089 | +0.082 | +0.089 |
| 25% positives | +0.016 | +0.017 | +0.017 | +0.011 |
| 5% positives, n = 200 | +0.197 | +0.171 | +0.158 | +0.171 |
| 5% positives, n = 1000 | +0.031 | +0.034 | +0.028 | +0.037 |

The hold-out PR-AUC is optimistic mostly at low rates and small n in all variants. The naive-CV PR-AUC gap at 5% positives is +0.031 to +0.035 in all four designs.

## Caveats

1. **The subset is small and noisy.** With 24 conditions and 40 seeds, the standard error of a hold-out gap is about 0.002–0.003. For the same cells, the TabPFN hold-out AUC gap is +0.0006 on seeds 0–39 and −0.0070 on seeds 40–79, so differences below about 0.005 between variants should not be interpreted.
2. **The sign of the AUC gap depends on the conditions.** Over the full grid, XGBoost with naive CV is slightly pessimistic (−0.0035). On this subset (more small-n and low-rate cells), it is slightly optimistic in all four designs (+0.002 to +0.007). The statement "AUC gaps are mostly pessimistic" holds on average, but not for tuned XGBoost with naive CV at small n and low rates. The hold-out behaves similarly in the n = 200, 5% cell, where the TabPFN hold-out AUC gap is positive (+0.013 with no noise columns, in the main design).
3. **The variants change weights, not the ingredients,** except `sparse`, which removes two of five. A truth built from different columns or different cut-offs is not tested here.
4. **The base design is unaffected by the code change** that introduced variants: the new `truth` argument of `Generator` defaults to the old configuration, and the added assertion only checks that the target rate and ceiling AUC are reached.
