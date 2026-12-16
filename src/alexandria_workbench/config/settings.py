from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
import os


@dataclass(frozen=True)
class WorkbenchSettings:
    workspace_root: Path
    review_bank_root: Path
    repository_registry: Path | None
    output_location: Path
    extra_repository_roots: tuple[Path, ...] = field(default_factory=tuple)

    @classmethod
    def from_environment(cls) -> "WorkbenchSettings":
        workspace = Path(os.environ.get("ALEXANDRIA_WORKBENCH_ROOT", Path.cwd())).resolve()
        bank = Path(os.environ.get("ALEXANDRIA_REVIEW_BANK", workspace / "canonical/review-bank")).resolve()
        registry_value = os.environ.get("ALEXANDRIA_REPOSITORY_REGISTRY")
        registry = Path(registry_value).resolve() if registry_value else workspace / "canonical/repositories.yaml"
        output = Path(os.environ.get("ALEXANDRIA_OUTPUT", workspace / "evolution/reviews")).resolve()

        extra_roots: list[Path] = []
        roots_value = os.environ.get("ALEXANDRIA_REPOSITORY_ROOTS")
        if roots_value:
            extra_roots = [Path(item).resolve() for item in roots_value.split(os.pathsep)]

        return cls(
            workspace_root=workspace,
            review_bank_root=bank,
            repository_registry=registry if registry.exists() else None,
            output_location=output,
            extra_repository_roots=tuple(extra_roots),
        )
