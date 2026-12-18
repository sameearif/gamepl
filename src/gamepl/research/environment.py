"""Single-agent episodes; one step includes the rival's response."""

from gamepl.games.tic_tac_toe import (
    EMPTY_BOARD, finished, place_mark, rival_view, winner,
)


class TrainingEnvironment:
    def __init__(self, rival):
        self.rival = rival
        self.board = EMPTY_BOARD
        self.started = False

    def _rival_move(self):
        move = self.rival(rival_view(self.board))
        self.board = place_mark(self.board, move, -1)

    def reset(self, *, learner_starts: bool = True):
        self.board = EMPTY_BOARD
        self.started = True
        if not learner_starts:
            self._rival_move()
        return self.board

    def step(self, move: int):
        if not self.started or finished(self.board):
            raise ValueError("Call reset() before starting a new episode.")
        self.board = place_mark(self.board, move)
        if not finished(self.board):
            self._rival_move()
        done = finished(self.board)
        return self.board, float(winner(self.board)), done
