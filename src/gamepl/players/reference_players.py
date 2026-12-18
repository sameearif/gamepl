"""Seeded random play and exact minimax reference values."""

from functools import cache
from random import Random

from gamepl.games.tic_tac_toe import Board, legal_moves, place_mark, rival_view, winner


@cache
def best_outcome(board: Board) -> int:
    result = winner(board)
    if result:
        return result
    moves = legal_moves(board)
    return max((move_outcome(board, move) for move in moves), default=0)


def move_outcome(board: Board, move: int) -> int:
    return -best_outcome(rival_view(place_mark(board, move)))


class RandomPlayer:
    def __init__(self, seed: int = 42):
        self.random = Random(seed)

    def __call__(self, board: Board) -> int:
        moves = legal_moves(board)
        if not moves:
            raise ValueError("No moves remain; the game is over.")
        return self.random.choice(moves)


class PerfectPlayer:
    """Maximize eventual win/draw/loss; lowest cell index breaks ties."""

    def __call__(self, board: Board) -> int:
        moves = legal_moves(board)
        if not moves:
            raise ValueError("No moves remain; the game is over.")
        return max(moves, key=lambda move: move_outcome(board, move))
