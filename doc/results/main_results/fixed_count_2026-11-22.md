# Fixed number of positives at n = 200 and 5% (2026-11-22)

## Problem
At n = 200 and a 5% positive rate a random sample has 10.2 positives on average (SD 3.1). Five-fold CV needs about 2 positives per fold, so the design skipped samples with fewer than 10 positives (`min_pos`). That removed 44% of the draws and kept only samples averaging 12.4 positives (6.2%). The positive rate of the analysed samples was therefore about 1.1 points above the 5% target, because the sample was selected on its outcome. The true PR-AUC is computed at the population rate, while the observed PR-AUC is computed at the sample rate, so PR-AUC gaps in this cell were inflated.

## Why not the alternatives
- Recalibrating the base rate cannot help: the mean of a count truncated at 10 is always above 10, so no truncated design can average exactly 10 positives.
- A lower floor (5) or fewer folds for small counts would change the estimator in about 43% of the replications of this cell.
- Keeping the skip rule and filling up to 80 replications would reduce the noise but not the bias.

## Rule (one rule for all 108 conditions)
The number of positives is random. If a random draw would fall below `min_pos` (10) in more than `max_skip` (1%) of the cases, it is fixed at its expected value, round(n x rate), by redrawing on the same random stream until the count is hit. Only n = 200 at 5% qualifies (P(count < 10) = 0.45; the next cell, n = 500 at 5%, has 0.0002). Implemented in `Generator.fixed_count` and `Generator.draw(n_pos=...)` (`src/2_simulation/sim.py`), called from `run_one` (`src/2_simulation/run.py`). The first attempt of a seed is the plain draw, so a seed whose plain draw already had 10 positives returns the same sample as before.

## Checks
1. **Other cells unchanged:** `fixed_count` returns None there; the draws are identical to the old code (checked on several seeds in all 8 other cell types).
2. **Cell:** all 240 draws (3 rules x 80 seeds) have exactly 10 positives (mean rate 5.0%); 24 seeds already had 10 positives and give identical samples; 105 previously skipped seeds now run.
3. **Reproduction of the old numbers on those 24 seed pairs (96 replications per model):** LR and TabPFN identical on every value. XGBoost differs on every replication because the old XGBoost results came from the Legion and the new ones from the MacBook. The differences are not systematic: mean AUC differences between -0.005 and +0.001 (SE 0.002 to 0.008), median absolute difference 0.010, 90th percentile 0.064, maximum 0.456.
4. **Fixing the count does not bias the gaps elsewhere:** in the 8 cells with random counts, the mean gap of samples near the mean count differs from the mean gap of all samples by less than 0.005 (AUC; all 95% intervals include 0) and by -0.003 to +0.005 (PR-AUC; one cell, n = 200 at 25%, +0.013). Within the old kept samples of the problem cell, the PR-AUC gap rose by 0.012 to 0.014 per extra positive, the AUC gap by 0.003 to 0.004 (not significant).

## Result (all replications re-run into `data/results/fixedcount_n200_r5_*.csv`, 960 per model; `scripts/analyze.py` `RERUN` replaces the old rows of the cell)
| | before | after |
|---|---|---|
| PR-AUC gap at n = 200, 5%, all models: naive / nested / hold-out | +0.068 / +0.057 / +0.151 | +0.036 / +0.023 / +0.100 |
| True AUC at n = 200 (all rates): LR / XGBoost / TabPFN | 0.785 / 0.781 / 0.818 | 0.775 / 0.765 / 0.807 |
| Tuning effect, naive minus nested AUC: LR / XGBoost | +0.0144 / +0.0150 | +0.0181 / +0.0172 |
| Best of three is not the true best: naive / hold-out / nested | 36.9 / 34.1 / 23.4% | 38.9 / 35.7 / 25.3% |
| AUC estimates more than 0.05 off at n = 200: naive / nested / hold-out | 31 / 35 / 51% | 36 / 40 / 56% |
| SD of the AUC gap at n = 200: naive / nested / hold-out | 0.060 / 0.061 / 0.088 | 0.072 / 0.074 / 0.102 |

Conclusions are unchanged. The PR-AUC claim for n = 200 at 5% is about a third smaller, and the selection caveat in the paper can be dropped.

## Still open
- Paper text and tables, the two figures, the deck, transcripts and cheat sheets use the old numbers.
- The sensitivity runs (162, 172 and 154 replications per model in this cell), the same-size experiment (74) and the alternative-truth archive (344) were generated with the skip rule. Re-run them or state it.
- XGBoost: the new cell comes from the MacBook, the other 107 conditions from the Legion (see check 3).
