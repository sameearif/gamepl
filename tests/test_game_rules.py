import pytest

from gamepl.games.tic_tac_toe import (
    EMPTY_BOARD, LocalGame, board_text, finished, legal_moves, parse_board,
    place_mark, rival_view, winner,
)
from gamepl.players.reference_players import PerfectPlayer, best_outcome, move_outcome
from gamepl.research.environment import TrainingEnvironment


def test_board_notation_round_trip():
    board = (1, -1, 0, 0, 1, 0, -1, 0, 0)
    assert parse_board(board_text(board)) == board
    with pytest.raises(ValueError):
        parse_board("X O .")


def test_invalid_moves_do_not_change_local_game():
    game = LocalGame()
    assert game.play(0)
    before = (game.board, game.turn)
    for move in (-1, 9, True, 0):
        assert not game.play(move)
        assert (game.board, game.turn) == before


def test_win_draw_and_terminal_rejection():
    game = LocalGame()
    for move in (0, 3, 1, 4, 2):
        assert game.play(move)
    assert winner(game.board) == 1
    assert legal_moves(game.board) == ()
    assert not game.play(8)
    draw = LocalGame()
    for move in (0, 1, 2, 4, 3, 5, 7, 6, 8):
        assert draw.play(move)
    assert finished(draw.board) and winner(draw.board) == 0


def test_environment_uses_learner_perspective_and_atomic_invalid_moves():
    environment = TrainingEnvironment(PerfectPlayer())
    board = environment.reset(learner_starts=False)
    assert board.count(-1) == 1
    with pytest.raises(ValueError):
        environment.step(0)
    assert environment.board == board
    board, reward, done = environment.step(4)
    assert board.count(1) == 1 and board.count(-1) == 2
    assert reward == 0 and not done


def test_perfect_player_cannot_lose_to_any_legal_opponent():
    perfect = PerfectPlayer()

    def explore(board, turn, protected_player):
        if finished(board):
            assert winner(board) in (0, protected_player)
            return
        perspective = board if turn == 1 else rival_view(board)
        moves = (perfect(perspective),) if turn == protected_player else legal_moves(board)
        for move in moves:
            explore(place_mark(board, move, turn), -turn, protected_player)

    for player in (1, -1):
        explore(EMPTY_BOARD, 1, player)
    assert best_outcome(EMPTY_BOARD) == 0
    assert all(move_outcome(EMPTY_BOARD, move) == 0 for move in range(9))
