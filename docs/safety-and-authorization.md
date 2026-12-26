# Safety and authorization

## Default posture

- offline snapshot analysis only;
- no credentials or provider API clients;
- no repository/ref writes;
- no mirror creation or propagation;
- no automatic conflict resolution;
- no workflow dispatch to external providers;
- no merge, release, deployment, or production activation.

Every report states `execution_enabled: false`, `provider_accessed: false`, and `mutations_performed: false`.

## Authorization boundary

A parity result is not permission to mutate a provider. Any future write-capable operation must require a separately approved operation envelope with provider, repository, ref, direction, exact mutation scope, actor, expiry, idempotency key, rollback/checkpoint strategy, and auditable policy decision. A default-deny gate must reject absent, stale, ambiguous, or out-of-scope approval.

## Threat controls for future collectors

Use least-privilege read-only credentials, endpoint allowlists, bounded pagination, request timeouts, rate-limit handling, redirect/SSRF protections, response-size limits, secret redaction, provenance/freshness metadata, and safe handling of untrusted repository content. Never execute source repository code as part of discovery or validation.
