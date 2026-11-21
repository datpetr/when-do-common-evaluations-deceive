"""Shared config loader. Every program does `from config import CFG` (project root on sys.path); values live in config.toml.

One dataclass per [section] of config.toml, so `CFG.design.n_truth` is typed and a misspelled or missing key fails on load.
"""
import tomllib
from dataclasses import asdict, dataclass, fields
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


@dataclass(frozen=True)
class Config:
    design: Design
    truth: Truth
    sensitivity: dict  # variant name -> overrides of [truth] keys
    evaluation: Evaluation
    lr: LR
    xgb: XGB


def load(path=ROOT / "config.toml"):
    with open(path, "rb") as f:
        raw = tomllib.load(f)
    return Config(**{f.name: f.type(**raw[f.name]) for f in fields(Config)})


CFG = load()
