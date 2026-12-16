from __future__ import annotations

from ..models.artifacts import Repository
from ..models.reviews import ReviewResult, Scorecard


def calculate_scorecard(
    repository: Repository,
    artifacts_reviewed: int,
    results: tuple[ReviewResult, ...],
    previous_score: float | None = None,
) -> Scorecard:
    scores = [result.score for result in results]
    current = round(sum(scores) / len(scores), 3) if scores else 100.0
    change_request_count = sum(len(result.change_requests) for result in results)
    blocked = any(result.status == "blocked" for result in results)
    return Scorecard(
        id=f"{repository.id}-scorecard",
        repository=repository.name,
        current_score=current,
        previous_score=previous_score,
        artifacts_reviewed=artifacts_reviewed,
        review_count=len(results),
        change_request_count=change_request_count,
        validation_status="blocked" if blocked else ("completed" if results else "no-selection"),
        results=results,
    )
