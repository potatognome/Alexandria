from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml


@dataclass(frozen=True)
class MenuItem:
    id: str
    label: str
    action: str | None = None
    capability: str | None = None
    target_pane: str | None = None
    enabled: bool = True


@dataclass(frozen=True)
class Menu:
    id: str
    udi: str
    title: str
    items: tuple[MenuItem, ...]


class MenuLoader:
    def __init__(self, root: Path):
        self.root = root

    @staticmethod
    def _mapping(value: object) -> dict[str, Any]:
        return value if isinstance(value, dict) else {}

    def load_by_udi(self, udi: str) -> Menu | None:
        menu_root = self.root / "menus"
        for path in sorted(menu_root.glob("*.yaml")):
            payload = yaml.safe_load(path.read_text(encoding="utf-8"))
            if not isinstance(payload, dict):
                continue
            if str(payload.get("udi")) != udi:
                continue
            content = self._mapping(payload.get("content"))
            metadata = self._mapping(payload.get("metadata"))
            items: list[MenuItem] = []
            for index, raw_item in enumerate(content.get("items", []), start=1):
                item_data = self._mapping(raw_item)
                item_id = str(item_data.get("id") or item_data.get("key") or index)
                items.append(
                    MenuItem(
                        id=item_id,
                        label=str(item_data.get("label") or item_data.get("name") or item_id),
                        action=str(item_data["action"]) if item_data.get("action") else None,
                        capability=str(item_data["capability"]) if item_data.get("capability") else None,
                        target_pane=str(item_data["target_pane"]) if item_data.get("target_pane") else None,
                        enabled=bool(item_data.get("enabled", True)),
                    )
                )
            return Menu(
                id=str(payload.get("id") or path.stem),
                udi=str(payload.get("udi") or ""),
                title=str(metadata.get("label") or metadata.get("name") or payload.get("id") or path.stem),
                items=tuple(items),
            )
        return None
