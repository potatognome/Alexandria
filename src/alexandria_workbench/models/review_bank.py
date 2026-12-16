from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class LifecycleState(str, Enum):
    PROPOSED = "proposed"
    DRAFT = "draft"
    ACTIVE = "active"
    SUSPENDED = "suspended"
    DEPRECATED = "deprecated"
    ARCHIVED = "archived"


class ChangeRequestState(str, Enum):
    PROPOSED = "proposed"
    ACCEPTED = "accepted"
    REJECTED = "rejected"
    DEFERRED = "deferred"


@dataclass(frozen=True)
class ReviewCategory:
    id: str
    name: str
    description: str = ""


@dataclass(frozen=True)
class ReviewDefinition:
    id: str
    udi: str
    title: str
    category: str
    methodology: str
    score_model: str
    handler: str
    version: str
    lifecycle_state: LifecycleState
    inputs: tuple[str, ...] = ()
    outputs: tuple[str, ...] = ()
    provenance: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class ReviewProfile:
    id: str
    udi: str
    title: str
    version: str
    lifecycle_state: LifecycleState
    definition_ids: tuple[str, ...] = ()


@dataclass(frozen=True)
class ReviewMethodology:
    id: str
    udi: str
    title: str
    version: str


@dataclass(frozen=True)
class ScoreModel:
    id: str
    udi: str
    title: str
    version: str
    rules: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class ChangeRequestType:
    id: str
    udi: str
    title: str
    description: str = ""
