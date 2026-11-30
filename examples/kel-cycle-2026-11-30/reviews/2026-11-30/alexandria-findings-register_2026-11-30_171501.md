# Alexandria Findings Register

- **Cycle:** 2026-11-30
- **Collection:** `PrismataCore/canonical/kadd`

| ID | Severity | Finding | Primary Files |
|---|---|---|---|
| ALEX-F001 | Critical | Relationship hierarchy misnesting affects deterministic traversal. | `2-architecture/2-03-relationships.yaml` |
| ALEX-F002 | High | Requirement evidence-chain fields are incomplete. | `3-planning/3-01-requirements.yaml` |
| ALEX-F003 | High | Roadmap lacks explicit phase/gate/owner/repository fields. | `3-planning/3-03-roadmap.yaml` |
| ALEX-F004 | Medium | Layer 5 records are sparse and nested identity fields are uneven. | `5-post-implementation/*` |
| ALEX-F005 | Medium | Reference provenance metadata is not uniformly citation-grade. | `9-reference/9-03-references.yaml` |
| ALEX-F006 | Medium | Capability identity ownership and terminology contract needs explicit codification. | `1-03-concepts.yaml`, `2-02-subsystems.yaml`, `9-01-glossary.yaml` |

## Ownership Classification

- **Core:** canonical contract updates and KAD structure changes
- **SDK:** implementation contract alignment where Core definitions are consumed
- **Corp:** governance/preservation impacts where evidence and archival workflows apply
