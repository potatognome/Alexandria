from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any

from .review_bank import ChangeRequestState


@dataclass(frozen=True)
class Finding:
    id: str
    title: str
    severity: str
    evidence: tuple[str, ...]
    source_udi: str


@dataclass(frozen=True)
class Recommendation:
    id: str
    title: str
    rationale: str
    finding_ids: tuple[str, ...] = ()


@dataclass(frozen=True)
class ChangeRequest:
    id: str
    udi: str
    title: str
    type: str
    state: ChangeRequestState
    description: str
    source_review_id: str


@dataclass(frozen=True)
class ReviewResult:
    id: str
    udi: str
    definition_id: str
    status: str
    score: float
    findings: tuple[Finding, ...] = ()
    recommendations: tuple[Recommendation, ...] = ()
    change_requests: tuple[ChangeRequest, ...] = ()
    metrics: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class Scorecard:
    id: str
    repository: str
    current_score: float
    previous_score: float | None
    artifacts_reviewed: int
    review_count: int
    change_request_count: int
    validation_status: str
    results: tuple[ReviewResult, ...] = ()

    @property
    def delta(self) -> float | None:
        if self.previous_score is None:
            return None
        return round(self.current_score - self.previous_score, 3)
