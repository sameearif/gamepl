import random

from gamepl.games.connect_four import finished, legal_moves
from gamepl.research.connect_four.prepare import tactical_cases
from gamepl.research.connect_four.sanity import balanced_training_batch, complete_training_trajectories


def test_sanity_records_continuations_instead_of_only_first_steps():
    board = next(case["board"] for case in tactical_cases() if case["name"] == "horizontal_block")
    roots, continuations = complete_training_trajectories([board], random.Random(42), 2)
    assert len(roots) == len(legal_moves(board))
    assert continuations
    for state, move, reward, following, terminal in roots + continuations:
        assert move in legal_moves(state)
        assert terminal == finished(following)
        assert reward in (-1., 0., 1.)
        if not terminal:
            assert legal_moves(following)
    for _, _, _, following, terminal in roots:
        if not terminal:
            assert any(state == following for state, *_ in continuations)
    assert any(terminal for *_, terminal in continuations)
    batch = balanced_training_batch(roots, continuations, random.Random(7), size=20)
    assert len(batch) == 20
    assert all(transition in roots for transition in batch[:10])
    assert all(transition in continuations for transition in batch[10:])
