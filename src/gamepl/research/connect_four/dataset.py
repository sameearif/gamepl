"""Sample independent legal games; split unique board/mirror groups before labeling."""

import csv
import random

from gamepl.games.connect_four import (
    EMPTY_BOARD, board_text, drop_disc, finished, group_key, legal_moves, parse_board, rival_view,
)
from gamepl.players.connect_four_players import TacticalPlayer
from gamepl.research.connect_four.files import (
    begin, file_hash, finish, load_plan, read_json, require, stage, write_json, write_table,
)


def sample_positions(games, seed):
    generator = random.Random(seed)
    tactical = TacticalPlayer()
    positions = set()
    for _ in range(games):
        board = EMPTY_BOARD
        while not finished(board):
            positions.add(board)
            # Mix within games to cover both competent and off-policy positions.
            move = generator.choice(legal_moves(board)) if generator.random() < 0.5 else tactical(board)
            board = rival_view(drop_disc(board, move))
    return sorted(positions)


def partition(boards, seed):
    groups = sorted({group_key(board) for board in boards})
    random.Random(seed).shuffle(groups)
    first, second = int(0.70 * len(groups)), int(0.85 * len(groups))
    assigned = {group: "training" if index < first else "validation" if index < second else "test"
                for index, group in enumerate(groups)}
    result = {name: [board for board in boards if assigned[group_key(board)] == name]
              for name in ("training", "validation", "test")}
    if any(not rows for rows in result.values()):
        raise ValueError("Too few distinct sampled groups. Increase --collection-games.")
    return result


def collect(arguments):
    from gamepl.players.connect_four_neural import NeuralPlayer

    root, plan = load_plan(arguments.run)
    if plan.get("prepared_benchmark"):
        from gamepl.research.connect_four.quality import ensure_quality
        for seed in plan["teacher_seeds"]:
            ensure_quality(root, seed, plan)
    pool = root / "position_pool"
    if plan.get("prepared_benchmark"):
        require(pool)
        if file_hash(root / "benchmark_plan.json") != plan["benchmark_plan_sha256"]:
            raise ValueError("The prepared benchmark plan changed after training.")
    elif begin(pool, {"games": plan["collection_games"], "seed": plan["collection_seed"], "split_seed": plan["split_seed"]}):
        boards = sample_positions(plan["collection_games"], plan["collection_seed"])
        splits = partition(boards, plan["split_seed"])
        for name, positions in splits.items():
            write_table(pool / f"{name}_boards.csv", [{"Board": board_text(board), "Mirror group": board_text(group_key(board))}
                                                     for board in positions])
        write_json(pool / "pool_details.json", {"games": plan["collection_games"], "boards": len(boards),
                   "split_counts": {name: len(rows) for name, rows in splits.items()}})
        finish(pool)
    for seed in plan["teacher_seeds"]:
        training = require(stage(root, seed, "train"))
        checkpoint = training / "trained_neural_policy.pt"
        folder = stage(root, seed, "collect")
        if not begin(folder, {"teacher": file_hash(checkpoint), "pool": file_hash(pool / "stage_complete.json")}):
            continue
        teacher = NeuralPlayer.load(checkpoint, plan["device"])
        counts = {}
        for name in ("training", "validation", "test"):
            with (pool / f"{name}_boards.csv").open(newline="") as stream:
                boards = [parse_board(row["Board"]) for row in csv.DictReader(stream)]
            write_table(folder / f"{name}_examples.csv", [{
                "Board (X = deciding player)": board_text(board), "Teacher column (1-7)": teacher(board) + 1,
                "Allowed columns": " ".join(str(column + 1) for column in legal_moves(board)),
                "Mirror group": board_text(group_key(board)),
            } for board in boards])
            counts[name] = len(boards)
        write_json(folder / "dataset_details.json", counts)
        (folder / "dataset_summary.md").write_text(
            "# Connect Four teacher examples\n\n" + "\n".join(f"- {name.title()}: {count:,} boards" for name, count in counts.items()) +
            "\n\nPositions come from independently seeded random/tactical games, not the neural teacher. "
            "Every teacher labels the same boards. Mirror images stay together. Duplicate boards are removed globally. "
            "The split is by board group, not by whole trajectory; related positions from one game may cross splits. "
            "This is a sampled distribution, not all Connect Four states.\n")
        finish(folder)
        print(f"Teacher {seed}: labeled {sum(counts.values()):,} sampled positions.", flush=True)


def load_examples(folder):
    require(folder)
    splits, seen, groups = {}, set(), set()
    for name in ("training", "validation", "test"):
        with (folder / f"{name}_examples.csv").open(newline="") as stream:
            rows = [{"board": parse_board(row["Board (X = deciding player)"]),
                     "move": int(row["Teacher column (1-7)"]) - 1} for row in csv.DictReader(stream)]
        boards = {row["board"] for row in rows}
        current_groups = {group_key(board) for board in boards}
        if not rows or len(boards) != len(rows) or boards & seen or current_groups & groups:
            raise ValueError("Empty split, duplicate boards, or mirror-group leakage.")
        if any(row["move"] not in legal_moves(row["board"]) for row in rows):
            raise ValueError("Illegal teacher label.")
        splits[name] = rows
        seen.update(boards)
        groups.update(current_groups)
    return splits
