# Git-platform adapter contract

An adapter translates provider-specific records into provider-neutral observations. It must not choose the canonical source or override FSA authorization policy.

## Required normalized fields

- `provider_id`: stable configured provider identifier.
- `identity.host`, `namespace`, `repository`, `ref`: canonical provider object identity.
- `digest`: SHA-256 content/ref evidence with a documented digest scope.
- `authority`: declared authority label, not an authorization grant.
- `origin_id` and `source_commit`: provenance fields when available.
- `evidence`: redacted evidence metadata, never credentials.

## GitLab phase-one registration

The GitLab adapter source is the repository `Interested-Deving-1896/fork-sync-all-gitlab`, branch `unified/osp-ooc-global-root`. The branch exists, and its CI configuration was inspected during initial setup. Its immutable head SHA has not yet been verified. The manifest therefore explicitly records a branch pin and a null immutable commit.

## Requirements before live read-only collection

- verify the exact source commit SHA and review the complete source tree;
- define GitLab API endpoint and project allowlists;
- implement bounded pagination and detect incomplete enumeration;
- redact tokens, private URLs, and sensitive response fields;
- test 401/403, 404, 429, timeout, partial pagination, and malformed response cases;
- emit evidence freshness and collector version;
- keep provider access read-only and disable all mutation scopes.

## Future adapter compatibility

Future GitHub, Gitea, Forgejo, and other providers must satisfy the same contract and conformance fixtures. Provider-specific metadata may be retained under a namespaced extension only when it cannot change canonical comparison semantics.
