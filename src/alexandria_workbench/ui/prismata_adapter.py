from __future__ import annotations

import os
from pathlib import Path
import sys
from typing import Any

from .framework import WorkbenchUIFramework


def load_prismata_sdk_primitives(framework: WorkbenchUIFramework) -> dict[str, Any] | None:
    """Resolve optional PrismataSDK UI primitives without making SDK an Alexandria dependency."""
    sdk_root = os.environ.get("PRISMATA_SDK_ROOT")
    if not sdk_root:
        return None
    root = Path(sdk_root).resolve()
    if not root.exists():
        return None
    if str(root) not in sys.path:
        sys.path.insert(0, str(root))
    try:
        from ui.frameworks import UIFramework, UIFrameworkRuntime
        from ui.panes import Pane, PaneRuntime
    except ImportError:
        return None

    pane_ids = [pane.id for pane in framework.panes]
    return {
        "UIFramework": UIFramework,
        "UIFrameworkRuntime": UIFrameworkRuntime,
        "Pane": Pane,
        "PaneRuntime": PaneRuntime,
        "framework": UIFramework(
            id=framework.id,
            panes=pane_ids,
            menu_routes=framework.menu_routes,
            metadata={
                "layout": framework.layout,
                "pane_slots": framework.pane_slots,
                "footer_region": framework.footer_region,
            },
        ),
    }
