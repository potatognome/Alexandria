# Default Paths (REQUIRED)

udi: alexandria.meta.agent-guidelines.default-paths
version: 1.0.0
source:
  author: Principal
  created: 2026-12-04
  last-updated: 2026-12-04
  path: .github/agents/agent-guidelines.d/default-paths.md

## Default Artifact Destination

- Seshat is the authoritative private registry for review handoff manifests, governance decisions, and package-reference metadata.
- Review packages may be stored in target repositories or secure package stores outside Seshat.
- The default expectation is that every cycle writes a Seshat handoff manifest with secure references to package locations, checksums, and access constraints.
- Seshat should record references and integrity metadata rather than housing package payloads directly unless a workflow explicitly requires payload retention.
- Follow the KADD-compatible proposal scaffolding for manifest records and governance lineage.
