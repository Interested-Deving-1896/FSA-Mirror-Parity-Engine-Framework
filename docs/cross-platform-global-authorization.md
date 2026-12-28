# Cross-platform Global Authorization Contract

FSA issue #1011 is the sole authorization authority for every FSA operation, independent of Git platform. GitHub, GitLab, and future providers are enforcement adapters, not independent policy authorities. MPEF must never issue, upgrade, infer, or broaden authorization.

## Core rules

- Default deny for missing, malformed, stale, expired, unverifiable, ambiguous, contradictory, or out-of-scope decisions.
- Bind each decision to one immutable operation ID, actor, requester, provider and host, owner/project/repository, action, mutation class, direction, source and destination refs, expected object IDs, credential class, plan digest, expiry, and issuer evidence.
- Recheck authorization immediately at every writer boundary: workflow, CLI, SDK, API, retry, recovery, and child-process paths.
- Dry-run and read-only constraints dominate force flags and provider permissions.
- No transitive grants: GitHub approval does not authorize GitLab; source inspection does not authorize destination writes; reverse transfer is a separate operation.
- Mutating retries must be idempotent and retain exact operation identity and preconditions. Plan drift requires a new decision.
- Independently read back and verify any separately authorized future mutation.
- Audit decisions and results without storing credential values.

## Lifecycle

Retain #962: discover -> plan -> authorize -> execute -> verify -> reconcile/report. The Global Authorization Gate is the only decision point between plan and execute. Execution cannot authorize itself. Dispatch integrations call the same gate; they do not create parallel policy engines.

## Platform adapters

GitHub and GitLab may implement different provider-native mechanics, but must enforce identical policy meaning, scope, decision semantics, and audit fields. Unsupported actions remain denied.

## Current boundary

This PR is an offline schema/documentation foundation only. It does not implement the gate, signature verification, credentials, provider clients, workflow bindings, or writer interception. Schema validity is not proof of issuer authenticity or permission. No live provider access or mutation is authorized.

## Acceptance before enforcement

Require independent review of the gate and SDK; negative tests for absent, stale, mismatched, replayed, or broadened decisions on every writer; cross-platform tests for direction/provider/repository/ref/head/expiry/plan drift, duplicate delivery, retries, and partial completion; a complete dispatch inventory; and exact-head CI. Live provider access, writer activation, mirror propagation, and production use remain separately authorized under #1011.

## Explicit exclusions

No merge, live dispatch, provider API access, credential retrieval, settings/protection changes, secrets/tokens/variables, provider writes, mirror propagation, release, publication, deployment, production activation, or automatic conflict resolution.
