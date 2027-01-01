# Alexandria Tooling Developer Guide

```yaml
udi: alexandria.docs.dev-guide.tooling-guide
version: 1.0.1
source:
  created-by: Principal
  created-date: 2026-12-04
  last-updated-by: Principal
  last-updated-date: 2026-12-31
  path: docs/tooling.dev-guide.md
```

---

## Purpose

This guide documents the local CMF tooling in [tooling/](../tooling/) and the standard workflow for producing CMF-compliant artifacts.

## Tooling Layout

- [tooling/md-to-cmf.ps1](../tooling/md-to-cmf.ps1)  
  Content-neutral wrapper: Markdown -> CMF YAML envelope.
- [tooling/cmf-handler.ps1](../tooling/cmf-handler.ps1)  
  CMF content handler runner: applies registered handlers to CMF YAML artifacts.
- [tooling/handlers/markdown-handler.ps1](../tooling/handlers/markdown-handler.ps1)  
  Production structural handler (headings, sections, lists, tables, code blocks, paragraphs).
- [tooling/handlers/instruction-handler.ps1](../tooling/handlers/instruction-handler.ps1)  
  Placeholder scaffold.
- [tooling/handlers/kad-handler.ps1](../tooling/handlers/kad-handler.ps1)  
  Placeholder scaffold.
- [tooling/handlers/research-handler.ps1](../tooling/handlers/research-handler.ps1)  
  Placeholder scaffold.
- [tooling/cmf-populate-source-created-date.ps1](../tooling/cmf-populate-source-created-date.ps1)  
  Populates `source.created-date` when missing or null (`YYYY-MM-DD`, GMT-5).
- [tooling/cmf-populate-source-last-updated-date.ps1](../tooling/cmf-populate-source-last-updated-date.ps1)  
  Populates `source.last-updated-date` when missing or null (`YYYY-MM-DD`, GMT-5).
- [tooling/cmf-normalize-root-spacing.ps1](../tooling/cmf-normalize-root-spacing.ps1)  
  Enforces deterministic spacing between CMF root fields.
- [tooling/cmf-populate-source-path.ps1](../tooling/cmf-populate-source-path.ps1)  
  Populates/validates `source.path` relative to project root with warning/prompt on mismatch.

## Standard Workflow

1. Produce markdown report files.
2. Wrap markdown files:

   ```powershell
   .\tooling\md-to-cmf.ps1 <file-or-folder> [-Recurse]
   ```

3. Add structural content:

   ```powershell
   .\tooling\cmf-handler.ps1 -Handler markdown -InputPath <file-or-folder> [-Recurse]
   ```

4. Deliver the resulting `.yaml` files as the CMF output set.

## Common Script Options

All tooling scripts support:

- `-DryRun` to preview changes without writing files
- `-LogPath <file>` to write an execution log

## CMF Output Requirements

- Preserve required CMF root fields:
  `id`, `udi`, `kind`, `version`, `tenant`, `source`, `metadata`, `relations`, `validation`, `notes`, `content`.
- Preserve original `content.markdown` exactly.
- Structural augmentation belongs under `content.structure`.
- Do not remove existing CMF metadata fields.

## Unique UDI Requirements for Output Sets

Each artifact in a produced set must have a unique `udi`. Do not reuse a `udi` for multiple files in the same run.

Recommended set-level pattern:

```text
alexandria.<scope>.<artifact-type>.<cycle-id>.<sequence>
```

Where:

- `<scope>` is `review`, `evolution`, `promotion`, or `cycle`
- `<artifact-type>` describes the artifact kind (`report`, `findings`, `scorecard`, etc.)
- `<cycle-id>` is operator-supplied and stable for the run
- `<sequence>` is zero-padded and monotonic (`001`, `002`, `003`, ...)

## Example Commands

Single markdown file to structured CMF:

```powershell
.\tooling\md-to-cmf.ps1 .\docs\review.md
.\tooling\cmf-handler.ps1 -Handler markdown -InputPath .\docs\review.yaml
```

Directory processing with recursion:

```powershell
.\tooling\md-to-cmf.ps1 .\docs -Recurse
.\tooling\cmf-handler.ps1 -Handler markdown -InputPath .\docs -Recurse
```

CMF source field and spacing maintenance:

```powershell
.\tooling\cmf-populate-source-created-date.ps1 -InputPath .\examples -Recurse
.\tooling\cmf-populate-source-last-updated-date.ps1 -InputPath .\examples -Recurse
.\tooling\cmf-normalize-root-spacing.ps1 -InputPath .\examples -Recurse
.\tooling\cmf-populate-source-path.ps1 -InputPath .\examples -Recurse
```

Dry-run with logs:

```powershell
.\tooling\cmf-populate-source-created-date.ps1 -InputPath . -Recurse -DryRun -LogPath .\examples\logs\created-date.dryrun.log
```
