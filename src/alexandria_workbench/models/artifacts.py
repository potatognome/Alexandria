from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class Repository:
    id: str
    name: str
    root: Path
    udi_namespace: str | None = None


@dataclass(frozen=True)
class Artifact:
    udi: str
    title: str
    status: str
    version: str
    repository: str
    relations: dict[str, list[str]] = field(default_factory=dict)
    notes: tuple[str, ...] = ()
    content: dict[str, Any] = field(default_factory=dict)
    path: Path | None = None
