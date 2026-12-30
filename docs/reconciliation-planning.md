# Offline reconciliation planning

## Purpose

The reconciliation planner consumes already-produced analyzer reports and emits deterministic, review-only recommendations. It is a planning/reporting boundary, not an execution engine.

## Inputs and validation

The Python API is `create_reconciliation_plan(reports)`, where `reports` is a non-empty list of parity, object-metadata, and/or origin-graph reports. The planner rejects malformed reports, unsupported statuses, source reports that indicate provider access or mutation, enabled execution, canonical-source selection, automatic repair, non-empty executable action lists, or enabled automatic conflict resolution.

The planner preserves source report identity, type, digest provenance when supplied, object identity, provider observations, status, and reason. Non-equal findings become `human_review_required` recommendations. Origin graph issues such as echoes and cycles are surfaced for review; they do not imply a repair direction.

## Safety invariants

- The plan always has an empty `actions` array.
- `apply_capable`, `execution_enabled`, `provider_accessed`, `mutations_performed`, and `canonical_source_selected` are always false.
- `automatic_conflict_resolution` is always false and `approval_required` is always true.
- No provider is selected as the winner; `selected_provider` is null for every recommendation.
- The plan is deterministic for identical ordered inputs and carries a SHA-256 digest over its canonical JSON representation before the digest field is added.
- An all-equal report set means only that no discrepancy was observed in the supplied evidence. It is not proof of live parity or evidence completeness.

## Non-goals

This version does not fetch evidence, call FSA, write refs, open provider APIs, create commits, resolve conflicts, apply plans, or decide which provider is authoritative. Those capabilities require separate contracts, threat modeling, independent review, and explicit authorization.
