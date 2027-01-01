# Exact-head evidence admission gate

**Status:** offline captured-evidence consumer; no provider client or production release authority.

## Purpose

This gate gives FSA a deterministic, fail-closed admission decision before a captured parity observation can be considered by the offline analysis engine. It binds the observation to exact resource identity, observed head, freshness, and pagination completeness.

## Input binding

The caller supplies the expected provider ID, canonical host, exact namespace/project path, exact ref name, and expected immutable head object ID. The evidence envelope must repeat provider, host, project path, and ref, and carry the exact observed head. Every record must remain bound to the expected project and ref and carry a SHA-256 digest. The caller must obtain the expected head independently from an authoritative, separately authorized source; this gate does not resolve refs.

## Admission requirements

Admission is denied for missing or unknown schema versions, any identity/head mismatch, missing records, malformed digests, partial/failed collection, pagination truncation, collection errors, invalid or timezone-naive timestamps, evidence more than 60 seconds in the future, evidence older than the configured freshness window, invalid bounds, or malformed pagination metadata.

The default freshness window is 900 seconds and the hard maximum is 86,400 seconds. Boolean values are not accepted as integer bounds. Reasons are stable, sorted, and deduplicated for reproducible CI.

An admitted result means only **eligible for offline analysis**. It is not proof that the provider was queried live, that the supplied capture is authentic, or that the mirror is equal. Evidence producer authentication and provenance remain independent trust requirements.

## Safety boundary

The result always has an empty action list and explicit false values for provider access, provider writes, mirror propagation, and release authorization. The gate performs no network requests, credential loading, ref resolution, workflow dispatch, mutation, merge, release, or deployment. FSA remains the sole orchestration and authorization authority under issue #1011.

## Integration sequence

1. A separately reviewed read-only collector emits a versioned evidence envelope with authenticated provenance and complete pagination.
2. FSA binds the requested repository/ref/head from its own run context.
3. This gate admits or denies the captured envelope.
4. Only admitted evidence proceeds to offline parity analysis.
5. FSA's pipeline policy blocks on denial, missing evidence, unsupported versions, stale captures, or any divergence.

This increment implements step 3 only. It does not implement the collector or claim a live release gate.
