"""Independent correctness checks for rules, oracle, splits and policy execution."""

from collections import deque
import json

import numpy as np
import pytest
import torch

from gamepl.games.sokoban import Level, State, legal_moves, parse_level, render_ascii, solved, step
from gamepl.players.sokoban_neural import NeuralPlayer, SokobanNetwork
from gamepl.players.sokoban_program import ProgramPlayer, batch_scores, tree_value
from gamepl.research.sokoban.data import generate_levels, layout_key
from gamepl.research.sokoban.evaluation import rollout
from gamepl.research.sokoban.extraction import export_tree, program
from gamepl.research.sokoban.features import FEATURE_NAMES, board_features, move_features
from gamepl.research.sokoban.pipeline import require, stage
from gamepl.research.sokoban.solver import distances, optimal_moves, predecessors, solution, states

TINY = "#####\n# . #\n# $ #\n# @ #\n#####"


def forward_distance(level, initial):
    queue, visited = deque([(initial, 0)]), {initial}
    while queue:
        state, distance = queue.popleft()
        if solved(level, state):
            return distance
        for action in range(4):
            following = step(level, state, action)
            if following is not None and following not in visited:
                visited.add(following)
                queue.append((following, distance + 1))
    return None


def test_push_win_and_no_pulling():
    level, initial = parse_level(TINY)
    following = step(level, initial, 0)
    assert solved(level, following)
    assert initial.boxes == (12,) and initial.player == 17
    assert step(level, following, 2).boxes == following.boxes
    assert step(level, initial, 2) is None
    assert step(level, following, 0) is None  # Cannot push a box through the boundary.


def test_cannot_push_two_boxes():
    level, initial = parse_level("######\n# .. #\n# $$@#\n#    #\n######")
    assert step(level, initial, 3) is None


def test_neighbors_do_not_wrap_and_invalid_action_rejected():
    level = Level(3, 3, tuple(range(9)), (1,))
    assert level.neighbor(2, 1) == -1
    assert level.neighbor(3, 3) == -1
    with pytest.raises(ValueError):
        step(level, State(0, (1,)), 4)


@pytest.mark.parametrize("text", ["###\n##", "###\n#x#\n###", "###\n#.#\n###", "####\n#@@#\n#$.#\n####"])
def test_invalid_level_rejected(text):
    with pytest.raises(ValueError):
        parse_level(text)


def test_state_validation_and_ascii_roundtrip():
    level, state = parse_level(TINY)
    other, recovered = parse_level(render_ascii(level, state))
    assert level == other and state == recovered
    with pytest.raises(ValueError):
        level.validate(State(12, (12,)))
    with pytest.raises(ValueError):
        level.validate(State(17, (0,)))


@pytest.mark.parametrize("text", [TINY, "#####\n# . #\n# $$#\n#@. #\n#####"])
def test_reverse_solver_matches_independent_forward_bfs_on_entire_tiny_domain(text):
    level, initial = parse_level(text)
    table = distances(level)
    for state in states(level):
        assert table.get(state) == forward_distance(level, state)
        for predecessor in predecessors(level, state):
            assert any(step(level, predecessor, a) == state for a in range(4))
    path = solution(level, initial, table)
    if path is not None:
        state = initial
        for a in path:
            state = step(level, state, a)
        assert solved(level, state) and len(path) == table[initial]


def test_corner_deadlock_and_optimal_actions():
    level, initial = parse_level(TINY)
    table = distances(level)
    assert optimal_moves(level, initial, table) == (0,)
    deadlock = State(17, (6,))
    assert deadlock not in table and solution(level, deadlock, table) is None


def test_generated_layouts_distinct_solvable_and_reproducible():
    levels = generate_levels(6, seed=1234)
    assert levels == generate_levels(6, seed=1234)
    assert len({layout_key(level) for level in levels}) == 6
    for level in levels:
        assert len(level.goals) == 2
        assert max(distances(level).values()) >= 10


def test_layout_key_groups_rotations_and_reflections():
    level = generate_levels(1, seed=45)[0]
    def rotate(p):
        r, c = divmod(p, 6)
        return c * 6 + 5 - r
    rotated = Level(6, 6, tuple(map(rotate, level.floor)), tuple(map(rotate, level.goals)))
    reflected = Level(6, 6, tuple(p // 6 * 6 + 5 - p % 6 for p in level.floor),
                      tuple(p // 6 * 6 + 5 - p % 6 for p in level.goals))
    assert layout_key(level) == layout_key(rotated) == layout_key(reflected)


def test_features_legal_mask_and_runtime_does_not_query_exact_solver(monkeypatch):
    from gamepl.research.sokoban import solver
    def forbidden(*args):
        raise AssertionError("Inference must not query the oracle")
    monkeypatch.setattr(solver, "distances", forbidden)
    level, _ = parse_level("######\n# . .#\n# $ $#\n# @  #\n#    #\n######")
    state = State(20, (14, 16))
    level.validate(state)
    x, mask = move_features(level, state)
    assert x.shape == (4, len(FEATURE_NAMES)) and np.isfinite(x).all()
    assert tuple(np.flatnonzero(mask)) == legal_moves(level, state)
    player = NeuralPlayer(SokobanNetwork())
    assert player(level, state) in legal_moves(level, state)


def test_neural_checkpoint_roundtrip(tmp_path):
    network = SokobanNetwork()
    path = tmp_path / "policy.pt"
    torch.save({"architecture": "sokoban_shared_24_64_64_v1", "state_dict": network.state_dict()}, path)
    loaded = NeuralPlayer.load(path)
    x = torch.randn(7, 4, len(FEATURE_NAMES))
    assert torch.equal(network(x), loaded.network(x))


@pytest.mark.parametrize("classifier", [False, True])
def test_export_matches_sklearn_and_scalar_interpreter(classifier):
    from sklearn.tree import DecisionTreeClassifier, DecisionTreeRegressor
    rng = np.random.default_rng(99)
    x = rng.normal(size=(100, 5)).astype(np.float32)
    y = rng.integers(0, 4, size=100) if classifier else rng.normal(size=100)
    model = (DecisionTreeClassifier if classifier else DecisionTreeRegressor)(max_depth=4, random_state=42).fit(x, y)
    tree = export_tree(model, classifier)
    scalar = np.array([tree_value(tree, row) for row in x])
    if classifier:
        assert np.array_equal(scalar.argmax(axis=1), model.predict(x))
    else:
        assert np.allclose(scalar, model.predict(x), rtol=0, atol=1e-12)
    candidate = program("board_tree" if classifier else "move_tree", [tree])
    vector = batch_scores(candidate, x, x)
    assert np.array_equal(scalar, vector)


def test_portable_player_masks_and_breaks_ties(tmp_path):
    level, state = parse_level("######\n# . .#\n# $ $#\n# @  #\n#    #\n######")
    candidate = program("board_tree", [{"value": [0., 0., 0., 0.]}])
    path = tmp_path / "program.json"
    path.write_text(json.dumps(candidate))
    assert ProgramPlayer.load(path)(level, state) == min(legal_moves(level, state))
    assert board_features(level, state).shape == (144,)


def test_rollout_distinguishes_solved_loop_and_deadlock():
    level, initial = parse_level(TINY)
    table = distances(level)
    assert rollout(level, initial, lambda l, s: 0, table)["outcome"] == "solved"
    loop = lambda l, s: 3 if s.player == initial.player else 1
    assert rollout(level, initial, loop, table)["outcome"] == "loop"
    assert rollout(level, State(17, (6,)), loop, table)["outcome"] == "deadlock"
    assert rollout(level, initial, lambda l, s: 2, table)["outcome"] == "illegal"


def test_stage_integrity_reuse_and_tamper_rejection(tmp_path):
    path = tmp_path / "stage"
    with stage(path) as run:
        assert run
        (path / "result.txt").write_text("original")
    assert require(path)
    with stage(path) as run:
        assert not run
    (path / "result.txt").write_text("changed")
    with pytest.raises(ValueError, match="changed"):
        require(path)
