# Alexandria Agents

udi: alexandria.agents.readme.first
version: 1.1.3
source:
  created-by: Principal
  created-date: 2026-11-30
  last-modified-by: Principal
  last-modified-date: 2026-12-20
  path: .github/agents/README.md

## Purpose

Alexandria agents evaluate understanding and generate actionable feedback for the Knowledge Evolution Loop (KEL).
Alexandria does not own discovery (PHAROS) or governance-rule definition (KADD).
Alexandria executes review, validation, knowledge evolution, and promotion-readiness evaluation against those governance rules.

---

## Alexandria v1 Minimal Agent Set

1. [alexandria-review-agent.agent.md](./alexandria-review-agent.agent.md)
2. [alexandria-evolution-agent.agent.md](./alexandria-evolution-agent.agent.md)
3. [alexandria-promotion-readiness-agent.agent.md](./alexandria-promotion-readiness-agent.agent.md)

Orchestration guide:

- [ALEXANDRIA-ORCHESTRATION-GUIDE.agent.md](./ALEXANDRIA-ORCHESTRATION-GUIDE.agent.md)
- [ALEXANDRIA-INVOCATION-PLAYBOOK.md](./ALEXANDRIA-INVOCATION-PLAYBOOK.md)

---

## Workflow

KADD Collection
    ->
Review
    ->
Findings
    ->
Evolution (change requests, experiments, lessons)
    ->
Principal Review / Governance Approval
    ->
Updated Collection
    ->
Promotion Readiness

---

## CMF Envelope Requirements

All agent generated *YAML* **(.yaml)** artifacts should always include only these 11 root fields:

- id:
- udi:
- kind:
- version:
- tenant:
- source:
- metadata:
- relations:
- validation:
- notes:
- content:

The majority of semantic content will be placed in the notes & content field.

---

All agent generated *MARKDOWN* **(.md)** artifacts should always include these fields listed and populated within the first 10 lines:

- udi:
- version:
- source

## Outputs

Reviews
Findings
Change Requests
Experiments
Lessons
Promotion Readiness Decisions
Scores

## Default Archive Destination

Alexandria-generated cycles publish authoritative handoff manifests to the private Seshat repository. Those manifests track package references, integrity metadata, and governance lineage; review package payloads are referenced from secure locations rather than stored in Seshat by default.

## Change Request Folder Scaffolding

Alexandria change-request execution should use the same operational folder structure as the KADD workflow:

- `proposals/inbox/`
- `proposals/active/`
- `proposals/approved/`
- `proposals/rejected/`
- `reviews/`
- `archive/`
- `historical/`
- `templates/`

This ensures Alexandria change requests follow the same governance lifecycle and archival conventions as the KADD proposal workflow.

---

## Guiding Principle

Challenge understanding so that confidence becomes justified.

## Reference Additional Content Folder

- Refer to the agent-guidelines.d/*.md for additions to this content.