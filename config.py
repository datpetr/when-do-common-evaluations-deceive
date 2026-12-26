"""Shared config loader. Every program does `from config import CFG` (project root on sys.path); values live in config.toml.

One dataclass per [section] of config.toml, so `CFG.design.n_truth` is typed and a misspelled or missing key fails on load.
"""
import tomllib
from dataclasses import MISSING, asdict, dataclass, field, fields
from pathlib import Path

ROOT = Path(__file__).parent


@dataclass(frozen=True)
class Design:
    boundary: list[str]
    rate: list[float]
    n: list[int]
    n_noise: list[int]
    reps: int
    truth_frac: float
    pool_seed: int
    min_pos: int
    max_skip: float = 0.01  # default keeps older config.toml files loading


@dataclass(frozen=True)
class Truth:
    """Hand-written churn rule: five ingredients from real Telco columns, nothing fitted to the churn labels."""
    ceiling_auc: float
    short_tenure: int
    w_contract: float
    w_tenure: float
    w_fiber: float
    w_nosupport: float
    w_charges: float
    w_interaction: float
    leaf_scores: list[float]


@dataclass(frozen=True)
class Evaluation:
    cv_folds: int
    holdout_test_size: float


@dataclass(frozen=True)
class LR:
    C: list[float]


@dataclass(frozen=True)
class XGB:
    n_iter: int
    max_depth: list[int]
    learning_rate: list[float]
    n_estimators: list[int]
    subsample: list[float]
    colsample_bytree: list[float]

    def grid(self):
        """The search space without n_iter, as RandomizedSearchCV wants it."""
        return {k: v for k, v in asdict(self).items() if k != "n_iter"}


def _default(d):
    return field(default_factory=lambda: dict(d))


@dataclass(frozen=True)
class Figures:
    """Settings of scripts/figures.py (paper figures). Every key has a default, so an older config.toml without [figures] still loads."""
    width: float = 3.45                # inches, one column of the paper
    font_size: float = 8
    title_size: float = 8
    marker_size: float = 3.5
    line_width: float = 1.1
    n_levels: list[int] = field(default_factory=lambda: [200, 500, 1000])
    rates: list[float] = field(default_factory=lambda: [0.05, 0.25, 0.5])
    cut: float = 0.05                  # "an estimate is off by more than this" (AUC)
    spread_n: int = 200                # sample size of the single-estimate spread figure
    dodge: float = 0.09                # horizontal offset between the three estimators
    ylim_misses: list[float] = field(default_factory=lambda: [0, 80])
    heights: dict = _default({"gap": 1.85, "misses": 1.85, "spread": 2.0, "tuning": 1.75,
                              "real_gap": 1.9, "real_tuning": 1.75, "real_spread": 1.85})
    # colour only says which estimator it is (colour-blind-safe set, none stressed): blue = naive CV, orange-red = nested CV, green = hold-out. Models are black and greys, told apart by marker and line style
    color: dict = _default({"naive_cv": "#0072b2", "nested_cv": "#d55e00", "holdout": "#009e73",
                            "LR": "#4d4d4d", "XGB": "#8a8a8a", "TabPFN": "#000000"})
    marker: dict = _default({"naive_cv": "o", "nested_cv": "s", "holdout": "^", "LR": "D", "XGB": "v", "TabPFN": "P"})
    linestyle: dict = _default({"naive_cv": "-", "nested_cv": "-", "holdout": "-", "LR": "--", "XGB": ":", "TabPFN": "-"})
    label: dict = _default({"naive_cv": "naive CV", "nested_cv": "nested CV", "holdout": "hold-out",
                            "sim": "Simulation", "credit": "Taiwan credit", "telco": "Telco churn",
                            "sim_short": "simulation", "credit_short": "credit", "telco_short": "Telco"})
    reference_rows: dict = _default({"credit": [1991, 7009], "telco": [561, 1552]})  # positives, negatives of the reference sets (doc/results/real_data/real_*)


@dataclass(frozen=True)
class Config:
    design: Design
    truth: Truth
    sensitivity: dict  # variant name -> overrides of [truth] keys
    evaluation: Evaluation
    lr: LR
    xgb: XGB
    figures: Figures = field(default_factory=Figures)


def load(path=ROOT / "config.toml"):
    with open(path, "rb") as f:
        raw = tomllib.load(f)
    # a section with defaults (Figures) may be missing from an older config.toml
    return Config(**{f.name: f.type(**raw[f.name]) for f in fields(Config) if f.name in raw or f.default is MISSING and f.default_factory is MISSING})


CFG = load()
