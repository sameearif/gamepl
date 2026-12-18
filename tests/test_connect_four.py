import numpy as np
import pytest
import torch
from sklearn.tree import DecisionTreeClassifier, DecisionTreeRegressor

from gamepl.games.connect_four import (
    EMPTY_BOARD, WINNING_LINES, board_text, drop_disc, finished, group_key,
    legal_moves, mirrored, parse_board, rival_view, winner,
)
from gamepl.players.connect_four_neural import ConnectFourNetwork, NeuralPlayer
from gamepl.players.connect_four_players import Environment, SearchPlayer, TacticalPlayer
from gamepl.players.connect_four_program import ProgramPlayer
from gamepl.research.connect_four.dataset import partition, sample_positions
from gamepl.research.connect_four.extraction import export_tree, make_program, ranking_residual
from gamepl.research.connect_four.features import move_features
from gamepl.research.connect_four.verification import check_player, opening_prefix


def position(sequence):
    board = EMPTY_BOARD
    for index, column in enumerate(sequence):
        board = drop_disc(board, column, 1 if index % 2 == 0 else -1)
    return board


def test_gravity_full_columns_and_invalid_moves():
    board = position([0] * 6)
    assert len(WINNING_LINES) == 69
    assert 0 not in legal_moves(board)
    assert board[35] == 1 and board[0] == -1
    for column in (-1, 7, True, 0):
        with pytest.raises(ValueError):
            drop_disc(board, column)


@pytest.mark.parametrize("sequence", [[0, 6, 1, 6, 2, 6, 3], [0, 1, 0, 1, 0, 1, 0]])
def test_horizontal_and_vertical_wins_end_play(sequence):
    board = position(sequence)
    assert winner(board) == 1
    assert not legal_moves(board)
    with pytest.raises(ValueError):
        drop_disc(board, 4)


def test_diagonal_both_directions_and_full_board_draw():
    board = [0] * 42
    for row, column in [(5, 0), (4, 1), (3, 2), (2, 3)]:
        board[row * 7 + column] = 1
    for row, column in [(5, 1), (5, 2), (5, 3), (4, 2), (4, 3), (3, 3)]:
        board[row * 7 + column] = -1
    assert winner(tuple(board)) == winner(mirrored(tuple(board))) == 1
    row = (1, 1, -1, -1, 1, 1, -1)
    draw = tuple(mark if index % 2 == 0 else -mark for index in range(6) for mark in row)
    assert finished(draw) and winner(draw) == 0
    assert parse_board(board_text(draw)) == draw


def test_reference_players_win_and_block():
    win = position([0, 6, 1, 6, 2, 5])
    block = position([6, 0, 6, 1, 5, 2])
    assert TacticalPlayer()(win) == SearchPlayer(2)(win) == 3
    assert TacticalPlayer()(block) == 3
    environment = Environment(TacticalPlayer())
    board = environment.reset(learner_starts=False)
    assert board.count(-1) == 1 and board.count(1) == 0
    old = board
    with pytest.raises(ValueError):
        environment.step(9)
    assert environment.board == old


def test_sampling_is_reproducible_and_mirror_splits_do_not_leak():
    boards = sample_positions(40, 42)
    assert boards == sample_positions(40, 42)
    assert all(not finished(board) for board in boards)
    splits = partition(boards, 7)
    seen = set()
    for rows in splits.values():
        groups = {group_key(board) for board in rows}
        assert not groups & seen
        seen.update(groups)
    assert sum(map(len, splits.values())) == len(boards)
    assert group_key(boards[-1]) == group_key(mirrored(boards[-1]))
    assert len(opening_prefix(2)) == 57


def test_neural_masking_and_portable_checkpoint(tmp_path):
    network = ConnectFourNetwork(16)
    with torch.no_grad():
        for parameter in network.parameters():
            parameter.zero_()
        network.layers[-1].bias[0] = 100
        network.layers[-1].bias[3] = 10
    player = NeuralPlayer(network, torch.device("cpu"))
    board = position([0] * 6)
    assert player.raw_action(board) == 0
    assert player(board) == 3
    path = tmp_path / "teacher.pt"
    torch.save({"network_weights": network.state_dict(), "hidden_units": 16}, path)
    assert NeuralPlayer.load(path, "cpu")(board) == 3


def test_tree_exports_match_sklearn_and_ties_choose_lowest_column():
    boards = sample_positions(8, 7)
    labels = [legal_moves(board)[0] for board in boards]
    classifier = DecisionTreeClassifier(max_depth=3, random_state=42).fit(boards, labels)
    control = ProgramPlayer(make_program("board_cells", [export_tree(classifier, True)]))
    assert [control.raw_action(board) for board in boards] == list(classifier.predict(boards))
    pairs = [(board, column) for board in boards[:20] for column in legal_moves(board)]
    features = [move_features(board, column) for board, column in pairs]
    regressor = DecisionTreeRegressor(max_depth=3, random_state=42).fit(features, [float(column == 3) for _, column in pairs])
    player = ProgramPlayer(make_program("move_tactics", [export_tree(regressor)]))
    assert [player.scores(board)[column] for board, column in pairs] == pytest.approx(regressor.predict(features))
    tied = ProgramPlayer(make_program("squared_error_ensemble", [{"score": .25}, {"score": .75}]))
    assert tied(EMPTY_BOARD) == 0 and tied.scores(EMPTY_BOARD)[0] == .5


def test_ranking_gradient_and_tactical_counterexample():
    residual = ranking_residual(np.zeros(5), np.asarray([1., 0., 0., 1., 0.]), [(0, 2), (2, 5)])
    assert residual == pytest.approx([.5, -.5, -1 / 3, 2 / 3, -1 / 3])
    board = position([0, 6, 1, 6, 2, 5])
    checks = check_player(lambda _: 4, [board])
    assert checks["take_immediate_win"]["violations"] == 1
    assert checks["legality"]["violations"] == 0
    assert rival_view(rival_view(board)) == board
