"""Swept collisions, score/life semantics, seeded waves and portable policies."""

from dataclasses import replace
import json
import random

import numpy as np
import pytest
from sklearn.tree import DecisionTreeClassifier, DecisionTreeRegressor
import torch

from gamepl.games.space_invaders import (ALIEN_W, Bullet, Config, COOLDOWN, DROP, SHIP_W, SHIP_Y,
    SPACING_X, State, WIDTH, aliens, fleet_motion, front_aliens, initial, segment_hit, step)
from gamepl.players.space_invaders_players import (NeuralPlayer, Network, ProgramPlayer, features,
    program_scores, reference_action, tactics, tree_batch, leaf)
from gamepl.research.space_invaders.data import restore, scenarios, state_record
from gamepl.research.space_invaders.learning import export, extract
from gamepl.research.space_invaders.pipeline import require, stage


def test_seeded_wave_is_reproducible_and_local_rng_only():
    cfg = Config(rows=2, cols=4)
    assert initial(12, cfg) == initial(12, cfg) != initial(13, cfg)
    rng_before = random.getstate()
    a, b = initial(14, cfg), initial(14, cfg)
    for _ in range(100):
        a, b = step(a, reference_action(a, cfg), cfg), step(b, reference_action(b, cfg), cfg)
        assert a == b
    assert random.getstate() == rng_before


def test_ship_bounds_and_all_six_joint_actions():
    s = replace(initial(1), player=SHIP_W)
    assert step(s, 0).player == SHIP_W
    s = replace(s, player=WIDTH - SHIP_W)
    assert step(s, 4).player == WIDTH - SHIP_W
    for action in range(6):
        assert step(initial(1), action).tick == 1
    with pytest.raises(ValueError):
        step(s, 6)


def test_shooting_cooldown_is_exactly_eight_ticks():
    cfg = Config(rows=1, cols=1, fire_interval=10000)
    s = initial(7, cfg)
    for _ in range(COOLDOWN):
        s = step(s, 3, cfg)
    assert len(s.shots) == 1
    s = step(s, 3, cfg)
    assert len(s.shots) == 2


def test_swept_shot_hits_frontmost_target_without_tunneling():
    cfg = Config(rows=2, cols=1, fire_interval=10000)
    s = State(200, 200, 100, 1, 3, 17, shots=(Bullet(200, 200, 0, -180),))
    t = step(s, 2, cfg)
    assert t.alive == 1 and t.score == 10 and not t.shots
    assert s.alive == 3 and s.score == 0


def test_fast_enemy_bullet_hits_moving_player_and_immunity_prevents_stack():
    bullets = tuple(Bullet(205 + i, 520, 0, 100) for i in range(3))
    s = replace(initial(2), player=200, enemy_shots=bullets)
    t = step(s, 5)
    assert t.lives == s.lives - 1 and t.immune > 0 and not t.enemy_shots
    immune = replace(s, immune=20)
    assert step(immune, 5).lives == immune.lives


def test_simultaneous_last_kill_and_last_life_is_a_loss():
    cfg = Config(rows=1, cols=1, fire_interval=10000)
    s = State(200, 200, 100, 1, 1, 19, lives=1, shots=(Bullet(200, 110, 0, -40),),
              enemy_shots=(Bullet(200, SHIP_Y, 0, 5),))
    t = step(s, 2, cfg)
    assert t.alive == 0 and t.lives == 0 and t.outcome == "destroyed"
    assert step(t, 3, cfg) == t


def test_last_kill_clears_wave_and_terminal_is_absorbing():
    cfg = Config(rows=1, cols=1, fire_interval=10000)
    s = State(200, 200, 100, 1, 1, 20, shots=(Bullet(200, 110, 0, -40),))
    t = step(s, 2, cfg)
    assert t.outcome == "cleared" and t.score == 10
    assert step(t, 5, cfg) == t


def test_breach_and_timeout_are_separate():
    cfg = Config(rows=1, cols=1, fire_interval=10000)
    s = State(200, 200, SHIP_Y - 20, 1, 1, 21)
    assert step(s, 2, cfg).outcome == "invaded"
    short = replace(cfg, horizon=1)
    assert step(initial(21, short), 2, short).outcome == "timeout"


def test_fleet_turns_at_live_bounds_and_descends():
    cfg = Config(rows=1, cols=2)
    high = WIDTH - ALIEN_W - 16 - SPACING_X
    s = State(200, high, 100, 1, 3, 4)
    x, y, direction = fleet_motion(s, cfg)
    assert x == high and y == 100 + DROP and direction == -1
    live_one = replace(s, alive=2)
    assert fleet_motion(live_one, cfg)[0] == high


def test_front_shooters_are_bottommost_surviving_per_column():
    cfg = Config(rows=3, cols=2)
    s = initial(2, cfg)
    assert {i for i, _, _ in front_aliens(s, cfg)} == {4, 5}
    assert {i for i, _, _ in front_aliens(replace(s, alive=s.alive & ~(1 << 5)), cfg)} == {3, 4}


@pytest.mark.parametrize("start,end,expected", [((-50, 0), (50, 0), .45), ((-50, 5), (50, 5), .45),
                                               ((-50, 6), (50, 6), None), ((0, 0), (0, 0), 0.)])
def test_segment_slab_intersections(start, end, expected):
    actual = segment_hit(*start, *end, 5, 5)
    assert actual is None if expected is None else actual == pytest.approx(expected)


def test_finite_projectiles_required():
    s = replace(initial(2), enemy_shots=(Bullet(1, 1, float("nan"), 4),))
    with pytest.raises(ValueError, match="Nonfinite"):
        step(s, 2)


def test_physics_horizontal_symmetry_when_no_new_random_fire_occurs():
    cfg = Config(rows=2, cols=4, fire_interval=100000)
    def mirror(s):
        alive = sum(1 << ((i // cfg.cols) * cfg.cols + cfg.cols - 1 - i % cfg.cols)
                    for i in range(cfg.rows * cfg.cols) if s.alive & (1 << i))
        reflect_bullets = lambda bullets: tuple(Bullet(WIDTH - b.x, b.y, -b.vx, b.vy) for b in bullets)
        return replace(s, player=WIDTH - s.player, fleet_x=WIDTH - s.fleet_x - (cfg.cols - 1) * SPACING_X,
                       direction=-s.direction, alive=alive, shots=reflect_bullets(s.shots), enemy_shots=reflect_bullets(s.enemy_shots))
    s = initial(63, cfg)
    for i in range(50):
        action = (i % 3) * 2
        a, b = mirror(step(s, action, cfg)), step(mirror(s), (2 - action // 2) * 2, cfg)
        assert a.player == pytest.approx(b.player) and a.fleet_x == pytest.approx(b.fleet_x)
        assert a.alive == b.alive and a.direction == b.direction
        s = step(s, action, cfg)


def test_reference_dodges_an_imminent_central_threat():
    cfg = Config(rows=1, cols=1)
    s = replace(initial(71, cfg), enemy_shots=(Bullet(240, 530, 0, 6),), player=240)
    _, clear, *_ = tactics(s, cfg)
    assert clear[1] < 0
    assert reference_action(s, cfg) // 2 != 1


def test_reference_full_wave_score_and_safety_invariants():
    cfg = Config(rows=2, cols=4)
    s = initial(11000, cfg)
    while s.outcome == "live":
        before = s
        s = step(s, reference_action(s, cfg), cfg)
        assert SHIP_W <= s.player <= WIDTH - SHIP_W
        assert s.lives <= before.lives and s.lives >= 0
        assert s.score == 10 * (cfg.rows * cfg.cols - s.alive.bit_count())
        assert 0 <= s.cooldown <= 8 and 0 <= s.immune <= 36
    assert s.outcome == "cleared"


def test_feature_dimensions_and_joint_actions_no_override(monkeypatch):
    import gamepl.players.space_invaders_players as players
    def forbidden(*args):
        raise AssertionError("Learned inference cannot call reference_action")
    monkeypatch.setattr(players, "reference_action", forbidden)
    cfg, s = Config(), initial(44)
    x = features(s, cfg)
    assert x.shape == (18,) and np.isfinite(x).all()
    assert NeuralPlayer(Network())(s, cfg) in range(6)
    program = {"language_version": 1, "game": "space_invaders", "input": "trajectory", "rate": 1.,
               "trees": [{"value": [1., 0., 0., 0., 0., 0.]}]}
    assert ProgramPlayer(program)(s, cfg) == 0  # No forced fire or tactical mask.


def test_state_serialization_and_episode_seed_disjointness():
    cfg = Config(rows=2, cols=4)
    s = replace(initial(2, cfg), shots=(Bullet(100, 300, 0, -14),))
    record = json.loads(json.dumps(state_record(s, cfg, "train", "natural", 0)))
    assert restore(record) == (s, cfg)
    a, b = scenarios(10, 222), scenarios(10, 223)
    assert a == scenarios(10, 222)
    assert {r['seed'] for r in a}.isdisjoint({r['seed'] for r in b})


def test_neural_checkpoint_roundtrip(tmp_path):
    net = Network()
    path = tmp_path / "policy.pt"
    torch.save({"architecture": "space_invaders_18_64_64_6_v1", "state_dict": net.state_dict()}, path)
    x = torch.randn(9, 18)
    assert torch.equal(net(x), NeuralPlayer.load(path).network(x))


@pytest.mark.parametrize("classifier", [False, True])
def test_six_action_export_and_scalar_batch_execution(classifier):
    rng = np.random.default_rng(65)
    x, labels = rng.normal(size=(80, 18)).astype(np.float32), rng.choice([1, 3, 5], 80)
    y = labels if classifier else np.eye(6)[labels]
    fitted = (DecisionTreeClassifier if classifier else DecisionTreeRegressor)(max_depth=4, random_state=42).fit(x, y)
    tree = export(fitted, classifier)
    scalar, vector = np.asarray([leaf(tree, row) for row in x]), tree_batch(tree, x)
    assert np.array_equal(scalar, vector)
    if classifier:
        assert np.array_equal(vector.argmax(axis=1), fitted.predict(x))
        assert not vector[:, [0, 2, 4]].any()
    else:
        assert np.allclose(vector, fitted.predict(x), rtol=0, atol=1e-12)


def test_distillation_never_reads_test_features(tmp_path):
    torch.set_num_threads(2)
    rng = np.random.default_rng(81)
    x = rng.random((90, 18), dtype=np.float32)
    x[70:] = np.nan
    data = {"x": x, "split": np.array(["train"] * 50 + ["validation"] * 20 + ["test"] * 20)}
    teacher = tmp_path / "policy.pt"
    torch.save({"architecture": "space_invaders_18_64_64_6_v1", "state_dict": Network().state_dict()}, teacher)
    folder = tmp_path / "programs"
    folder.mkdir()
    settings = {"raw_depths": [2], "trajectory_depths": [2], "ensemble_depths": [1], "ensemble_counts": [2], "ensemble_rate": .5}
    extract(folder, teacher, data, settings)
    assert len(json.loads((folder / "selections.json").read_text())) == 4


def test_stage_integrity_and_safe_reuse(tmp_path):
    folder = tmp_path / "stage"
    with stage(folder) as execute:
        assert execute
        (folder / "result").write_text("original")
    with stage(folder) as execute:
        assert not execute
    (folder / "result").write_text("changed")
    with pytest.raises(ValueError, match="changed"):
        require(folder)
