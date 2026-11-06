"""Run the grid defined in config.toml in parallel, appending to a CSV so an interrupted run resumes.

    uv run python src/2_simulation/grid.py --time            # one replication at the extreme conditions
    uv run python src/2_simulation/grid.py                   # the full grid, reps from config.toml
    uv run python src/2_simulation/grid.py --variant equal --n 200 1000 --rate 0.05 0.25 --n-noise 0 50 --reps 40 --out ...
                                                             # sensitivity check: the [sensitivity] variant of the truth rule, on a smaller grid
"""
import os

for v in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ.setdefault(v, "1")  # one core per worker, the pool provides the parallelism

import argparse
import dataclasses
import itertools
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from functools import lru_cache
from pathlib import Path

import pandas as pd

from run import CFG, run_one, truth_set
from sim import Generator

OUT = Path(__file__).parents[2] / "data" / "results" / "results.csv"
KEYS = ["boundary", "rate", "n", "n_noise", "seed"]
D = CFG.design
GRID = dict(boundary=D.boundary, rate=D.rate, n=D.n, n_noise=D.n_noise)


def truth_rule(variant):
    """The [truth] weights, with the overrides of a [sensitivity] variant applied (None = the main design)."""
    return CFG.truth if variant is None else dataclasses.replace(CFG.truth, **CFG.sensitivity[variant])


@lru_cache(maxsize=1)
def condition(boundary, rate, n_noise, variant=None):
    gen = Generator(boundary, rate, truth=truth_rule(variant))
    return gen, truth_set(gen, n_noise, 0)  # truth sample shared by all replications of a condition


def task(boundary, rate, n, n_noise, seed, names, variant=None, same_size=False):
    gen, truth = condition(boundary, rate, n_noise, variant)
    t = time.time()
    df = run_one(gen, n, n_noise, seed, truth, names, same_size)
    if df is None:
        return None
    df = df.assign(boundary=boundary, rate=rate, seconds=time.time() - t)
    return df if variant is None else df.assign(variant=variant)


def bar(i, total, t0, width=30):
    """One-line progress bar with elapsed time and a rough ETA (jobs are replication-major, so their cost is roughly even)."""
    tty = sys.stdout.isatty()
    if not tty and i % 25 and i != total:
        return  # a log file or Kaggle's log has no carriage return: one plain line every 25 replications
    full = width * i // total
    el = time.time() - t0
    print(f"\r[{'#' * full}{'-' * (width - full)}] {i}/{total} {100 * i / total:5.1f}%  elapsed {el / 3600:.1f}h  eta {el / i * (total - i) / 3600:.1f}h",
          end="\n" if i == total or not tty else "", flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--reps", type=int, default=D.reps)
    ap.add_argument("--seed-start", type=int, default=0, help="run seeds seed-start..reps-1, to shard a run over sessions")
    ap.add_argument("--workers", type=int, default=os.cpu_count() - 2)
    ap.add_argument("--models", nargs="*", default=None)
    ap.add_argument("--out", type=Path, default=OUT)
    ap.add_argument("--time", action="store_true")
    ap.add_argument("--n", type=int, nargs="*", default=GRID["n"])
    ap.add_argument("--rate", type=float, nargs="*", default=GRID["rate"])
    ap.add_argument("--n-noise", type=int, nargs="*", default=GRID["n_noise"])
    ap.add_argument("--variant", choices=sorted(CFG.sensitivity), default=None, help="truth-rule variant from [sensitivity]; needs its own --out")
    ap.add_argument("--same-size", action="store_true", help="also score the models the estimators trained (fold models, hold-out model) on the truth pool; needs its own --out")
    a = ap.parse_args()
    GRID.update(n=a.n, rate=a.rate, n_noise=a.n_noise)
    if (a.variant or a.same_size) and a.out == OUT:
        ap.error("--variant and --same-size need their own --out file")
    for b in GRID["boundary"]:
        for r in GRID["rate"]:
            Generator(b, r, truth=truth_rule(a.variant))  # fail now, not in a worker, if the rule cannot reach the targets

    if a.time:
        lo, hi, k0, k1 = min(GRID["n"]), max(GRID["n"]), min(GRID["n_noise"]), max(GRID["n_noise"])  # the cheapest and the most expensive corners of the grid
        b0, b1, r0, r1 = D.boundary[0], D.boundary[-1], min(GRID["rate"]), max(GRID["rate"])
        for b, r, n, k in [(b0, r1, lo, k0), (b0, r0, lo, k1), (b1, r1, hi, k0), (b1, r1, hi, k1)]:
            t = time.time()
            df = task(b, r, n, k, 0, a.models, a.variant)
            print(f"{b:7s} rate={r:<5} n={n:<5} noise={k:<3} {time.time() - t:6.1f}s  models={None if df is None else sorted(df.model.unique())}", flush=True)
        return

    done = set()
    if a.out.exists():
        done = set(map(tuple, pd.read_csv(a.out)[KEYS].drop_duplicates().to_numpy().tolist()))
    jobs = [(b, r, n, k, s) for s in range(a.seed_start, a.reps) for b, r, n, k in itertools.product(*GRID.values())
            if (b, r, n, k, s) not in done]
    jobs.sort(key=lambda j: (j[4], j[0], j[1], j[3]))  # replication-major, so cache hits and a partial run covers every condition
    print(f"{len(jobs)} replications to run on {a.workers} workers", flush=True)
    t0 = time.time()
    with ProcessPoolExecutor(a.workers) as ex:
        futs = {ex.submit(task, *j, a.models, a.variant, a.same_size): j for j in jobs}
        for i, f in enumerate(as_completed(futs), 1):
            df = f.result()
            if df is not None:
                df.to_csv(a.out, mode="a", header=not a.out.exists(), index=False)
            bar(i, len(jobs), t0)


if __name__ == "__main__":
    main()
