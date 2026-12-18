"""Planning completeness, runtime isolation, export fidelity and split protection."""

from dataclasses import replace
import json

import numpy as np
import pytest
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.tree import DecisionTreeRegressor
import torch

from gamepl.games.sokoban import State, parse_level, solved, step
from gamepl.players.sokoban_planner import (BoardValueNetwork, NeuralHeuristic, ProgramHeuristic,
    plan, program_values, state_features, zero_heuristic)
from gamepl.research.sokoban.data import generate_levels, layout_key
from gamepl.research.sokoban.extraction import export_tree
from gamepl.research.sokoban.features import board_features
from gamepl.research.sokoban.planning_data import fresh_levels
from gamepl.research.sokoban.planning_evaluation import greedy, greedy_value, validate_solution
from gamepl.research.sokoban.planning_learning import extract
from gamepl.research.sokoban.solver import distances, states

TINY = "#####\n# . #\n# $ #\n# @ #\n#####"
TWO = "######\n# . .#\n# $ $#\n# @  #\n#    #\n######"


@pytest.mark.parametrize("text", [TINY, "#####\n# . #\n# $$#\n#@. #\n#####"])
def test_uniform_cost_matches_all_exact_tiny_state_distances(text):
    level, _ = parse_level(text)
    table = distances(level)
    for state in states(level):
        result = plan(level, state, zero_heuristic, budget=1000)
        if state in table:
            assert result.outcome == "solved" and len(result.actions) == table[state]
            validate_solution(level, state, result.actions, table[state])
        else:
            assert result.outcome == "exhausted" and not result.actions


def test_nonadmissible_heuristic_cannot_make_search_cycle():
    level, initial = parse_level(TWO)
    def adversarial(level, states):
        return np.array([1000 * (state.player % 3) - 900 for state in states])
    result = plan(level, initial, adversarial, budget=2000)
    assert result.outcome == "solved" and result.expanded <= 1680
    validate_solution(level, initial, result.actions, distances(level)[initial])


def test_budget_failure_is_explicit_and_does_not_use_fallback():
    level, initial = parse_level(TWO)
    result = plan(level, initial, zero_heuristic, budget=1)
    assert result.outcome == "budget" and result.expanded == 1 and not result.actions
    with pytest.raises(ValueError, match="positive"):
        plan(level, initial, zero_heuristic, budget=0)


def test_goal_can_be_returned_without_expanding_it():
    level, initial = parse_level(TINY)
    result = plan(level, initial, zero_heuristic, budget=1)
    assert result.outcome == "solved" and result.expanded == 1 and result.actions == [0]


def test_bad_heuristic_rejected():
    level, initial = parse_level(TINY)
    with pytest.raises(ValueError, match="invalid"):
        plan(level, initial, lambda l, s: np.full(len(s), np.nan))


def test_runtime_planner_and_learned_heuristics_never_query_oracle(monkeypatch):
    from gamepl.research.sokoban import solver
    def forbidden(*args):
        raise AssertionError("Runtime must not read exact distances")
    monkeypatch.setattr(solver, "distances", forbidden)
    monkeypatch.setattr(solver, "solution", forbidden)
    level, initial = parse_level(TWO)
    neural = NeuralHeuristic(BoardValueNetwork())
    assert plan(level, initial, neural).outcome == "solved"
    portable = ProgramHeuristic({"language_version": 2, "game": "sokoban_value", "input": "geometry",
                                  "rate": 1., "trees": [{"value": .25}]})
    assert plan(level, initial, portable).outcome == "solved"


def test_full_board_checkpoint_roundtrip_and_metadata(tmp_path):
    net = BoardValueNetwork()
    path = tmp_path / "policy.pt"
    torch.save({"architecture": "sokoban_board_value_144_128_128_v1", "state_dict": net.state_dict()}, path)
    loaded = NeuralHeuristic.load(path)
    level, initial = parse_level(TWO)
    assert np.array_equal(NeuralHeuristic(net)(level, [initial]), loaded(level, [initial]))
    assert board_features(level, initial).shape == (144,)
    assert state_features(level, initial).shape == (12,)


@pytest.mark.parametrize("loss", ["squared_error", "absolute_error"])
def test_boosted_values_include_bias_and_match_export(loss):
    rng = np.random.default_rng(11)
    x, y = rng.normal(size=(80, 12)).astype(np.float32), rng.normal(size=80)
    model = GradientBoostingRegressor(loss=loss, n_estimators=4, max_depth=2, learning_rate=.1, random_state=42).fit(x, y)
    trees = [{"value": float(np.asarray(model.init_.constant_).ravel()[0]) / .1}]
    trees += [export_tree(t[0]) for t in model.estimators_]
    program = {"rate": .1, "trees": trees}
    assert np.allclose(program_values(program, x), model.predict(x), rtol=0, atol=1e-10)


def test_fresh_layout_groups_exclude_previous_benchmark():
    excluded = generate_levels(4, seed=127)
    fresh = fresh_levels(8, seed=128, excluded=excluded)
    assert len(fresh) == 8
    keys = {layout_key(l) for l in fresh}
    assert len(keys) == 8 and keys.isdisjoint({layout_key(l) for l in excluded})
    assert layout_key(replace(fresh[0], name="Changed name")) == layout_key(fresh[0])


def test_greedy_control_still_records_cycles():
    level, initial = parse_level(TINY)
    outcome, actions, _ = greedy(level, initial, lambda l, s: 3 if s.player == initial.player else 1, 128)
    assert outcome == "loop" and len(actions) == 2
    assert plan(level, initial, zero_heuristic).outcome == "solved"


def test_solution_replay_rejects_wrong_and_cyclic_paths():
    level, initial = parse_level(TINY)
    with pytest.raises(ValueError):
        validate_solution(level, initial, [2], 1)
    with pytest.raises(ValueError):
        validate_solution(level, initial, [3, 1, 0], 1)


def test_distillation_does_not_read_test_values(tmp_path):
    torch.set_num_threads(2)
    rng = np.random.default_rng(42)
    net = BoardValueNetwork()
    path = tmp_path / "policy.pt"
    torch.save({"architecture": "sokoban_board_value_144_128_128_v1", "state_dict": net.state_dict()}, path)
    boards = rng.integers(0, 2, size=(48, 144)).astype(np.float32)
    geometry = rng.random((48, 12), dtype=np.float32)
    boards[40:], geometry[40:] = np.nan, np.nan  # Any test scoring would fail export/selection.
    data = {"boards": boards, "geometry": geometry,
            "split": np.array(["train"] * 32 + ["validation"] * 8 + ["test"] * 8)}
    settings = {"distillation_seed": 42, "distillation_states": 24, "tree_depths": [2],
                "ensemble_depths": [1], "ensemble_counts": [2], "ensemble_rate": .1}
    folder = tmp_path / "programs"
    folder.mkdir()
    extract(folder, path, data, settings)
    selected = json.loads((folder / "selections.json").read_text())
    assert len(selected) == 4
    assert all(np.isfinite(r["validation_teacher_mae_steps"]) for r in selected.values())
