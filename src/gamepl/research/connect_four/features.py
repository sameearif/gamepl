"""Teacher-independent action-relative tactical features."""

from functools import lru_cache

from gamepl.games.connect_four import WINNING_LINES, drop_disc, landing_cell, winner, winning_moves

FEATURE_NAMES = ["Wins immediately", "Occupies an opponent winning column",
                 "Opponent winning columns after move", "Our winning columns after move",
                 "Creates at least two immediate threats", "Distance from center column",
                 "Landing row (zero at top)", "Our open three-disc lines after move",
                 "Opponent open three-disc lines after move"]


@lru_cache(maxsize=100000)
def move_features(board, column):
    following = drop_disc(board, column)
    wins = winner(following) == 1
    opponent_threats = 0 if wins else len(winning_moves(following, -1))
    own_threats = 0 if wins else len(winning_moves(following, 1))
    own_lines = rival_lines = 0
    for line in WINNING_LINES:
        marks = [following[cell] for cell in line]
        own_lines += marks.count(1) == 3 and marks.count(0) == 1
        rival_lines += marks.count(-1) == 3 and marks.count(0) == 1
    return (int(wins), int(column in winning_moves(board, -1)), opponent_threats, own_threats,
            int(own_threats >= 2), abs(column - 3), landing_cell(board, column) // 7,
            own_lines, rival_lines)
