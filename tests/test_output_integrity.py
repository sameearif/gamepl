import pytest

from gamepl.research.output_files import begin_stage, check_stage, finish_stage, run_folder


def test_completed_stage_can_be_reused_but_changed_outputs_are_rejected(tmp_path):
    stage = tmp_path / "stage"
    assert begin_stage(stage, {"seed": 42})
    artifact = stage / "summary.md"
    artifact.write_text("A readable summary.\n")
    finish_stage(stage)
    assert not begin_stage(stage, {"seed": 42})
    artifact.write_text("Changed.\n")
    with pytest.raises(ValueError, match="Changed or missing output"):
        check_stage(stage)


def test_partial_stages_and_invalid_run_names_are_rejected(tmp_path):
    stage = tmp_path / "partial"
    assert begin_stage(stage, {"seed": 42})
    with pytest.raises(ValueError, match="incomplete"):
        begin_stage(stage, {"seed": 42})
    with pytest.raises(ValueError):
        run_folder("../../outside-project")
