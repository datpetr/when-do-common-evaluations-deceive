# What the research paper needs

Status: 2026-11-24 (final pass of the draft report, due 2026-12-07). A tick means it exists in `paper/`, in `doc/` or in the results; an empty box means it is still open.

## Robustness (asked at the 14 December meeting, for the final report, 28 December)

Done so far: three weight variants (24 conditions, seeds 0-39), a fitted-LR truth (72 conditions), a real-data check (one reference split per dataset).

### 1. Writing only, no new runs (do first)
- [ ] Open the "Robustness" section (`paper/sections/results.md`) with what is being tested and why: each of our own choices could drive the results
- [x] Add a table for the three weight variants (they are only described in text)
- [x] Add one summary table: finding (tuning inflation, spread, wrong choice, PR-AUC) against check (weights, fitted-LR truth, real data): held / moved
- [ ] Say what moved: LR is truly best more often under the fitted-LR truth; naive CV and hold-out swap order in model choice
- [ ] Say what was not tested: best possible AUC, choice of facts and cut-offs, correlated or discrete noise columns, number of folds, hold-out fraction, size of the XGBoost search

### 2. Uses existing results
- [ ] Spread (share of estimates off by more than 0.05) for the weight variants and the fitted-LR truth; it is a main finding and is not reported for them

### 3. New runs, in this order
- [ ] Lower best possible AUC (`ceiling_auc` 0.75 instead of 0.85): a new `[sensitivity]` entry, same 24 conditions and seeds 0-39. Never varied so far
- [ ] Different facts or cut-offs in the rule, same 24 conditions (cut-offs such as `short_tenure` are a config change; other facts need code)
- [ ] More reference splits for Taiwan credit and Telco
- [ ] Only if time allows: weight variants on all 108 conditions and 80 seeds (days of machine time)

## Methods (generator and design)
- [x] How the data is generated, step by step (`paper/sections/methods.md`, Sections 3.1-3.2)
- [x] Why a hand-written rule and not a fitted logistic regression
- [x] Design of the experiment, factors and levels (`paper/sections/methods.md`, Sections 3.3-3.8)
- [x] Computing environment
- [x] Sensitivity check on the weights of the rule: three variants, 24 conditions, seeds 0-39 (`doc/results/superseded/sensitivity_2026-11-03.md`)
- [x] Robustness check against the archived fitted-LR truth (`doc/results/superseded/robustness_v2_2026-11-01.md`)
- [x] Plasmode simulation is mentioned and cited (Stolte et al., 2025) in `background.md`
- [x] Decide the n=200, 5%-positive cell: the number of positives is fixed at 10 there (2026-11-22, `doc/results/main_results/fixed_count_2026-11-22.md`); the cell was re-run (`data/results/fixedcount_n200_r5_*.csv`) and `scripts/analyze.py` uses it. Paper, figures and deck updated (paper commit `c881519`)
- [x] The sensitivity runs were re-run in the n=200, 5% cell with the fixed count (2026-11-22, `doc/results/side_checks/sensitivity_2026-11-22.md`, `uv run manage.py sensitivity`); paper Section 4.7, validity and the deck updated
- [x] The same-size experiment and the alternative-truth archive were re-run in the n=200, 5% cell with the fixed count (2026-11-22, `doc/results/superseded/same_size_2026-11-22.md`, `doc/results/side_checks/robustness_v2_2026-11-22.md`, `archive/altruth_v2_fixedcount.patch`); no analysis uses the skip rule any more. Paper, deck, transcripts and study guide updated
- [x] Sensitivity and robustness results are in the paper (`results.md`, Section 4.7)

## Results
- [x] Full run of the current design: 108 conditions × 80 replications, for LR, XGBoost and TabPFN (`doc/results/superseded/results_review_2026-10-25.md`)
- [x] Table of mean gaps (observed minus true) by model, estimator and metric, with standard errors
- [x] Regression of the AUC gap on model, n, noise columns, rate and rule (AUC only)
- [x] Spread of the estimation error: SD of the gap and share of estimates that miss by more than 0.05 (`doc/results/superseded/spread_2026-11-06.md`, reproduce with `uv run manage.py spread current`). A single estimate misses by far more than the average bias: 31% to 51% of the n = 200 AUC estimates are off by more than 0.05.
- [x] Spread table in the Results text (Table 11, Figures 5 and 6); not reported separately for the sensitivity variants and for `_v2` (open, optional)
- [x] Same regression for PR-AUC, Brier score and log loss (`doc/results/main_results/regression_other_metrics_2026-11-23.md`, `analyze.py` section 8; paper Section 4.5)
- [x] Paired contrasts with standard errors: naive against nested CV, hold-out against both, model against model (paper Table 7)
- [x] How often the estimator picks the wrong model (RQ4), reported separately for each rule (paper Table 13)
- [x] Figures: gap by n for each model and estimator (`fig_gap`), share of large misses (`fig_misses`), single-estimate spread at n=200 (`fig_spread`), wrong model choice (`fig_choice`), tuning effect (`fig_tuning`)

## Real-data check (RQ5)
- [x] Second, independent real dataset (imbalanced binary): Taiwan credit default, with Telco as a secondary check (`doc/results/real_data/real_credit_2026-11-23.md`, `doc/results/real_data/real_telco_2026-11-23.md`, `uv run manage.py real`)
- [x] Same protocol: 30% reference test set, training draws of 200, 500 and 1000, estimates against the reference score
- [x] State clearly that the reference score is itself noisy (standard error 0.007 credit, 0.011 Telco; Methods and Results, Section 4.8)

## Paper text (two-column draft, `uv run manage.py paper`)
- [x] Abstract, introduction (research questions, contributions), background and related work, data and methods, results, discussion, threats to validity, conclusion, data availability, references (`paper/sections/`)
- [x] Layout and language modelled on the reference paper: two columns, title block, running header, numbered sections, captioned tables, two figures (`uv run manage.py figures`)
- [x] (2026-11-07, checked by hand against regenerated `analyze`/`spread` output and the CSVs; all agree, one 0.1 difference from random tie-breaking in the wrong-choice rate at a 25% rate; scripted generation of the tables still open) Check every number in the paper tables against `doc/results/superseded/results_review_2026-10-25.md`, `doc/results/superseded/spread_2026-11-06.md` and the sensitivity and robustness documents, or generate the paper tables by script, so they cannot drift from the results
- [x] Citations checked by web search on 2026-11-07: Bates et al. (now JASA 119(546):1434-1445, 2024), Stolte et al., Wainer and Cawley, Kapoor and Narayanan, Hollmann et al., Morris et al., Varma and Simon, Saito and Rehmsmeier, Grinsztajn et al. are correct; not searched: Arlot and Celisse, Cawley and Talbot, Chen and Guestrin, Dietterich, Nadeau and Bengio, Raschka
- [x] Repository address in the Data availability section (private repository, available on request; archive DOI to be added with the final report, open)
- [x] Running header: "STAT499 research project · December 2026 – draft"; single author, METU (final author block and affiliation line to be confirmed)
- [x] Title: the subtitle now reads "A Simulation Study and Real-Data Check"
- [x] Real-data check (RQ5) added: RQ5 in the introduction, Methods 3.x, Results 4.8, discussion, validity, conclusion
- [x] Figures for the sensitivity and robustness results (Figure 10), the true AUC by model and noise (Figure 1), the size split (Figure 3), the PR-AUC gap (Figure 8) and the bias of average precision (Figure 9)

## Other
- [x] Editable Word version of the final report, asked for by the instructor: `paper/build/paper.docx` (`uv run manage.py word`, 2026-12-30)
- [x] Update the proposal-level documents to the new generator (2026-12-13: `data_preparation_and_generation.md` rewritten, `simulation_plan.md` marked as superseded)
- [ ] Rotate the TabPFN key (it was shared in a chat)
- [x] Push the local commits (pushed up to 8f1239d on 2026-11-22; later commits are local until pushed)
- [x] (2026-12-13, checked on the Legion: 3.4.1 installed) Give the XGBoost version of the Legion 5 (Ryzen 5 4600H, GTX 1650 Ti), which produced the XGBoost part of `results_new_lrxgb.csv`; add it to Methods 3.8 if it is not 3.4.1- [x] Results manifest with file hashes, coverage, header check, config and environment (`data/results/MANIFEST.md`, regenerate with `uv run manage.py manifest`)
- [x] The machine of every result file is recorded in `data/results/provenance.csv` (MacBook Pro M5, 32 GB; the XGBoost part of `results_new_lrxgb.csv` came from the Legion 5, corrected 2026-11-07) and shown in `MANIFEST.md`. Edit `provenance.csv` if this ever changes, then rerun `uv run manage.py manifest`.

## Same-size experiment (2026-11-07)
- [x] Score the models the estimators actually trained on the truth pool (8 conditions, 20 seeds, 480 replications per model after the 2026-11-22 re-run of the n=200, 5% cell; 434 before); `doc/results/superseded/same_size_2026-11-22.md`, `uv run manage.py decompose`
- [x] Paper: Section 4.3 table `tbl:split`, discussion, validity, conclusion, abstract
- [x] The positive AUC error of the small hold-out (+0.022 at n = 200) was an artefact of the skip rule: after the re-run it is -0.003 (SE 0.004), about zero (`doc/results/superseded/same_size_2026-11-22.md`)
- [x] Split extended to the whole grid (LR and XGBoost seeds 0-19; `doc/results/side_checks/same_size_full_2026-11-24.md`). Open: TabPFN has only seeds 0-2 (memory; 15-60 replications per hour), reported pooled
- [ ] Rerun the main XGBoost grid on the MacBook (optional) to drop the two-machine caveat

## Known issues and TODO (found in the review of 2026-11-03)

1. **Damaged CSV headers.** The three `data/results/sensitivity_*_tabpfn.csv` files had lost the first four column names (`model,estimator,metric,value`). They were repaired by hand on 2026-11-03; the cause is unknown.
   - [x] Find the cause: closed as not determinable (2026-12-13). The files entered git already repaired, so there is no damaged copy to examine; the header checks below guard against a repeat.
   - [x] A header check now exists in `scripts/manifest.py`, which reports a damaged header.
   - [x] `scripts/analyze.py` now fails loudly on a damaged header (missing column names)
2. **Analysis code outside the repository.** The tables of `sensitivity_2026-11-03.md` came from an ad-hoc script that is not in `scripts/`.
   - [x] The spread tables are now reproducible (`uv run manage.py spread current`), and the manifest too.
   - [x] `scripts/sensitivity.py` reproduces the tables of `sensitivity_2026-11-03.md` (`uv run manage.py sensitivity old`) and of the re-run (`uv run manage.py sensitivity`).
3. **The sign of the AUC gap depends on the conditions.** Tuned XGBoost with naive CV is slightly pessimistic over the full grid (-0.0033) but slightly optimistic at n = 200, at a 5% rate and on the small-n, low-rate subset (+0.002 to +0.007).
   - [x] The same breakdown for `_v2`: naive-CV gap of XGBoost +0.0054 at n = 200, -0.0075 at n = 500, -0.0035 at n = 1000 (same sign pattern as the main design; paper Section 4.7)
   - [x] Report AUC gaps by condition (n, rate), not only as grid averages, in the paper (2026-11-15: `results.md` table `tbl:bycond`, `uv run manage.py bycond current`; XGBoost naive CV is +0.025 at n = 200, 5% rate; +0.014 after the 2026-11-22 re-run with the fixed count).
4. **Hypotheses not tested yet** (marked "not tested" in `results_review_2026-10-25.md`):
   - [x] Pooled out-of-fold predictions lower the AUC: tested for plain LR (`uv run manage.py pooled_auc`, `doc/results/mechanisms/pooled_auc_2026-11-24.md`): pooled minus fold-wise AUC -0.0044 (SE 0.0002), -0.007 at n = 200: real but small.
   - [x] Hold-out PR-AUC is optimistic because average precision on very few positives is biased upwards: confirmed (`uv run manage.py ap_bias`, `doc/results/mechanisms/ap_bias_2026-11-24.md`): with a score of AUC 0.78 the AP of a set with 3 or 4 positives is too high by +0.097, as large as the observed +0.100; the AUC shows no bias.
   - [x] Noise columns: the loss in true AUC from 0 to 200 columns shrinks with n (LR 0.075, 0.049, 0.037; XGBoost 0.059, 0.028, 0.015; TabPFN about 0), which agrees with the hypothesis (paper Section 4.1, Figure 1); not tested beyond that.
5. **The sensitivity check is small.** 24 of 108 conditions and 40 of 80 seeds: the standard error of a hold-out gap is about 0.002-0.003, so only differences above about 0.005 mean anything. The variants change weights, not the five ingredients (except `sparse`, which drops two).
   - [ ] Optionally extend to all 108 conditions and 80 seeds, and add a variant with different ingredients or cut-offs.
6. **The noise of the hold-out gap per replication** has not been analysed (standard deviation of the gap by estimator, and how it falls with n). Done since: paper Section 4.4, table `tbl:spread`.
7. **Repository hygiene**
   - [x] `config.toml` is gitignored; `config.example.toml` is in sync (it has `[sensitivity]` and `[figures]`)
   - [ ] The untracked `config.toml.mac-old` is a backup copy and is not committed.

## Final pass of the draft report (2026-11-24)
- [x] Numbers: every decimal in the paper text and tables was matched against the regenerated `analyze`, `spread`, `bycond`, `sensitivity`, `decompose`, `real` and regression outputs (all found; the three pooled PR-AUC values of `tbl:prauc` were recomputed)
- [x] References: Yeh and Lien (2009) and the UCI dataset page added and cited for the Taiwan credit data (checked by web search)
- [x] Abstract shortened to about 300 words
- [x] Read the whole paper once more for style and typographic details (2026-12-13: typo and five wordings fixed, clipped axis label of Figure 2 fixed)
- [ ] Confirm the author block, affiliation line and whether a title page or student ID is required for the draft report
- [x] Archive DOI (Zenodo or similar) for the final report: 10.5281/zenodo.25626401 reserved and in the paper on 2026-12-25; published on 2026-12-26 and the link checked
