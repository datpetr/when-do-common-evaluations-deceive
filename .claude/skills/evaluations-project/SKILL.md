---
name: evaluations-project
description: Use when doing any work in this repository (STAT499, "When Do Common Evaluations Deceive?"), such as editing the paper, rerunning a simulation or analysis script, changing a table, figure or number, preparing the submission or a talk, or using git here.
---

# STAT499 project rules (performance estimation study)

Petr owns the project. Every assistant (Claude Code, Codex) follows this file. If a rule here conflicts with what you were asked, say so before acting. A change of method or scope is Petr's decision.

The study is complete and the paper is being revised for the final report. Change as little as possible.

## 0. Before you do anything

1. `git pull`.
2. Read `doc/README.md` (map of the files), `doc/planning/paper_requirements.md` (checklist: what is done and open) and the `doc/results/` file of the topic you touch.
3. Tell Petr in a few lines what exists, what is open and what you will touch.
4. At the end: tick or add items in `doc/planning/paper_requirements.md`, commit and push (section 6).

## 1. Where every file goes

| What | Where | Rule |
|---|---|---|
| Raw and cleaned data | `data/telco/`, `data/credit/` | `raw.csv` is never edited. |
| Data preparation | `src/1_preprocessing/` | |
| Simulation code | `src/2_simulation/` | `grid.py` runs the grid. |
| Analysis, figure and build commands | `scripts/<name>.py` with `DESCRIPTION` and `run(args)` | Run with `uv run manage.py <name>`. |
| Current results | `data/results/*.csv` | Written by the grid only; never edit by hand. |
| Earlier designs | `data/results/archive/` | Never pool with current results. |
| Who produced each result file | `data/results/provenance.csv` | Kept by hand, then `uv run manage.py manifest`. |
| Written results | `doc/results/{main_results,side_checks,mechanisms,real_data}/` | Date in the file name. |
| Old results | `doc/results/superseded/` | **Do not quote numbers from here.** |
| Paper text | `paper/sections/*.md`, order and title block in `paper/structure.md` | Edit here, then rebuild. |
| Paper figures | `paper/figures/` | Written by `scripts/figures.py`; `fig_apbias.pdf` by `scripts/ap_bias.py`, so running it changes a tracked file. |
| Built paper | `paper/build/` | Written by `manage.py paper`; never edit. |
| Submission bundle | `paper/submission/` | Written by `manage.py submit`, which deletes the folder first. |
| Talks and meeting notes | `doc/presentation/<date>_<name>/` | |
| Progress reports | `doc/reports/` | Handed in; do not rewrite. |
| Settings | `config.example.toml` (tracked), `config.toml` (local, ignored) | A new or changed setting goes in both. |

Do not create new top-level folders. Do not commit `.venv`, `__pycache__`, `config.toml`, `config.toml.mac-old` or any token.

## 2. Rules for the analysis

- **Current design only.** The hand-written churn rules in `results_new_*.csv`. The cell n = 200, 5% positives is replaced by `fixedcount_n200_r5_*.csv` (10 positives fixed); `analyze.load()` does this, so load results through it.
- **Standard errors are clustered by seed** (runs with one seed share customers).
- **Never overwrite or append to current results by accident.** `grid.py` appends to its `--out` file; give every trial or variant run its own `--out`. Ask Petr before a long run.
- **TabPFN** runs only with `TABPFN_TOKEN` in the environment. Never print, write or commit it.
- **After a result file changes:** update `provenance.csv`, run `manifest`, rerun the analysis, then update the written result, the paper, and the talk if it quotes the number.
- **Short code.** Code Petr can explain in two minutes.

## 3. Rules for the paper

- **Numbers.** Every number comes from a script's output or a current file in `doc/results/`, never from memory. Paper tables are typed by hand in the markdown, so after any change check the table, the text that quotes it, the abstract and the conclusion together.
- **Claims** are about simulated churn rules with covariates from one dataset, n up to 1,000, plus a two-dataset real-data check. Do not generalise beyond that.
- **The real-data reference score is noisy**; keep that stated.
- **No first person in the paper.** No "we", "us" or "our": use the passive voice or name the subject ("the study").
- **Own words.** Do not paste literature or lecture text. Cite only sources that exist and were checked.
- Show proposed wording or a table in chat first, then edit with the Edit tool so Petr sees the change. Never cut Petr's text without showing the cut.

### Figures and tables

- One question per chart; categories on x, measured value on y; no overlapping or cut-off labels.
- Colours, markers, sizes and labels come from `[figures]` in the config. Draw at column width (3.45 in); colour is never the only signal. Colour marks estimators only (blue naive CV, orange-red nested CV, green hold-out; none stressed); models and everything else are black or grey.
- Every title, axis, heading and tick label makes sense without the text.
- Tables: each row names itself; bold only as the caption explains.
- After a change, rebuild and look at the pages.

## 4. Commands

| Task | Command |
|---|---|
| List all commands | `uv run manage.py` |
| Main result tables | `uv run manage.py analyze` |
| Spread, by condition | `uv run manage.py spread current`, `uv run manage.py bycond current` |
| Side checks | `uv run manage.py sensitivity`, `decompose`, `pooled_auc`, `ap_bias` |
| Real data | `uv run manage.py real credit` (or `telco`) |
| Time one replication | `uv run python src/2_simulation/grid.py --time` |
| Figures, paper | `uv run manage.py figures`, then `uv run manage.py paper` |
| Submission bundle | `uv run manage.py submit` |

Building the paper needs pandoc and `latexmk`.

## 5. Environment

- `uv sync` once, then `uv run ...`. No pip or conda (the Kaggle script `kaggle/run_kaggle.py` is the exception).
- `cp config.example.toml config.toml` on a new machine.
- Adding a package: `uv add <package>`, then tell Petr.

## 6. Git

```
git pull
git status
git add <files by name>      # never git add -A
git commit -m "paper: shorten the abstract"
git push
```

- Message starts with an area (`paper:`, `sim:`, `analysis:`, `docs:`, `infra:`); present tense, one line.
- Branch is `master`. Small commits; push at the end of each session.
- Never `git push --force`, `git reset --hard`, or rewrite history. On a merge conflict stop and ask Petr.
- If GitHub cannot be reached, give Petr the exact push command.

## 7. Course and status (as of 2026-12-25)

- Final report due **28 December 2026**; seminar presentations **4-11 January 2027**.
- Nothing is submitted, sent, uploaded or made public on Petr's behalf without their go-ahead (the repository is private).
- Open items live in `doc/planning/paper_requirements.md`; do not keep a second list here.
