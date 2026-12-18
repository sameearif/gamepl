from gamepl.players.program_player import ProgramPlayer
from gamepl.players.reference_players import PerfectPlayer
from gamepl.research.evaluation import play_matches
from gamepl.research.extraction import make_program
from gamepl.research.verification import check_player, decision_details, trace_against_perfect


def test_perfect_play_preserves_outcomes_on_all_boards():
    checks = check_player(PerfectPlayer())
    assert checks["legality"]["eligible_boards"] == 4520
    assert checks["legality"]["violations"] == 0
    assert checks["optimal_outcome"]["violations"] == 0
    for example in checks["immediate_safety"]["counterexamples"]:
        assert example["best_outcome"] == -1


def test_immediate_win_ends_the_threat_and_invalid_actions_are_reported():
    board = (1, 1, 0, -1, -1, 0, 0, 0, 0)
    correct = check_player(lambda _: 2, [board])
    assert all(result["violations"] == 0 for result in correct.values())
    wrong = check_player(lambda _: 6, [board])
    assert wrong["immediate_win"]["violations"] == 1
    assert wrong["immediate_safety"]["violations"] == 1
    illegal = check_player(lambda _: 0, [board])
    assert illegal["legality"]["violations"] == 1


def test_known_tie_failure_is_explained():
    player = ProgramPlayer(make_program("move_tactics", [{"score": 0.5}]))
    details = decision_details(player, (-1, 1, 0, 0, 1, 0, 0, -1, 0))
    assert details["chosen_cell"] == 3
    assert details["chosen_outcome"] == -1
    assert details["best_outcome"] == 0
    assert details["best_cells"] == [4, 6, 7, 9]
    trace = trace_against_perfect(player, learner_starts=False)
    assert trace["reward"] == -1
    assert trace["first_nonlosing_to_losing_decision"] is not None


def test_reference_matchup_and_illegal_forfeit():
    result = play_matches(PerfectPlayer(), PerfectPlayer(), 10)
    assert result == {"wins": 0, "draws": 10, "losses": 0, "illegal_move_forfeits": 0}
    forfeits = play_matches(lambda _: -1, PerfectPlayer(), 4)
    assert forfeits["losses"] == forfeits["illegal_move_forfeits"] == 4
