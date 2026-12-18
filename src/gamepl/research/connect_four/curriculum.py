"""Reward-only tactical restarts, disjoint from explicit benchmark groups."""

import csv

from gamepl.games.connect_four import drop_disc, finished, group_key, legal_moves, parse_board, winning_moves
from gamepl.research.connect_four.dataset import sample_positions
from gamepl.research.connect_four.files import require


def benchmark_groups(root):
    pool = require(root / "position_pool")
    groups = set()
    for split in ("training", "validation", "test"):
        with (pool / f"{split}_boards.csv").open(newline="") as stream:
            groups.update(group_key(parse_board(row["Board"])) for row in csv.DictReader(stream))
    with (pool / "constructed_tactical_cases.csv").open(newline="") as stream:
        groups.update(group_key(parse_board(row["Board"])) for row in csv.DictReader(stream))
    return groups


def make_curriculum(root, seed):
    excluded = benchmark_groups(root)
    wins, blocks = [], []
    for board in sample_positions(500, seed + 70000):
        if group_key(board) in excluded:
            continue
        immediate = winning_moves(board)
        if immediate:
            wins.append(board)
        elif winning_moves(board, -1):
            # Include only positions where at least one move really prevents the loss.
            if any(finished(drop_disc(board, move)) or not winning_moves(drop_disc(board, move), -1)
                   for move in legal_moves(board)):
                blocks.append(board)
    if not wins or not blocks:
        raise ValueError("Could not build both tactical training pools; use a new teacher seed.")
    return wins, blocks
