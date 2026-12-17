from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Callable

from ..models.artifacts import Artifact, Repository
from ..services.workbench import Workbench


@dataclass(frozen=True)
class CapabilityResult:
    summary: str
    details: tuple[str, ...] = ()


CapabilityHandler = Callable[[Workbench, Repository], CapabilityResult]


def _synthetic_artifact(repository: Repository, proposal_path: Path) -> Artifact:
    relative = proposal_path.relative_to(repository.root)
    stem = proposal_path.stem.replace("-", " ")
    return Artifact(
        udi=f"udi:{repository.id}:proposal:{proposal_path.stem}",
        title=stem.title(),
        status="approved",
        version="1.0.0",
        repository=repository.name,
        notes=(f"Synthetic proposal artifact for {relative.as_posix()}",),
        path=proposal_path,
    )


def _proposal_targets(workbench: Workbench, repository: Repository) -> tuple[Artifact, ...]:
    approved_root = repository.root / "evolution" / "change-requests" / "proposals" / "approved"
    if not approved_root.exists():
        return ()
    known_by_path = {
        artifact.path.resolve(): artifact
        for artifact in workbench.load_artifacts(repository.id)
        if artifact.path is not None
    }

    targets: list[Artifact] = []
    for path in sorted(approved_root.rglob("*")):
        if not path.is_file():
            continue
        if path.suffix.lower() not in {".yaml", ".yml", ".md"}:
            continue
        resolved = path.resolve()
        targets.append(known_by_path.get(resolved) or _synthetic_artifact(repository, path))
    return tuple(targets)


def action_all_approved_proposals(workbench: Workbench, repository: Repository) -> CapabilityResult:
    targets = _proposal_targets(workbench, repository)
    if not targets:
        return CapabilityResult(
            summary=f"No approved proposals found in {repository.name}",
            details=("Expected folder: evolution/change-requests/proposals/approved",),
        )

    scorecard = workbench.execute_profile_for_artifacts(
        repository.id,
        "alexandria-review",
        targets,
    )
    return CapabilityResult(
        summary=(
            f"Actioned {len(targets)} approved proposal(s) in {repository.name}: "
            f"{scorecard.review_count} review run(s), {scorecard.change_request_count} generated change request(s)."
        ),
        details=tuple(
            f"{result.id} [{result.status}]"
            for result in scorecard.results[:20]
        ),
    )


class CapabilityRegistry:
    def __init__(self) -> None:
        self._handlers: dict[str, CapabilityHandler] = {
            "action-all-approved-proposals": action_all_approved_proposals,
        }

    def execute(self, capability_id: str, workbench: Workbench, repository: Repository) -> CapabilityResult:
        handler = self._handlers.get(capability_id)
        if handler is None:
            return CapabilityResult(
                summary=f"Unknown capability: {capability_id}",
                details=("No handler registered.",),
            )
        return handler(workbench, repository)
