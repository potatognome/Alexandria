from __future__ import annotations

import shutil
import textwrap

from ..models.artifacts import Artifact
from ..models.reviews import ChangeRequest, ReviewResult, Scorecard
from .framework import WorkbenchUIFramework
from .menus import Menu


def _box(title: str, content: list[str], width: int, height: int) -> list[str]:
    title_text = f" {title} "[: max(1, width - 2)]
    lines = [f"+-{title_text:-<{width - 2}}-+"]
    body_width = max(1, width - 2)
    wrapped: list[str] = []
    for line in content:
        wrapped.extend(
            textwrap.wrap(
                str(line),
                width=body_width,
                replace_whitespace=False,
                drop_whitespace=False,
                break_long_words=True,
                break_on_hyphens=False,
            )
            or [""]
        )
    for index in range(height - 2):
        line = wrapped[index] if index < len(wrapped) else ""
        lines.append("|" + line[:body_width].ljust(body_width) + "|")
    lines.append("+" + "-" * (width - 2) + "+")
    return lines


class WorkbenchTerminalRuntime:
    """Terminal preview/runtime for the PrismataCore-compatible four-pane contract."""

    def __init__(self, framework: WorkbenchUIFramework):
        self.framework = framework

    def render(
        self,
        *,
        repository: str = "No repository selected",
        artifact: Artifact | None = None,
        reviews: tuple[ReviewResult, ...] = (),
        change_requests: tuple[ChangeRequest, ...] = (),
        categories: tuple[str, ...] = (),
        profiles: tuple[str, ...] = (),
        definitions: tuple[str, ...] = (),
        scorecard: Scorecard | None = None,
        search_query: str = "",
        menu: Menu | None = None,
        menu_messages: tuple[str, ...] = (),
    ) -> str:
        terminal = shutil.get_terminal_size((120, 40))
        total_width = max(60, terminal.columns)
        total_height = max(24, terminal.lines)

        pane_map = {pane.udi: pane for pane in self.framework.panes}
        search = pane_map[self.framework.pane_slots["search"]]
        configuration = pane_map[self.framework.pane_slots["configuration"]]
        artifact_view = pane_map[self.framework.pane_slots["artifact_view"]]
        review_bank = pane_map[self.framework.pane_slots["review_bank"]]

        search_width = total_width
        search_lines = _box(
            search.title,
            [search_query or "UDI / title / review ID / change-request ID"],
            search_width,
            5,
        )

        middle_width = total_width - 4
        config_width = max(18, int(middle_width * 0.20))
        artifact_width = max(30, int(middle_width * 0.50))
        bank_width = max(18, middle_width - config_width - artifact_width)
        pane_height = max(12, total_height - 12)

        config_content = [
            f"Repository: {repository}",
            "Categories:",
            *(f"- {item}" for item in categories),
            "Profiles:",
            *(f"- {item}" for item in profiles),
            "Definitions:",
            *(f"- {item}" for item in definitions),
        ]
        if menu is not None:
            config_content.extend(
                [
                    "Menu:",
                    *(f"{item.id}) {item.label}" for item in menu.items if item.enabled),
                    "q) Quit",
                ]
            )
        if menu_messages:
            config_content.extend(
                [
                    "Last action:",
                    *menu_messages,
                ]
            )

        artifact_content = []
        if artifact is None:
            artifact_content = ["Select a UDI or title to inspect an artifact."]
        else:
            artifact_content = [
                f"UDI: {artifact.udi}",
                f"Title: {artifact.title}",
                f"Status: {artifact.status}",
                f"Version: {artifact.version}",
                f"Repository: {artifact.repository}",
                "Relations:",
                *(f"- {key}: {value}" for key, values in artifact.relations.items() for value in values),
                "Notes:",
                *(f"- {note}" for note in artifact.notes),
            ]

        bank_content = [
            f"Reviews: {len(reviews)}",
            *(f"- {result.id} [{result.status}]" for result in reviews),
            f"Change requests: {len(change_requests)}",
            *(f"- {request.id} [{request.state.value}]" for request in change_requests),
        ]

        left = _box(configuration.title, config_content, config_width, pane_height)
        center = _box(artifact_view.title, artifact_content, artifact_width, pane_height)
        right = _box(review_bank.title, bank_content, bank_width, pane_height)

        middle_lines: list[str] = []
        for left_line, center_line, right_line in zip(left, center, right):
            middle_lines.append(left_line + " " + center_line + " " + right_line)

        if scorecard is None:
            status = "Validation: no selection | Score: - | Previous: - | Delta: -"
        else:
            delta = "-" if scorecard.delta is None else f"{scorecard.delta:+.3f}"
            status = (
                f"Repository: {scorecard.repository} | "
                f"Artifacts: {scorecard.artifacts_reviewed} | "
                f"Reviews: {scorecard.review_count} | "
                f"Change requests: {scorecard.change_request_count} | "
                f"Validation: {scorecard.validation_status} | "
                f"Score: {scorecard.current_score:.3f} | "
                f"Previous: {'-' if scorecard.previous_score is None else f'{scorecard.previous_score:.3f}'} | "
                f"Delta: {delta}"
            )
        status_lines = _box("Status / Scorecard", [status], total_width, 5)

        return "\n".join(search_lines + [""] + middle_lines + [""] + status_lines)
