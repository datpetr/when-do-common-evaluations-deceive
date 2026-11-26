# Where things are

| Folder | What is in it |
|---|---|
| `planning/` | The checklist of what the paper needs, and early notes and plans |
| `results/` | Written results of the analyses, grouped by topic (below) |
| `reports/` | Progress reports handed in (PDF and LaTeX source) |
| `presentation/` | One folder per meeting: slides, scripts, cheat sheets |
| `figures/` | Figures from the data preparation (the paper figures are in `../paper/figures/`) |

The paper itself is in `../paper/` (`paper/build/paper.pdf`).

## results/
| Folder | Contents |
|---|---|
| `main_results/` | Main grid: result tables, gaps by condition, spread of single estimates, regression of the other metrics, the fixed-count fix |
| `side_checks/` | Reweighted rules (sensitivity), fitted-LR truth (robustness), split of the gap into training size and estimator error |
| `mechanisms/` | Why: bias of average precision with few positives; pooled against fold-wise AUC |
| `real_data/` | Taiwan credit default and Telco churn |
| `superseded/` | Older versions, kept as history. **Do not quote numbers from here** |

## presentation/
| Folder | Contents |
|---|---|
| `2026-10-25_proposal/` | Notes for the proposal presentation |
| `2026-11-16_meeting/` | Slides (PDF and source in `deck/`), transcripts, cheat sheets, study guide |
| `2026-11-30_meeting/` | **The current talk (9 slides):** PDF, scripts in English and Russian, source in `deck/` |
| `2026-11-30_meeting/backup_23_slides/` | The long version with all figures: PDF, source, transcripts, cheat sheets |

## planning/
- `paper_requirements.md`: the checklist; start here to see what is still open.
- `main_questions.md`, `draft_ideas.md`, `simulation_plan.md`, `data_preparation_and_generation.md`: early notes. The last two still describe the old generator.

File names carry the date they were written. When two versions of a result exist, the newer one is in a topic folder and the older one in `results/superseded/`.
