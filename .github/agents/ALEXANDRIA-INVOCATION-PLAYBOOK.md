# Alexandria v1 Invocation Playbook

udi: alexandria.meta.agent-playbook.alexandria-invocation-playbook
version: 1.1.0
source:
  author: Principal
  created: 2026-11-30
  last-updated: 2026-11-30
  path: agents/ALEXANDRIA-INVOCATION-PLAYBOOK.md

## Purpose

Provide a simple, repeatable way to run the Alexandria 3-agent cycle end-to-end.

## Preconditions

1. KADD collection location is known.
2. Governance rules source is known (KADD-owned).
3. Output folder for current cycle date is prepared.
4. Repository commit/ref and target namespace are known.
5. Baseline manifest has not yet been inferred or reused; it is selected and validated for this cycle.
6. Template registry and scoring specification are available.
7. Seshat availability is checked and its result is recorded.

---

## Agent Execution Order

1. `alexandria-review-agent`
2. `alexandria-evolution-agent`
3. `alexandria-promotion-readiness-agent`

Always run in this order unless an explicit rerun is needed for blockers.
Before the review agent starts, generate and validate the cycle baseline manifest. Before promotion, validate the complete cycle manifest.

---

## Standard Prompt Templates

## 1) Review Agent Prompt

```text
Run Alexandria Review on <KADD_COLLECTION_PATH>.
Evaluate layer quality, cross-layer coherence, terminology consistency, relationship integrity, and compliance against <GOVERNANCE_RULES_PATH>.
Generate:
1) review report
2) findings register
3) scorecard
4) governance-compliance evaluation
Store outputs in <CYCLE_OUTPUT_PATH>/reviews/<YYYY-MM-DD>/.
Read-only analysis only. Proposal-based recommendations only.
```

## 2) Evolution Agent Prompt

```text
Run Alexandria Evolution using outputs from <CYCLE_OUTPUT_PATH>/reviews/<YYYY-MM-DD>/.
Prioritize findings, draft change requests, propose experiments for unresolved uncertainty, and extract/update lessons.
Validate proposal completeness for required fields.
Generate:
1) prioritized change requests
2) experiment backlog
3) lessons update set
4) evolution plan
5) proposal completeness results
Store outputs in <CYCLE_OUTPUT_PATH>/evolution/<YYYY-MM-DD>/.
Use the same change request folder scaffolding as the KADD workflow:
- proposals/inbox/
- proposals/active/
- proposals/approved/
- proposals/rejected/
- reviews/
- archive/
- historical/
- templates/
No canonical KADD edits.
```

## 3) Promotion Readiness Prompt

```text
Run Alexandria Promotion Readiness using review and evolution outputs for <YYYY-MM-DD>.
Assess readiness criteria, verify closure status of high-priority findings, and produce a readiness decision with blockers.
Generate:
1) promotion readiness report
2) decision (Ready / Conditionally Ready / Blocked)
3) blocker register
4) evidence packet index
Store outputs in <CYCLE_OUTPUT_PATH>/promotion/<YYYY-MM-DD>/.
Decision must be evidence-based and reproducible.
```

---

## Recommended Output Naming

Use timestamped filenames:

- `alexandria-review-report_YYYY-MM-DD_HHMMSS.md`
- `alexandria-findings-register_YYYY-MM-DD_HHMMSS.md`
- `alexandria-scorecard_YYYY-MM-DD_HHMMSS.md`
- `alexandria-governance-compliance_YYYY-MM-DD_HHMMSS.md`
- `alexandria-evolution-plan_YYYY-MM-DD_HHMMSS.md`
- `alexandria-experiment-backlog_YYYY-MM-DD_HHMMSS.md`
- `alexandria-lessons-update_YYYY-MM-DD_HHMMSS.md`
- `alexandria-proposal-completeness_YYYY-MM-DD_HHMMSS.md`
- `alexandria-promotion-readiness_YYYY-MM-DD_HHMMSS.md`
- `alexandria-blocker-register_YYYY-MM-DD_HHMMSS.md`
- `alexandria-evidence-index_YYYY-MM-DD_HHMMSS.md`

---

## Minimal Cycle Checklist

- [ ] Review agent completed and outputs saved.
- [ ] Findings prioritized.
- [ ] Change requests drafted and completeness-checked.
- [ ] Experiments/backlog documented for unresolved uncertainty.
- [ ] Lessons captured.
- [ ] Promotion readiness decision produced.
- [ ] Blockers (if any) routed back into next cycle scope.

---

## Blocker Handling

If decision is `Blocked`:

1. Use blocker register as next-cycle review scope seed.
2. Rerun review/evolution only for affected findings when possible.
3. Re-run promotion readiness after evidence is updated.
