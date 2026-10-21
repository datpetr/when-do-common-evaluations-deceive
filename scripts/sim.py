"""Run the simulation grid (src/2_simulation/grid.py); arguments are passed straight through."""
import subprocess
import sys
from pathlib import Path

DESCRIPTION = "Run the simulation grid (args: --reps, --workers, --models, --n, --out, --time)"


def run(args):
    subprocess.run([sys.executable, str(Path(__file__).parents[1] / "src/2_simulation/grid.py"), *args], check=True)
