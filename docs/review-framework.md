# Review Framework

## Default Archive Destination

Alexandria writes authoritative handoff manifests to the private Seshat repository. Seshat stores review-package references, integrity metadata, and governance lineage rather than hosting review-package payloads by default.

Each handoff manifest must include:

- destination repository or package store
- immutable package reference (URL/URI)
- integrity hash/checksum
- signature or attestation reference (when available)
- access and visibility classification
- retrieval verification status

## Change Request Folder Scaffolding

Alexandria change-request processing should mirror the KADD workflow’s operational scaffolding:

- `proposals/inbox/`
- `proposals/active/`
- `proposals/approved/`
- `proposals/rejected/`
- `reviews/`
- `archive/`
- `historical/`
- `templates/`

This preserves consistent lifecycle handling for proposals, reviews, and archival decisions.
