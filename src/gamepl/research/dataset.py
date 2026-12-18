"""Enumerate decision boards and collect readable neural-teacher examples."""

import csv
import random
from functools import cache

from gamepl.games.tic_tac_toe import (
    EMPTY_BOARD, board_text, finished, legal_moves, parse_board, place_mark, rival_view,
)
from gamepl.research.output_files import (
    begin_stage, file_hash, finish_stage, load_plan, read_json, require_stage,
    stage_folder, write_json, write_table,
)

SPLIT_FILES = {
    "training": "training_examples.csv", "validation": "validation_examples.csv",
    "test": "test_examples.csv",
}


@cache
def reachable_boards():
    visited, decisions = set(), set()

    def visit(board, player):
        if board in visited:
            return
        visited.add(board)
        if finished(board):
            return
        decisions.add(board if player == 1 else rival_view(board))
        for move in legal_moves(board):
            visit(place_mark(board, move, player), -player)

    visit(EMPTY_BOARD, 1)
    return tuple(sorted(decisions))


@cache
def symmetry_group(board):
    variants = []
    for _ in range(4):
        variants.append(board)
        variants.append(tuple(board[row * 3 + (2 - column)]
                              for row in range(3) for column in range(3)))
        board = tuple(board[(2 - column) * 3 + row]
                      for row in range(3) for column in range(3))
    return min(variants)


def split_boards(seed=42):
    boards = reachable_boards()
    groups = sorted({symmetry_group(board) for board in boards})
    random.Random(seed).shuffle(groups)
    training_end, validation_end = int(len(groups) * 0.70), int(len(groups) * 0.85)
    assignment = {group: "training" if index < training_end else
                  "validation" if index < validation_end else "test"
                  for index, group in enumerate(groups)}
    return {name: [board for board in boards if assignment[symmetry_group(board)] == name]
            for name in SPLIT_FILES}


def collect_examples(arguments):
    from gamepl.players.neural_player import NeuralPlayer

    root, plan = load_plan(arguments.run)
    for seed in plan["teacher_seeds"]:
        training = require_stage(root, seed, "train")
        checkpoint = training / "trained_neural_policy.pt"
        teacher = NeuralPlayer.load(checkpoint, plan["device"])
        folder = stage_folder(root, seed, "collect")
        inputs = {"teacher_sha256": file_hash(checkpoint), "split_seed": plan["split_seed"],
                  "device": str(teacher.device)}
        if not begin_stage(folder, inputs):
            continue
        splits = split_boards(plan["split_seed"])
        details = {**inputs, "splits": {}}
        for name, boards in splits.items():
            rows = []
            for board in boards:
                move = teacher(board)
                rows.append({"Board (X = deciding player, O = rival)": board_text(board),
                             "Teacher move (cell 1-9)": move + 1,
                             "Allowed cells": " ".join(str(cell + 1) for cell in legal_moves(board)),
                             "Rotation/reflection group": board_text(symmetry_group(board))})
            path = folder / SPLIT_FILES[name]
            write_table(path, rows)
            details["splits"][name] = {
                "boards": len(boards), "groups": len({symmetry_group(board) for board in boards}),
                "sha256": file_hash(path),
            }
        write_json(folder / "dataset_details.json", details)
        lines = [f"# Teacher examples: seed {seed}", "",
                 "Each board is a decision state. X is the deciding player, O the rival, and . an empty cell.",
                 "Cells are numbered 1-9, left to right and top to bottom.", "",
                 "| Split | Boards | Symmetry groups |", "|---|---:|---:|"]
        for name, counts in details["splits"].items():
            lines.append(f"| {name.title()} | {counts['boards']} | {counts['groups']} |")
        lines += ["", "Rotations and reflections stay in the same split. The teacher labels every orientation "
                  "separately; symmetry-invariant decisions are not assumed. These are all unique reachable "
                  "nonterminal boards, not a sample weighted by gameplay frequency.", ""]
        (folder / "dataset_summary.md").write_text("\n".join(lines))
        finish_stage(folder)
        print(f"Teacher {seed}: labeled {sum(len(rows) for rows in splits.values()):,} decision boards.", flush=True)


def load_examples(folder):
    details = read_json(folder / "dataset_details.json")
    splits, seen_boards, seen_groups = {}, set(), set()
    for name, filename in SPLIT_FILES.items():
        path = folder / filename
        if file_hash(path) != details["splits"][name]["sha256"]:
            raise ValueError(f"Dataset changed: {path}")
        with path.open(newline="") as stream:
            rows = [{"board": parse_board(row["Board (X = deciding player, O = rival)"]),
                     "move": int(row["Teacher move (cell 1-9)"]) - 1}
                    for row in csv.DictReader(stream)]
        if not rows:
            raise ValueError(f"Empty dataset split: {name}")
        boards = {row["board"] for row in rows}
        groups = {symmetry_group(board) for board in boards}
        if len(boards) != len(rows) or boards & seen_boards or groups & seen_groups:
            raise ValueError("Duplicate boards or symmetry leakage in dataset splits.")
        if any(row["move"] not in legal_moves(row["board"]) for row in rows):
            raise ValueError("The teacher examples contain an illegal move.")
        seen_boards.update(boards)
        seen_groups.update(groups)
        splits[name] = rows
    if seen_boards != set(reachable_boards()):
        raise ValueError("Dataset does not cover exactly the reachable decision boards.")
    return splits
