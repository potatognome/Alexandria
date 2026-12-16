from __future__ import annotations

from pathlib import Path
from typing import Iterator

import yaml


def load_yaml(path: Path) -> dict:
    with path.open("r", encoding="utf-8") as stream:
        data = yaml.safe_load(stream)
    if not isinstance(data, dict):
        raise ValueError(f"YAML document must be a mapping: {path}")
    return data


def discover_yaml(root: Path) -> Iterator[tuple[Path, dict]]:
    if not root.exists():
        return
    for path in sorted(root.rglob("*")):
        if path.is_file() and path.suffix.lower() in {".yaml", ".yml"}:
            try:
                yield path, load_yaml(path)
            except (OSError, yaml.YAMLError, ValueError):
                continue
