# Offline branch, tag, and release metadata parity

## Scope

This contract compares captured metadata for branch, tag, and release objects. Each record is keyed by provider-neutral host, namespace, repository, object type, and object name. It is separate from repository/ref content parity.

## Digest and identity rules

- metadata_sha256 is computed from canonical JSON for the captured metadata object (UTF-8, sorted keys, compact separators).
- object_id is retained only as provider-supplied provenance. Commit IDs, tag object IDs, release IDs, and ref targets are never treated as content digests.
- Adapters must normalize semantically equivalent fields before capture. Provider-specific fields that are not comparable should be omitted or placed in a separately versioned extension, not silently coerced.
- Branch metadata can include target commit identity and protection/default flags; tag metadata can include target type/identity and annotation/signature facts; release metadata can include tag name, title/body, draft/prerelease state, and publication metadata. Captured fields define the comparison scope.
- A metadata mismatch is divergent; missing/unsupported records or insufficient distinct providers are incomplete. No winner is selected.

## Safety

The analyzer reads JSON evidence only. It does not query providers, resolve tags, fetch assets, verify signatures, inspect branch protection live, alter refs, publish releases, or apply changes. Reports contain no actions, require approval, and keep provider access and mutation flags false. Empty evidence is incomplete, not proof of parity.

## Future collector requirements

A future collector needs explicit opt-in, least-privilege read-only scopes, bounded pagination, freshness and capture provenance, per-object error reporting, rate-limit/timeout handling, redaction, and independent review. Release assets and binary payloads are outside this metadata contract unless a later version adds explicit digest scope.
