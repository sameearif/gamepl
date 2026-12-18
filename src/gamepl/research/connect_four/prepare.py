"""Freeze fresh benchmark groups and tactical cases before improved training."""

import csv
import shutil

from gamepl.games.connect_four import (
    EMPTY_BOARD, board_text, drop_disc, group_key, mirrored, parse_board,
)
from gamepl.research.connect_four.dataset import partition, sample_positions
from gamepl.research.connect_four.files import (
    begin, file_hash, finish, read_json, run_folder, write_json, write_table,
)


def tactical_cases():
    """Reachable immediate-win/block cases; no search labels or fabricated boards."""
    cases = []
    sequences = {
        "horizontal_win": [0, 6, 1, 6, 2, 5],
        "vertical_win": [0, 1, 0, 1, 0, 2],
        "horizontal_block": [6, 0, 6, 1, 5, 2],
        "vertical_block": [6, 0, 5, 0, 6, 0],
        "diagonal_win": [0, 1, 1, 2, 4, 2, 2, 3, 4, 3, 5, 3],
    }
    for name, moves in sequences.items():
        board = EMPTY_BOARD
        for index, column in enumerate(moves):
            board = drop_disc(board, column, 1 if index % 2 == 0 else -1)
        for reflected in (False, True):
            case = mirrored(board) if reflected else board
            cases.append({"name": name + ("_mirror" if reflected else ""), "board": case})
    return cases


def prepare(arguments):
    root, baseline = run_folder(arguments.run), run_folder(arguments.baseline)
    if arguments.reuse_pool:
        origin = run_folder(arguments.reuse_pool)
        if root == origin or (root / "run_settings.json").exists():
            raise ValueError("Reuse a frozen pool only in a new, untrained run.")
        source = origin / "position_pool"
        record = read_json(source / "stage_complete.json")
        for name, digest in record["files"].items():
            if file_hash(source / name) != digest:
                raise ValueError("The frozen source benchmark changed.")
        original_plan = read_json(origin / "benchmark_plan.json")
        if original_plan != read_json(source / "stage_settings.json"):
            raise ValueError("The frozen source benchmark plan changed.")
        settings = {**original_plan, "reused_pool_from": arguments.reuse_pool,
                    "reused_pool_sha256": file_hash(source / "stage_complete.json")}
        if (root / "benchmark_plan.json").exists() and read_json(root / "benchmark_plan.json") != settings:
            raise ValueError("The destination run already has a different benchmark plan.")
        root.mkdir(parents=True, exist_ok=True)
        destination = root / "position_pool"
        if not begin(destination, settings):
            return
        for name in ("training_boards.csv", "validation_boards.csv", "test_boards.csv",
                     "constructed_tactical_cases.csv", "pool_details.json"):
            shutil.copyfile(source / name, destination / name)
        write_json(root / "benchmark_plan.json", settings)
        finish(destination)
        print(f"Copied the unchanged frozen benchmark from {arguments.reuse_pool}; no resampling.", flush=True)
        return
    if root == baseline:
        raise ValueError("Use a new run name; the baseline must remain unchanged.")
    excluded, excluded_sources = set(), {}
    for run in dict.fromkeys([arguments.baseline, *arguments.exclude_runs]):
        prior = run_folder(run)
        if prior == root:
            raise ValueError("A new run cannot exclude its own benchmark.")
        baseline_pool = prior / "position_pool"
        marker = read_json(baseline_pool / "stage_complete.json")
        # Archived data can be checked even though diagnostic/training source has changed.
        for name, digest in marker["files"].items():
            if file_hash(baseline_pool / name) != digest:
                raise ValueError(f"A prior benchmark artifact changed: {run}")
        excluded_sources[run] = file_hash(baseline_pool / "stage_complete.json")
        for split in ("training", "validation", "test"):
            with (baseline_pool / f"{split}_boards.csv").open(newline="") as stream:
                excluded.update(group_key(parse_board(row["Board"])) for row in csv.DictReader(stream))
    cases = tactical_cases()
    excluded.update(group_key(case["board"]) for case in cases)
    settings = {"baseline_run": arguments.baseline,
                "baseline_pool_sha256": excluded_sources[arguments.baseline],
                "excluded_prior_benchmarks": excluded_sources,
                "collection_games": arguments.collection_games, "collection_seed": arguments.benchmark_seed,
                "split_seed": arguments.split_seed, "excluded_groups": len(excluded),
                "prepared_before_training": True,
                "quality_thresholds": {"max_missed_win_rate": 0.15, "max_unsafe_rate": 0.15,
                                       "min_random_win_rate": 0.80, "constructed_tactical_violations": 0}}
    root.mkdir(parents=True, exist_ok=True)
    plan_path = root / "benchmark_plan.json"
    if plan_path.exists() and read_json(plan_path) != settings:
        raise ValueError("Benchmark preparation settings changed; choose another run name.")
    if (root / "run_settings.json").exists() and not plan_path.exists():
        raise ValueError("Prepare the benchmark before training this new run.")
    pool = root / "position_pool"
    if not begin(pool, settings):
        return
    boards = [board for board in sample_positions(arguments.collection_games, arguments.benchmark_seed)
              if group_key(board) not in excluded]
    splits = partition(boards, arguments.split_seed)
    for name, positions in splits.items():
        write_table(pool / f"{name}_boards.csv", [
            {"Board": board_text(board), "Mirror group": board_text(group_key(board))} for board in positions])
    write_table(pool / "constructed_tactical_cases.csv", [
        {"Case": case["name"], "Board": board_text(case["board"])} for case in cases])
    write_json(pool / "pool_details.json", {"boards": len(boards), "games": arguments.collection_games,
               "split_counts": {name: len(rows) for name, rows in splits.items()},
               "constructed_cases": len(cases), "excluded_baseline_and_fixture_groups": len(excluded)})
    write_json(plan_path, settings)
    finish(pool)
    print(f"Frozen {len(boards):,} fresh boards and {len(cases)} constructed tactical cases before training.", flush=True)
