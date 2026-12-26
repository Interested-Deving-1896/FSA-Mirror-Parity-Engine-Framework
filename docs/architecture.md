# Architecture

## Separation of responsibilities

- **Fork-Sync-All:** orchestration, repository governance, credential ownership, authorization, and existing mirror-chain authority.
- **FSA-MPEF core:** canonical identity, snapshot contracts, digest comparison, deterministic reports, and offline plan classification.
- **Provider adapter:** platform-specific identity and evidence translation. Adapters do not define global authority.
- **Policy:** declares accepted authority vocabulary and minimum evidence. Policy is not itself an authorization grant.

## Data flow

1. A future adapter may collect bounded, authenticated, read-only evidence after separate implementation review and authorization.
2. Evidence is normalized into the versioned snapshot contract.
3. The core validates required fields and groups observations by canonical repository/ref identity.
4. Digests and authority declarations are compared.
5. A deterministic report is emitted. Divergence, ambiguity, or missing evidence blocks planning.

The current implementation starts at step 2: it accepts a local captured JSON snapshot. It does not implement live collection.

## Integrity and identity

Repository identity is represented as host, namespace, repository, and ref. Digest comparison uses SHA-256 values supplied by the snapshot. The engine does not claim those digests are authentic; collection provenance, freshness, signatures, and pagination completeness remain future adapter responsibilities.
