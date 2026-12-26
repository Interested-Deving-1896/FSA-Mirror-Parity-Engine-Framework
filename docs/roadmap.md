# Roadmap

## Phase 1 — completed foundation in this branch
- [x] Provider-neutral snapshot and policy schemas
- [x] GitLab adapter registration pinned to the requested branch and verified immutable source commit
- [x] Offline deterministic digest/authority comparison
- [x] Fixture tests for equal, divergent, incomplete, and ambiguous authority
- [x] Minimum observation quorum counts distinct providers, not repeated rows
- [x] Read-only CI validation

## Phase 2 — adapter verification and read-only discovery
- [ ] Resolve and record immutable GitLab adapter source commit
- [ ] Review complete adapter source tree and capability inventory
- [ ] Implement bounded GitLab read-only collector behind explicit opt-in
- [ ] Add pagination completeness, freshness, redaction, and API error fixtures
- [x] Verify policy and valid snapshot schemas with JSON Schema validator in CI

## Phase 3 — parity and reconciliation planning
- [ ] Add origin/ancestry graph and echo-loop signals
- [ ] Add branch/tag/release metadata parity with explicit object-specific digest rules
- [ ] Add deterministic offline reconciliation plans (no apply)
- [ ] Add status-check/report integration and audit artifact retention policy

## Phase 4 — FSA integration
- [x] Define versioned FSA-MPEF invocation/report contract v1 (schemas and offline fixtures/tests)
- [ ] Integrate read-only report consumption into FSA without replacing existing mirror workflows
- [ ] Add cross-repository contract and end-to-end fixtures

## Phase 5 — separately authorized controlled operations
- [ ] Threat model and independent review
- [ ] Explicit per-operation approval, idempotency, checkpoints, rollback, and conflict policy
- [ ] Dedicated test environment and end-to-end evidence
- [ ] No production activation until separately authorized

Future providers are not enabled by this roadmap entry.
