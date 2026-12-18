"""Game rules. Internal moves are 0..8; readable files use cells 1..9.

Research boards use +1 for the deciding player, -1 for the rival, and 0 for empty.
"""

from dataclasses import dataclass

Board = tuple[int, ...]
EMPTY_BOARD: Board = (0,) * 9
WINNING_LINES = (
    (0, 1, 2), (3, 4, 5), (6, 7, 8),
    (0, 3, 6), (1, 4, 7), (2, 5, 8),
    (0, 4, 8), (2, 4, 6),
)
CELL_NAMES = (
    "top-left", "top-middle", "top-right", "middle-left", "center",
    "middle-right", "bottom-left", "bottom-middle", "bottom-right",
)


def winner(board: Board) -> int:
    for first, second, third in WINNING_LINES:
        if board[first] and board[first] == board[second] == board[third]:
            return board[first]
    return 0


def finished(board: Board) -> bool:
    return bool(winner(board)) or all(board)


def legal_moves(board: Board) -> tuple[int, ...]:
    if finished(board):
        return ()
    return tuple(cell for cell, mark in enumerate(board) if mark == 0)


def place_mark(board: Board, move: int, player: int = 1) -> Board:
    if player not in (-1, 1):
        raise ValueError("A player must be +1 or -1.")
    if type(move) is not int or move not in legal_moves(board):
        raise ValueError(f"Illegal move: {move!r} (internal indices are 0..8).")
    return board[:move] + (player,) + board[move + 1:]


def rival_view(board: Board) -> Board:
    return tuple(-mark for mark in board)


def board_text(board: Board) -> str:
    symbols = {1: "X", -1: "O", 0: "."}
    return " / ".join(" ".join(symbols[x] for x in board[row:row + 3])
                      for row in (0, 3, 6))


def parse_board(text: str) -> Board:
    symbols = {"X": 1, "O": -1, ".": 0}
    tokens = text.replace("/", " ").split()
    if len(tokens) != 9 or any(token not in symbols for token in tokens):
        raise ValueError("Expected nine board cells using X, O, and .")
    return tuple(symbols[token] for token in tokens)


def move_text(move: int) -> str:
    return f"{CELL_NAMES[move]} (cell {move + 1})" if 0 <= move < 9 else f"invalid cell {move}"


@dataclass
class LocalGame:
    """Absolute X/O marks for the graphical two-player game."""

    board: Board = EMPTY_BOARD
    turn: int = 1

    def play(self, move: int) -> bool:
        if type(move) is not int or move not in legal_moves(self.board):
            return False
        self.board = place_mark(self.board, move, self.turn)
        if not finished(self.board):
            self.turn = -self.turn
        return True
