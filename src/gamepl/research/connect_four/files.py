"""Connect Four run settings, provenance, and readable output stages."""

import hashlib
import re
from pathlib import Path

from gamepl.research.output_files import (
    file_hash, read_json, software_versions, write_json, write_table,
)

STAGES = {"train": "01_neural_training", "collect": "02_teacher_examples",
          "quality": "01b_teacher_quality",
          "extract": "03_readable_policies", "evaluate": "04_game_evaluation",
          "verify": "05_tactical_checks", "report": "06_research_report"}


def source_hash():
    package = Path(__file__).resolve().parents[2]
    paths = list((package / "research/connect_four").glob("*.py"))
    paths += [package / relative for relative in (
        "games/connect_four.py", "players/connect_four_players.py",
        "players/connect_four_neural.py", "players/connect_four_program.py",
        "players/neural_player.py", "research/output_files.py",
        "research/training.py",
    )]
    digest = hashlib.sha256()
    for path in sorted(paths):
        digest.update(str(path.relative_to(package)).encode())
        digest.update(path.read_bytes())
    return digest.hexdigest()


def run_folder(name):
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]*", name):
        raise ValueError("Use letters, numbers, underscores, and hyphens in run names.")
    return Path("outputs/connect_four") / name


def load_plan(name):
    root = run_folder(name)
    plan = read_json(root / "run_settings.json")
    if plan["software"] != software_versions() or plan["source_sha256"] != source_hash():
        raise ValueError("Code or software changed. Use the original environment or a new run name.")
    return root, plan


def stage(root, seed, name):
    return root / f"teacher_seed_{seed}" / STAGES[name]


def require(path):
    record = read_json(path / "stage_complete.json")
    if record["source_sha256"] != source_hash():
        raise ValueError("This Connect Four output belongs to different source code.")
    for name, digest in record["files"].items():
        if not (path / name).is_file() or file_hash(path / name) != digest:
            raise ValueError(f"Missing or changed output: {path / name}")
    return path


def begin(path, settings):
    if path.exists() and any(path.iterdir()):
        require(path)
        if read_json(path / "stage_settings.json") != settings:
            raise ValueError("Stage settings changed; use a new run name.")
        print(f"Already complete: {path}", flush=True)
        return False
    path.mkdir(parents=True, exist_ok=True)
    write_json(path / "stage_settings.json", settings)
    return True


def finish(path):
    write_json(path / "stage_complete.json", {
        "source_sha256": source_hash(),
        "files": {str(item.relative_to(path)): file_hash(item) for item in sorted(path.rglob("*"))
                  if item.is_file() and item.name != "stage_complete.json"},
    })
