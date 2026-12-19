# Change Request & Review Artifact Folder Scaffolding (REQUIRED)

udi: alexandria.meta.agent-guidelines.change-request-and-review-artifact.file-placement
version: 2.0.0
source:
  created-by: Principal
  created-date: 2026-12-04
  last-modified-by: Principal
  last-modified-date: 2026-12-18
  path: .github/agents/agent-guidelines.d/change-request-and-review-artifact.file-placement.md

## Purpose

This document defines the required folder scaffolding for change request and review artifacts within the Alexandria repository.

## Output Artifact Default Scaffolding

Alexandria change-request processing must follow the repository evolution scaffolding:

- `evolution/change-requests/proposals/inbox/` — newly identified or newly received proposals ready for review.
- `evolution/change-requests/proposals/active/` — active proposals under review or consideration.
- `evolution/change-requests/proposals/approved/` — CR proposals that have been approved by the Principal, but not yet actioned by an agent.
- `evolution/change-requests/proposals/rejected/` — proposals that have been reviewed and rejected.
- `evolution/change-requests/actioned-workflow/` — completed and actioned change request workflows.
- `evolution/change-requests/reviews/` — review records and recommendation memos.
- `evolution/findings/` — evidence-backed findings.
- `evolution/experiments/` — validation and experiment artifacts.
- `evolution/lessons/` — learned process or knowledge updates.
- `evolution/kadd/` — the evolving Alexandria KADD collection.

The evolving KADD collection in `evolution/kadd/` remains the architectural reference. Alexandria change requests are governance artifacts that track review, change, and archival processing around that knowledge collection.

## Guidelines for Safe File Editing for Agents

Agents must adhere to the following guidelines when editing files within the Alexandria repository:

- Always ensure that edits are consistent with the established folder scaffolding.
- Avoid making changes outside of the designated change request and review artifact folders.
- Maintain the integrity of existing artifacts by preserving their structure and metadata.
- Validate any new or modified artifacts against the repository's schema and standards before committing changes.
- Document the rationale for any edits in the appropriate review or change request records.
- Seek approval from the Principal or designated authority for any structural changes to the repository.

## Principal Approved List of Agent Editable fields

The following fields within change request and review artifacts are approved for agents to edit during reviews and whenever proposals are being actioned or reevaluated by the agents, ensuring that the repository's governance and knowledge integrity are maintained.

- `version` - (refer to version-bumping guidelines)
- `source.last-modified-by`
- `source.last-modified-date`
- `source.path`
- `relations.reference`
- `relations.imports`
- `relations.dependencies`
- `validation.agent-review` - (update all relevant subfields fields whenever available, refer to agent review guidelines)
- `validation.agent-review.last-review-date`
- `validation.notes` - (append only, prefix with date yyyy-mm-dd and agent id)
- `content.status.state`
- `content.proposed_change`
- `content.rationale`
- `content.impact.benefits`
- `content.impact.risks`
- `content.implementation_notes`
