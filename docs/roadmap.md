# Roadmap

## Phase 1 — completed foundation
- [x] Provider-neutral snapshot and policy schemas
- [x] GitLab adapter registration pinned to requested repository/branch; immutable source commit audited
- [x] Offline deterministic digest/authority comparison
- [x] Fixture tests for equal, divergent, incomplete, and ambiguous authority
- [x] Distinct-provider quorum
- [x] Read-only CI validation

## Phase 2 — adapter verification and read-only discovery
- [x] Define offline GitLab evidence envelope with pagination/completeness, provenance, and explicit errors
- [x] Add complete and partial capture fixtures and offline normalization/redaction tests
- [x] Define deny-by-default offline collector admission policy and inert request-intent planner
- [ ] Implement bounded GitLab read-only collector behind explicit opt-in
- [ ] Add live-collector API error, rate-limit, timeout, and freshness fixtures
- [ ] Independent review of adapter source and collector threat model

## Phase 3 — parity and reconciliation planning
- [x] Add offline origin-chain graph and echo-loop signals; document FSA evidence reuse boundary
- [x] Add offline branch/tag/release metadata parity with explicit object-specific digest rules
- [x] Add deterministic offline reconciliation plans (review-only; no apply or winner selection)
- [ ] Add status-check/report integration and audit artifact retention policy

## Phase 4 — FSA integration
- [x] Define versioned FSA-MPEF invocation/report contract v1
- [x] Define offline cross-platform #1011 authorization decision schema and deny fixture
- [ ] Integrate FSA Global Authorization Gate decision checks at every provider writer boundary
- [ ] Integrate read-only report consumption into FSA without replacing existing mirror workflows
- [ ] Add cross-repository contract and end-to-end fixtures

## Phase 5 — separately authorized controlled operations
- [ ] Threat model and independent review of the cross-platform authorization contract, gate, and provider enforcement adapters
- [ ] Explicit per-operation approval, idempotency, checkpoints, rollback, and conflict policy
- [ ] Dedicated test environment and end-to-end evidence
- [ ] No production activation until separately authorized

Live provider access, provider writes, mirror propagation, conflict resolution, and production activation remain gated and disabled.
