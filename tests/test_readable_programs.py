import numpy as np
import pytest
from sklearn.tree import DecisionTreeClassifier, DecisionTreeRegressor

from gamepl.players.program_player import ProgramPlayer, program_text
from gamepl.research.dataset import reachable_boards
from gamepl.research.extraction import export_tree, make_program, ranking_residual
from gamepl.research.features import board_features, move_features
from gamepl.games.tic_tac_toe import legal_moves


@pytest.mark.parametrize("mode", ["board_cells", "board_tactics"])
def test_exported_board_tree_matches_fitted_classifier(mode):
    boards = reachable_boards()
    features = [board_features(board, mode) for board in boards]
    labels = [legal_moves(board)[0] for board in boards]
    model = DecisionTreeClassifier(max_depth=5, random_state=42).fit(features, labels)
    player = ProgramPlayer(make_program(mode, [export_tree(model, classifier=True)]))
    assert [player.raw_action(board) for board in boards] == list(model.predict(features))
    assert all(player(board) in legal_moves(board) for board in boards)


def test_after_move_features_separate_the_known_failure():
    board = (-1, 1, 0, 0, 1, 0, 0, -1, 0)
    assert move_features(board, 2, "move_tactics") == move_features(board, 8, "move_tactics")
    assert move_features(board, 2, "move_after_effects") != move_features(board, 8, "move_after_effects")
    win_board = (1, 1, 0, -1, -1, 0, 0, 0, 0)
    assert move_features(win_board, 2, "move_after_effects")[-3:] == (0, 0, 0)


def test_exported_scoring_tree_matches_regressor():
    pairs = [(board, move) for board in reachable_boards()[:100] for move in legal_moves(board)]
    features = [move_features(board, move, "move_after_effects") for board, move in pairs]
    model = DecisionTreeRegressor(max_depth=3, random_state=42).fit(features, [float(move == 4) for _, move in pairs])
    player = ProgramPlayer(make_program("move_after_effects", [export_tree(model)]))
    assert [player.scores(board)[move] for board, move in pairs] == pytest.approx(model.predict(features))


def test_ensemble_addition_legality_and_tie_breaking():
    program = make_program("ranking_ensemble", [{"score": 0.25}, {"score": 0.75}])
    player = ProgramPlayer(program)
    board = (1, -1, 0, 0, 0, 0, 0, 0, 0)
    assert player.scores(board)[2] == 0.5
    assert player(board) == 2
    assert "lowest cell number" in program_text(program)
    with pytest.raises(ValueError):
        player((1, 1, 1, -1, -1, 0, 0, 0, 0))


def test_ranking_residual_matches_cross_entropy_gradient():
    scores = np.zeros(5)
    labels = np.asarray([1., 0., 0., 1., 0.])
    groups = [(0, 2), (2, 5)]
    gradient = ranking_residual(scores, labels, groups)
    assert gradient == pytest.approx([0.5, -0.5, -1 / 3, 2 / 3, -1 / 3])

    def loss(values):
        return sum(np.log(np.exp(values[start:end]).sum()) - np.dot(labels[start:end], values[start:end])
                   for start, end in groups)

    epsilon = 1e-5
    numerical = (loss(scores + epsilon * gradient) - loss(scores - epsilon * gradient)) / (2 * epsilon)
    assert numerical == pytest.approx(-np.dot(gradient, gradient))
