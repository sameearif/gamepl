"""Run and freeze the prespecified planning follow-up without overwriting baselines."""

import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

import numpy as np

from gamepl.research.sokoban.pipeline import digest, root_for, source_hash, stage, versions, verify_snapshot, write, require

SETTINGS = {"schema_version": 2, "level_seed": 873201, "split_seed": 552811, "sample_seed": 237119,
            "case_seed": 679011, "split_counts": [300, 40, 40], "states_per_class": 128,
            "cases_per_level": 10, "deadlock_target": 64, "teacher_seeds": [42, 7, 123],
            "epochs": 80, "learning_rate": .001, "batch_size": 512,
            "tree_depths": [4, 8, 12], "ensemble_depths": [2, 3], "ensemble_counts": [10, 30],
            "ensemble_rate": .1, "distillation_states": 20000, "distillation_seed": 480971,
            "search_budget": 2000, "greedy_horizon": 128, "minimum_solve_rate": .95,
            "method": "full_board_value_supervision_and_explicit_graph_search", "device": "cpu"}


def planning_baseline():
    snapshot = Path("artifacts/sokoban/final_run")
    if snapshot.exists():
        verify_snapshot(snapshot)
        return snapshot / "experiment", digest(snapshot / "manifest.json")

    # The repository contains the four baseline inputs without a duplicate snapshot.
    baseline = Path("outputs/sokoban/final_run")
    manifest = Path("outputs/sokoban/planning_run/sokoban_baseline.json")
    entries = json.loads(manifest.read_text())
    required = ["00_benchmark/levels.json"] + [
        f"teacher_seed_{seed}/01_teacher/policy.pt" for seed in SETTINGS["teacher_seeds"]
    ]
    for name in required:
        if digest(baseline / name) != entries.get("experiment/" + name):
            raise ValueError(f"Sokoban baseline integrity failure: {name}")
    return baseline, digest(manifest)


def run(name):
    from gamepl.research.sokoban.planning_data import prepare
    from gamepl.research.sokoban.planning_learning import train, extract
    from gamepl.research.sokoban.planning_evaluation import evaluate
    from gamepl.research.sokoban.planning_report import build
    root = root_for(name)
    baseline, baseline_hash = planning_baseline()
    expected = {**SETTINGS, "source_sha256": source_hash(), "software": versions(),
                "baseline_manifest_sha256": baseline_hash}
    if (root / "run_settings.json").exists():
        if json.loads((root / "run_settings.json").read_text()) != expected:
            raise ValueError("Planning source, settings or environment changed. Use a new run name.")
    else:
        if root.exists() and any(root.iterdir()):
            raise ValueError("Refusing to overwrite a nonempty run without a planning manifest.")
        root.mkdir(parents=True, exist_ok=True)
        write(root / "run_settings.json", expected)
    with stage(root / "00_benchmark") as execute:
        if execute:
            prepare(root / "00_benchmark", expected, baseline)
    data = np.load(root / "00_benchmark/examples.npz")
    for seed in SETTINGS["teacher_seeds"]:
        folder = root / f"teacher_seed_{seed}/01_teacher"
        with stage(folder, [root / "00_benchmark"]) as execute:
            if execute:
                train(folder, data, expected, seed)
    for seed in SETTINGS["teacher_seeds"]:
        folder = root / f"teacher_seed_{seed}/02_programs"
        teacher = root / f"teacher_seed_{seed}/01_teacher"
        with stage(folder, [teacher]) as execute:
            if execute:
                extract(folder, teacher / "policy.pt", data, expected)
    prerequisites = [root / f"teacher_seed_{seed}/02_programs" for seed in SETTINGS["teacher_seeds"]]
    with stage(root / "03_validation", prerequisites) as execute:
        if execute:
            evaluate(root, root / "03_validation", expected, "validation", baseline)
    with stage(root / "04_test", [root / "03_validation"]) as execute:
        if execute:
            evaluate(root, root / "04_test", expected, "test", baseline)
    with stage(root / "05_report", [root / "04_test"]) as execute:
        if execute:
            build(root, root / "05_report", expected)
    lock(root, expected)


def lock(root, settings):
    destination = Path("artifacts/sokoban") / root.name
    if destination.exists():
        verify_snapshot(destination)
        print(f"Planning follow-up already locked: {destination}", flush=True)
        return
    for marker in root.rglob("stage_complete.json"):
        require(marker.parent)
    require(root / "05_report")
    for folder in ("03_validation", "04_test"):
        if not json.loads((root / folder / "gate.json").read_text())["passed"]:
            raise ValueError("Cannot lock failed readiness gates.")
    completed = subprocess.run([sys.executable, "-m", "pytest", "-q"], text=True, capture_output=True)
    if completed.returncode:
        raise ValueError("Tests failed before locking:\n" + completed.stdout + completed.stderr)
    smoke = subprocess.run([sys.executable, "-m", "gamepl.research.sokoban.smoke", str(root / "ui_smoke.png")],
          env=dict(os.environ, SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy"), text=True, capture_output=True)
    if smoke.returncode:
        raise ValueError("UI check failed:\n" + smoke.stdout + smoke.stderr)
    write(root / "validation.json", {"tests": completed.stdout, "ui": smoke.stdout, "software": versions()})
    write(root / "completion.json", {"status": "ready_for_next_game_bounded_planning_condition", "settings": settings,
          "warning": "Readiness relies on explicit graph search; greedy policies and large-board performance are separate.",
          "stage_hashes": {str(p.parent.relative_to(root)): digest(p) for p in root.rglob("stage_complete.json")}})
    frozen = subprocess.run([sys.executable, "-m", "pip", "freeze", "--all"], text=True, capture_output=True, check=True)
    (root / "environment.txt").write_text(frozen.stdout)
    destination.mkdir(parents=True)
    shutil.copytree(root, destination / "experiment")
    reproduction = destination / "reproduction"
    reproduction.mkdir()
    for name in ("src", "tests"):
        shutil.copytree(name, reproduction / name, ignore=shutil.ignore_patterns("__pycache__", "*.pyc", "*.egg-info"))
    for name in ("README.md", "requirements.txt", "pyproject.toml"):
        shutil.copyfile(name, reproduction / name)
    write(destination / "package_versions.json", versions())
    (destination / "README.md").write_text(
        "# Sokoban planning follow-up: frozen\n\nRead [the report](experiment/05_report/report.md). "
        "This condition combines full-board neural values or extracted heuristic programs with explicit graph search. "
        "Reliable bounded solves are a search result, not a claim of strong greedy neural planning. "
        "The old baseline remains separately archived. All paths, control results, source, models, "
        "candidate programs, tests, protocol and dependencies are included.\n\n"
        "Verify all file hashes with `python -m gamepl sokoban verify-lock --run " + root.name + "`.\n")
    write(destination / "manifest.json", {str(p.relative_to(destination)): digest(p)
                                          for p in sorted(destination.rglob("*")) if p.is_file()})
    verify_snapshot(destination)
    print(f"Sokoban planning follow-up complete and locked: {destination}", flush=True)
