from pathlib import Path

from alexandria_workbench.config.settings import WorkbenchSettings
from alexandria_workbench.services.workbench import Workbench
from alexandria_workbench.ui.capabilities import CapabilityRegistry


def _write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.strip() + "\n", encoding="utf-8")


def test_action_all_approved_proposals_executes_review_profile(tmp_path: Path):
    repo_root = tmp_path / "PrismataCore"
    _write(
        repo_root / "evolution/change-requests/proposals/approved/2026-12-14-AX-001.md",
        "# Approved proposal",
    )
    _write(
        repo_root / "evolution/change-requests/proposals/approved/2026-12-14-AX-002.yaml",
        """
        id: AX-002
        udi: udi:prismatacore:change-request:ax-002
        kind: change-request
        version: 1.0.0
        tenant: null
        source:
          author: Test
        metadata:
          name: AX-002
        relations: {}
        validation:
          status: approved
        notes: []
        content: {}
        """,
    )

    registry = tmp_path / "repositories.yaml"
    _write(
        registry,
        f"""
        repositories:
          - id: prismatacore
            name: PrismataCore
            root: {repo_root.as_posix()}
        """,
    )

    settings = WorkbenchSettings(
        workspace_root=tmp_path,
        review_bank_root=Path(__file__).parents[1] / "canonical" / "review-bank",
        repository_registry=registry,
        output_location=tmp_path / "out",
    )
    workbench = Workbench(settings)
    target_repository = next(item for item in workbench.repositories if item.id == "prismatacore")

    result = CapabilityRegistry().execute(
        "action-all-approved-proposals",
        workbench,
        target_repository,
    )

    assert "Actioned 2 approved proposal(s)" in result.summary
    scorecard = workbench.get_scorecard("prismatacore")
    assert scorecard is not None
    assert scorecard.review_count > 0
