"""Framework-neutral application entry point for the Alexandria Review Workbench."""

from __future__ import annotations

import argparse

from .config.settings import WorkbenchSettings
from .repositories.review_bank import ReviewBankLoader
from .services.workbench import Workbench
from .ui.capabilities import CapabilityRegistry
from .ui.framework import PrismataUIFrameworkLoader
from .ui.menus import MenuLoader
from .ui.runtime import WorkbenchTerminalRuntime


def main() -> int:
    parser = argparse.ArgumentParser(description="Alexandria Review Workbench")
    parser.add_argument("--list-bank", action="store_true", help="List discovered Review Bank capabilities")
    parser.add_argument("--udi", help="Search a repository for an artifact UDI")
    parser.add_argument("--profile", help="Execute a Review Profile by ID")
    parser.add_argument("--ui", action="store_true", help="Render the framework-neutral four-pane terminal preview")
    parser.add_argument(
        "--menu",
        action="store_true",
        help="Run interactive four-pane menu with capability resolution",
    )
    parser.add_argument(
        "--target-repository",
        default="PrismataCore",
        help="Repository name or id for menu capability execution (default: PrismataCore)",
    )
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

    if args.menu:
        framework = PrismataUIFrameworkLoader(
            settings.workspace_root / "canonical/ui"
        ).load()
        runtime = WorkbenchTerminalRuntime(framework)
        menu_loader = MenuLoader(settings.workspace_root / "canonical/ui")
        capability_registry = CapabilityRegistry()

        repository = next(
            (
                item for item in workbench.repositories
                if args.target_repository.casefold() in {item.id.casefold(), item.name.casefold()}
            ),
            None,
        )
        if repository is None:
            print(f"Repository not found: {args.target_repository}")
            print("Discovered repositories:")
            for item in workbench.repositories:
                print(f"  {item.id}: {item.name}")
            return 1

        menu_udi = framework.menus[0] if framework.menus else ""
        menu = menu_loader.load_by_udi(menu_udi) if menu_udi else None
        if menu is None:
            print("No menu definition available for this framework.")
            return 1

        last_messages: tuple[str, ...] = ()
        while True:
            scorecard = workbench.get_scorecard(repository.id)
            print(
                runtime.render(
                    repository=repository.name,
                    reviews=scorecard.results if scorecard else (),
                    change_requests=workbench.change_requests,
                    categories=tuple(item.name for item in workbench.review_bank.load_categories()),
                    profiles=tuple(item.title for item in workbench.review_bank.load_profiles()),
                    definitions=tuple(item.title for item in workbench.review_bank.load_definitions()),
                    scorecard=scorecard,
                    menu=menu,
                    menu_messages=last_messages,
                )
            )
            choice = input("Selection: ").strip()
            if choice.casefold() in {"q", "quit", "exit", "0"}:
                print("Goodbye.")
                return 0
            menu_item = next((item for item in menu.items if item.id == choice and item.enabled), None)
            if menu_item is None:
                last_messages = ("Unknown selection.",)
                continue
            if menu_item.action != "execute_capability" or not menu_item.capability:
                last_messages = (f"Menu item {menu_item.id} is not executable.",)
                continue
            result = capability_registry.execute(menu_item.capability, workbench, repository)
            details = result.details[:6] if result.details else ()
            last_messages = (result.summary, *details)

    parser.print_help()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
