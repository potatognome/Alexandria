udi: alexandria.cycle.review.findings.prismata-kadd-20261204.002
version: 1.0.0
source:
  author: alexandria-orchestration-guide
  created: 2026-12-04
  path: examples/prismata-kadd-orchestration-2026-12-04/02-findings-register.md

# Prismata KADD Findings Register

| ID | Severity | Title | Evidence | Impact | Owner |
|---|---|---|---|---|---|
| F-001 | High | Duplicate YAML key prevents strict parse | `1-definitions/1-00-documentation-discipline.yaml` | Breaks deterministic parser-based automation | Architecture team |
| F-002 | High | Duplicate YAML key prevents strict parse | `4-implementation/4-05-development.yaml` | Breaks deterministic parser-based automation | Architecture team |
| F-003 | Medium | Overdue next-review-date across implementation/reference | 9 files dated `2026-12-03` while run date is `2026-12-04` | Review cadence drift | Review operations |
| F-004 | Medium | ID prefix non-uniformity | `KAD-KADD-...` and `PRISMATA-KAD-...` variants | Weakens uniform identity conventions | Documentation governance |
| F-005 | Positive | Full validation status coverage | 25/25 files contain `review-status: completed` and `validation-status: valid` | Indicates disciplined review execution | Review operations |

## Evidence Notes

- Total files in scope: 25
- YAML parser failures observed: 2
- Overdue next review files observed: 9
- ID prefix mismatch files observed: 2
