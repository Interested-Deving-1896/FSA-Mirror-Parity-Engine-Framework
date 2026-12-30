# Cross-platform Global Authorization Contract

FSA issue #1011 is the sole authorization authority for every FSA operation, independent of Git platform. GitHub, GitLab, and future providers are enforcement adapters, not independent policy authorities. MPEF must never issue, upgrade, infer, or broaden authorization.

## Core rules

- Default deny for missing, malformed, stale, expired, unverifiable, ambiguous, contradictory, revoked, replayed, or out-of-scope decisions.
- Bind each decision to one immutable operation ID, actor, requester, provider and host, owner/project/repository, action, mutation class, direction, source and destination refs, expected object IDs, credential class, plan digest, expiry, and issuer evidence.
- A decision must be cryptographically verified against a trusted issuer/key registry. A schema-valid object, non-empty signature reference, or caller-supplied issuer name is not authentication.
- Verify key identity, allowed algorithm, key validity/revocation status, canonical signed-payload digest, audience, decision expiry, and replay protection. Reject unknown key IDs, revoked keys, duplicate/replayed operation nonces, unsupported algorithms, and expired decisions.
- Recheck the exact decision immediately at every writer boundary: workflow, CLI, SDK, API, retry, recovery, child-process, provider-specific helper, and dispatch paths.
- Bind the decision to the exact operation and plan digest. Replanning, head/ref drift, direction/provider/repository/action changes, or changed expected object IDs require a new decision.
- Dry-run and read-only constraints dominate force flags and provider permissions.
- No transitive grants: GitHub approval does not authorize GitLab; source inspection does not authorize destination writes; reverse transfer is a separate operation.
- Mutating retries must be idempotent and retain exact operation identity and preconditions. A retry must not widen the authorized scope.
- Independently read back and verify any separately authorized future mutation.
- Audit decisions and results without storing credential values.

## Lifecycle

Retain #962: discover -> plan -> authorize -> execute -> verify -> reconcile/report. The Global Authorization Gate is the only decision point between plan and execute. Execution cannot authorize itself. Dispatch integrations call the same gate; they do not create parallel policy engines.

## Platform adapters

GitHub and GitLab may implement different provider-native mechanics, but must enforce identical policy meaning, scope, decision semantics, and audit fields. Unsupported actions remain denied.

## Current boundary

This is an offline schema/documentation contract only. It does not implement the cryptographic verifier, trusted issuer/key registry, revocation service, nonce store, credentials, provider clients, workflow bindings, or writer interception. It does not prove that every mutation-capable path is protected. Schema validity is not proof of issuer authenticity or permission. No live provider access or mutation is authorized.

## Required enforcement and acceptance evidence

Before enforcement can be claimed, require:

1. a verifier that validates signatures over a canonical, complete operation payload using trusted keys and explicit algorithm policy;
2. trusted issuer/key registration, key expiry/revocation handling, audience binding, clock-skew policy, and replay/nonce protection;
3. exact binding of actor, requester, operation ID, provider/host, resource, action, mutation class, direction, source/destination refs, expected object IDs, credential class, plan digest, and expiry;
4. interception at every writer, workflow dispatch, retry, recovery, child-process, and provider helper boundary;
5. fake-transport tests proving zero provider writes for absent, malformed, invalid-signature, untrusted/revoked-key, expired, replayed, stale-head, plan-drift, provider/direction/resource mismatch, and broadened-scope decisions;
6. a complete, revision-pinned writer/dispatch inventory and independent security review;
7. exact-head CI and separately authorized disposable-environment validation.

Live provider access, writer activation, mirror propagation, and production use remain separately authorized under #1011. A passing schema test or offline fixture suite is not production enforcement evidence.

## Explicit exclusions

No merge, live dispatch, provider API access, credential retrieval, settings/protection changes, secrets/tokens/variables, provider writes, mirror propagation, release, publication, deployment, production activation, or automatic conflict resolution.
