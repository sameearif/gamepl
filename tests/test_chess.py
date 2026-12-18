"""Original KRK rules, independent legal oracle, policy isolation and exports."""

import json
import random

import numpy as np
import pytest
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.tree import DecisionTreeRegressor
import torch

from gamepl.games.chess import (Move, State, TRANSFORMS, apply_unchecked, canonical_id, from_id,
    in_check, legal_moves, legal_position, parse_fen, state_id, step, terminal, to_fen)
from gamepl.players.chess_players import (ChessNetwork, NeuralValue, ProgramValue, choose, features, program_values, values)
from gamepl.research.chess.differential import audit
from gamepl.research.chess.learning import export_tree, extract
from gamepl.research.chess.pipeline import require, stage
from gamepl.research.chess.tablebase import predecessors


@pytest.mark.parametrize("state", [State(18, 0, 63), State(42, 56, 58, 1), State(42, 49, 56, 1), State(0, -1, 63)])
def test_krk_fen_and_index_roundtrip(state):
    assert parse_fen(to_fen(state)) == state
    if state.rook >= 0:
        assert from_id(state_id(state)) == state


@pytest.mark.parametrize("state", [State(0, 0, 63), State(0, 4, 1), State(0, 4, 0), State(0, 7, 63, 0), State(64, 1, 3)])
def test_illegal_positions_rejected(state):
    assert not legal_position(state)
    with pytest.raises(ValueError):
        legal_moves(state)


def test_mate_stalemate_and_material_draw_are_distinct():
    assert terminal(State(42, 56, 58, 1)) == "checkmate"
    assert terminal(State(42, 49, 56, 1)) == "stalemate"
    assert terminal(State(0, -1, 63)) == "insufficient_material"


def test_rook_cannot_jump_king_or_capture_enemy_king():
    s = State(16, 0, 63)
    assert Move("R", 8) in legal_moves(s)
    assert Move("R", 24) not in legal_moves(s)
    assert Move("R", 16) not in legal_moves(s)
    checked = State(42, 56, 58, 1)
    assert in_check(checked)


def test_rook_capture_only_if_not_protected():
    unprotected = State(0, 55, 63, 1)
    captured = step(unprotected, Move("k", 55))
    assert captured.rook == -1 and terminal(captured) == "insufficient_material"
    protected = State(45, 54, 63, 1)
    assert Move("k", 54) not in legal_moves(protected)


def test_illegal_move_does_not_mutate_state():
    s = State(18, 0, 63)
    with pytest.raises(ValueError):
        step(s, Move("R", 9))
    assert s == State(18, 0, 63)


def test_independent_rule_oracle():
    result = audit(1500, seed=271811)
    assert result["disagreements"] == 0 and result["successors_checked"] > 5000


def test_predecessors_are_exact_forward_edges_on_sampled_legal_states():
    rng, checked = random.Random(91), 0
    while checked < 150:
        s = State(rng.randrange(64), rng.randrange(64), rng.randrange(64), rng.randrange(2))
        if not legal_position(s):
            continue
        for previous in predecessors(s):
            if legal_position(previous):
                assert any(apply_unchecked(previous, m) == s for m in legal_moves(previous))
        for move in legal_moves(s):
            child = apply_unchecked(s, move)
            assert legal_position(child)
            if child.rook >= 0:
                assert s in predecessors(child)
        checked += 1


def test_d4_move_and_feature_invariance():
    s = State(18, 0, 63)
    for t in TRANSFORMS:
        transformed = State(t[s.white_king], t[s.rook], t[s.black_king], s.turn)
        assert legal_position(transformed)
        assert canonical_id(transformed) == canonical_id(s)
        assert np.array_equal(features(transformed), features(s))
        assert {Move(m.piece, t[m.destination]) for m in legal_moves(s)} == set(legal_moves(transformed))


def test_feature_shape_and_side_to_move_is_present():
    a, b = features(State(18, 0, 63)), features(State(18, 0, 63, 1))
    assert a.shape == (214,) and np.isfinite(a).all()
    assert a[198] == 0 and b[198] == 1


def test_terminal_handling_and_value_cache_do_not_use_reference():
    class Model:
        def __init__(self):
            self.cache, self.calls = {}, 0
        def batch(self, x):
            self.calls += len(x)
            return np.ones(len(x)) * .5
    m = Model()
    s = State(18, 0, 63)
    result = values(m, [State(42, 56, 58, 1), State(0, -1, 63), s, s])
    assert np.array_equal(result, [0, 48, 16, 16]) and m.calls == 1
    assert values(m, [s])[0] == 16 and m.calls == 1


def test_unshielded_selector_does_not_query_tablebase_and_finds_mate():
    class Forbidden:
        def optimal_moves(self, *args):
            raise AssertionError("Unshielded play must not query the exact tablebase")
    model = NeuralValue(ChessNetwork())
    s = State(41, 7, 56)
    move = choose(model, s, table=Forbidden(), certified=False)
    assert terminal(step(s, move)) == "checkmate"


def test_certified_mode_is_explicitly_oracle_dependent():
    model = NeuralValue(ChessNetwork())
    s = State(41, 7, 56)
    with pytest.raises(ValueError, match="requires"):
        choose(model, s, certified=True)
    class Exact:
        def optimal_moves(self, s):
            return (Move("R", 63),)
    assert choose(model, s, table=Exact(), certified=True) == Move("R", 63)


def test_checkpoint_preserves_values(tmp_path):
    net = ChessNetwork()
    path = tmp_path / "policy.pt"
    torch.save({"architecture": "krk_214_128_128_value_v1", "state_dict": net.state_dict()}, path)
    x = np.stack([features(State(18, 0, 63)), features(State(37, 17, 54))])
    assert np.array_equal(NeuralValue(net).batch(x), NeuralValue.load(path).batch(x))


@pytest.mark.parametrize("loss", ["squared_error", "absolute_error"])
def test_boosting_export_includes_scalar_bias(loss):
    rng = np.random.default_rng(18)
    x, y = rng.random((80, 214), dtype=np.float32), rng.random(80)
    model = GradientBoostingRegressor(loss=loss, max_depth=2, n_estimators=3, learning_rate=.1, random_state=42).fit(x[:, 192:], y)
    trees = [{"value": float(np.asarray(model.init_.constant_).ravel()[0]) / .1}]
    trees += [export_tree(t[0]) for t in model.estimators_]
    program = {"language_version": 1, "game": "chess_krk_value", "input": "geometry", "rate": .1, "trees": trees}
    assert np.allclose(program_values(program, x), model.predict(x[:, 192:]), rtol=0, atol=1e-10)


def test_raw_board_program_includes_turn_feature():
    a, b = features(State(18, 0, 63)), features(State(18, 0, 63, 1))
    program = {"language_version": 1, "game": "chess_krk_value", "input": "board", "rate": 1.,
               "trees": [{"feature": 192, "threshold": .5, "left": {"value": .2}, "right": {"value": .7}}]}
    assert np.allclose(ProgramValue(program).batch(np.stack([a, b])), [.2, .7])


def test_distillation_never_uses_poisoned_test_split(tmp_path):
    torch.set_num_threads(2)
    rng = np.random.default_rng(98)
    x = rng.random((50, 214), dtype=np.float32)
    x[40:] = np.nan
    data = {"x": x, "split": np.array(["train"] * 30 + ["validation"] * 10 + ["test"] * 10)}
    teacher = tmp_path / "policy.pt"
    torch.save({"architecture": "krk_214_128_128_value_v1", "state_dict": ChessNetwork().state_dict()}, teacher)
    folder = tmp_path / "programs"
    folder.mkdir()
    settings = {"distillation_seed": 42, "distillation_states": 24, "tree_depths": [2],
                "ensemble_depths": [1], "ensemble_counts": [2], "ensemble_rate": .1}
    extract(folder, teacher, data, settings)
    selections = json.loads((folder / "selections.json").read_text())
    assert len(selections) == 4


@pytest.mark.parametrize("fen", ["8/8/8/8/8/8/8/K6k w - - 1 1", "8/8/8/8/8/8/Q7/K6k w - - 0 1"])
def test_fen_scope_is_not_silently_expanded(fen):
    with pytest.raises(ValueError):
        parse_fen(fen)


def test_chess_stage_integrity(tmp_path):
    folder = tmp_path / "stage"
    with stage(folder) as execute:
        assert execute
        (folder / "result").write_text("original")
    with stage(folder) as execute:
        assert not execute
    (folder / "result").write_text("changed")
    with pytest.raises(ValueError, match="Changed"):
        require(folder)
