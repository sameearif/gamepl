"""Ordered shooter experiment with immutable inputs, gates and final snapshot."""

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

PLAN = {"version": 1, "teacher_seeds": [42, 7, 123], "scenario_counts": [120, 30, 60],
        "scenario_seeds": [941101, 941113, 941117], "stress_episodes": 30, "stress_seeds": [941123, 941129],
        "sample_stride": 2, "probe_fraction": .5, "probe_seed": 941137, "baseline_seed": 941141,
        "epochs": 100, "learning_rate": .002, "batch_size": 512, "device": "cpu",
        "raw_depths": [4, 8, 12], "trajectory_depths": [2, 4, 6, 8, 12],
        "ensemble_depths": [2, 3], "ensemble_counts": [5, 15], "ensemble_rate": .5,
        "minimum_clear_rate": .90, "min_neural_fidelity": .98, "min_neural_probe_fidelity": .95,
        "min_program_fidelity": .95, "min_program_probe_fidelity": .90,
        "method": "reference_supervised_trajectory_feature_joint_movement_fire_imitation"}


def write(path, value):
    path.write_text(json.dumps(value, indent=2, allow_nan=False) + "\n")


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def source_hash():
    package = Path(__file__).resolve().parents[2]
    paths = list((package / "research/space_invaders").glob("*.py"))
    paths += [package / p for p in ("games/space_invaders.py", "players/space_invaders_players.py",
                                    "ui/space_invaders_window.py", "cli.py")]
    items = {str(p.relative_to(package)): p.read_bytes() for p in paths}
    items["PROJECT/pyproject.toml"] = (package.parents[1] / "pyproject.toml").read_bytes()
    result = hashlib.sha256()
    for name, content in sorted(items.items()):
        result.update(name.encode())
        result.update(content)
    return result.hexdigest()


def versions():
    return {"python": sys.version, **{name: importlib.metadata.version(name) for name in
            ("torch", "numpy", "scikit-learn", "matplotlib", "pygame", "pytest", "chess")}}


def require(folder):
    marker = json.loads((folder / "stage_complete.json").read_text())
    if marker["source_sha256"] != source_hash():
        raise ValueError("Space Invaders source changed. Use a new run name or archived source.")
    for name, expected in marker["files"].items():
        if not (folder / name).is_file() or digest(folder / name) != expected:
            raise ValueError(f"Missing or changed shooter output: {folder / name}")
    return marker


@contextmanager
def stage(folder, prerequisites=()):
    for p in prerequisites:
        require(p)
    inputs = {str(p): digest(p / "stage_complete.json") for p in prerequisites}
    if folder.exists() and any(folder.iterdir()):
        if require(folder)["inputs"] != inputs:
            raise ValueError("Shooter stage inputs changed; use a new run name.")
        print(f"Already complete: {folder}", flush=True)
        yield False
        return
    folder.mkdir(parents=True, exist_ok=True)
    fingerprint = source_hash()
    yield True
    if source_hash() != fingerprint:
        raise ValueError("Shooter source changed during execution; no completion marker written.")
    write(folder / "stage_complete.json", {"source_sha256": fingerprint, "inputs": inputs,
          "files": {str(p.relative_to(folder)): digest(p) for p in sorted(folder.rglob("*")) if p.is_file()}})


def root_for(name):
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]*", name):
        raise ValueError("Run names allow letters, numbers, underscores and hyphens.")
    return Path("outputs/space_invaders") / name


def verify(destination):
    entries = json.loads((destination / "manifest.json").read_text())
    for name, expected in entries.items():
        path = destination / name
        if not path.is_file() or digest(path) != expected:
            raise ValueError(f"Space Invaders archive integrity failure: {path}")
    print(f"Verified {len(entries)} frozen Space Invaders files.", flush=True)


def run(name):
    from gamepl.research.space_invaders.data import prepare
    from gamepl.research.space_invaders.learning import train, extract
    from gamepl.research.space_invaders.evaluation import evaluate
    from gamepl.research.space_invaders.report import build
    root = root_for(name)
    expected = {**PLAN, "source_sha256": source_hash(), "software": versions()}
    if (root / "run_settings.json").exists():
        if json.loads((root / "run_settings.json").read_text()) != expected:
            raise ValueError("Shooter source/settings/environment changed. Use a new run name.")
    else:
        if root.exists() and any(root.iterdir()):
            raise ValueError("Refusing to overwrite a nonempty shooter run.")
        root.mkdir(parents=True, exist_ok=True)
        write(root / "run_settings.json", expected)
    with stage(root / "00_benchmark") as execute:
        if execute:
            prepare(root / "00_benchmark", expected)
    data = np.load(root / "00_benchmark/decisions.npz")
    for seed in PLAN["teacher_seeds"]:
        teacher = root / f"teacher_seed_{seed}/01_teacher"
        with stage(teacher, [root / "00_benchmark"]) as execute:
            if execute:
                train(teacher, data, expected, seed)
    for seed in PLAN["teacher_seeds"]:
        teacher = root / f"teacher_seed_{seed}/01_teacher"
        programs = root / f"teacher_seed_{seed}/02_programs"
        with stage(programs, [teacher]) as execute:
            if execute:
                extract(programs, teacher / "policy.pt", data, expected)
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
    destination = Path("artifacts/space_invaders") / root.name
    if destination.exists():
        verify(destination)
        return
    for marker in root.rglob("stage_complete.json"):
        require(marker.parent)
    require(root / "05_report")
    if not all(json.loads((root / s / "gate.json").read_text())["passed"] for s in ("03_validation", "04_test")):
        raise ValueError("Cannot lock a failed Space Invaders gate.")
    tests = subprocess.run([sys.executable, "-m", "pytest", "-q"], text=True, capture_output=True)
    if tests.returncode:
        raise ValueError("Tests failed before shooter lock:\n" + tests.stdout + tests.stderr)
    smoke = subprocess.run([sys.executable, "-m", "gamepl.research.space_invaders.smoke", str(root / "ui_smoke.png"),
            str(root / "teacher_seed_42/01_teacher/policy.pt")],
            env=dict(os.environ, SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy"), text=True, capture_output=True)
    if smoke.returncode:
        raise ValueError("Shooter game check failed:\n" + smoke.stdout + smoke.stderr)
    write(root / "validation.json", {"tests": tests.stdout, "ui": smoke.stdout, "software": versions()})
    write(root / "completion.json", {"status": "ready_for_cross_game_review_bounded_space_invaders_pilot", "plan": plan,
        "limits": "Single-wave supervised trajectory control; not pixel perception, RL or learned fire timing; stress is descriptive.",
        "stages": {str(p.parent.relative_to(root)): digest(p) for p in root.rglob("stage_complete.json")}})
    environment = subprocess.run([sys.executable, "-m", "pip", "freeze", "--all"], text=True, capture_output=True, check=True)
    (root / "environment.txt").write_text(environment.stdout)
    destination.mkdir(parents=True)
    shutil.copytree(root, destination / "experiment")
    reproduction = destination / "reproduction"
    reproduction.mkdir()
    for directory in ("src", "tests", "docs"):
        shutil.copytree(directory, reproduction / directory, ignore=shutil.ignore_patterns("__pycache__", "*.pyc", "*.egg-info"))
    for name in ("README.md", "requirements.txt", "pyproject.toml"):
        shutil.copyfile(name, reproduction / name)
    write(destination / "package_versions.json", versions())
    (destination / "README.md").write_text(
        "# Frozen Space Invaders pilot\n\nRead [the report](experiment/05_report/report.md). "
        "The original game/art, state data, models, all candidate and selected programs, episode outcomes, "
        "failure traces, source, tests, protocol and dependency versions are included.\n\n"
        "This is supervised single-wave control with hand-designed trajectory features and a fire-held reference. "
        "It does not establish pixel perception, strategic fire timing, pure RL or arbitrary-difficulty competence. "
        "Verify with `python -m gamepl space-invaders verify-lock --run " + root.name + "`.\n")
    write(destination / "manifest.json", {str(p.relative_to(destination)): digest(p)
                                          for p in sorted(destination.rglob("*")) if p.is_file()})
    verify(destination)
    print(f"Space Invaders complete and locked: {destination}", flush=True)


def register(commands):
    parser = commands.add_parser("space-invaders", aliases=["spaceinvaders"], help="Original shooter and bounded research pipeline.")
    sub = parser.add_subparsers(dest="space_invaders_stage", required=True)
    playing = sub.add_parser("play")
    choice = playing.add_mutually_exclusive_group()
    choice.add_argument("--checkpoint", type=Path)
    choice.add_argument("--program", type=Path)
    for name in ("run", "verify-lock"):
        item = sub.add_parser(name)
        item.add_argument("--run", default="final_run")


def dispatch(arguments):
    if arguments.space_invaders_stage == "play":
        from gamepl.ui.space_invaders_window import SpaceInvadersWindow
        SpaceInvadersWindow(arguments.checkpoint, arguments.program).run()
    elif arguments.space_invaders_stage == "verify-lock":
        root_for(arguments.run)
        verify(Path("artifacts/space_invaders") / arguments.run)
    else:
        run(arguments.run)
