"""Run a trajectory like run_trajectory.py, but with all pipelines in one Python session

    uv run python scripts/run_trajectory_optimized.py <trajectory> [rule ...]
    uv run python scripts/run_trajectory_optimized.py spaceship_titanic_students unwrap_main

The rules are listed in STAGES in optimizer/optimizer.py. Without any rule, the pipelines only run in the session.
The results are saved to trajectories/<trajectory>/ablations/<config>/<date>_<n>/summary.json. The name of the
config is "session" plus the rules that ran, joined with a plus sign, for example session+unwrap_main
"""

import json
import os
import sys
from datetime import date
from pathlib import Path
from time import perf_counter

ROOT = Path(__file__).resolve().parent.parent

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from optimizer.optimizer import CodeOptimizer
from optimizer.session import Session


def main():
    if len(sys.argv) < 2:
        sys.exit(f"usage: uv run python scripts/{Path(__file__).name} <trajectory> [rule ...]")
    try:
        optimizer = CodeOptimizer(sys.argv[2:])
    except ValueError as error:
        sys.exit(str(error))
    session = Session()
    candidate = ROOT / "trajectories" / sys.argv[1]
    folder = (candidate if (candidate / "trajectory.json").is_file() else Path(sys.argv[1])).resolve()
    if not (folder / "trajectory.json").is_file():
        sys.exit(f"no trajectory.json for {sys.argv[1]!r} (looked in {candidate} and {folder})")
    # Pipelines read ./input/ relative to their competition folder.
    os.chdir(folder)  # move to trajectory folder
    manifest = json.loads((folder / "trajectory.json").read_text())
    maximize = manifest["evaluation"]["maximize"]
    results = []
    for step in manifest["steps"]:
        print(f"Step {step['step']}: {step['name']}", flush=True)
        for candidate in step["pipelines"]:
            pipeline_id = Path(candidate["file"]).stem
            score = None
            path = folder / candidate["file"]
            tree = optimizer(path.read_text(encoding="utf-8"))
            started = perf_counter()  # only the run, not the rewriting
            for line in session.run(tree, path):
                print(line, end="", flush=True)
                if line.startswith("Final Validation Score: "):
                    score = float(line.split(":", 1)[1])
            if score is None:
                raise RuntimeError(
                    f"{pipeline_id} did not report a final validation score"
                )
            results.append(
                {
                    "pipeline_id": pipeline_id,
                    "score": score,
                    "seconds": perf_counter() - started,
                }
            )
    # Stable display order for ties; equal scores still share rank.
    print("-" * 60)
    print(
        f"Ranking by {manifest['evaluation']['metric']} "
        f"({'higher' if maximize else 'lower'} is better)"
    )
    results.sort(key=lambda result: -result["score"] if maximize else result["score"])
    previous_score, rank = None, 0
    for position, result in enumerate(results, start=1):
        if result["score"] != previous_score:
            rank = position
        result["rank"] = rank
        previous_score = result["score"]
        print(f"{rank:2d}  {result['pipeline_id']}  {result['score']:.6f}")
    # every run uses the session, plus the rules that ran, e.g. session+vectorize
    names = ["session"] + [rule.__name__ for rule in optimizer.rules]
    config_dir = folder / "ablations" / "+".join(names)
    # next free folder, e.g. ablations/session+vectorize/2026-11-26_1
    day = date.today().isoformat()
    runs_today = len(list(config_dir.glob(f"{day}_*")))
    output_dir = config_dir / f"{day}_{runs_today + 1}"
    output_dir.mkdir(parents=True)
    (output_dir / "summary.json").write_text(json.dumps(results, indent=2) + "\n")


if __name__ == "__main__":
    main()
