# CMF Envelope Requirements (CRITICAL)

udi: alexandria.meta.agent-guidelines.cmf-envelope-requirements
version: 1.0.0
source:
  author: Principal
  created: 2026-12-04
  last-updated: 2026-12-04
  path: .github/agents/agent-guidelines.d/cmf-envelope-requirements.md

## CMF Root Fields Requirement

All agent generated *YAML* **(.yaml)** artifacts should always include only these 11 root fields in this order with this spacing:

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

---

The majority of semantic content will be placed in the notes & content field of generated YAML files.

---

All agent generated *MARKDOWN* **(.md)** artifacts should always include these fields listed and populated within the first 20 lines:

- udi:
- version:
- source
