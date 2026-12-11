# Alexandria Governance Remediation

## Executive Summary

Alexandria's 2026-12-10 independent audit confirmed that lifecycle design is coherent but review execution lacks mandatory baseline, inventory, provenance, template, scoring, validation, lineage, and Seshat controls. The seven findings in AX-001 through AX-007 are accepted and each is covered by AX-CR-001 through AX-CR-007.

Remediation makes cycle evidence replayable and executable. No review may proceed without a validated baseline. No review may publish if provenance, inventory, template, scorecard, packaging, lineage, or Seshat gates fail.

## Audit Findings Disposition

| Finding | Status | Reasoning | Planned Action |
|---|---|---|---|
| AX-001 | Accepted | Repository evidence directly shows missing mandatory baseline and inventory controls. | Add baseline and inventory manifest validation. |
| AX-002 | Accepted | Wrapper output is inconsistent with cycle-specific unique-UDI provenance. | Require explicit agent/cycle/target provenance and reject placeholder or duplicate UDIs. |
| AX-003 | Accepted | Shared and specialist scoring behavior has no reproducible formula or version. | Publish and apply a versioned scorecard method. |
| AX-004 | Accepted | CMF packaging does not validate substantive artifact correctness. | Add semantic post-packaging validation. |
| AX-005 | Accepted | Lifecycle lineage is descriptive rather than machine-verifiable. | Add and validate a cycle manifest. |
| AX-006 | Accepted | Templates exist but artifact selection and completeness are not enforceable. | Add an artifact-type template registry and validators. |
| AX-007 | Accepted | Authoritative Seshat evidence is not verifiable in the available evidence set. | Require Seshat record IDs or an explicit blocking unavailable state. |

AX-007 may remain uncertain about external Seshat availability even while the governance requirement is accepted.

## Baseline Selection Standard

### Authoritative sources

Source precedence, highest to lowest:

1. Validated baseline manifest and repository snapshot.
2. Active Alexandria governance and review standards.
3. Authoritative Seshat review records for the target repository.
4. Active findings and change requests.
5. Experiments and lessons.
6. Historical review reports.
7. Examples.

### Baseline selection

Select the latest qualifying baseline that:

- Matches the target repository namespace.
- Names an existing commit or resolvable ref.
- Records the review date and baseline review path.
- Has a reconciled inventory.
- Names the applicable template and scoring versions.
- Has source authority classifications and exclusions.

### Baseline validation

A baseline is valid only when commit/ref identity, worktree state, inventory, source authority, exclusions, prior-review reference, template versions, and scoring version are recorded and independently resolvable.

### Failure conditions

BLOCKED when the baseline is missing, ambiguous, stale for a required source, unresolvable, conflicting, or not reconciled. Historical reports and examples cannot establish a baseline.

## Provenance Standard

Every review manifest and generated artifact must record:

- `review-id`
- `review-date`
- `repository`
- `baseline-source`
- `baseline-review-date`
- `baseline-review-path`
- `artifacts-discovered`
- `artifacts-reviewed`
- `artifacts-added`
- `artifacts-modified`
- `artifacts-removed`
- `review-template`
- `review-template-version`
- `scoring-method`
- `scoring-method-version`
- `validation-status`

Artifacts must also identify generating agent, author, source path, source commit, target namespace, artifact kind, sequence, and UDI. UDIs must be unique and non-placeholder. Conclusions must retain evidence paths and uncertainty.

## Inventory Standard

### Discovery

Enumerate the declared repository ref and classify every in-scope file or directory. Exclusions must be explicit and justified.

### Inventory

Produce discovered, reviewed, added, modified, and removed sets with artifact-kind classifications.

### Reconciliation

Compare the current inventory to the selected baseline and independently verify counts and paths.

### Validation

BLOCKED for missing paths, unknown classifications, count mismatches, unresolved files, or unclassified in-scope artifacts.

## Template Standard

Template authority is the versioned artifact-type registry, not examples or prior formatting.

An entry must include template UDI, version, artifact kind, required fields, permitted values, and validator. The selected template must match the artifact kind and pass all required fields. Unknown, mismatched, superseded, or unvalidated templates are BLOCKED.

## Scorecard Standard

The governing method must define:

- shared and specialist dimensions
- weights
- normalized formula
- rounding
- unavailable-evidence behavior
- baseline/delta behavior
- score and delta sign conventions
- methodology UDI and version

Each cycle regenerates scores from current evidence and the selected baseline. Prior scores are evidence for delta comparison only. A missing or obsolete method, missing evidence mapping, or untraceable formula is BLOCKED.

## Validation Standard

Mandatory pre-publication checks:

| Gate | Blocking condition |
|---|---|
| baseline-check | baseline missing or invalid |
| provenance-check | required provenance or UDI missing/invalid |
| inventory-check | inventory not reconciled |
| template-check | template unknown or incomplete |
| scorecard-check | score not regenerated or method unresolved |
| cmf-envelope-check | roots or YAML invalid |
| udi-uniqueness-check | duplicate or placeholder UDI |
| evidence-link-check | broken or unclassified evidence |
| lineage-check | required review/evolution/promotion edge missing |
| seshat-check | required authority unavailable or unresolved |

If any gate fails, set `Review Status = BLOCKED`. A blocked review may record diagnostics but cannot publish authoritative promotion evidence.

## Seshat Integration

Authoritative handoffs require resolvable Seshat record IDs or URLs and must link the exact review, findings, proposals, experiments, lessons, approval, promotion, and archive records. Seshat is the authority for handoff manifests and review-package references, not the default storage location for package payloads. Each handoff must include immutable package references, integrity hashes, and retrieval verification. If Seshat cannot be verified, record `seshat-status: unavailable` and block Ready and production decisions. Historical examples never establish Seshat authority.

## Falsifiability Standard

Every conclusion must identify evidence paths and uncertainty. Challenges must identify the disputed baseline, artifact, field, score, or conclusion and provide counter-evidence. Contradictions must remain visible rather than being averaged away. Alternative explanations and unresolved evidence must be retained.

## Review Lifecycle vNext

```text
Review Request
→ Baseline Selection
→ Evidence Collection
→ Inventory Validation
→ Provenance Validation
→ Review Generation
→ Score Generation
→ Validation Gate
→ Seshat Handoff
→ Promotion Decision
```

## Consolidated Change Set

- **Prompt Changes:** mandatory baseline, provenance, inventory, template, scoring, blocked-state, and Seshat rules in review and lifecycle prompts.
- **Workflow Changes:** baseline-first review execution and manifest-bound lifecycle handoff.
- **Governance Changes:** source precedence, review provenance, inventory reconciliation, template authority, score versioning, falsifiability, and promotion controls.
- **Validation Changes:** CMF, YAML, UDI, evidence, baseline, inventory, template, lineage, and Seshat gates.
- **Schema Changes:** baseline manifest, review manifest, inventory record, template registry entry, score method record, validation record, and Seshat handoff fields.

## Certification and Verification

Current certification: **Not Ready**. Required change requests exist and the process controls are now documented, but implementation and positive verification evidence are not complete.

The verification objective is to prove a complete self-review cycle with baseline, inventory, provenance, template, score, validation, challenge, lineage, and Seshat controls before the next PrismataCore review.
