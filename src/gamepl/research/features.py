"""Fixed, teacher-independent game predicates with readable feature names."""

from functools import cache

from gamepl.games.tic_tac_toe import CELL_NAMES, WINNING_LINES

MOVE_FEATURE_NAMES = [
    "This move wins immediately", "This move occupies an opponent winning cell",
    "This move creates a fork", "This move occupies an opponent fork cell",
    "This cell is the center", "This cell is a corner", "This cell is an edge",
]
AFTER_FEATURE_NAMES = MOVE_FEATURE_NAMES + [
    "Opponent immediate winning cells after this move",
    "Opponent fork cells after this move", "Our immediate winning cells after this move",
]


@cache
def winning_moves(board, player):
    return frozenset(cell for cell, mark in enumerate(board) if mark == 0 and any(
        cell in line and all(other == cell or board[other] == player for other in line)
        for line in WINNING_LINES))


@cache
def fork_moves(board, player):
    result = set()
    wins = winning_moves(board, player)
    for cell, mark in enumerate(board):
        if mark or cell in wins:
            continue
        following = board[:cell] + (player,) + board[cell + 1:]
        if len(winning_moves(following, player)) >= 2:
            result.add(cell)
    return frozenset(result)


def feature_names(mode):
    if mode == "board_cells":
        return [f"Mark in the {name} cell" for name in CELL_NAMES]
    if mode == "board_tactics":
        return feature_names("board_cells") + [f"{name}: {description}" for description in (
            "we can win here", "opponent can win here", "we can fork here", "opponent can fork here",
        ) for name in CELL_NAMES]
    if mode == "move_tactics":
        return MOVE_FEATURE_NAMES
    if mode == "move_after_effects":
        return AFTER_FEATURE_NAMES
    raise ValueError(f"Unknown feature set: {mode}")


@cache
def board_features(board, mode):
    if mode == "board_cells":
        return board
    if mode != "board_tactics":
        raise ValueError(f"Expected board features, received {mode}.")
    groups = (winning_moves(board, 1), winning_moves(board, -1),
              fork_moves(board, 1), fork_moves(board, -1))
    return board + tuple(int(cell in moves) for moves in groups for cell in range(9))


@cache
def move_features(board, cell, mode):
    basic = (
        int(cell in winning_moves(board, 1)), int(cell in winning_moves(board, -1)),
        int(cell in fork_moves(board, 1)), int(cell in fork_moves(board, -1)),
        int(cell == 4), int(cell in (0, 2, 6, 8)), int(cell in (1, 3, 5, 7)),
    )
    if mode == "move_tactics":
        return basic
    if mode != "move_after_effects":
        raise ValueError(f"Expected move features, received {mode}.")
    following = board[:cell] + (1,) + board[cell + 1:]
    after = (0, 0, 0) if basic[0] else (
        len(winning_moves(following, -1)), len(fork_moves(following, -1)),
        len(winning_moves(following, 1)),
    )
    return basic + after
