"""Pong collisions, symmetry, reference-feasible scenarios and portable inference."""

from dataclasses import replace
import json
import math

import numpy as np
import pytest
from sklearn.tree import DecisionTreeClassifier, DecisionTreeRegressor
import torch

from gamepl.games.pong import (BALL_RADIUS, DT, HEIGHT, LEFT_PLANE, PADDLE_HALF, State,
    intercept, mirror, reference_action, reflected_y, serve, step)
from gamepl.players.pong_players import (NeuralPlayer, PongNetwork, ProgramPlayer, features,
    program_scores, tree_batch, tree_value)
from gamepl.research.pong.data import canonical, decision_states, incoming_states, return_trial
from gamepl.research.pong.evaluation import match
from gamepl.research.pong.learning import export, extract
from gamepl.research.pong.pipeline import require, stage


@pytest.mark.parametrize("vy", [-10., -1., .4, 10.])
def test_event_wall_bounces_match_independent_fold_formula(vy):
    initial = State(.5, .22, 0., vy)
    following = step(initial, 0, 0, dt=.1)
    assert following.y == pytest.approx(reflected_y(initial.y + vy * .1), abs=1e-10)
    assert BALL_RADIUS <= following.y <= HEIGHT - BALL_RADIUS


def test_swept_paddle_hit_and_speed_cap():
    initial = State(LEFT_PLANE + .04, .3, -2., 0., left=.3)
    following = step(initial, 0, 0, dt=.05)
    assert following.left_hits == 1 and following.vx > 0 and following.x > LEFT_PLANE
    assert math.hypot(following.vx, following.vy) <= 1.25 + 1e-10


def test_missed_paddle_scores_once_and_terminal_is_absorbing():
    initial = State(LEFT_PLANE + .005, .025, -1.2, 0., left=.5)
    following = step(initial, 0, 0, dt=.1)
    assert following.point == -1 and following.left_hits == 0
    assert step(following, 1, -1) == following


def test_contact_edge_uses_declared_radius_expansion():
    inside = State(LEFT_PLANE + .005, .3 + PADDLE_HALF + BALL_RADIUS - 1e-5, -.8, 0., left=.3)
    outside = replace(inside, y=inside.y + 2e-5)
    assert step(inside, 0, 0).left_hits == 1
    assert step(outside, 0, 0).left_hits == 0


def test_paddle_clamping():
    s = State(.5, .3, .5, 0., PADDLE_HALF, HEIGHT - PADDLE_HALF)
    t = step(s, -1, 1)
    assert t.left == PADDLE_HALF and t.right == HEIGHT - PADDLE_HALF


def test_horizontal_mirror_commutes_with_physics():
    for seed in range(60):
        s = serve(seed)
        for tick in range(15):
            a, b = (tick % 3) - 1, (seed % 3) - 1
            t, u = mirror(step(s, a, b)), step(mirror(s), b, a)
            assert np.allclose([t.x, t.y, t.vx, t.vy, t.left, t.right], [u.x, u.y, u.vx, u.vy, u.left, u.right], atol=1e-10)
            assert (t.left_hits, t.right_hits, t.point) == (u.left_hits, u.right_hits, u.point)
            s = step(s, a, b)


def test_serve_reproducible_and_both_directions():
    assert serve(99) == serve(99) and serve(99) != serve(98)
    assert serve(10, direction=-1).vx < 0 < serve(10, direction=1).vx


@pytest.mark.parametrize("kwargs", [{"left_action": 3, "right_action": 0},
                                    {"left_action": 0, "right_action": 0, "dt": 0},
                                    {"left_action": 0, "right_action": 0, "dt": .2}])
def test_invalid_control_rejected(kwargs):
    with pytest.raises(ValueError):
        step(serve(1), **kwargs)


def test_nonfinite_and_outside_state_rejected():
    with pytest.raises(ValueError):
        step(replace(serve(1), vx=float("nan")), 0, 0)
    with pytest.raises(ValueError):
        step(replace(serve(1), y=-.1), 0, 0)


def test_intercept_matches_actual_contact_with_wall_bounces():
    for y, vy in ((.1, -3.), (.58, 3.), (.3, .3)):
        s = State(LEFT_PLANE + .06, y, -.8, vy)
        landing, time = intercept(s)
        t = step(replace(s, left=min(HEIGHT - PADDLE_HALF, max(PADDLE_HALF, landing))), 0, 0, dt=time)
        assert t.left_hits == 1 and t.y == pytest.approx(landing, abs=1e-9)


def test_vertical_reference_symmetry_and_feature_normalization():
    s = State(.6, .1, -.7, .3, .2, .4)
    v = State(s.x, HEIGHT - s.y, s.vx, -s.vy, HEIGHT - s.left, HEIGHT - s.right)
    assert reference_action(v) == -reference_action(s)
    assert features(v)[7] == pytest.approx(-features(s)[7])
    assert features(s).shape == (10,) and np.isfinite(features(s)).all()
    assert canonical(v) == canonical(s)


def test_decision_banks_balanced_disjoint_and_reproducible():
    first, second = decision_states(90, 51), decision_states(90, 52)
    assert first == decision_states(90, 51)
    assert [sum(reference_action(s) == a for s in first) for a in (-1, 0, 1)] == [30, 30, 30]
    assert {canonical(s) for s in first}.isdisjoint({canonical(s) for s in second})


def test_incoming_shots_really_returnable_in_engine():
    for stress in (False, True):
        bank = incoming_states(15, 93 + stress, stress)
        assert all(return_trial(s, reference_action)["outcome"] == "returned" for s in bank)


def test_learned_runtime_does_not_call_reference_action(monkeypatch):
    import gamepl.games.pong as game
    import gamepl.players.pong_players as players
    def forbidden(*args):
        raise AssertionError("No runtime reference-action override")
    monkeypatch.setattr(game, "reference_action", forbidden)
    monkeypatch.setattr(players, "reference_action", forbidden)
    s = serve(22)
    assert NeuralPlayer(PongNetwork())(s) in (-1, 0, 1)
    program = {"language_version": 1, "game": "pong", "input": "trajectory", "rate": 1., "trees": [{"value": [1., 0., 0.]}]}
    assert ProgramPlayer(program)(s) == -1


def test_neural_reload_preserves_logits(tmp_path):
    net = PongNetwork()
    path = tmp_path / "policy.pt"
    torch.save({"architecture": "pong_10_64_64_3_v1", "state_dict": net.state_dict()}, path)
    other = NeuralPlayer.load(path)
    x = torch.randn(15, 10)
    assert torch.equal(net(x), other.network(x))


@pytest.mark.parametrize("classifier", [False, True])
def test_vector_leaf_export_matches_sklearn_and_scalar(classifier):
    rng = np.random.default_rng(42)
    x = rng.normal(size=(80, 10)).astype(np.float32)
    labels = rng.integers(0, 3, size=80)
    target = labels if classifier else np.eye(3)[labels]
    fitted = (DecisionTreeClassifier if classifier else DecisionTreeRegressor)(max_depth=4, random_state=42).fit(x, target)
    tree = export(fitted, classifier)
    scalar = np.asarray([tree_value(tree, row) for row in x])
    vector = tree_batch(tree, x)
    assert np.array_equal(scalar, vector)
    if classifier:
        assert np.array_equal(vector.argmax(axis=1), fitted.predict(x))
    else:
        assert np.allclose(vector, fitted.predict(x), rtol=0, atol=1e-12)


def test_match_seed_seats_and_timeout_accounting():
    settings = {"match_ticks": 20, "points_to_win": 3}
    a = match(reference_action, "predictive", 333, "left", settings)
    b = match(reference_action, "predictive", 333, "right", settings)
    assert a["outcome"] == b["outcome"] == "timeout"
    assert a["ticks"] == 20 and a["own_points"] == b["own_points"]


def test_distillation_never_reads_poisoned_test_bank(tmp_path):
    torch.set_num_threads(2)
    rng = np.random.default_rng(8)
    x = rng.random((90, 10), dtype=np.float32)
    x[70:] = np.nan
    data = {"x": x, "split": np.array(["train"] * 50 + ["validation"] * 20 + ["test"] * 20)}
    teacher = tmp_path / "policy.pt"
    torch.save({"architecture": "pong_10_64_64_3_v1", "state_dict": PongNetwork().state_dict()}, teacher)
    folder = tmp_path / "programs"
    folder.mkdir()
    settings = {"raw_depths": [2], "trajectory_depths": [2], "ensemble_depths": [1], "ensemble_counts": [2], "ensemble_rate": .5}
    extract(folder, teacher, data, settings)
    selected = json.loads((folder / "selections.json").read_text())
    assert len(selected) == 4


def test_pong_stage_integrity_and_reuse(tmp_path):
    folder = tmp_path / "stage"
    with stage(folder) as execute:
        assert execute
        (folder / "data.txt").write_text("original")
    with stage(folder) as execute:
        assert not execute
    (folder / "data.txt").write_text("changed")
    with pytest.raises(ValueError, match="changed"):
        require(folder)
