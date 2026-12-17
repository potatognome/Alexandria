# Alexandria Review Workbench

The workbench is a local-first, framework-neutral Python module. It discovers governed review capabilities and repositories without requiring network access or a database.

PySide6 is intentionally not used. PrismataCore and PrismataSDK will provide the UI integration; this module exposes public models and services for that integration.

## Requirements

- Python 3.12 or newer
- PyYAML

## Install

```bash
python -m venv .venv
.venv/bin/python -m pip install -e .
```

## Run

```bash
.venv/bin/alexandria-workbench --list-bank
.venv/bin/alexandria-workbench --udi udi:alexandria:kad:l4:4-04-review-workbench-interface-configuration
.venv/bin/alexandria-workbench --profile basic-validation
```

The module entry point is also available with:

```bash
.venv/bin/python -m alexandria_workbench
```

## Configuration

Environment variables:

- `ALEXANDRIA_WORKBENCH_ROOT`: local workspace root
- `ALEXANDRIA_REVIEW_BANK`: Review Bank root
- `ALEXANDRIA_REPOSITORY_REGISTRY`: YAML registry of repository roots
- `ALEXANDRIA_REPOSITORY_ROOTS`: OS-path-separated extra repository roots
- `ALEXANDRIA_OUTPUT`: review output location

Repository registry format:

```yaml
repositories:
  - id: example
    name: Example Repository
    root: ../example
    udi_namespace: example
```

## Review Bank

Governed discovery assets live under `canonical/review-bank`:

- `categories`
- `definitions`
- `methodologies`
- `profiles`
- `score-models`
- `change-request-types`

New definitions and profiles can be added as YAML documents. UI frameworks should consume discovered models rather than hardcoding review capabilities.

## Four-pane UI framework

The UI contract follows the PrismataCore `pane` and `ui-framework` schemas and the
PrismataSDK runtime primitives.

Registry assets are:

- `canonical/ui/alexandria-review-workbench.ui-framework.object.yaml`
- `canonical/ui/panes/*.pane.object.yaml`

The framework has four primary panes:

- Search / UDI Lookup
- Configuration
- Artifact View
- Review Bank

Status / Scorecard is rendered as a framework footer region in the layout definition.
PrismataSDK primitives are optional and can be activated with:

```bash
PRISMATA_SDK_ROOT=/path/to/PrismataSDK .venv/bin/alexandria-workbench --ui
```

Without PrismataSDK, the CLI renders a framework-neutral terminal preview from the same
CMF/UDI pane definitions.

Hello-UDI-style menu capability flow:

```bash
.venv/bin/alexandria-workbench --menu --target-repository PrismataCore
```

In the menu, select:

- `1) Action all Approved Proposals`

This executes the Alexandria review profile against artifacts in:

- `evolution/change-requests/proposals/approved`

## Authority boundary

The workbench generates findings and recommendations. Accept, Reject, and Defer transitions are explicit local state changes and do not grant the application governance authority. Principal decisions remain external to Alexandria.
