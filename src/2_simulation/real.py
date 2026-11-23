"""Real-data check (RQ5): the same estimators and models as the simulation, on Taiwan credit default (data/credit/encoded.csv, the main check)
or on the Telco churn data (--dataset telco, the secondary check).

A fixed 30% stratified reference test set is held out once (one seed). Every replication draws its training samples at random from the other 70%,
with the sample's natural number of positives (22% credit, 27% Telco, so the min_pos floor never binds), fits the three models and scores naive
CV, nested CV and hold-out, exactly as run.evaluate does. Within a seed the samples of n = 200, 500 and 1000 are disjoint (consecutive slices of
one permutation of the pool); different seeds overlap, as the pool is far too small for 80 disjoint sets. The "truth" is the final model
(trained on all n rows) scored on the reference set, so the reference score is itself noisy (see scripts/real.py). Appends to a CSV, so an
interrupted run resumes.

    uv run python src/2_simulation/real.py --time                       # one replication per n
    uv run python src/2_simulation/real.py --models LR XGB --out data/results/real_credit_lrxgb.csv
    uv run python src/2_simulation/real.py --models TabPFN --out data/results/real_credit_tabpfn.csv     # needs TABPFN_TOKEN
    uv run python src/2_simulation/real.py --dataset telco --models LR XGB --out data/results/real_telco_lrxgb.csv
"""
import os

for v in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ.setdefault(v, "1")  # one core per worker, the pool provides the parallelism

import argparse
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split

from run import MIN_POS, evaluate  # run.py puts src/1_preprocessing and the project root on sys.path
from credit import load_credit  # noqa: E402
from features import credit_preprocessor, lr_preprocessor  # noqa: E402
from telco import load_telco  # noqa: E402

OUT = Path(__file__).parents[2] / "data" / "results" / "real_credit.csv"
KEYS = ["n", "seed"]
SIZES = [200, 500, 1000]
REF_SEED, REF_FRAC = 0, 0.3


def dataset():
    return os.environ.get("REAL_DATASET", "credit")  # an environment variable, so the pool workers see the --dataset choice


def lr_pre():
    """The unfitted LR preprocessing of the dataset: the credit one for the dummy-coded credit frame, the simulation's for Telco."""
    return credit_preprocessor(encoded=True) if dataset() == "credit" else lr_preprocessor()


@lru_cache(maxsize=2)
def data(name):
    """Encoded features, labels, indices of the reference set and of the pool the training samples are drawn from."""
    X, y = load_credit() if name == "credit" else load_telco()
    y = np.asarray(y)
    pool, ref = train_test_split(np.arange(len(X)), test_size=REF_FRAC, stratify=y, random_state=REF_SEED)
    return X, y, pool, ref


def draw(n, seed):
    """n distinct rows from the pool, plain random; the positives are whatever the draw gives.

    One permutation of the pool per seed, cut into consecutive slices for n = 200, 500, 1000, so the three samples of a seed share no row."""
    X, y, pool, _ = data(dataset())
    start = sum(m for m in SIZES if m < n)
    assert n in SIZES, f"n must be one of {SIZES}"
    idx = np.random.default_rng(seed).permutation(pool)[start:start + n]
    return X.iloc[idx].reset_index(drop=True), y[idx]


def task(n, seed, names):
    X, y, _, ref = data(dataset())
    Xs, ys = draw(n, seed)
    if ys.sum() < MIN_POS:
        return None
    t = time.time()
    df = evaluate(Xs, ys, (X.iloc[ref], y[ref], None), seed, names, lr_pre=lr_pre())
    return df.assign(n=n, seed=seed, seconds=time.time() - t)


def bar(i, total, t0, width=30):
    full = width * i // total
    el = time.time() - t0
    print(f"\r[{'#' * full}{'-' * (width - full)}] {i}/{total} {100 * i / total:5.1f}%  elapsed {el / 3600:.1f}h  eta {el / i * (total - i) / 3600:.1f}h",
          end="\n" if i == total else "", flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--reps", type=int, default=80, help="seeds 0..reps-1")
    ap.add_argument("--workers", type=int, default=os.cpu_count() - 2)
    ap.add_argument("--models", nargs="*", default=None)
    ap.add_argument("--out", type=Path, default=OUT)
    ap.add_argument("--n", type=int, nargs="*", default=SIZES)
    ap.add_argument("--dataset", choices=["credit", "telco"], default="credit")
    ap.add_argument("--time", action="store_true", help="one replication (seed 0) per n, printed, nothing written")
    a = ap.parse_args()
    os.environ["REAL_DATASET"] = a.dataset

    if a.time:
        for n in a.n:
            t = time.time()
            df = task(n, 0, a.models)
            print(f"n={n:<5} {time.time() - t:6.1f}s  positives={int(draw(n, 0)[1].sum())}  models={sorted(df.model.unique())}", flush=True)
        return

    done = set(map(tuple, pd.read_csv(a.out)[KEYS].drop_duplicates().to_numpy().tolist())) if a.out.exists() else set()
    jobs = sorted(((n, s) for s in range(a.reps) for n in a.n if (n, s) not in done), key=lambda j: (j[1], j[0]))  # replication-major
    print(f"{len(jobs)} replications to run on {a.workers} workers", flush=True)
    t0 = time.time()
    with ProcessPoolExecutor(a.workers) as ex:
        futs = {ex.submit(task, *j, a.models): j for j in jobs}
        for i, f in enumerate(as_completed(futs), 1):
            df = f.result()
            if df is not None:
                df.to_csv(a.out, mode="a", header=not a.out.exists(), index=False)
            bar(i, len(jobs), t0)


if __name__ == "__main__":
    main()
