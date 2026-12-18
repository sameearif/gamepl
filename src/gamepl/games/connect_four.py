"""Connect Four rules. Row zero is the top; move indices are columns 0..6."""

from functools import lru_cache

ROWS, COLUMNS = 6, 7
EMPTY_BOARD = (0,) * (ROWS * COLUMNS)
WINNING_LINES = tuple(
    tuple((row + step * dr) * COLUMNS + column + step * dc for step in range(4))
    for row in range(ROWS) for column in range(COLUMNS)
    for dr, dc in ((0, 1), (1, 0), (1, 1), (1, -1))
    if 0 <= row + 3 * dr < ROWS and 0 <= column + 3 * dc < COLUMNS
)


@lru_cache(maxsize=100000)
def winner(board):
    for line in WINNING_LINES:
        first = board[line[0]]
        if first and all(board[cell] == first for cell in line):
            return first
    return 0


def finished(board):
    return bool(winner(board)) or all(board)


def legal_moves(board):
    return () if finished(board) else tuple(column for column in range(COLUMNS) if board[column] == 0)


def landing_cell(board, column):
    if type(column) is not int or not 0 <= column < COLUMNS or board[column]:
        raise ValueError("Choose a non-full column from 1 to 7.")
    return next(row * COLUMNS + column for row in range(ROWS - 1, -1, -1)
                if board[row * COLUMNS + column] == 0)


def drop_disc(board, column, player=1):
    if player not in (-1, 1) or finished(board):
        raise ValueError("The game is finished or the player is invalid.")
    cell = landing_cell(board, column)
    return board[:cell] + (player,) + board[cell + 1:]


def rival_view(board):
    return tuple(-mark for mark in board)


def mirrored(board):
    return tuple(board[row * COLUMNS + COLUMNS - 1 - column]
                 for row in range(ROWS) for column in range(COLUMNS))


def group_key(board):
    return min(board, mirrored(board))


def board_text(board):
    return " / ".join(" ".join({1: "X", -1: "O", 0: "."}[mark]
                               for mark in board[row * COLUMNS:(row + 1) * COLUMNS])
                      for row in range(ROWS))


def parse_board(text):
    tokens = text.replace("/", " ").split()
    if len(tokens) != 42 or any(token not in ("X", "O", ".") for token in tokens):
        raise ValueError("Expected six rows of seven cells using X, O, and .")
    return tuple({"X": 1, "O": -1, ".": 0}[token] for token in tokens)


@lru_cache(maxsize=100000)
def winning_moves(board, player=1):
    return frozenset(column for column in legal_moves(board)
                     if winner(drop_disc(board, column, player)) == player)
