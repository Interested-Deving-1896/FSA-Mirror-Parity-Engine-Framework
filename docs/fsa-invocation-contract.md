# FSA-MPEF invocation and report contract

**Contract version:** 1.0  
**Status:** v1 schemas and offline runtime boundary implemented; FSA runtime integration remains pending.

## Purpose

This contract defines a stable, provider-neutral boundary between Fork-Sync-All (the orchestrator and authorization authority) and FSA-MPEF (the offline parity-analysis component). It does not transfer authority from FSA to MPEF, and a parity result is never an authorization to act.

## Request

A request conforms to `schemas/fsa-invocation.schema.json` and contains:

- a caller-supplied correlation `request_id`;
- caller identity/version and optional FSA run identifier;
- the sole v1 operation, `analyze_snapshot`;
- the fixed `offline_snapshot_analysis` execution mode;
- explicit false values for provider access, provider writes, mirror propagation, and conflict resolution;
- an inline versioned snapshot and policy.

The inline payload makes the boundary self-contained and fixture-testable. Implementations must validate both nested objects against their own schemas before analysis. Unknown top-level or authorization fields are rejected.

## Response

A response conforms to `schemas/fsa-report-envelope.schema.json`. It echoes `request_id`, identifies `fsa-mpef` as producer, repeats the fixed execution mode and fail-closed safety flags, and carries the deterministic engine report.

The response schema requires an empty action list, approval-required true, and automatic conflict resolution false. FSA must treat malformed, missing, mismatched-correlation, or unsupported-version responses as failed/incomplete—not as parity success.

## Authority and lifecycle

- FSA remains the only orchestration and authorization authority.
- MPEF is an analysis service/library; it cannot grant permission, select a canonical winner, or apply a plan.
- The contract contains no credentials, API endpoints, arbitrary command, URL, or mutation instruction.
- Any future live collector or write operation requires a separate design, threat review, independent review, and explicit scoped authorization under FSA's global authorization gate.
- Consumers must preserve provenance and must not interpret `equal` as proof of live remote state unless the evidence itself establishes authenticated completeness and freshness.

## Compatibility

Version 1.0 is intentionally narrow. Breaking changes require a new contract version and schemas/fixtures. Consumers must reject unknown major versions and fail closed on unknown operations. Additive fields require a reviewed schema evolution rather than silently relaxing the v1 contract.

## Current implementation boundary

The Python `fsa_mpef.invocation.invoke()` entry point enforces the v1 operation, fixed offline mode, caller identity, false authorization flags, and safe policy invariants before calling the existing offline engine. It returns a correlated report envelope with fail-closed safety flags. Runtime tests validate the generated envelope against the published response schema and exercise rejection of unsafe requests. The caller remains responsible for validating the complete request (including nested schemas) before invoking the library. This is still a local library boundary: no FSA runtime caller, network service, GitLab collector, credential path, workflow dispatch, or provider mutation has been added.
