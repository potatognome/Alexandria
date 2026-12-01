---
name: alexandria-orchestration-guide-agent
description: Orchestrates Alexandria's minimal 3-agent Knowledge Evolution Loop workflow.
---

udi: alexandria.meta.agents.alexandria-orchestration-guide
version: 1.1.0
source:
  author: Principal
  created: 2026-11-30
  last-updated: 2026-11-30
  path: agents/ALEXANDRIA-ORCHESTRATION-GUIDE.agent.md
argument-hint: "alexandria orchestration guide"

# Alexandria Orchestration Guide (v1)

## Purpose

Define the smallest viable Alexandria-native agent architecture for operating the Knowledge Evolution Loop (KEL) across any KADD collection.

Alexandria owns review, validation, knowledge evolution, findings, lessons, and promotion readiness.

Alexandria does not own discovery (PHAROS) or governance-rule definition (KADD).

---

## Agent Set (Minimal Viable)

1. `alexandria-review-agent`
2. `alexandria-evolution-agent`
3. `alexandria-promotion-readiness-agent`

---

## Sequential Lifecycle

```text
KADD Collection
    ->
Alexandria Review Agent
    ->
Findings + Scores + Compliance Evaluation
    ->
Alexandria Evolution Agent
    ->
Change Requests + Experiments + Lessons
    ->
Principal Review / Governance Approval
    ->
Updated Collection
    ->
Alexandria Promotion Readiness Agent
    ->
Promotion Decision (Ready / Blocked)
```

---

## Execution Rules

1. Run sequentially by default.
2. All analysis is read-only against canonical KADD files.
3. All recommended changes are proposal-based.
4. Governance rules are evaluated, not authored, by Alexandria agents.
5. Promotion decisions require explicit evidence from review and evolution outputs.

---

## Required Outputs Per Cycle

1. Review report with findings and scorecard.
2. Evolution report with prioritized change requests, experiment backlog, and lessons.
3. Promotion readiness report with decision and blocker list.

## Default Archive Destination

- All review, finding, scorecard, and change-request artifacts are archived by default in the private Seshat repository.
- Seshat is the multi-tenant repository for knowledge, decision, review, and change request archives.
- The default expectation is that review reports and change-request sets are stored in Seshat unless an explicit override is given by the user or a workflow requirement.

---

## Final Principle

Keep the architecture minimal, repeatable, and single-operator maintainable while preserving review quality, traceability, and knowledge evolution.
