"""Ordered Pong experiment with source fingerprints and immutable snapshots."""

from contextlib import contextmanager
import hashlib
import importlib.metadata
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

import numpy as np

PLAN = {"version": 1, "teacher_seeds": [42, 7, 123], "decision_counts": [40000, 8000, 8000],
        "decision_seeds": [190301, 290303, 390307], "incoming_seeds": [490309, 590311],
        "incoming_count": 400, "stress_count": 200, "validation_match_seed": 690313,
        "test_match_seed": 790321, "matches_per_opponent": 20, "points_to_win": 3, "match_ticks": 1800,
        "epochs": 80, "learning_rate": .002, "batch_size": 512, "device": "cpu",
        "raw_depths": [4, 8, 12], "trajectory_depths": [2, 4, 6, 8],
        "ensemble_depths": [2, 3], "ensemble_counts": [5, 15], "ensemble_rate": .5,
        "min_return_rate": .95, "min_stress_return_rate": .90, "min_random_win_rate": .80,
        "min_neural_fidelity": .98, "min_program_fidelity": .95,
        "method": "trajectory_feature_reference_supervised_control"}


def write(path, value):
    path.write_text(json.dumps(value, indent=2, allow_nan=False) + "\n")


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def source_hash():
    package = Path(__file__).resolve().parents[2]
    paths = list((package / "research/pong").glob("*.py"))
    paths += [package / p for p in ("games/pong.py", "players/pong_players.py", "ui/pong_window.py", "cli.py")]
    result = hashlib.sha256()
    for path in sorted(paths):
        result.update(str(path.relative_to(package)).encode())
        result.update(path.read_bytes())
    return result.hexdigest()


def versions():
    return {"python": sys.version, **{p: importlib.metadata.version(p) for p in
                ("torch", "numpy", "scikit-learn", "matplotlib", "pygame", "pytest")}}


def require(folder):
    record = json.loads((folder / "stage_complete.json").read_text())
    if record["source_sha256"] != source_hash():
        raise ValueError("Pong source changed after this stage; use a new run name.")
    for relative, expected in record["files"].items():
        path = folder / relative
        if not path.is_file() or digest(path) != expected:
            raise ValueError(f"Missing or changed Pong output: {path}")
    return record


@contextmanager
def stage(folder, prerequisites=()):
    for path in prerequisites:
        require(path)
    inputs = {str(p): digest(p / "stage_complete.json") for p in prerequisites}
    if folder.exists() and any(folder.iterdir()):
        record = require(folder)
        if record["inputs"] != inputs:
            raise ValueError("Pong inputs changed; use a new run name.")
        print(f"Already complete: {folder}", flush=True)
        yield False
        return
    folder.mkdir(parents=True, exist_ok=True)
    fingerprint = source_hash()
    yield True
    if source_hash() != fingerprint:
        raise ValueError("Pong source changed during execution; no completion marker written.")
    write(folder / "stage_complete.json", {"source_sha256": fingerprint, "inputs": inputs,
          "files": {str(p.relative_to(folder)): digest(p) for p in sorted(folder.rglob("*")) if p.is_file()}})


def root_for(name):
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]*", name):
        raise ValueError("Run names allow letters, numbers, underscores and hyphens.")
    return Path("outputs/pong") / name


def verify(destination):
    entries = json.loads((destination / "manifest.json").read_text())
    for name, expected in entries.items():
        path = destination / name
        if not path.is_file() or digest(path) != expected:
            raise ValueError(f"Pong snapshot integrity failure: {path}")
    print(f"Verified {len(entries)} frozen Pong files.", flush=True)


def run(name):
    from gamepl.research.pong.data import prepare
    from gamepl.research.pong.learning import train, extract
    from gamepl.research.pong.evaluation import evaluate
    from gamepl.research.pong.report import build
    root = root_for(name)
    expected = {**PLAN, "source_sha256": source_hash(), "software": versions()}
    if (root / "run_settings.json").exists():
        if json.loads((root / "run_settings.json").read_text()) != expected:
            raise ValueError("Pong source/settings/environment changed; use a new run name.")
    else:
        if root.exists() and any(root.iterdir()):
            raise ValueError("Refusing to overwrite a nonempty Pong run.")
        root.mkdir(parents=True, exist_ok=True)
        write(root / "run_settings.json", expected)
    with stage(root / "00_benchmark") as execute:
        if execute:
            prepare(root / "00_benchmark", expected)
    data = np.load(root / "00_benchmark/decisions.npz")
    for seed in PLAN["teacher_seeds"]:
        folder = root / f"teacher_seed_{seed}/01_teacher"
        with stage(folder, [root / "00_benchmark"]) as execute:
            if execute:
                train(folder, data, expected, seed)
    for seed in PLAN["teacher_seeds"]:
        folder = root / f"teacher_seed_{seed}/02_programs"
        teacher = root / f"teacher_seed_{seed}/01_teacher"
        with stage(folder, [teacher]) as execute:
            if execute:
                extract(folder, teacher / "policy.pt", data, expected)
    programs = [root / f"teacher_seed_{seed}/02_programs" for seed in PLAN["teacher_seeds"]]
    with stage(root / "03_validation", programs) as execute:
        if execute:
            evaluate(root, root / "03_validation", expected, "validation")
    with stage(root / "04_test", [root / "03_validation"]) as execute:
        if execute:
            evaluate(root, root / "04_test", expected, "test")
    with stage(root / "05_report", [root / "04_test"]) as execute:
        if execute:
            build(root, root / "05_report", expected)
    lock(root, expected)


def lock(root, plan):
    destination = Path("artifacts/pong") / root.name
    if destination.exists():
        verify(destination)
        return
    for marker in root.rglob("stage_complete.json"):
        require(marker.parent)
    require(root / "05_report")
    if not all(json.loads((root / stage / "gate.json").read_text())["passed"] for stage in ("03_validation", "04_test")):
        raise ValueError("Cannot lock a failed Pong gate.")
    tests = subprocess.run([sys.executable, "-m", "pytest", "-q"], text=True, capture_output=True)
    if tests.returncode:
        raise ValueError("Tests failed before Pong lock:\n" + tests.stdout + tests.stderr)
    smoke = subprocess.run([sys.executable, "-m", "gamepl.research.pong.smoke", str(root / "ui_smoke.png"),
                            str(root / "teacher_seed_42/01_teacher/policy.pt")],
              env=dict(os.environ, SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy"), text=True, capture_output=True)
    if smoke.returncode:
        raise ValueError("Pong UI check failed:\n" + smoke.stdout + smoke.stderr)
    write(root / "validation.json", {"tests": tests.stdout, "ui": smoke.stdout, "software": versions()})
    write(root / "completion.json", {"status": "ready_for_next_game_bounded_pong_control_pilot", "plan": plan,
          "limits": "Supervised trajectory-feature control, not pixel-based perception, pure RL or optimal competitive Pong.",
          "stages": {str(p.parent.relative_to(root)): digest(p) for p in root.rglob("stage_complete.json")}})
    frozen = subprocess.run([sys.executable, "-m", "pip", "freeze", "--all"], text=True, capture_output=True, check=True)
    (root / "environment.txt").write_text(frozen.stdout)
    destination.mkdir(parents=True)
    shutil.copytree(root, destination / "experiment")
    reproduction = destination / "reproduction"
    reproduction.mkdir()
    for folder in ("src", "tests", "docs"):
        shutil.copytree(folder, reproduction / folder, ignore=shutil.ignore_patterns("__pycache__", "*.pyc", "*.egg-info"))
    for file in ("README.md", "pyproject.toml", "requirements.txt"):
        shutil.copyfile(file, reproduction / file)
    write(destination / "package_versions.json", versions())
    (destination / "README.md").write_text(
        "# Frozen Pong control pilot\n\nRead [the full report](experiment/05_report/report.md). "
        "Data, models, portable programs, all candidates, closed-loop outcomes, counterexamples, "
        "tests, game preview, protocol, source and dependency versions are included.\n\n"
        "The neural teacher uses reference-supervised learning and hand-designed reflected-intercept features. "
        "This is not a claim of pixel perception, pure reinforcement learning or optimal game play. "
        "Verify every file with `python -m gamepl pong verify-lock --run " + root.name + "`.\n")
    write(destination / "manifest.json", {str(p.relative_to(destination)): digest(p)
                                          for p in sorted(destination.rglob("*")) if p.is_file()})
    verify(destination)
    print(f"Pong complete and locked: {destination}", flush=True)


def register(commands):
    parser = commands.add_parser("pong", help="Pong game and bounded neural-controller extraction pilot.")
    sub = parser.add_subparsers(dest="pong_stage", required=True)
    playing = sub.add_parser("play")
    choices = playing.add_mutually_exclusive_group()
    choices.add_argument("--checkpoint", type=Path)
    choices.add_argument("--program", type=Path)
    for name in ("run", "verify-lock"):
        item = sub.add_parser(name)
        item.add_argument("--run", default="final_run")


def dispatch(arguments):
    if arguments.pong_stage == "play":
        from gamepl.ui.pong_window import PongWindow
        PongWindow(arguments.checkpoint, arguments.program).run()
    elif arguments.pong_stage == "verify-lock":
        root_for(arguments.run)
        verify(Path("artifacts/pong") / arguments.run)
    else:
        run(arguments.run)
