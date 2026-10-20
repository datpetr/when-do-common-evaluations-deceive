"""Run the 72-condition grid in parallel, appending to a CSV so an interrupted run resumes.

    uv run python src/2_simulation/grid.py --time            # one replication at the extreme conditions
    uv run python src/2_simulation/grid.py --reps 100        # the full grid
"""
import os

for v in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ.setdefault(v, "1")  # one core per worker, the pool provides the parallelism

import argparse
import itertools
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from functools import lru_cache
from pathlib import Path

import pandas as pd

from run import run_one, truth_set
from sim import Generator

OUT = Path(__file__).parents[2] / "data" / "results.csv"
KEYS = ["boundary", "rate", "n", "n_noise", "seed"]
GRID = dict(boundary=["linear", "curved"], rate=[0.5, 0.25, 0.05], n=[200, 1000, 5000], n_noise=[0, 10, 50, 200])


@lru_cache(maxsize=1)
def condition(boundary, rate, n_noise):
    gen = Generator(boundary, rate)
    return gen, truth_set(gen, n_noise, 0)  # truth sample shared by all replications of a condition


def task(boundary, rate, n, n_noise, seed, names):
    gen, truth = condition(boundary, rate, n_noise)
    t = time.time()
    df = run_one(gen, n, n_noise, seed, truth, names)
    if df is None:
        return None
    return df.assign(boundary=boundary, rate=rate, seconds=time.time() - t)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--reps", type=int, default=100)
    ap.add_argument("--workers", type=int, default=os.cpu_count() - 2)
    ap.add_argument("--models", nargs="*", default=None)
    ap.add_argument("--out", type=Path, default=OUT)
    ap.add_argument("--time", action="store_true")
    ap.add_argument("--n", type=int, nargs="*", default=GRID["n"])
    a = ap.parse_args()
    GRID["n"] = a.n

    if a.time:
        for b, r, n, k in [("linear", 0.25, 200, 0), ("linear", 0.05, 200, 200), ("curved", 0.25, 5000, 0), ("curved", 0.5, 5000, 200)]:
            t = time.time()
            df = task(b, r, n, k, 0, a.models)
            print(f"{b:7s} rate={r:<5} n={n:<5} noise={k:<3} {time.time() - t:6.1f}s  models={None if df is None else sorted(df.model.unique())}", flush=True)
        return

    done = set()
    if a.out.exists():
        done = set(map(tuple, pd.read_csv(a.out, usecols=KEYS).drop_duplicates().to_numpy().tolist()))
    jobs = [(b, r, n, k, s) for s in range(a.reps) for b, r, n, k in itertools.product(*GRID.values())
            if (b, r, n, k, s) not in done]
    jobs.sort(key=lambda j: (j[4], j[0], j[1], j[3]))  # replication-major, so cache hits and a partial run covers every condition
    print(f"{len(jobs)} replications to run on {a.workers} workers", flush=True)
    with ProcessPoolExecutor(a.workers) as ex:
        futs = {ex.submit(task, *j, a.models): j for j in jobs}
        for i, f in enumerate(as_completed(futs), 1):
            df = f.result()
            if df is not None:
                df.to_csv(a.out, mode="a", header=not a.out.exists(), index=False)
            if i % 25 == 0:
                print(f"{i}/{len(jobs)} done", flush=True)


if __name__ == "__main__":
    main()
