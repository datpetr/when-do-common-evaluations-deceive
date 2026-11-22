# Sensitivity check, re-run with a fixed count of 10 positives at n = 200 and 5% (2026-11-22)

Supersedes the tables of `sensitivity_2026-11-03.md` (kept as the record of the skip-rule run). Reproduce with `uv run manage.py sensitivity` (`uv run manage.py sensitivity old` reproduces the 2026-11-03 tables from the original files).

**What changed.** The 2026-11-03 runs skipped samples with fewer than 10 positives, which removed about 45% of the draws at n = 200 and 5% and kept samples with a positive rate above 5% (see `fixed_count_2026-11-22.md`). That cell was re-run on the MacBook for the three variants with the number of positives fixed at 10: `data/results/sensitivity_{equal,reversed,sparse}_n200_r5_{lrxgb,tabpfn}.csv`, 3 rules x 2 noise levels x seeds 0-39 = 240 replications per model and variant (162, 172 and 154 before). `scripts/sensitivity.py` replaces the old rows of that cell with these files. The base design is the main run restricted to the same 24 conditions and seeds 0-39, which already uses its own fixed-count re-run (`fixedcount_n200_r5_*.csv`). The other 18 conditions of each variant, and the variant definitions, are unchanged. Every design now has 960 replications per model (24 conditions x 40 seeds), against 874-892 before. As before, XGBoost of the re-run cell comes from the MacBook and the rest from the Legion (`fixed_count_2026-11-22.md`, check 3).

## Verdict

**The main conclusions hold under all three variants, as before.** The tuning optimism, the ranking of the estimators in model choice and the dominance of TabPFN have the same direction and size in each variant. One result differs from the skip-rule run, and it differs in the base design too: in the n = 200, 5% cell the hold-out AUC gap was mostly optimistic (up to +0.037 for XGBoost in the base design; only the sparse variant of LR and TabPFN was slightly negative) and is now pessimistic (-0.011 to -0.037) for every model and variant. The old sign came from the skip rule, which kept samples with more positives than the 5% target. The PR-AUC gap of the hold-out in that cell fell by about a third to a half (base +0.197 to +0.096; variants +0.158-0.171 to +0.090-0.105, all models pooled).

## Results

Replications per model: base 960, equal 960, reversed 960, sparse 960

### True AUC

| | base | equal | reversed | sparse |
|---|---|---|---|---|
| LR | 0.8011 | 0.8022 | 0.7893 | 0.7980 |
| XGBoost | 0.7945 | 0.7918 | 0.7909 | 0.7982 |
| TabPFN | 0.8230 | 0.8227 | 0.8166 | 0.8245 |

### Share of replications where the model is truly best

| | base | equal | reversed | sparse |
|---|---|---|---|---|
| LR | 8.3% | 9.3% | 4.7% | 4.5% |
| XGBoost | 8.2% | 8.1% | 12.5% | 9.7% |
| TabPFN | 83.4% | 82.6% | 82.8% | 85.8% |

### AUC gap, mean

| | base | equal | reversed | sparse |
|---|---|---|---|---|
| LR, naive CV | -0.0036 | -0.0021 | +0.0013 | -0.0042 |
| LR, nested CV | -0.0297 | -0.0274 | -0.0245 | -0.0305 |
| LR, hold-out | -0.0115 | -0.0104 | -0.0099 | -0.0148 |
| XGBoost, naive CV | -0.0006 | +0.0046 | +0.0065 | -0.0003 |
| XGBoost, nested CV | -0.0213 | -0.0149 | -0.0140 | -0.0198 |
| XGBoost, hold-out | -0.0165 | -0.0123 | -0.0131 | -0.0169 |
| TabPFN, naive = nested CV | -0.0192 | -0.0157 | -0.0108 | -0.0167 |
| TabPFN, hold-out | -0.0124 | -0.0098 | -0.0071 | -0.0136 |

### Share of replications that underestimate AUC (%)

| | base | equal | reversed | sparse |
|---|---|---|---|---|
| LR, naive CV | 55 | 51 | 48 | 53 |
| LR, nested CV | 72 | 70 | 66 | 73 |
| LR, hold-out | 54 | 53 | 51 | 56 |
| XGB, naive CV | 52 | 47 | 48 | 55 |
| XGB, nested CV | 65 | 60 | 61 | 67 |
| XGB, hold-out | 55 | 53 | 56 | 56 |
| TabPFN, naive CV | 64 | 60 | 61 | 65 |
| TabPFN, nested CV | 64 | 60 | 61 | 65 |
| TabPFN, hold-out | 54 | 51 | 51 | 54 |

### Selection optimism (naive CV minus nested CV)

| | base | equal | reversed | sparse |
|---|---|---|---|---|
| AUC, LR | +0.0260 | +0.0253 | +0.0257 | +0.0263 |
| AUC, XGBoost | +0.0207 | +0.0196 | +0.0205 | +0.0196 |
| PR-AUC, LR | +0.0228 | +0.0200 | +0.0175 | +0.0207 |
| PR-AUC, XGBoost | +0.0120 | +0.0124 | +0.0111 | +0.0118 |

### Best of three is not the true best (%)

| | base | equal | reversed | sparse |
|---|---|---|---|---|
| naive CV | 50.0 | 49.6 | 51.9 | 47.8 |
| nested CV | 35.1 | 35.0 | 37.2 | 31.3 |
| hold-out | 43.9 | 42.7 | 43.6 | 40.8 |

### PR-AUC gap, hold-out (all models)

| | base | equal | reversed | sparse |
|---|---|---|---|---|
| all conditions | +0.0395 | +0.0435 | +0.0396 | +0.0372 |
| 5% positives | +0.0635 | +0.0696 | +0.0626 | +0.0633 |
| 25% positives | +0.0155 | +0.0173 | +0.0166 | +0.0111 |
| 5% positives, n = 200 | +0.0959 | +0.1049 | +0.0976 | +0.0901 |
| 5% positives, n = 1000 | +0.0311 | +0.0343 | +0.0276 | +0.0365 |

### Hold-out AUC gap in the n = 200, 5% cell by model

| | base | equal | reversed | sparse |
|---|---|---|---|---|
| LR | -0.0164 | -0.0156 | -0.0189 | -0.0298 |
| XGBoost | -0.0292 | -0.0205 | -0.0285 | -0.0331 |
| TabPFN | -0.0298 | -0.0271 | -0.0107 | -0.0371 |


## What changed against 2026-11-03

- The tuning effect (naive minus nested AUC) rose from +0.015-0.019 to +0.025-0.026 for LR and +0.020-0.021 for XGBoost, in the base design as well (+0.0166 to +0.0260 for LR, +0.0169 to +0.0207 for XGBoost). The tuning effect is largest at n = 200 and low rates, and the skipped draws removed the hardest samples of that cell. The variants agree with the base within 0.001 (LR) and 0.001 (XGBoost).
- The wrong-choice rates went up by 0 to 4 points for naive CV, by -1 to +3 for nested CV and by 1 to 3 for the hold-out (nested CV 31-37%, hold-out 41-44%, naive CV 48-52%); their order is unchanged: nested CV is wrong least often, naive CV most often, in every design.
- Hold-out PR-AUC at 5% positives: base +0.064, variants +0.063 to +0.070 (before +0.097 and +0.082 to +0.089).
- XGBoost with naive CV: AUC gap -0.001 to +0.007 (before +0.002 to +0.007), still the one cell of the table whose sign depends on the variant.
- The share of replications where TabPFN is truly best is 83-86% (before 82-86%); XGBoost reaches 12.5% under `reversed` (13.6% before).

## Caveats

1. **Small and noisy.** 24 conditions and 40 seeds: the standard error of a hold-out gap is about 0.002-0.003 (about 0.006-0.010 in the n = 200, 5% cell alone, 240 replications), so differences below about 0.005 between variants should not be interpreted.
2. **The sign of the AUC gap depends on the conditions.** Same as 2026-11-03: tuned XGBoost with naive CV is near zero or optimistic on this small-n, low-rate subset and pessimistic over the full grid.
3. **The variants change weights, not the ingredients,** except `sparse`.
4. **XGBoost comes from two machines** (re-run cell: MacBook; other cells: Legion), without a systematic difference on the 24 seed pairs checked.
5. The same-size experiment (74 replications in the cell) and the alternative-truth archive (344) still use the skip rule.
