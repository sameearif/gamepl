"""Descriptive output folders, readable tables, and provenance checks."""

import csv
import hashlib
import importlib.metadata
import json
import platform
import re
from pathlib import Path

OUTPUT_ROOT = Path("outputs/tic_tac_toe")
STAGES = {
    "train": "01_neural_training", "collect": "02_teacher_examples",
    "extract": "03_readable_policies", "evaluate": "04_game_evaluation",
    "verify": "05_behavior_checks",
}


def read_json(path):
    return json.loads(Path(path).read_text())


def write_json(path, data):
    Path(path).write_text(json.dumps(data, indent=2, allow_nan=False) + "\n")


def write_table(path, rows):
    if not rows:
        raise ValueError(f"Cannot write an empty table: {path}")
    with Path(path).open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def file_hash(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def source_hash():
    package = Path(__file__).resolve().parents[1]
    digest = hashlib.sha256()
    for path in sorted(package.rglob("*.py")):
        digest.update(str(path.relative_to(package)).encode())
        digest.update(path.read_bytes())
    return digest.hexdigest()


def software_versions():
    result = {"Python": platform.python_version(), "Platform": platform.platform()}
    for package in ("pygame", "torch", "numpy", "scikit-learn", "matplotlib"):
        try:
            result[package] = importlib.metadata.version(package)
        except importlib.metadata.PackageNotFoundError:
            result[package] = "not installed"
    return result


def run_folder(name):
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]*", name):
        raise ValueError("Run names may contain letters, numbers, underscores, and hyphens.")
    return OUTPUT_ROOT / name


def load_plan(name):
    root = run_folder(name)
    path = root / "run_settings.json"
    if not path.is_file():
        raise ValueError(f"No training plan for '{name}'. Run the train command first.")
    plan = read_json(path)
    if plan["software"] != software_versions():
        raise ValueError("The software environment differs from this run's training environment. Use the original environment or a new run name.")
    return root, plan


def stage_folder(root, seed, stage):
    return root / f"teacher_seed_{seed}" / STAGES[stage]


def check_stage(path):
    marker = path / "stage_complete.json"
    if not marker.is_file():
        raise ValueError(f"Stage is incomplete: {path}. Finish the preceding command or use a new run name.")
    record = read_json(marker)
    for name, expected in record["files"].items():
        artifact = path / name
        if not artifact.is_file() or file_hash(artifact) != expected:
            raise ValueError(f"Changed or missing output: {artifact}. Use a new run name.")
    return record


def begin_stage(path, settings):
    """Reuse only completed, unchanged stages with matching inputs and source."""
    expected = {"settings": settings, "source_sha256": source_hash()}
    if path.exists() and any(path.iterdir()):
        record = check_stage(path)
        if record["inputs"] != expected:
            raise ValueError(f"Settings or code changed for {path}. Choose a new --run name.")
        print(f"Already complete: {path}", flush=True)
        return False
    path.mkdir(parents=True, exist_ok=True)
    write_json(path / "stage_inputs.json", expected)
    return True


def finish_stage(path):
    inputs = read_json(path / "stage_inputs.json")
    artifacts = {str(file.relative_to(path)): file_hash(file)
                 for file in sorted(path.rglob("*"))
                 if file.is_file() and file.name != "stage_complete.json"}
    write_json(path / "stage_complete.json", {"inputs": inputs, "files": artifacts})


def require_stage(root, seed, name):
    path = stage_folder(root, seed, name)
    record = check_stage(path)
    if record["inputs"]["source_sha256"] != source_hash():
        raise ValueError("The source changed after this run began. Use a new --run name.")
    if name == "train" and record["inputs"]["settings"]["plan"] != read_json(root / "run_settings.json"):
        raise ValueError("The run plan changed after training. Use a new --run name.")
    return path
