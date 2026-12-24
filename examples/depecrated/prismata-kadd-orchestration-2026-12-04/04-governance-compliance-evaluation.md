udi: alexandria.cycle.review.governance-compliance.prismata-kadd-20261204.004
version: 1.0.0
source:
  author: alexandria-orchestration-guide
  created: 2026-12-04
  path: examples/prismata-kadd-orchestration-2026-12-04/04-governance-compliance-evaluation.md

# Prismata KADD Governance Compliance Evaluation

## Result

Overall status: **Compliant with tracked exceptions**

## Compliance Checks

| Check | Result | Notes |
|---|---|---|
| Canonical layer coverage present | Pass | Layers 1,2,3,4,5,9 represented |
| Validation metadata present | Pass | 25/25 files include populated validation.agent-review |
| Review and validation status fields | Pass | 25/25 completed + valid |
| Deterministic parser compatibility | Exception | 2 files fail strict YAML parse due to duplicate keys |
| Identifier normalization consistency | Exception | 2 files deviate from dominant ID prefix |
| Review scheduling adherence | Exception | 9 files with overdue next-review-date |

## Compliance Exceptions

1. Duplicate-key parse exceptions:
   - `1-definitions/1-00-documentation-discipline.yaml`
   - `4-implementation/4-05-development.yaml`
2. ID normalization exceptions:
   - `1-definitions/1-00-documentation-discipline.yaml`
   - `5-post-implementation/5-02-lessons-learned.yaml`
3. Review-date adherence exceptions:
   - Files under `4-implementation`, `5-post-implementation/5-01-research.yaml`, `9-reference/*`

## Required Follow-Up

- Raise targeted change requests for each exception class.
- Re-run compliance check after corrective updates land.
