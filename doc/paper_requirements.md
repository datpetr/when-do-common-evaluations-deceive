# What the research paper needs

Status: 2026-11-07. A tick means it exists in `paper/`, in `doc/` or in the results; an empty box means it is still open.

## Methods (generator and design)
- [x] How the data is generated, step by step (`paper/sections/methods.md`, Sections 3.1-3.2)
- [x] Why a hand-written rule and not a fitted logistic regression
- [x] Design of the experiment, factors and levels (`paper/sections/methods.md`, Sections 3.3-3.8)
- [x] Computing environment
- [x] Sensitivity check on the weights of the rule: three variants, 24 conditions, seeds 0-39 (`doc/sensitivity_2026-11-03.md`)
- [x] Robustness check against the archived fitted-LR truth (`doc/robustness_v2_2026-11-01.md`)
- [x] Plasmode simulation is mentioned and cited (Stolte et al., 2025) in `background.md`
- [x] Decide the n=200, 5%-positive cell: the number of positives is fixed at 10 there (2026-11-22, `doc/fixed_count_2026-11-22.md`); the cell was re-run (`data/results/fixedcount_n200_r5_*.csv`) and `scripts/analyze.py` uses it. Paper, figures and deck updated (paper commit `c881519`)
- [x] The sensitivity runs were re-run in the n=200, 5% cell with the fixed count (2026-11-22, `doc/sensitivity_2026-11-22.md`, `uv run manage.py sensitivity`); paper Section 4.7, validity and the deck updated
- [x] The same-size experiment and the alternative-truth archive were re-run in the n=200, 5% cell with the fixed count (2026-11-22, `doc/same_size_2026-11-22.md`, `doc/robustness_v2_2026-11-22.md`, `archive/altruth_v2_fixedcount.patch`); no analysis uses the skip rule any more. Paper, deck, transcripts and study guide updated
- [x] Sensitivity and robustness results are in the paper (`results.md`, Section 4.7)

## Results
- [x] Full run of the current design: 108 conditions × 80 replications, for LR, XGBoost and TabPFN (`doc/results_review_2026-10-25.md`)
- [x] Table of mean gaps (observed minus true) by model, estimator and metric, with standard errors
- [x] Regression of the AUC gap on model, n, noise columns, rate and rule (AUC only)
- [x] Spread of the estimation error: SD of the gap and share of estimates that miss by more than 0.05 (`doc/spread_2026-11-06.md`, reproduce with `uv run manage.py spread current`). A single estimate misses by far more than the average bias: 31% to 51% of the n = 200 AUC estimates are off by more than 0.05.
- [ ] Put the spread table in the Results text, and report it for the sensitivity variants and for `_v2`
- [x] Same regression for PR-AUC, Brier score and log loss (`doc/regression_other_metrics_2026-11-23.md`, `analyze.py` section 8; paper Section 4.5)
- [ ] Paired contrasts with standard errors: nested CV against CV tuned on its own folds (done as selection optimism), CV against hold-out, model against model
- [ ] How often the estimator picks the wrong model (RQ4), reported separately for each rule
- [x] Figures: gap by n for each model and estimator (`fig_gap`), share of large misses (`fig_misses`), single-estimate spread at n=200 (`fig_spread`), wrong model choice (`fig_choice`), tuning effect (`fig_tuning`)

## Real-data check (RQ5)
- [x] Second, independent real dataset (imbalanced binary): Taiwan credit default, with Telco as a secondary check (`doc/real_credit_2026-11-23.md`, `doc/real_telco_2026-11-23.md`, `uv run manage.py real`)
- [x] Same protocol: 30% reference test set, training draws of 200, 500 and 1000, estimates against the reference score
- [x] State clearly that the reference score is itself noisy (standard error 0.007 credit, 0.011 Telco; Methods and Results, Section 4.8)

## Paper text (two-column draft, `uv run manage.py paper`)
- [x] Abstract, introduction (research questions, contributions), background and related work, data and methods, results, discussion, threats to validity, conclusion, data availability, references (`paper/sections/`)
- [x] Layout and language modelled on the reference paper: two columns, title block, running header, numbered sections, captioned tables, two figures (`uv run manage.py figures`)
- [x] (2026-11-07, checked by hand against regenerated `analyze`/`spread` output and the CSVs; all agree, one 0.1 difference from random tie-breaking in the wrong-choice rate at a 25% rate; scripted generation of the tables still open) Check every number in the paper tables against `doc/results_review_2026-10-25.md`, `doc/spread_2026-11-06.md` and the sensitivity and robustness documents, or generate the paper tables by script, so they cannot drift from the results
- [x] Citations checked by web search on 2026-11-07: Bates et al. (now JASA 119(546):1434-1445, 2024), Stolte et al., Wainer and Cawley, Kapoor and Narayanan, Hollmann et al., Morris et al., Varma and Simon, Saito and Rehmsmeier, Grinsztajn et al. are correct; not searched: Arlot and Celisse, Cawley and Talbot, Chen and Guestrin, Dietterich, Nadeau and Bengio, Raschka
- [ ] Fill in the repository address and archive DOI in the Data availability section
- [ ] Decide the running header text, author list and affiliation (currently a single author, METU, "STAT499 research project, November 2026, draft")
- [x] Title: the subtitle now reads "A Simulation Study and Real-Data Check"
- [x] Real-data check (RQ5) added: RQ5 in the introduction, Methods 3.x, Results 4.8, discussion, validity, conclusion
- [ ] Figures for the sensitivity and robustness results, and a figure of the true AUC by model

## Other
- [ ] Update the proposal-level documents (`doc/simulation_plan.md`, `doc/data_preparation_and_generation.md`) to the new generator
- [ ] Rotate the TabPFN key (it was shared in a chat)
- [x] Push the local commits (pushed up to 8f1239d on 2026-11-22; later commits are local until pushed)
- [ ] Give the XGBoost version of the Legion 5 (Ryzen 5 4600H, GTX 1650 Ti), which produced the XGBoost part of `results_new_lrxgb.csv`; add it to Methods 3.8 if it is not 3.4.1
- [x] Results manifest with file hashes, coverage, header check, config and environment (`data/results/MANIFEST.md`, regenerate with `uv run manage.py manifest`)
- [x] The machine of every result file is recorded in `data/results/provenance.csv` (MacBook Pro M5, 32 GB; the XGBoost part of `results_new_lrxgb.csv` came from the Legion 5, corrected 2026-11-07) and shown in `MANIFEST.md`. Edit `provenance.csv` if this ever changes, then rerun `uv run manage.py manifest`.

## Same-size experiment (2026-11-07)
- [x] Score the models the estimators actually trained on the truth pool (8 conditions, 20 seeds, 480 replications per model after the 2026-11-22 re-run of the n=200, 5% cell; 434 before); `doc/same_size_2026-11-22.md`, `uv run manage.py decompose`
- [x] Paper: Section 4.3 table `tbl:split`, discussion, validity, conclusion, abstract
- [x] The positive AUC error of the small hold-out (+0.022 at n = 200) was an artefact of the skip rule: after the re-run it is -0.003 (SE 0.004), about zero (`doc/same_size_2026-11-22.md`)
- [x] Split extended to the whole grid (LR and XGBoost seeds 0-19; `doc/same_size_full_2026-11-24.md`). Open: TabPFN has only seeds 0-2 (memory; 15-60 replications per hour), reported pooled
- [ ] Rerun the main XGBoost grid on the MacBook (optional) to drop the two-machine caveat

## Known issues and TODO (found in the review of 2026-11-03)

1. **Damaged CSV headers.** The three `data/results/sensitivity_*_tabpfn.csv` files had lost the first four column names (`model,estimator,metric,value`). They were repaired by hand on 2026-11-03; the cause is unknown.
   - [ ] Find the cause (how the files were copied or merged between machines, or an interrupted append).
   - [x] A header check now exists in `scripts/manifest.py`, which reports a damaged header.
   - [ ] Make `scripts/analyze.py` fail loudly on a damaged header as well, when it loads the files.
2. **Analysis code outside the repository.** The tables of `sensitivity_2026-11-03.md` came from an ad-hoc script that is not in `scripts/`.
   - [x] The spread tables are now reproducible (`uv run manage.py spread current`), and the manifest too.
   - [x] `scripts/sensitivity.py` reproduces the tables of `sensitivity_2026-11-03.md` (`uv run manage.py sensitivity old`) and of the re-run (`uv run manage.py sensitivity`).
3. **The sign of the AUC gap depends on the conditions.** Tuned XGBoost with naive CV is slightly pessimistic over the full grid (-0.0033) but slightly optimistic at n = 200, at a 5% rate and on the small-n, low-rate subset (+0.002 to +0.007).
   - [ ] Check the same breakdown for the archived `_v2` results.
   - [x] Report AUC gaps by condition (n, rate), not only as grid averages, in the paper (2026-11-15: `results.md` table `tbl:bycond`, `uv run manage.py bycond current`; XGBoost naive CV is +0.025 at n = 200, 5% rate; +0.014 after the 2026-11-22 re-run with the fixed count).
4. **Hypotheses not tested yet** (marked "not tested" in `results_review_2026-10-25.md`):
   - [x] CV is more pessimistic than the hold-out because pooled out-of-fold predictions mix five fold models: no evidence in the whole-grid same-size run (naive-CV estimator error of LR -0.001, of TabPFN -0.002 on 3 seeds); not separately tested with per-fold AUCs.
   - [ ] Hold-out PR-AUC is optimistic because average precision on very few positives is biased upwards.
   - [ ] Noise columns deepen the pessimism because the models need more data to ignore them.
5. **The sensitivity check is small.** 24 of 108 conditions and 40 of 80 seeds: the standard error of a hold-out gap is about 0.002-0.003, so only differences above about 0.005 mean anything. The variants change weights, not the five ingredients (except `sparse`, which drops two).
   - [ ] Optionally extend to all 108 conditions and 80 seeds, and add a variant with different ingredients or cut-offs.
6. **The noise of the hold-out gap per replication** has not been analysed (standard deviation of the gap by estimator, and how it falls with n).
7. **Repository hygiene**
   - [ ] `config.toml` is gitignored; keep `config.example.toml` in sync (it now has a `[sensitivity]` section).
   - [ ] The untracked `config.toml.mac-old` is a backup copy and is not committed.
