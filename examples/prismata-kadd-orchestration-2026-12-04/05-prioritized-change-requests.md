udi: alexandria.cycle.evolution.change-requests.prismata-kadd-20261204.005
version: 1.0.0
source:
  author: alexandria-orchestration-guide
  created: 2026-12-04
  path: examples/prismata-kadd-orchestration-2026-12-04/05-prioritized-change-requests.md

# Prioritized Change Requests

## CR-001 Duplicate YAML Key Remediation (Priority: critical)

- Objective: eliminate duplicate-key patterns causing parser failure.
- Scope:
  - `1-definitions/1-00-documentation-discipline.yaml`
  - `4-implementation/4-05-development.yaml`
- Acceptance criteria:
  - strict parser loads both files without exception
  - semantic intent unchanged after key normalization

## CR-002 ID Prefix Normalization (Priority: high)

- Objective: normalize all IDs to a single convention (`KAD-PRISMATA-*`).
- Scope:
  - `KAD-KADD-1-00-DOCUMENTATION-DISCIPLINE`
  - `PRISMATA-KAD-5-02-LESSONS-LEARNED`
- Acceptance criteria:
  - IDs follow one convention across all 25 files
  - any dependent references are updated consistently

## CR-003 Review Schedule Closure (Priority: high)

- Objective: clear overdue `next-review-date` entries.
- Scope:
  - 9 files currently dated `2026-12-03`
- Acceptance criteria:
  - review metadata rolled forward with governance-justified dates
  - status remains completed/valid where still applicable
