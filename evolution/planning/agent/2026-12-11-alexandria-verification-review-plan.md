# Alexandria Internal Verification Review Plan

## Verification Objective

Demonstrate that Alexandria can execute a complete review cycle with provenance validation, baseline validation, inventory reconciliation, template governance, score regeneration, falsifiability, and Seshat handoff controls.

This verification is for Alexandria itself. It must not initiate or reproduce a PrismataCore substantive assessment.

## Preconditions

- Approved remediation scope for AX-CR-001 through AX-CR-007.
- Governance, prompts, manifest schema, and validation tooling exist on one test ref.
- A synthetic repository fixture is available.
- Seshat access is available or a controlled unavailable-Seshat fixture is used.

## Steps

1. Freeze the synthetic fixture baseline with commit/ref and complete inventory.
2. Submit a review request and verify baseline resolution.
3. Inject missing, conflicting, stale, and ambiguous baseline cases.
4. Recompute discovery and inventory sets and reconcile counts.
5. Validate all mandatory provenance fields and unique UDIs.
6. Select the governing template through the artifact registry.
7. Remove prior score values and regenerate the scorecard with the versioned formula.
8. Inject malformed YAML, invalid CMF roots, duplicate UDIs, broken evidence links, unknown templates, and missing lineage.
9. Confirm each defect emits a diagnostic and sets Review Status = BLOCKED.
10. Run the evolution and promotion stages for a successful fixture.
11. Verify finding-to-proposal, proposal-to-experiment, and experiment-to-promotion edges.
12. Verify connected-Seshat and unavailable-Seshat handoffs, including package-reference integrity fields.
13. Challenge at least one score and one conclusion with contradictory evidence.
14. Re-run the fixture from the same baseline and compare manifest, inventory, score, and validation results.

## Exit Criteria

Verification passes only when:

- A successful fixture reaches handoff with every gate passing.
- Every injected defect is rejected or BLOCKED.
- Inventory and scoring results reproduce identically from the same baseline.
- Provenance and UDI uniqueness pass.
- Template and scoring versions resolve.
- Seshat available/unavailable behavior is explicit.
- Seshat handoff manifests include valid package references and integrity metadata without requiring Seshat-hosted payloads.
- Review and evolution lineage remains complete.
- No unresolved high-severity process defect remains.

## Certification

Passing this plan establishes **Ready for Internal Verification** as the first internal certification milestone. A later controlled external cycle may establish **Ready for Pilot Review** and **Ready for Production Review**.
