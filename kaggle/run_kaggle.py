"""Kaggle notebook body: paste into one cell (or upload as a script). One notebook per MODE.

Inputs (Add data): the private dataset with the project ("stat499-code": src/, config.py, config.toml, data/telco/raw.csv,
pyproject.toml) and, from the second session on, the previous output as a dataset ("stat499-results-<mode>").
Secret (Add-ons > Secrets): TABPFN_TOKEN. Settings: Internet on; GPU T4 for MODE=tabpfn, none for MODE=cpu.
"""
import os, shutil, subprocess, sys
from pathlib import Path

MODE = "all"        # "all" = LR + XGBoost + TabPFN on the GPU notebook, 4 workers; "cpu" = LR + XGBoost only; "tabpfn" = TabPFN only
HOURS = 30          # the weekly GPU quota; the CSV is append-only, so an interrupted session resumes from it
TEST = True         # True: only `grid.py --time`; set False for the real run

IN, WORK = Path("/kaggle/input"), Path("/kaggle/working")
proj = WORK / "stat499"
code = next(p.parent for p in IN.rglob("config.py") if "stat499-code" in str(p))   # Kaggle mounts datasets at varying depths
shutil.copytree(code, proj, dirs_exist_ok=True)
out = proj / "data" / "results" / f"results_{MODE}.csv"
out.parent.mkdir(parents=True, exist_ok=True)
for prev in IN.rglob(f"results_{MODE}.csv"):   # resume from the last session's output dataset
    shutil.copy(prev, out)

subprocess.run([sys.executable, "-m", "pip", "install", "-q", "tabpfn", "xgboost"], check=True)
if MODE != "cpu":   # run.py adds TabPFN only when the token is set, so the cpu notebook leaves it out
  try:
    from kaggle_secrets import UserSecretsClient
    os.environ["TABPFN_TOKEN"] = UserSecretsClient().get_secret("TABPFN_TOKEN")  # never print or hard-code the key
  except Exception as e:
    print("no TABPFN_TOKEN secret:", e)

models = {"all": ["LR", "XGB", "TabPFN"], "cpu": ["LR", "XGB"], "tabpfn": ["TabPFN"]}[MODE]   # names as in run.py: models()
cmd = [sys.executable, "src/2_simulation/grid.py", "--models", *models, "--out", str(out), "--workers", {"all": "2", "tabpfn": "1", "cpu": "4"}[MODE]]   # ~3.4 GB of GPU per TabPFN worker; a T4 has 16 GB
if TEST:
    cmd.append("--time")
try:
    subprocess.run(cmd, cwd=proj, timeout=HOURS * 3600)
except subprocess.TimeoutExpired:
    print("time box reached; output is partial, rerun to resume")
finally:
    if out.exists():
        shutil.copy(out, WORK / out.name)   # the notebook's output = next session's input dataset
        print(out.name, sum(1 for _ in open(out)) - 1, "rows")
