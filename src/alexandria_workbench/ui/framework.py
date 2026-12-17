from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml


@dataclass(frozen=True)
class WorkbenchPane:
    id: str
    udi: str
    title: str
    content_role: str
    position: dict[str, Any]
    size: dict[str, int]
    visible: bool = True
    enabled: bool = True
    colour_scheme: str = "default"
    colour_roles: tuple[str, ...] = ("primary-surface",)
    border_role: str = "border"
    border_pattern: str = "single-line"


@dataclass(frozen=True)
class WorkbenchUIFramework:
    id: str
    udi: str
    title: str
    layout: str
    panes: tuple[WorkbenchPane, ...]
    menus: tuple[str, ...]
    pane_slots: dict[str, str]
    menu_routes: dict[str, str]
    footer_region: dict[str, str]
    colour_scheme: str = "default"
    border_pattern: str = "single-line"


class PrismataUIFrameworkLoader:
    """Load PrismataCore-compatible pane/framework definitions locally."""

    def __init__(self, root: Path):
        self.root = root

    @staticmethod
    def _mapping(value: object) -> dict[str, Any]:
        return value if isinstance(value, dict) else {}

    def load(self) -> WorkbenchUIFramework:
        framework_path = self.root / "alexandria-review-workbench.ui-framework.object.yaml"
        payload = yaml.safe_load(framework_path.read_text(encoding="utf-8"))
        if not isinstance(payload, dict):
            raise ValueError(f"UI framework must be a YAML mapping: {framework_path}")

        pane_by_udi: dict[str, WorkbenchPane] = {}
        pane_root = self.root / "panes"
        for pane_path in sorted(pane_root.glob("*.yaml")):
            pane_payload = yaml.safe_load(pane_path.read_text(encoding="utf-8"))
            if not isinstance(pane_payload, dict):
                continue
            content = self._mapping(pane_payload.get("content"))
            position = self._mapping(content.get("position"))
            size = self._mapping(content.get("size"))
            metadata = self._mapping(pane_payload.get("metadata"))
            pane_by_udi[str(pane_payload["udi"])] = WorkbenchPane(
                id=str(pane_payload["id"]),
                udi=str(pane_payload["udi"]),
                title=str(content.get("title") or metadata.get("label") or pane_payload["id"]),
                content_role=str(content.get("content_role") or "default"),
                position=position,
                size={
                    "width": int(size.get("width", 40)),
                    "height": int(size.get("height", 20)),
                },
                visible=bool(content.get("visible", True)),
                enabled=bool(content.get("enabled", True)),
                colour_scheme=str(content.get("colour_scheme", "default")),
                colour_roles=tuple(str(role) for role in content.get("colour_roles", ["primary-surface"])),
                border_role=str(content.get("border_role", "border")),
                border_pattern=str(content.get("border_pattern", "single-line")),
            )

        content = self._mapping(payload.get("content"))
        panes = tuple(
            pane_by_udi[str(udi)]
            for udi in content.get("panes", [])
            if str(udi) in pane_by_udi
        )
        metadata = self._mapping(payload.get("metadata"))
        footer = self._mapping(content.get("footer_region"))
        return WorkbenchUIFramework(
            id=str(payload["id"]),
            udi=str(payload["udi"]),
            title=str(metadata.get("label") or metadata.get("name") or payload["id"]),
            layout=str(content.get("layout", "four_pane")),
            panes=panes,
            menus=tuple(str(item) for item in content.get("menus", [])),
            pane_slots={
                str(slot): str(target)
                for slot, target in self._mapping(content.get("pane_slots")).items()
            },
            menu_routes={
                str(route): str(target)
                for route, target in self._mapping(content.get("menu_routes")).items()
            },
            footer_region={
                str(key): str(value)
                for key, value in footer.items()
            },
            colour_scheme=str(content.get("colour_scheme", "default")),
            border_pattern=str(content.get("border_pattern", "single-line")),
        )
