"""Freeze a completed, passing experiment with its source and artifact hashes.

Run from the project root after report generation. Never overwrites a snapshot.
"""

import argparse
import hashlib
import importlib.metadata
import json
from pathlib import Path
import shutil


def read(path):
    return json.loads(path.read_text())


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", default="connect_four_final")
    parser.add_argument("--destination", type=Path, default=Path("artifacts/connect_four/final"))
    args = parser.parse_args()
    source = Path("outputs/connect_four") / args.run
    destination = args.destination
    if destination.exists() and any(destination.iterdir()):
        raise ValueError("Snapshot destination is not empty; use a new destination.")
    plan = read(source / "run_settings.json")
    if not read(source / "00_learning_sanity/sanity_result.json")["passed"]:
        raise ValueError("Cannot lock a run whose learning sanity check failed.")
    markers = [source / "position_pool/stage_complete.json", source / "00_learning_sanity/stage_complete.json",
               source / "06_research_report/stage_complete.json"]
    stages = ("01_neural_training", "01b_teacher_quality", "02_teacher_examples", "03_readable_policies",
              "04_game_evaluation", "05_tactical_checks")
    for seed in plan["teacher_seeds"]:
        teacher = source / f"teacher_seed_{seed}"
        if not read(teacher / "01b_teacher_quality/quality_results.json")["passed"]:
            raise ValueError(f"Cannot lock failed teacher seed {seed}.")
        markers += [teacher / stage / "stage_complete.json" for stage in stages]
    for marker in markers:
        record = read(marker)
        for relative, expected in record["files"].items():
            if digest(marker.parent / relative) != expected:
                raise ValueError(f"Changed experiment output: {marker.parent / relative}")
    destination.mkdir(parents=True, exist_ok=True)
    shutil.copytree(source, destination / "experiment")
    reproduction = destination / "reproduction"
    reproduction.mkdir()
    shutil.copytree("src", reproduction / "src", ignore=shutil.ignore_patterns("__pycache__", "*.pyc", "*.egg-info"))
    shutil.copytree("tests", reproduction / "tests", ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    for name in ("pyproject.toml", "requirements.txt", "README.md"):
        shutil.copyfile(name, reproduction / name)
    shutil.copytree("docs", reproduction / "docs")
    versions = {name: importlib.metadata.version(name) for name in
                ("torch", "numpy", "scikit-learn", "matplotlib", "pygame", "pytest")}
    (destination / "package_versions.json").write_text(json.dumps(versions, indent=2) + "\n")
    (destination / "README.md").write_text(
        "# Connect Four: locked research experiment\n\n"
        f"Run: {args.run}. Teacher seeds: {plan['teacher_seeds']}. Episodes per teacher: {plan['episodes']:,}.\n\n"
        f"Architecture: {plan.get('architecture')}. Algorithm: {plan.get('algorithm')}. "
        f"Tactical ranking weight: {plan.get('tactical_ranking_weight')}.\n\n"
        "Read [the full report](experiment/06_research_report/report.md). Teacher assessments, "
        "paired baseline comparisons, all candidate policies, datasets, and trained weights are included. "
        "The experiment copy retains the original relative links.\n\n"
        "This teacher uses hand-designed tactical features and rule-derived ranking supervision. "
        "There is no runtime win/block override. Raw-board reward-only failures are retained in the "
        "main workspace and described in the protocol; they must not be described as successful pure RL.\n\n"
        "Reproduction source, tests, dependency definitions, and method notes are in reproduction/. "
        "Exact primary package versions are recorded. Source fingerprints and all output hashes are preserved. "
        "Re-running training can vary by platform; this snapshot preserves the actual measured models and data.\n\n"
        "The tactical gate and bounded/sample checks do not establish optimal play or human interpretability. "
        "The final report records the remaining limitations.\n"
    )
    hashes = {str(path.relative_to(destination)): digest(path) for path in sorted(destination.rglob("*")) if path.is_file()}
    (destination / "manifest.json").write_text(json.dumps(hashes, indent=2) + "\n")
    for relative, expected in hashes.items():
        if digest(destination / relative) != expected:
            raise ValueError(f"Snapshot hash verification failed: {relative}")
    print(f"Locked {len(hashes)} verified files at {destination}")


if __name__ == "__main__":
    main()
