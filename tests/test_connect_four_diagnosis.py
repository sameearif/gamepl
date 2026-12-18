import pytest

from gamepl.research.connect_four.diagnosis import decision_diagnosis
from gamepl.research.connect_four.prepare import tactical_cases


def test_diagnosis_distinguishes_bad_scores_from_ties():
    board = tactical_cases()[0]["board"]
    scores = [0., 0., 0., 1., 2., 0., 0.]
    result = decision_diagnosis(board, scores)
    assert result["chosen"] == 4
    assert result["missed_win"]
    assert result["winning_score_margin"] == -1
    tied = decision_diagnosis(board, [0.] * 7)
    assert tied["missed_win"] and tied["winning_score_margin"] == 0
    scores[3] = 3
    assert not decision_diagnosis(board, scores)["missed_win"]


def test_nonfinite_scores_are_rejected():
    with pytest.raises(ValueError, match="non-finite"):
        decision_diagnosis((0,) * 42, [float("nan")] * 7)
