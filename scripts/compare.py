"""Compare the scores and seconds of two trajectory runs

    uv run python scripts/compare.py <run> <run>

A run is a summary.json or a folder that contains one. To compare a baseline with a session run:

    uv run python scripts/compare.py trajectories/spaceship_titanic_students/baselines/2026-11-26_1 trajectories/spaceship_titanic_students/ablations/session/2026-11-26_1
"""

import json
import sys
from pathlib import Path


def summary_file(run):
    """Return the summary.json of a run, which is either that file or a folder that contains it"""
    run = Path(run)
    file = run if run.is_file() else run / "summary.json"
    if not file.is_file():
        sys.exit(f"no summary.json at {file} (has that run been done yet?)")
    return file


def compare(first, second):
    one = {r["pipeline_id"]: r for r in json.loads(first.read_text())}
    two = {r["pipeline_id"]: r for r in json.loads(second.read_text())}
    print(f"{first.parent.name} vs {second.parent.name}")
    for p in sorted(one):
        diff = two[p]["score"] - one[p]["score"]
        print(f"{p}: score diff {diff:+}, seconds {one[p]['seconds']:.1f} vs {two[p]['seconds']:.1f}")
    total_one = sum(r["seconds"] for r in one.values())
    total_two = sum(r["seconds"] for r in two.values())
    change = (total_two - total_one) / total_one * 100
    print(f"total seconds {total_one:.1f} vs {total_two:.1f} ({change:+.1f}%)")
    return all(one[p]["score"] == two[p]["score"] for p in one)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("usage: uv run python scripts/compare.py <run> <run>")
    sys.exit(0 if compare(summary_file(sys.argv[1]), summary_file(sys.argv[2])) else 1)
