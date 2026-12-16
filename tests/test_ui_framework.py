from pathlib import Path

from alexandria_workbench.ui.framework import PrismataUIFrameworkLoader
from alexandria_workbench.ui.runtime import WorkbenchTerminalRuntime


ROOT = Path(__file__).parents[1] / "canonical" / "ui"


def test_four_pane_ui_framework_loads():
    framework = PrismataUIFrameworkLoader(ROOT).load()

    assert framework.layout == "four_pane"
    assert len(framework.panes) == 4
    assert set(framework.pane_slots) == {
        "search",
        "configuration",
        "artifact_view",
        "review_bank",
    }
    assert framework.footer_region["id"] == "alexandria.workbench.ui.status.scorecard"


def test_terminal_runtime_renders_four_primary_regions():
    framework = PrismataUIFrameworkLoader(ROOT).load()
    output = WorkbenchTerminalRuntime(framework).render(
        repository="Example",
        categories=("Compliance", "Governance"),
        profiles=("Basic Validation",),
        definitions=("UDI Validation",),
    )

    assert "Search / UDI Lookup" in output
    assert "Configuration" in output
    assert "Artifact View" in output
    assert "Review Bank" in output
    assert "Status / Scorecard" in output
