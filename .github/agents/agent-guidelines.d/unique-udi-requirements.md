# Unique UDI Requirements (CRITICAL)

udi: alexandria.meta.agent-guidelines.unique-udi-requirements
version: 1.0.0
source:
  author: Principal
  created: 2026-12-04
  last-updated: 2026-12-04
  path: .github/agents/agent-guidelines.d/unique-udi-requirements.md

## Unique UDI Requirements (CRITICAL)

- Every artifact in the output set must have a unique `udi`.
- Do not reuse the same `udi` for multiple files in a cycle.
- Use the existing UDI naming convention: <namespace>.<scope>.<kind>.<slug> where:
  - `<namespace>` is <alexandria-agent-id>
  - `<scope>` is <review-target-namespace>-<artifact-type>
  - `<kind>` is <artifact-type>-review
  - `<slug>` is agent-review-<datestamp(YYYY-MM-DD)>-<sequence>
- Use this pattern: `<review-type>-<datestamp(YYYY-MM-DD)>-<sequence>`.
- `<sequence>` should be zero-padded and monotonic within the set (for example `001`, `002`, `003`).
- `<alexandria-agent-id>` should be the identifier of the Alexandria agent generating the artifact.
- `<review-target-namespace>` should indicate the namespace (i.e. repository id) of the review target. (e.g., `prismata`, `pharos`, `alexandria`, etc.)
- `<artifact-type>` should describe the type of artifact (e.g., kad, log, schema, manifest, agent-file, agent-instruction).
- `<datestamp(YYYY-MM-DD)>` should be the date of the review (local GMT - 5 timezone).

## Wrapper Provenance

CMF wrappers must receive explicit provenance inputs rather than generic utility values:

- generating agent UDI
- review/cycle ID
- target namespace
- artifact kind
- review date
- sequence
- author
- source path
- source commit

Reject `unknown` provenance, placeholder values, duplicate UDIs, or UDIs that do not match the cycle manifest.
