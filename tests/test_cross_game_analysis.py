"""Prevent unit, provenance and teacher-self-fidelity errors in the report."""

import json

import pytest

import tools.build_cross_game_report as analysis


def row(**changes):
    base = {"condition": "pong", "seed": 42, "policy": "trajectory_tree", "execution_mode": "policy",
            "role": "extracted", "fidelity_kind": "action_agreement", "test_fidelity": .99,
            "outcome_numerator": 400, "outcome_denominator": 400}
    return {**base, **changes}


def test_percentages_and_missing_fidelity_are_distinct():
    assert analysis.number("67.80%") == pytest.approx(.678)
    assert analysis.number("1.234") == pytest.approx(1.234)
    assert analysis.number("Reference") is None and analysis.number("") is None


def test_mae_above_one_is_not_treated_as_action_accuracy():
    analysis.validate_models([row(fidelity_kind="value_mae_to_teacher_steps", test_fidelity=5.2)])
    with pytest.raises(ValueError, match="fraction"):
        analysis.validate_models([row(test_fidelity=98.5)])


def test_teacher_self_agreement_is_rejected():
    with pytest.raises(ValueError, match="self-agreement"):
        analysis.validate_models([row(role="teacher", test_fidelity=1.)])
    analysis.validate_models([row(role="teacher", test_fidelity=None)])


def test_duplicate_mode_and_invalid_outcome_counts_rejected():
    with pytest.raises(ValueError, match="Duplicate"):
        analysis.validate_models([row(), row()])
    analysis.validate_models([row(execution_mode="unshielded"), row(execution_mode="certified")])
    with pytest.raises(ValueError, match="fraction"):
        analysis.validate_models([row(outcome_numerator=401)])


def test_archive_audit_detects_changed_bytes(tmp_path, monkeypatch):
    monkeypatch.setattr(analysis, "ROOT", tmp_path)
    root = tmp_path / "archive"
    (root / "experiment").mkdir(parents=True)
    (root / "item").write_text("original")
    (root / "manifest.json").write_text(json.dumps({"item": analysis.digest(root / "item")}))
    assert analysis.audit_source(root)["hash_errors"] == 0
    (root / "item").write_text("changed")
    with pytest.raises(ValueError, match="mismatch"):
        analysis.audit_source(root)


def test_normalization_keeps_loss_counts_and_never_invents_teacher_fidelity(tmp_path, monkeypatch):
    monkeypatch.setattr(analysis, "ROOT", tmp_path)
    path = tmp_path / "comparison.csv"
    analysis.table(path, [{"Teacher seed": 42, "Player": "Neural teacher", "Total program nodes": "Not applicable",
                          "Validation agreement": "Teacher reference", "Descriptive test agreement": "Teacher reference",
                          "Perfect opponent: losses": 0}])
    normalized = analysis.normalize("tic_tac_toe", path)[0]
    assert normalized["outcome_metric"] == "losses_vs_fixed_minimax"
    assert normalized["outcome_numerator"] == 0 and normalized["outcome_denominator"] == 1000
    assert normalized["test_fidelity"] is None
