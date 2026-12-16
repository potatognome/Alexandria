from __future__ import annotations

from pathlib import Path
from typing import Iterable

import yaml

from ..models.artifacts import Artifact, Repository
from ..providers.yaml_provider import discover_yaml


def discover_repositories(
    workspace: Path,
    registry: Path | None,
    extra_roots: tuple[Path, ...],
) -> list[Repository]:
    repositories: dict[str, Repository] = {}

    if registry is not None and registry.exists():
        data = yaml.safe_load(registry.read_text(encoding="utf-8")) or {}
        entries = data.get("repositories", []) if isinstance(data, dict) else []
        for entry in entries:
            if not isinstance(entry, dict):
                continue
            root = Path(str(entry.get("root", ""))).expanduser()
            if not root.is_absolute():
                root = (registry.parent / root).resolve()
            repository_id = str(entry.get("id") or entry.get("name") or root.name)
            repositories[repository_id] = Repository(
                id=repository_id,
                name=str(entry.get("name") or repository_id),
                root=root,
                udi_namespace=entry.get("udi_namespace"),
            )

    if workspace.exists():
        repositories.setdefault(
            "local-workspace",
            Repository("local-workspace", "Local Workspace", workspace),
        )

    for root in extra_roots:
        if root.exists():
            repository_id = root.name
            repositories.setdefault(
                repository_id,
                Repository(repository_id, root.name, root),
            )

    return sorted(repositories.values(), key=lambda item: item.name.lower())


def find_artifacts(repository: Repository) -> list[Artifact]:
    artifacts: list[Artifact] = []
    for path, data in discover_yaml(repository.root):
        udi = str(data.get("udi") or "")
        if not udi or udi in {"", "unknown", "unknown.meta.document"}:
            continue
        metadata = data.get("metadata") or {}
        source = data.get("source") or {}
        relations = data.get("relations") or {}
        normalized_relations = {
            key: [str(value) for value in (values if isinstance(values, list) else [values])]
            for key, values in relations.items()
            if isinstance(relations, dict) and values is not None
        }
        notes = data.get("notes") or []
        if isinstance(notes, str):
            notes = [notes]
        elif not isinstance(notes, list):
            notes = []
        artifacts.append(
            Artifact(
                udi=udi,
                title=str(metadata.get("name") or metadata.get("title") or data.get("id") or path.stem),
                status=str((data.get("validation") or {}).get("status") or (data.get("content") or {}).get("status") or "unknown"),
                version=str(data.get("version") or "0.0.0"),
                repository=repository.name,
                relations=normalized_relations,
                notes=tuple(str(note) for note in notes),
                content=data.get("content") if isinstance(data.get("content"), dict) else {},
                path=path,
            )
        )
    return sorted(artifacts, key=lambda item: item.title.lower())
