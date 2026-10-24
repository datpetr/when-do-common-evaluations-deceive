"""Kaggle notebook body: paste into one cell (or upload as a script). One notebook per MODE.

Inputs (Add data): the private dataset with the project ("stat499-code": src/, config.py, config.toml, data/telco/raw.csv,
pyproject.toml) and, from the second session on, the previous output as a dataset ("stat499-results-<mode>").
Secret (Add-ons > Secrets): TABPFN_TOKEN. Settings: Internet on; GPU T4 for MODE=tabpfn, none for MODE=cpu.
"""
import os, shutil, subprocess, sys
from pathlib import Path

MODE = "tabpfn"     # "tabpfn" = TabPFN only (LR + XGBoost run on the local machine); "all" = all three; "cpu" = LR + XGBoost only
HOURS = 8.5         # Kaggle stops a GPU session at 9 h; the CSV is append-only, so the next session resumes from it
TEST = False        # True: only `grid.py --time`; set False for the real run

IN, WORK = Path("/kaggle/input"), Path("/kaggle/working")
proj = WORK / "stat499"
code = next(p.parent for p in IN.rglob("config.py") if "stat499-code" in str(p))   # Kaggle mounts datasets at varying depths
shutil.copytree(code, proj, dirs_exist_ok=True)
import time, tomllib
reps = tomllib.load(open(proj / "config.toml", "rb"))["design"]["reps"]
shards = 1 if MODE == "cpu" else 2   # the GPU notebook has two T4s: one grid.py per GPU, each on its own half of the seeds
res = proj / "data" / "results"
res.mkdir(parents=True, exist_ok=True)
for prev in IN.rglob(f"results_{MODE}_*.csv"):   # resume from the last session's output dataset
    shutil.copy(prev, res / prev.name)

subprocess.run([sys.executable, "-m", "pip", "install", "-q", "tabpfn", "xgboost"], check=True)
if MODE != "cpu":   # run.py adds TabPFN only when the token is set, so the cpu notebook leaves it out
  try:
    from kaggle_secrets import UserSecretsClient
    os.environ["TABPFN_TOKEN"] = UserSecretsClient().get_secret("TABPFN_TOKEN")  # never print or hard-code the key
  except Exception as e:
    sys.exit(f"no TABPFN_TOKEN secret ({e}); attach it in Add-ons > Secrets and start the run from the web page")

models = {"all": ["LR", "XGB", "TabPFN"], "cpu": ["LR", "XGB"], "tabpfn": ["TabPFN"]}[MODE]   # names as in run.py: models()
procs = []
for i in range(shards):
    cmd = [sys.executable, "src/2_simulation/grid.py", "--models", *models, "--out", str(res / f"results_{MODE}_{i}.csv"),
           "--workers", {"all": "1", "tabpfn": "2", "cpu": "4"}[MODE],   # ~3.4 GB of GPU per TabPFN worker; a T4 has 16 GB
           "--seed-start", str(i * reps // shards), "--reps", str((i + 1) * reps // shards)]
    if TEST:
        cmd.append("--time")
    procs.append(subprocess.Popen(cmd, cwd=proj, env={**os.environ, "CUDA_VISIBLE_DEVICES": str(i)}))
deadline = time.time() + HOURS * 3600
try:
    for p in procs:
        p.wait(timeout=max(1, deadline - time.time()))
except subprocess.TimeoutExpired:
    print("time box reached; output is partial, rerun to resume")
    for p in procs:
        p.terminate()
    for p in procs:
        p.wait(timeout=60)
finally:
    for f in res.glob(f"results_{MODE}_*.csv"):
        shutil.copy(f, WORK / f.name)   # the notebook's output = next session's input dataset
        print(f.name, sum(1 for _ in open(f)) - 1, "rows")
