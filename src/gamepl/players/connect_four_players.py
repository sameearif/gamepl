"""Random, tactical, and explicitly depth-limited search reference players."""

import random
from functools import lru_cache

from gamepl.games.connect_four import (
    WINNING_LINES, drop_disc, finished, legal_moves, rival_view, winner, winning_moves,
)

CENTER_ORDER = (3, 2, 4, 1, 5, 0, 6)


class RandomPlayer:
    def __init__(self, seed=42):
        self.random = random.Random(seed)

    def __call__(self, board):
        moves = legal_moves(board)
        if not moves:
            raise ValueError("No legal columns remain.")
        return self.random.choice(moves)


class TacticalPlayer:
    """Win, block immediate defeat if possible, then prefer central safe columns."""

    def __call__(self, board):
        moves = legal_moves(board)
        if not moves:
            raise ValueError("No legal columns remain.")
        wins = winning_moves(board)
        if wins:
            return next(column for column in CENTER_ORDER if column in wins)
        safe = [column for column in CENTER_ORDER if column in moves and
                not winning_moves(drop_disc(board, column), -1)]
        return safe[0] if safe else next(column for column in CENTER_ORDER if column in moves)


class VariedTacticalPlayer:
    """Randomize among safe moves instead of repeating one fixed trajectory."""

    def __init__(self, seed):
        self.random = random.Random(seed)

    def __call__(self, board):
        moves = legal_moves(board)
        if not moves:
            raise ValueError("No legal columns remain.")
        wins = sorted(winning_moves(board))
        if wins:
            return self.random.choice(wins)
        safe = [column for column in moves if not winning_moves(drop_disc(board, column), -1)]
        candidates = safe or list(moves)
        return self.random.choices(candidates, weights=[4 - abs(column - 3) for column in candidates])[0]


def heuristic(board):
    score = 0
    weights = (0, 1, 8, 40, 1000)
    for line in WINNING_LINES:
        marks = [board[cell] for cell in line]
        if -1 not in marks:
            score += weights[marks.count(1)]
        if 1 not in marks:
            score -= weights[marks.count(-1)]
    return score + 3 * sum(board[row * 7 + 3] for row in range(6))


@lru_cache(maxsize=100000)
def search_value(board, remaining):
    result = winner(board)
    if result:
        return result * (100000 + remaining)
    if finished(board):
        return 0
    if remaining == 0:
        return heuristic(board)
    return max(-search_value(rival_view(drop_disc(board, column)), remaining - 1)
               for column in legal_moves(board))


class SearchPlayer:
    """Negamax reference with a fixed horizon, not a perfect solver."""

    def __init__(self, depth=3):
        if depth < 1:
            raise ValueError("Search depth must be positive.")
        self.depth = depth

    def __call__(self, board):
        moves = [column for column in CENTER_ORDER if column in legal_moves(board)]
        if not moves:
            raise ValueError("No legal columns remain.")
        return max(moves, key=lambda column: -search_value(
            rival_view(drop_disc(board, column)), self.depth - 1))


class VariedSearchPlayer:
    """Random search tie-breaking, with occasional off-policy moves in training."""

    def __init__(self, seed, depth=2, exploration=0.05):
        self.random = random.Random(seed)
        self.depth, self.exploration = depth, exploration

    def __call__(self, board):
        moves = legal_moves(board)
        if not moves:
            raise ValueError("No legal columns remain.")
        wins = sorted(winning_moves(board))
        if wins:
            return self.random.choice(wins)
        if self.random.random() < self.exploration:
            return self.random.choice(moves)
        values = {column: -search_value(rival_view(drop_disc(board, column)), self.depth - 1)
                  for column in moves}
        best = max(values.values())
        return self.random.choice([column for column in moves if values[column] == best])


class Environment:
    """Observations always keep the learner as +1, including when it plays second."""

    def __init__(self, rival):
        self.rival = rival
        self.board = None

    def reset(self, learner_starts=True, board=None):
        from gamepl.games.connect_four import EMPTY_BOARD
        if board is not None:
            if not legal_moves(board):
                raise ValueError("A curriculum start must be a nonterminal decision board.")
            self.board = tuple(board)
            return self.board
        self.board = EMPTY_BOARD
        if not learner_starts:
            self.board = drop_disc(self.board, self.rival(rival_view(self.board)), -1)
        return self.board

    def step(self, column):
        if self.board is None:
            raise ValueError("Reset the environment first.")
        self.board = drop_disc(self.board, column)
        if not finished(self.board):
            self.board = drop_disc(self.board, self.rival(rival_view(self.board)), -1)
        return self.board, float(winner(self.board)), finished(self.board)
