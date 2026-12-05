udi: alexandria.cycle.evolution.experiment-backlog.prismata-kadd-20261204.006
version: 1.0.0
source:
  author: alexandria-orchestration-guide
  created: 2026-12-04
  path: examples/prismata-kadd-orchestration-2026-12-04/06-experiment-backlog.md

# Experiment Backlog

## EXP-001 Parser Gate Trial

- Hypothesis: strict parse gate in CI prevents future duplicate-key regressions.
- Method: run `ConvertFrom-Yaml` parse check against all canonical KADD files per PR.
- Success signal: zero duplicate-key regressions for 2 consecutive review cycles.

## EXP-002 ID Linting Trial

- Hypothesis: ID prefix linting prevents drift from canonical naming.
- Method: enforce regex rule for root `id:` values.
- Success signal: 100% compliance for newly changed KADD files.

## EXP-003 Review-Date Rollover Automation

- Hypothesis: automated pre-check for overdue `next-review-date` improves schedule hygiene.
- Method: pipeline warning/fail policy by threshold.
- Success signal: overdue file count remains at zero for one cycle.
