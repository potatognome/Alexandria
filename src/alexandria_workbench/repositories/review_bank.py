from __future__ import annotations

from pathlib import Path

from ..models.review_bank import (
    ChangeRequestType,
    LifecycleState,
    ReviewCategory,
    ReviewDefinition,
    ReviewMethodology,
    ReviewProfile,
    ScoreModel,
)
from ..providers.yaml_provider import discover_yaml


def _lifecycle(value: object) -> LifecycleState:
    try:
        return LifecycleState(str(value or "draft").lower())
    except ValueError:
        return LifecycleState.DRAFT


def _nested_udi(value: object) -> str:
    if isinstance(value, dict):
        return str(value.get("udi") or value.get("id") or "")
    return str(value or "")


class ReviewBankLoader:
    def __init__(self, root: Path):
        self.root = root

    def load_categories(self) -> list[ReviewCategory]:
        categories: list[ReviewCategory] = []
        for path, data in discover_yaml(self.root / "categories"):
            id_value = str(data.get("id") or path.stem)
            metadata = data.get("metadata") or {}
            categories.append(
                ReviewCategory(
                    id=id_value,
                    name=str(metadata.get("name") or id_value.replace("-", " ").title()),
                    description=str(metadata.get("description") or ""),
                )
            )
        return sorted(categories, key=lambda item: item.name.lower())

    def load_definitions(self) -> list[ReviewDefinition]:
        definitions: list[ReviewDefinition] = []
        for path, data in discover_yaml(self.root / "definitions"):
            id_value = str(data.get("id") or path.stem)
            udi = str(data.get("udi") or "")
            if not udi or udi.startswith("unknown"):
                continue
            metadata = data.get("metadata") or {}
            execution = data.get("execution") or {}
            governance = data.get("governance") or {}
            handler = execution.get("handler") or data.get("handler")
            if not handler:
                continue
            definitions.append(
                ReviewDefinition(
                    id=id_value,
                    udi=udi,
                    title=str(metadata.get("title") or metadata.get("name") or id_value),
                    category=str(data.get("category") or metadata.get("category") or ""),
                    methodology=_nested_udi(governance.get("methodology") or data.get("methodology")),
                    score_model=_nested_udi(governance.get("score-model") or data.get("score-model")),
                    handler=str(handler),
                    version=str(data.get("version") or "0.1.0"),
                    lifecycle_state=_lifecycle(data.get("status") or metadata.get("status")),
                    inputs=tuple(str(item) for item in (execution.get("inputs") or data.get("inputs") or [])),
                    outputs=tuple(str(item) for item in (execution.get("outputs") or data.get("outputs") or [])),
                    provenance=dict(data.get("source") or {}),
                )
            )
        return sorted(definitions, key=lambda item: item.title.lower())

    def load_profiles(self) -> list[ReviewProfile]:
        profiles: list[ReviewProfile] = []
        for path, data in discover_yaml(self.root / "profiles"):
            id_value = str(data.get("id") or path.stem)
            udi = str(data.get("udi") or "")
            if not udi or udi.startswith("unknown"):
                continue
            metadata = data.get("metadata") or {}
            content = data.get("content") or {}
            definition_ids = content.get("review-definitions") or content.get("definitions") or data.get("definitions") or []
            profiles.append(
                ReviewProfile(
                    id=id_value,
                    udi=udi,
                    title=str(metadata.get("name") or metadata.get("title") or id_value),
                    version=str(data.get("version") or "0.1.0"),
                    lifecycle_state=_lifecycle(data.get("status") or metadata.get("status")),
                    definition_ids=tuple(str(item) for item in definition_ids),
                )
            )
        return sorted(profiles, key=lambda item: item.title.lower())

    def load_methodologies(self) -> list[ReviewMethodology]:
        items: list[ReviewMethodology] = []
        for path, data in discover_yaml(self.root / "methodologies"):
            items.append(
                ReviewMethodology(
                    id=str(data.get("id") or path.stem),
                    udi=str(data.get("udi") or ""),
                    title=str((data.get("metadata") or {}).get("name") or path.stem),
                    version=str(data.get("version") or "0.1.0"),
                )
            )
        return items

    def load_score_models(self) -> list[ScoreModel]:
        items: list[ScoreModel] = []
        for path, data in discover_yaml(self.root / "score-models"):
            items.append(
                ScoreModel(
                    id=str(data.get("id") or path.stem),
                    udi=str(data.get("udi") or ""),
                    title=str((data.get("metadata") or {}).get("name") or path.stem),
                    version=str(data.get("version") or "0.1.0"),
                    rules=dict(data.get("content") or {}),
                )
            )
        return items

    def load_change_request_types(self) -> list[ChangeRequestType]:
        items: list[ChangeRequestType] = []
        for path, data in discover_yaml(self.root / "change-request-types"):
            metadata = data.get("metadata") or {}
            items.append(
                ChangeRequestType(
                    id=str(data.get("id") or path.stem),
                    udi=str(data.get("udi") or ""),
                    title=str(metadata.get("name") or path.stem),
                    description=str(metadata.get("description") or ""),
                )
            )
        return items
