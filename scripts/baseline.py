"""Run a trajectory with run_trajectory.py and keep a copy of its results/ as a baseline

    uv run python scripts/baseline.py <trajectory>

The copy is saved to trajectories/<trajectory>/baselines/<date>_<n>/, for example 2026-11-26_1.
Two runs can be compared with scripts/compare.py
"""

import shutil
import subprocess
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def record(folder):
    subprocess.run([sys.executable, ROOT / "scripts" / "run_trajectory.py", folder], check=True)
    # next free folder, e.g. baselines/2026-11-26_1
    day = date.today().isoformat()
    runs_today = len(list((folder / "baselines").glob(f"{day}_*")))
    target = folder / "baselines" / f"{day}_{runs_today + 1}"
    shutil.copytree(folder / "results", target)
    print(f"Saved {target}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: uv run python scripts/baseline.py <trajectory>")
    record(ROOT / "trajectories" / sys.argv[1])
