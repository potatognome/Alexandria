from __future__ import annotations

from collections.abc import Callable
from dataclasses import replace

from ..models.artifacts import Artifact
from ..models.review_bank import ReviewDefinition
from ..models.reviews import ChangeRequest, Finding, Recommendation, ReviewResult
from ..models.review_bank import ChangeRequestState


Handler = Callable[[ReviewDefinition, Artifact], ReviewResult]


def _placeholder_handler(definition: ReviewDefinition, artifact: Artifact) -> ReviewResult:
    finding = Finding(
        id=f"{definition.id}-finding",
        title=f"{definition.title} placeholder result",
        severity="info",
        evidence=(f"Reviewed {artifact.udi} with {definition.id}",),
        source_udi=artifact.udi,
    )
    recommendation = Recommendation(
        id=f"{definition.id}-recommendation",
        title=f"Continue governed review for {artifact.udi}",
        rationale="This initial implementation provides an evidence-shaped placeholder; replace it with a substantive handler.",
        finding_ids=(finding.id,),
    )
    review_id = f"{definition.id}:{artifact.udi}"
    change_request = ChangeRequest(
        id=f"{definition.id}-change-request",
        udi=f"{artifact.udi}.change-request.{definition.id}",
        title=f"Review follow-up: {definition.title}",
        type="governance",
        state=ChangeRequestState.PROPOSED,
        description=recommendation.rationale,
        source_review_id=review_id,
    )
    return ReviewResult(
        id=review_id,
        udi=f"{artifact.udi}.review.{definition.id}",
        definition_id=definition.id,
        status="completed",
        score=100.0,
        findings=(finding,),
        recommendations=(recommendation,),
        change_requests=(change_request,),
        metrics={"handler": definition.handler, "placeholder": True},
    )


class HandlerRegistry:
    def __init__(self) -> None:
        self._handlers: dict[str, Handler] = {}
        for name in (
            "udi-validation",
            "cmf-validation",
            "version-validation",
            "schema-validation",
            "kad-review",
            "agent-review",
            "provenance-review",
        ):
            self._handlers[name] = _placeholder_handler

    def register(self, name: str, handler: Handler) -> None:
        self._handlers[name] = handler

    def execute(self, definition: ReviewDefinition, artifact: Artifact) -> ReviewResult:
        handler = self._handlers.get(definition.handler)
        if handler is None:
            finding = Finding(
                id=f"{definition.id}-unknown-handler",
                title="Unknown review handler",
                severity="error",
                evidence=(f"Handler reference not registered: {definition.handler}",),
                source_udi=artifact.udi,
            )
            return ReviewResult(
                id=f"{definition.id}:{artifact.udi}",
                udi=f"{artifact.udi}.review.{definition.id}",
                definition_id=definition.id,
                status="blocked",
                score=0.0,
                findings=(finding,),
                metrics={"handler": definition.handler, "handler_registered": False},
            )
        return handler(definition, artifact)
