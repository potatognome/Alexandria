"""Framework-neutral application entry point for the Alexandria Review Workbench."""

from __future__ import annotations

import argparse

from .config.settings import WorkbenchSettings
from .repositories.review_bank import ReviewBankLoader
from .services.workbench import Workbench
from .ui.framework import PrismataUIFrameworkLoader
from .ui.runtime import WorkbenchTerminalRuntime


def main() -> int:
    parser = argparse.ArgumentParser(description="Alexandria Review Workbench")
    parser.add_argument("--list-bank", action="store_true", help="List discovered Review Bank capabilities")
    parser.add_argument("--udi", help="Search a repository for an artifact UDI")
    parser.add_argument("--profile", help="Execute a Review Profile by ID")
    parser.add_argument("--ui", action="store_true", help="Render the framework-neutral four-pane terminal preview")
    args = parser.parse_args()

    settings = WorkbenchSettings.from_environment()
    workbench = Workbench(settings)

    if args.list_bank:
        bank = ReviewBankLoader(settings.review_bank_root)
        print("Categories:")
        for item in bank.load_categories():
            print(f"  {item.id}: {item.name}")
        print("Definitions:")
        for item in bank.load_definitions():
            print(f"  {item.id}: {item.title} [{item.category}]")
        print("Profiles:")
        for item in bank.load_profiles():
            print(f"  {item.id}: {item.title}")
        return 0

    if args.udi:
        for repository in workbench.repositories:
            artifact = workbench.find_artifact(repository.id, args.udi)
            if artifact:
                print(f"{artifact.udi}\t{artifact.title}\t{artifact.version}\t{artifact.status}")
                return 0
        print("Artifact not found")
        return 1

    if args.profile:
        repository = workbench.repositories[0] if workbench.repositories else None
        if repository is None:
            print("No repository available")
            return 1
        scorecard = workbench.execute_profile(repository.id, args.profile)
        print(f"score={scorecard.current_score} reviews={scorecard.review_count} change_requests={scorecard.change_request_count}")
        return 0

    if args.ui:
        framework = PrismataUIFrameworkLoader(
            settings.workspace_root / "canonical/ui"
        ).load()
        runtime = WorkbenchTerminalRuntime(framework)
        repository = workbench.repositories[0] if workbench.repositories else None
        repository_name = repository.name if repository else "No repository selected"
        scorecard = workbench.execute_profile(repository.id, "basic-validation") if repository else None
        print(
            runtime.render(
                repository=repository_name,
                reviews=scorecard.results if scorecard else (),
                change_requests=workbench.change_requests,
                categories=tuple(item.name for item in workbench.review_bank.load_categories()),
                profiles=tuple(item.title for item in workbench.review_bank.load_profiles()),
                definitions=tuple(item.title for item in workbench.review_bank.load_definitions()),
                scorecard=scorecard,
            )
        )
        return 0

    parser.print_help()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
