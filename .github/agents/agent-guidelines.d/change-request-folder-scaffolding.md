# Change Request Folder Scaffolding (REQUIRED)

udi: alexandria.meta.agent-guidelines.change-request-folder-scaffolding
version: 1.0.0
source:
  author: Principal
  created: 2026-12-04
  last-updated: 2026-12-04
  path: .github/agents/agent-guidelines.d/change-request-folder-scaffolding.md

## Output Artifact Default Scaffolding

Alexandria change-request processing must follow the same operational folder scaffolding used by the KADD workflow:

- `proposals/inbox/` — newly identified or newly received proposals ready for review.
- `proposals/active/` — proposals under review or awaiting implementation.
- `proposals/approved/` — accepted proposals approved for implementation.
- `proposals/rejected/` — proposals declined or superseded.
- `reviews/` — review records, change notes, and recommendation memos.
- `archive/` — current operational archive for approved and superseded artifacts.
- `historical/` — long-lived legacy snapshots retained for traceability.
- `templates/` — reusable review and archival templates.

The canonical KADD collection remains the normative reference. Alexandria change requests are governance artifacts that track review, change, and archival processing around the canonical documents.
