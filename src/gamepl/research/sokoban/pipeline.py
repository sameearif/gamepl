"""Ordered, resumable Sokoban research stages with immutable input fingerprints."""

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

PLAN = {"schema_version": 1, "level_seed": 271828, "split_seed": 161803, "rollout_seed": 314159,
        "levels": 60, "training_layouts": 40, "validation_layouts": 10, "test_layouts": 10,
        "teacher_seeds": [42, 7, 123], "epochs": 120, "learning_rate": .002, "batch_size": 512,
        "cases_per_level": 12, "horizon": 128, "board_depths": [4, 8, 12], "move_depths": [2, 4, 6, 8],
        "ensemble_depths": [2, 3], "ensemble_counts": [5, 10, 20], "ensemble_rate": .5,
        "training_method": "exact_solver_supervised_multi_optimal_action_imitation",
        "architecture": "sokoban_shared_24_64_64_v1", "device": "cpu"}


def write(path, value):
    path.write_text(json.dumps(value, indent=2, allow_nan=False) + "\n")


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def source_hash():
    package = Path(__file__).resolve().parents[2]
    paths = list((package / "research/sokoban").glob("*.py"))
    paths += [package / p for p in ("games/sokoban.py", "players/sokoban_neural.py", "players/sokoban_planner.py",
                                    "players/sokoban_program.py", "ui/sokoban_window.py", "cli.py")]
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
        raise ValueError("Sokoban source changed after this stage. Use a new run name.")
    for name, expected in record["files"].items():
        if not (folder / name).is_file() or digest(folder / name) != expected:
            raise ValueError(f"Missing or changed Sokoban output: {folder / name}")
    return record


@contextmanager
def stage(folder, prerequisites=()):
    inputs = {str(p): digest(p / "stage_complete.json") for p in prerequisites if require(p)}
    if folder.exists() and any(folder.iterdir()):
        record = require(folder)
        if record["inputs"] != inputs:
            raise ValueError("Stage inputs changed; use a new run name.")
        print(f"Already complete: {folder}", flush=True)
        yield False
        return
    folder.mkdir(parents=True, exist_ok=True)
    fingerprint = source_hash()
    yield True
    if source_hash() != fingerprint:
        raise ValueError("Source changed during execution; refusing completion marker.")
    write(folder / "stage_complete.json", {"source_sha256": fingerprint, "inputs": inputs,
          "files": {str(p.relative_to(folder)): digest(p) for p in sorted(folder.rglob("*")) if p.is_file()}})


def root_for(name):
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]*", name):
        raise ValueError("Run names may contain letters, digits, hyphens and underscores.")
    return Path("outputs/sokoban") / name


def plan_for(root, creating=False):
    path = root / "run_settings.json"
    expected = {**PLAN, "source_sha256": source_hash(), "software": versions()}
    if not path.exists() and creating:
        root.mkdir(parents=True, exist_ok=True)
        write(path, expected)
    actual = json.loads(path.read_text())
    if actual != expected:
        raise ValueError("Sokoban plan, source or environment changed. Use a new run name.")
    return actual


def prepare(root, plan):
    from gamepl.research.sokoban.data import prepare as build
    with stage(root / "00_benchmark") as run:
        if run:
            build(root / "00_benchmark", plan)


def train(root, plan):
    from gamepl.research.sokoban.training import train as fit
    data = np.load(root / "00_benchmark/examples.npz")
    for seed in plan["teacher_seeds"]:
        folder = root / f"teacher_seed_{seed}/01_teacher"
        with stage(folder, [root / "00_benchmark"]) as run:
            if run:
                summary = fit(folder, data, plan, seed)
                if not summary["training_loss_final_epoch"] < summary["training_loss_first_epoch"]:
                    raise ValueError("Teacher failed to reduce its training loss; inspect the saved history.")


def collect(root, plan):
    from gamepl.players.sokoban_neural import NeuralPlayer
    from gamepl.research.sokoban.training import network_scores
    import torch
    torch.set_num_threads(2)
    data = np.load(root / "00_benchmark/examples.npz")
    mask = data["split"] != "test"
    for seed in plan["teacher_seeds"]:
        teacher = root / f"teacher_seed_{seed}"
        with stage(teacher / "02_examples", [teacher / "01_teacher", root / "00_benchmark"]) as run:
            if run:
                player = NeuralPlayer.load(teacher / "01_teacher/policy.pt")
                scores = network_scores(player.network, data["features"][mask])
                labels = np.full(len(mask), -1, dtype=int)
                labels[mask] = np.where(data["legal"][mask], scores, -np.inf).argmax(axis=1)
                np.save(teacher / "02_examples/teacher_actions.npy", labels)
                write(teacher / "02_examples/summary.json", {"train_validation_labels": int(mask.sum()),
                      "test_labels": "not computed; -1 sentinel", "action_ties": "U,R,D,L order"})


def extract(root, plan):
    from gamepl.research.sokoban.extraction import extract as fit
    data = np.load(root / "00_benchmark/examples.npz")
    for seed in plan["teacher_seeds"]:
        teacher = root / f"teacher_seed_{seed}"
        with stage(teacher / "03_programs", [teacher / "02_examples"]) as run:
            if run:
                fit(teacher / "03_programs", data, np.load(teacher / "02_examples/teacher_actions.npy"), plan)


def evaluate(root, plan):
    from gamepl.research.sokoban.data import load_levels
    from gamepl.research.sokoban.evaluation import evaluate as measure
    import torch
    torch.set_num_threads(2)
    prerequisites = [root / f"teacher_seed_{s}/03_programs" for s in plan["teacher_seeds"]]
    with stage(root / "04_evaluation", prerequisites) as run:
        if run:
            measure(root, root / "04_evaluation", np.load(root / "00_benchmark/examples.npz"), plan,
                    load_levels(root / "00_benchmark/levels.json"))


def report(root, plan):
    from gamepl.research.sokoban.report import report as build
    with stage(root / "05_report", [root / "04_evaluation"]) as run:
        if run:
            build(root, root / "05_report", plan)


def lock(root, plan):
    destination = Path("artifacts/sokoban") / root.name
    if destination.exists():
        verify_snapshot(destination)
        print(f"Already locked and verified: {destination}", flush=True)
        return
    for marker in root.rglob("stage_complete.json"):
        require(marker.parent)
    require(root / "05_report")
    # Validation is part of the evidence package, not a claim based on unexecuted tests.
    completed = subprocess.run([sys.executable, "-m", "pytest", "-q"], text=True, capture_output=True)
    if completed.returncode:
        raise ValueError("Tests failed before locking:\n" + completed.stdout + completed.stderr)
    env = dict(os.environ, SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy")
    smoke = subprocess.run([sys.executable, "-m", "gamepl.research.sokoban.smoke", str(root / "ui_smoke.png")],
                           env=env, text=True, capture_output=True)
    if smoke.returncode:
        raise ValueError("UI smoke failed:\n" + smoke.stdout + smoke.stderr)
    write(root / "validation.json", {"pytest": completed.stdout, "ui_smoke": smoke.stdout,
                                    "source_sha256": source_hash(), "software": versions()})
    write(root / "completion.json", {"status": "complete_bounded_supervised_pilot", "plan": plan,
          "stages": {str(p.parent.relative_to(root)): digest(p) for p in root.rglob("stage_complete.json")}})
    destination.mkdir(parents=True)
    shutil.copytree(root, destination / "experiment")
    source = destination / "reproduction"
    source.mkdir()
    for name in ("src", "tests", "docs"):
        shutil.copytree(name, source / name, ignore=shutil.ignore_patterns("__pycache__", "*.pyc", "*.egg-info"))
    for name in ("README.md", "pyproject.toml", "requirements.txt"):
        shutil.copyfile(name, source / name)
    write(destination / "package_versions.json", versions())
    (destination / "README.md").write_text(
        "# Locked Sokoban research pilot\n\nRead [the final report](experiment/05_report/report.md). "
        "Models, datasets, readable programs, candidate selections, counterexamples, exact reference audits, "
        "test output and a game screenshot are preserved. Reproduction source and method notes are included.\n\n"
        "This is a two-box, 6×6, solver-supervised neural-teacher experiment using hand-designed features. "
        "It is not a claim of reinforcement learning, optimal extracted play, or general Sokoban competence.\n\n"
        "Verify without rerunning experiments: `python -m gamepl sokoban verify-lock --run " + root.name + "`. "
        "Every file listed in manifest.json has a SHA-256 digest; the manifest excludes itself.\n")
    write(destination / "manifest.json", {str(p.relative_to(destination)): digest(p)
                                          for p in sorted(destination.rglob("*")) if p.is_file()})
    verify_snapshot(destination)
    print(f"Sokoban locked at {destination}. Tests and UI checks passed.", flush=True)


def verify_snapshot(destination):
    entries = json.loads((destination / "manifest.json").read_text())
    for relative, expected in entries.items():
        path = destination / relative
        if not path.is_file() or digest(path) != expected:
            raise ValueError(f"Snapshot integrity failure: {path}")
    print(f"Verified {len(entries)} frozen files.", flush=True)


def register(commands):
    parser = commands.add_parser("sokoban", help="Two-box Sokoban game and research pilot.")
    stages = parser.add_subparsers(dest="sokoban_stage", required=True)
    playing = stages.add_parser("play", help="Open the Sokoban window.")
    playing.add_argument("--level", type=Path, help="Optional 6x6 ASCII level file.")
    improvement = stages.add_parser("improve", help="Run and freeze the fresh full-board planning follow-up.")
    improvement.add_argument("--run", default="planning_run")
    for name in ("run", "prepare", "train", "collect", "extract", "evaluate", "report", "lock", "verify-lock"):
        item = stages.add_parser(name)
        item.add_argument("--run", default="final_run")


def dispatch(arguments):
    name = arguments.sokoban_stage
    if name == "play":
        from gamepl.ui.sokoban_window import play
        play(arguments.level)
        return
    root = root_for(arguments.run)
    if name == "improve":
        from gamepl.research.sokoban.planning_experiment import run
        run(arguments.run)
        return
    if name == "verify-lock":
        verify_snapshot(Path("artifacts/sokoban") / root.name)
        return
    plan = plan_for(root, creating=name in ("run", "prepare"))
    names = ("prepare", "train", "collect", "extract", "evaluate", "report", "lock") if name == "run" else (name,)
    for action in names:
        globals()[action](root, plan)
