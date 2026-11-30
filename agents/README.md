# Alexandria Agents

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

```text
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
```

---

## Outputs

```text
Reviews
Findings
Change Requests
Experiments
Lessons
Promotion Readiness Decisions
Scores
```

---

## Guiding Principle

```text
Challenge understanding so that confidence becomes justified.
```