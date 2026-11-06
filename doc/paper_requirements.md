# What the research paper needs

Status: 2026-11-06. A tick means it exists in `paper/`, in `doc/` or in the results; an empty box means it is still open.

## Methods (generator and design)
- [x] How the data is generated, step by step (`paper/sections/methods/generator.md`)
- [x] Why a hand-written rule and not a fitted logistic regression
- [x] Design of the experiment, factors and levels (`paper/sections/methods/design.md`)
- [x] Computing environment
- [x] Sensitivity check on the weights of the rule: three variants, 24 conditions, seeds 0-39 (`doc/sensitivity_2026-11-03.md`)
- [x] Robustness check against the archived fitted-LR truth (`doc/robustness_v2_2026-11-01.md`)
- [ ] Cite plasmode simulation in `generator.md` (the reference Stolte et al., 2025 is already in `references.md`)
- [ ] Decide the n=200, 5%-positive cell (about 55% of replications are kept, and the kept rate is about 6.2%)
- [ ] Move the sensitivity and robustness results into the Methods/Results text of the paper, not only `doc/`

## Results
- [x] Full run of the current design: 108 conditions × 80 replications, for LR, XGBoost and TabPFN (`doc/results_review_2026-10-25.md`)
- [x] Table of mean gaps (observed minus true) by model, estimator and metric, with standard errors
- [x] Regression of the AUC gap on model, n, noise columns, rate and rule (AUC only)
- [x] Spread of the estimation error: SD of the gap and share of estimates that miss by more than 0.05 (`doc/spread_2026-11-06.md`, reproduce with `uv run manage.py spread current`). A single estimate misses by far more than the average bias: 31% to 51% of the n = 200 AUC estimates are off by more than 0.05.
- [ ] Put the spread table in the Results text, and report it for the sensitivity variants and for `_v2`
- [ ] Same regression for PR-AUC, Brier score and log loss
- [ ] Paired contrasts with standard errors: nested CV against CV tuned on its own folds (done as selection optimism), CV against hold-out, model against model
- [ ] How often the estimator picks the wrong model (RQ4), reported separately for each rule
- [ ] Figures: gap by n and rate for each model and estimator

## Real-data check (RQ5)
- [ ] Second, independent real dataset (imbalanced binary): Taiwan credit default is prepared in `data/credit/`; keep Telco as a secondary check
- [ ] Same protocol: 30% reference test set, training draws of 200, 500 and 1000, estimates against the reference score
- [ ] State clearly that the reference score is itself noisy (standard error about 0.01 in AUC)

## Introduction and discussion
- [ ] Introduction using the proposal text and the references already listed
- [ ] Discussion: what the gaps mean in practice, limits of a simulation, what the real data adds
- [ ] Abstract

## Other
- [ ] Update the proposal-level documents (`doc/simulation_plan.md`, `doc/data_preparation_and_generation.md`) to the new generator
- [ ] Rotate the TabPFN key (it was shared in a chat)
- [x] Results manifest with file hashes, coverage, header check, config and environment (`data/results/MANIFEST.md`, regenerate with `uv run manage.py manifest`)
- [x] The machine of every result file is recorded in `data/results/provenance.csv` (all 13 files: MacBook Pro M5, 32 GB, as stated by the author on 2026-11-06) and shown in `MANIFEST.md`. Edit `provenance.csv` if this ever changes, then rerun `uv run manage.py manifest`.

## Known issues and TODO (found in the review of 2026-11-03)

1. **Damaged CSV headers.** The three `data/results/sensitivity_*_tabpfn.csv` files had lost the first four column names (`model,estimator,metric,value`). They were repaired by hand on 2026-11-03; the cause is unknown.
   - [ ] Find the cause (how the files were copied or merged between machines, or an interrupted append).
   - [x] A header check now exists in `scripts/manifest.py`, which reports a damaged header.
   - [ ] Make `scripts/analyze.py` fail loudly on a damaged header as well, when it loads the files.
2. **Analysis code outside the repository.** The tables of `sensitivity_2026-11-03.md` came from an ad-hoc script that is not in `scripts/`.
   - [x] The spread tables are now reproducible (`uv run manage.py spread current`), and the manifest too.
   - [ ] Add a `sensitivity` mode to `scripts/analyze.py`, so the tables of `sensitivity_2026-11-03.md` can be reproduced with `uv run manage.py analyze ...`.
3. **The sign of the AUC gap depends on the conditions.** Tuned XGBoost with naive CV is slightly pessimistic over the full grid (-0.0035) but slightly optimistic at n = 200, at a 5% rate and on the small-n, low-rate subset (+0.002 to +0.007).
   - [ ] Check the same breakdown for the archived `_v2` results.
   - [ ] Report AUC gaps by condition (n, rate), not only as grid averages, in the paper.
4. **Hypotheses not tested yet** (marked "not tested" in `results_review_2026-10-25.md`):
   - [ ] CV is more pessimistic than the hold-out because pooled out-of-fold predictions mix five fold models (needs per-fold AUCs, which are not stored).
   - [ ] Hold-out PR-AUC is optimistic because average precision on very few positives is biased upwards.
   - [ ] Noise columns deepen the pessimism because the models need more data to ignore them.
5. **The sensitivity check is small.** 24 of 108 conditions and 40 of 80 seeds: the standard error of a hold-out gap is about 0.002-0.003, so only differences above about 0.005 mean anything. The variants change weights, not the five ingredients (except `sparse`, which drops two).
   - [ ] Optionally extend to all 108 conditions and 80 seeds, and add a variant with different ingredients or cut-offs.
6. **The noise of the hold-out gap per replication** has not been analysed (standard deviation of the gap by estimator, and how it falls with n).
7. **Repository hygiene**
   - [ ] `config.toml` is gitignored; keep `config.example.toml` in sync (it now has a `[sensitivity]` section).
   - [ ] The untracked `config.toml.mac-old` is a backup copy and is not committed.
