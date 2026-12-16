from pathlib import Path

from alexandria_workbench.config.settings import WorkbenchSettings
from alexandria_workbench.models.review_bank import ChangeRequestState
from alexandria_workbench.services.workbench import Workbench


def test_profile_execution_and_change_request_transition(tmp_path: Path):
    settings = WorkbenchSettings(
        workspace_root=Path(__file__).parents[1],
        review_bank_root=Path(__file__).parents[1] / "canonical" / "review-bank",
        repository_registry=None,
        output_location=tmp_path,
    )
    workbench = Workbench(settings)
    repository_id = workbench.repositories[0].id

    scorecard = workbench.execute_profile(repository_id, "basic-validation")

    assert scorecard.review_count > 0
    assert scorecard.current_score == 100.0
    assert workbench.change_requests

    request = workbench.change_requests[0]
    updated = workbench.transition_change_request(request.id, ChangeRequestState.ACCEPTED)
    assert updated.state == ChangeRequestState.ACCEPTED


def test_profile_execution_tracks_previous_score(tmp_path: Path):
    settings = WorkbenchSettings(
        workspace_root=Path(__file__).parents[1],
        review_bank_root=Path(__file__).parents[1] / "canonical" / "review-bank",
        repository_registry=None,
        output_location=tmp_path,
    )
    workbench = Workbench(settings)
    repository_id = workbench.repositories[0].id

    first = workbench.execute_profile(repository_id, "basic-validation")
    second = workbench.execute_profile(repository_id, "basic-validation")

    assert first.current_score == 100.0
    assert second.previous_score == 100.0
    assert second.delta == 0.0
