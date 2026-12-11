# Report Packaging Requirements (REQUIRED)

udi: alexandria.meta.agent-guidelines.report-packaging-requirements
version: 1.0.0
source:
  author: Principal
  created: 2026-12-04
  last-updated: 2026-12-04
  path: .github/agents/agent-guidelines.d/report-packaging-requirements.md

## CMF Packaging Requirements

All generated reports must be automatically CMF-wrapped and delivered as a CMF-compliant set.

1. Generate report artifacts (typically markdown) as normal.
2. Wrap each report using `tooling/md-to-cmf.ps1`.
3. Apply structural extraction using `tooling/cmf-handler.ps1 -Handler markdown`.
4. Deliver the resulting `.yaml` artifacts in addition to the markdown set.
5. Place the resulting `.yaml` artifacts alongside the corresponding markdown files in the output set in a /cmf/ subfolder unless instructed otherwise.

## Mandatory Substantive Validation Gate

Packaging completes only after post-generation validation passes:

1. Exact CMF envelope roots and strict YAML parsing.
2. Complete provenance and required review-manifest fields.
3. Unique, non-placeholder UDIs for every artifact.
4. Artifact kind matches the selected template.
5. Template UDI and version exist in the governing template registry.
6. Baseline commit/ref, source authority, inventory, and evidence links resolve.
7. Finding-to-proposal-to-experiment-to-promotion lineage is complete where required.
8. Seshat record availability is proven or explicitly marked unavailable.

Any failed check sets `Review Status = BLOCKED` and blocks promotion. Packaging success alone is never evidence of review validity.
