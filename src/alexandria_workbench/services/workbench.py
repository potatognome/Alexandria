from __future__ import annotations

from dataclasses import replace
from pathlib import Path

from ..config.settings import WorkbenchSettings
from ..models.artifacts import Artifact, Repository
from ..models.review_bank import ChangeRequestState
from ..models.reviews import ChangeRequest, ReviewResult, Scorecard
from ..repositories.local_repository import discover_repositories, find_artifacts
from ..repositories.review_bank import ReviewBankLoader
from ..reviews.handlers import HandlerRegistry
from ..scorecards.calculator import calculate_scorecard


class Workbench:
    def __init__(self, settings: WorkbenchSettings, handler_registry: HandlerRegistry | None = None):
        self.settings = settings
        self.review_bank = ReviewBankLoader(settings.review_bank_root)
        self.repositories = discover_repositories(
            settings.workspace_root,
            settings.repository_registry,
            settings.extra_repository_roots,
        )
        self.handlers = handler_registry or HandlerRegistry()
        self._artifacts: dict[str, list[Artifact]] = {}
        self._change_requests: dict[str, ChangeRequest] = {}
        self._previous_scores: dict[str, float] = {}
        self._scorecards: dict[str, Scorecard] = {}

    def load_artifacts(self, repository_id: str) -> list[Artifact]:
        if repository_id not in self._artifacts:
            repository = self.get_repository(repository_id)
            self._artifacts[repository_id] = find_artifacts(repository) if repository else []
        return self._artifacts[repository_id]

    def get_repository(self, repository_id: str) -> Repository | None:
        return next((item for item in self.repositories if item.id == repository_id), None)

    def find_artifact(self, repository_id: str, udi: str) -> Artifact | None:
        for artifact in self.load_artifacts(repository_id):
            if artifact.udi == udi:
                return artifact
        return None

    def search(self, repository_id: str, query: str) -> list[Artifact]:
        needle = query.casefold()
        matches: list[Artifact] = []
        for artifact in self.load_artifacts(repository_id):
            searchable = " ".join(
                (
                    artifact.udi,
                    artifact.title,
                    artifact.status,
                    artifact.version,
                    " ".join(artifact.notes),
                )
            ).casefold()
            if needle in searchable:
                matches.append(artifact)
        return matches

    def search_reviews(self, query: str) -> tuple[ReviewResult, ...]:
        needle = query.casefold()
        matches: list[ReviewResult] = []
        for scorecard in self._scorecards.values():
            for result in scorecard.results:
                searchable = f"{result.id} {result.udi} {result.definition_id} {result.status}".casefold()
                if needle in searchable:
                    matches.append(result)
        return tuple(matches)

    def search_change_requests(self, query: str) -> tuple[ChangeRequest, ...]:
        needle = query.casefold()
        return tuple(
            item
            for item in self.change_requests
            if needle in f"{item.id} {item.udi} {item.title} {item.description}".casefold()
        )

    def execute_profile(self, repository_id: str, profile_id: str) -> Scorecard:
        profile = next(
            (item for item in self.review_bank.load_profiles() if item.id == profile_id),
            None,
        )
        if profile is None:
            raise KeyError(f"Unknown review profile: {profile_id}")
        return self.execute_definitions(
            repository_id,
            tuple(
                definition_id
                for definition_id in profile.definition_ids
            ),
        )

    def execute_profile_for_artifacts(
        self,
        repository_id: str,
        profile_id: str,
        artifacts: tuple[Artifact, ...],
    ) -> Scorecard:
        profile = next(
            (item for item in self.review_bank.load_profiles() if item.id == profile_id),
            None,
        )
        if profile is None:
            raise KeyError(f"Unknown review profile: {profile_id}")
        return self.execute_definitions_for_artifacts(
            repository_id,
            tuple(profile.definition_ids),
            artifacts,
        )

    def execute_definitions(self, repository_id: str, definition_ids: tuple[str, ...]) -> Scorecard:
        repository = self.get_repository(repository_id)
        if repository is None:
            raise KeyError(f"Unknown repository: {repository_id}")

        artifacts = self.load_artifacts(repository_id)
        if not artifacts:
            artifacts = [
                Artifact(
                    udi=f"udi:local:{repository_id}:repository",
                    title=repository.name,
                    status="selected",
                    version="1.0.0",
                    repository=repository.name,
                )
            ]
        return self.execute_definitions_for_artifacts(
            repository_id,
            definition_ids,
            tuple(artifacts),
        )

    def execute_definitions_for_artifacts(
        self,
        repository_id: str,
        definition_ids: tuple[str, ...],
        artifacts: tuple[Artifact, ...],
    ) -> Scorecard:
        repository = self.get_repository(repository_id)
        if repository is None:
            raise KeyError(f"Unknown repository: {repository_id}")

        definitions = {
            item.id: item
            for item in self.review_bank.load_definitions()
        }
        results: list[ReviewResult] = []
        for definition_id in definition_ids:
            definition = definitions.get(definition_id)
            if definition is None:
                continue
            for artifact in artifacts:
                result = self.handlers.execute(definition, artifact)
                results.append(result)
                for change_request in result.change_requests:
                    self._change_requests[change_request.id] = change_request

        previous = self._previous_scores.get(repository_id)
        scorecard = calculate_scorecard(
            repository,
            len(artifacts),
            tuple(results),
            previous_score=previous,
        )
        self._previous_scores[repository_id] = scorecard.current_score
        self._scorecards[repository_id] = scorecard
        return scorecard

    def transition_change_request(
        self,
        change_request_id: str,
        state: ChangeRequestState,
    ) -> ChangeRequest:
        change_request = self._change_requests.get(change_request_id)
        if change_request is None:
            raise KeyError(f"Unknown change request: {change_request_id}")
        updated = replace(change_request, state=state)
        self._change_requests[change_request_id] = updated
        return updated

    @property
    def change_requests(self) -> tuple[ChangeRequest, ...]:
        return tuple(sorted(self._change_requests.values(), key=lambda item: item.id))

    def get_scorecard(self, repository_id: str) -> Scorecard | None:
        return self._scorecards.get(repository_id)
