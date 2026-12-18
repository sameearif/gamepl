"""Ordered, fingerprinted KRK research workflow and immutable evidence package."""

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

PLAN = {"version": 1, "teacher_seeds": [42, 7, 123], "split_seed": 830117,
        "validation_case_seed": 830119, "test_case_seed": 830123, "rollout_seed": 830129,
        "cases_per_distance_band": 8, "ply_budget": 100, "epochs": 100, "learning_rate": .001,
        "batch_size": 512, "device": "cpu", "distillation_states": 20000, "distillation_seed": 830137,
        "tree_depths": [4, 8, 12], "ensemble_depths": [2, 3], "ensemble_counts": [10, 30], "ensemble_rate": .1,
        "rule_audit_positions": 10000, "rule_audit_seed": 234199,
        "method": "exact_supervised_KRK_values_with_separate_unshielded_and_tablebase_certified_modes"}


def write(path, value):
    path.write_text(json.dumps(value, indent=2, allow_nan=False) + "\n")


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def source_hash():
    package = Path(__file__).resolve().parents[2]
    paths = list((package / "research/chess").glob("*.py"))
    paths += [package / p for p in ("games/chess.py", "players/chess_players.py", "ui/chess_window.py", "cli.py")]
    items = {str(p.relative_to(package)): p.read_bytes() for p in paths}
    items["PROJECT/pyproject.toml"] = (package.parents[1] / "pyproject.toml").read_bytes()
    result = hashlib.sha256()
    for name, content in sorted(items.items()):
        result.update(name.encode())
        result.update(content)
    return result.hexdigest()


def versions():
    return {"python": sys.version, **{p: importlib.metadata.version(p) for p in
          ("torch", "numpy", "scikit-learn", "matplotlib", "pygame", "pytest", "chess")}}


def require(folder):
    record = json.loads((folder / "stage_complete.json").read_text())
    if record["source_sha256"] != source_hash():
        raise ValueError("Chess source changed; use a new run name or the archived source.")
    for name, expected in record["files"].items():
        if not (folder / name).is_file() or digest(folder / name) != expected:
            raise ValueError(f"Changed or missing Chess result: {folder / name}")
    return record


@contextmanager
def stage(folder, prerequisites=()):
    for p in prerequisites:
        require(p)
    inputs = {str(p): digest(p / "stage_complete.json") for p in prerequisites}
    if folder.exists() and any(folder.iterdir()):
        if require(folder)["inputs"] != inputs:
            raise ValueError("Chess inputs changed; use a new run name.")
        print(f"Already complete: {folder}", flush=True)
        yield False
        return
    folder.mkdir(parents=True, exist_ok=True)
    fingerprint = source_hash()
    yield True
    if source_hash() != fingerprint:
        raise ValueError("Chess code changed during execution; no completion marker written.")
    write(folder / "stage_complete.json", {"source_sha256": fingerprint, "inputs": inputs,
          "files": {str(p.relative_to(folder)): digest(p) for p in sorted(folder.rglob("*")) if p.is_file()}})


def root_for(name):
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]*", name):
        raise ValueError("Use letters, numbers, underscores and hyphens in run names.")
    return Path("outputs/chess") / name


def verify(destination):
    entries = json.loads((destination / "manifest.json").read_text())
    for name, expected in entries.items():
        path = destination / name
        if not path.is_file() or digest(path) != expected:
            raise ValueError(f"Chess archive integrity failure: {path}")
    print(f"Verified {len(entries)} frozen Chess files.", flush=True)


def run(name):
    from gamepl.research.chess.tablebase import Tablebase, cached_build
    from gamepl.research.chess.differential import audit
    from gamepl.research.chess.learning import prepare, train, extract
    from gamepl.research.chess.evaluation import evaluate
    from gamepl.research.chess.report import build
    root = root_for(name)
    expected = {**PLAN, "source_sha256": source_hash(), "software": versions()}
    if (root / "run_settings.json").exists():
        if json.loads((root / "run_settings.json").read_text()) != expected:
            raise ValueError("Chess source/settings/environment changed; use a new run name.")
    else:
        if root.exists() and any(root.iterdir()):
            raise ValueError("Refusing to overwrite a nonempty Chess run.")
        root.mkdir(parents=True, exist_ok=True)
        write(root / "run_settings.json", expected)
    with stage(root / "00_reference") as execute:
        if execute:
            cached_build(root / "00_reference")
            write(root / "00_reference/differential_audit.json", audit(PLAN["rule_audit_positions"], PLAN["rule_audit_seed"]))
    table = Tablebase.load(root / "00_reference/tablebase.npz")
    with stage(root / "00_data", [root / "00_reference"]) as execute:
        if execute:
            prepare(root / "00_data", table, expected)
    data = np.load(root / "00_data/examples.npz")
    for seed in PLAN["teacher_seeds"]:
        teacher = root / f"teacher_seed_{seed}/01_teacher"
        with stage(teacher, [root / "00_data"]) as execute:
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
            evaluate(root, root / "03_validation", expected, table, "validation")
    with stage(root / "04_test", [root / "03_validation"]) as execute:
        if execute:
            evaluate(root, root / "04_test", expected, table, "test")
    with stage(root / "05_report", [root / "04_test"]) as execute:
        if execute:
            build(root, root / "05_report", expected)
    lock(root, expected)


def lock(root, plan):
    destination = Path("artifacts/chess") / root.name
    if destination.exists():
        verify(destination)
        return
    for marker in root.rglob("stage_complete.json"):
        require(marker.parent)
    require(root / "05_report")
    if not all(json.loads((root / s / "gate.json").read_text())["passed"] for s in ("03_validation", "04_test")):
        raise ValueError("Cannot lock failed KRK gates.")
    tests = subprocess.run([sys.executable, "-m", "pytest", "-q"], text=True, capture_output=True)
    if tests.returncode:
        raise ValueError("Tests failed before Chess lock:\n" + tests.stdout + tests.stderr)
    smoke = subprocess.run([sys.executable, "-m", "gamepl.research.chess.smoke", str(root / "ui_smoke.png"),
            str(root / "00_reference/tablebase.npz"), str(root / "teacher_seed_42/01_teacher/policy.pt")],
            env=dict(os.environ, SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy"), text=True, capture_output=True)
    if smoke.returncode:
        raise ValueError("Chess UI smoke failed:\n" + smoke.stdout + smoke.stderr)
    write(root / "validation.json", {"tests": tests.stdout, "ui": smoke.stdout, "software": versions()})
    write(root / "completion.json", {"status": "ready_for_next_game_certified_KRK_pilot", "plan": plan,
          "limits": "KRK only; certified wins rely on runtime exact tablebase; unshielded results are separate.",
          "stages": {str(p.parent.relative_to(root)): digest(p) for p in root.rglob("stage_complete.json")}})
    installed = subprocess.run([sys.executable, "-m", "pip", "freeze", "--all"], text=True, capture_output=True, check=True)
    (root / "environment.txt").write_text(installed.stdout)
    destination.mkdir(parents=True)
    shutil.copytree(root, destination / "experiment")
    reproduction = destination / "reproduction"
    reproduction.mkdir()
    for folder in ("src", "tests", "docs"):
        shutil.copytree(folder, reproduction / folder, ignore=shutil.ignore_patterns("__pycache__", "*.pyc", "*.egg-info"))
    for name in ("README.md", "requirements.txt", "pyproject.toml"):
        shutil.copyfile(name, reproduction / name)
    write(destination / "package_versions.json", versions())
    (destination / "README.md").write_text(
        "# Frozen Chess KRK endgame pilot\n\nRead [the report](experiment/05_report/report.md). "
        "This is king-and-rook versus king, not full-game Chess. Certified mode requires a runtime exact tablebase; "
        "its guaranteed mates are not evidence of standalone learned Chess ability. Unshielded play is reported separately. "
        "The reference table was generated locally; python-chess is a test-only rule oracle, not the game engine.\n\n"
        "Source, data, models, every candidate, portable programs, complete moves, counters, audits, protocol, dependencies "
        "and game preview are included. Verify with `python -m gamepl chess verify-lock --run " + root.name + "`.\n")
    write(destination / "manifest.json", {str(p.relative_to(destination)): digest(p)
                                          for p in sorted(destination.rglob("*")) if p.is_file()})
    verify(destination)
    print(f"Chess KRK complete and locked: {destination}", flush=True)


def register(commands):
    parser = commands.add_parser("chess", help="Scoped king-and-rook versus king game and research workflow.")
    sub = parser.add_subparsers(dest="chess_stage", required=True)
    playing = sub.add_parser("play")
    playing.add_argument("--tablebase", type=Path)
    playing.add_argument("--fen")
    group = playing.add_mutually_exclusive_group()
    group.add_argument("--checkpoint", type=Path)
    group.add_argument("--program", type=Path)
    for name in ("run", "verify-lock"):
        item = sub.add_parser(name)
        item.add_argument("--run", default="final_run")


def dispatch(arguments):
    if arguments.chess_stage == "play":
        from gamepl.ui.chess_window import ChessWindow
        ChessWindow(arguments.tablebase, arguments.checkpoint, arguments.program, arguments.fen).run()
    elif arguments.chess_stage == "verify-lock":
        root_for(arguments.run)
        verify(Path("artifacts/chess") / arguments.run)
    else:
        run(arguments.run)
