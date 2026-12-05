udi: alexandria.cycle.promotion.blocker-register.prismata-kadd-20261204.012
version: 1.0.0
source:
  author: alexandria-orchestration-guide
  created: 2026-12-04
  path: examples/prismata-kadd-orchestration-2026-12-04/12-blocker-register.md

# Blocker Register

| Blocker ID | Severity | Description | Affected Artifacts | Clear Condition |
|---|---|---|---|---|
| B-001 | High | Duplicate YAML key (`governance`) parse failure | `1-definitions/1-00-documentation-discipline.yaml` | Strict parser success |
| B-002 | High | Duplicate YAML key (`purpose`) parse failure | `4-implementation/4-05-development.yaml` | Strict parser success |
| B-003 | Medium | Overdue next-review-date metadata | 9 files (`4-implementation/*`, `5-01-research`, `9-reference/*`) | Overdue count = 0 |

## Status

- All blockers: **Open**
