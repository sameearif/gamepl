from gamepl.games.connect_four import finished, group_key, mirrored, winning_moves
from gamepl.players.connect_four_players import Environment, VariedSearchPlayer, VariedTacticalPlayer
from gamepl.research.connect_four.curriculum import make_curriculum
from gamepl.research.connect_four.prepare import tactical_cases
from gamepl.research.connect_four.quality import screening_reasons
from gamepl.research.connect_four.verification import check_player


def test_constructed_cases_are_nonterminal_and_exercise_real_tactical_opportunities():
    cases = tactical_cases()
    assert len(cases) == 10
    boards = [case["board"] for case in cases]
    assert all(not finished(board) for board in boards)
    assert any(winning_moves(board) for board in boards)
    checks = check_player(VariedTacticalPlayer(42), boards)
    assert checks["take_immediate_win"]["eligible"] > 0
    assert checks["avoid_immediate_loss"]["eligible"] > 0
    assert all(result["violations"] == 0 for result in checks.values())


def test_randomized_opponents_are_seeded_and_respect_immediate_wins():
    board = tactical_cases()[0]["board"]
    for player in (VariedTacticalPlayer(1), VariedSearchPlayer(1, depth=2, exploration=1)):
        assert player(board) in winning_moves(board)
    empty = (0,) * 42
    first, second = VariedTacticalPlayer(7), VariedTacticalPlayer(7)
    assert [first(empty) for _ in range(20)] == [second(empty) for _ in range(20)]


def test_curriculum_excludes_benchmark_mirror_groups(monkeypatch, tmp_path):
    cases = {case["name"]: case["board"] for case in tactical_cases()}
    excluded = cases["horizontal_win"]
    win, block = cases["vertical_win"], cases["horizontal_block"]
    monkeypatch.setattr("gamepl.research.connect_four.curriculum.benchmark_groups", lambda _: {group_key(excluded)})
    monkeypatch.setattr("gamepl.research.connect_four.curriculum.sample_positions",
                        lambda games, seed: [excluded, mirrored(excluded), win, block])
    wins, blocks = make_curriculum(tmp_path, 42)
    assert wins == [win] and blocks == [block]
    environment = Environment(VariedTacticalPlayer(42))
    assert environment.reset(learner_starts=False, board=win) == win
    assert environment.step(next(iter(winning_moves(win))))[1:] == (1., True)


def test_quality_gate_rejects_vacuous_checks_and_simple_tactical_failures():
    thresholds = {"max_missed_win_rate": .15, "max_unsafe_rate": .15,
                  "min_random_win_rate": .8, "constructed_tactical_violations": 0}
    checks = {"legality": {"violations": 0, "eligible": 100},
              "take_immediate_win": {"violations": 1, "eligible": 10},
              "avoid_immediate_loss": {"violations": 1, "eligible": 10}}
    constructed = {name: {"violations": 0, "eligible": 10} for name in checks}
    games = {"random": {"wins": 90}}
    _, reasons = screening_reasons(checks, constructed, games, 100, thresholds)
    assert not reasons
    checks["take_immediate_win"] = {"violations": 0, "eligible": 0}
    _, reasons = screening_reasons(checks, constructed, games, 100, thresholds)
    assert reasons
    checks["take_immediate_win"] = {"violations": 0, "eligible": 10}
    constructed["avoid_immediate_loss"]["violations"] = 1
    _, reasons = screening_reasons(checks, constructed, games, 100, thresholds)
    assert any("Constructed-case" in reason for reason in reasons)
