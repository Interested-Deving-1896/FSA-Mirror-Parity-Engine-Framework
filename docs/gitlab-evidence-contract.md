# GitLab evidence envelope (offline contract)

This contract describes captured evidence only. No GitLab HTTP collector, credential loader, or live discovery path is included.

## Capture envelope

- Stable capture ID, UTC capture time, provider identifier, and collector version.
- Collection status: complete, partial, or failed.
- Pagination accounting: pages fetched, configured page limit, and whether more pages remain.
- Explicit errors, including retryability and HTTP status where known.
- Records carry project path, ref, SHA-256 content digest, optional commit provenance, origin, and declared authority.

A capture is complete only when pagination is exhausted within the declared bound and no collection errors remain. Partial and failed captures remain diagnostic evidence and cannot be promoted into parity observations.

## Digest semantics

A Git commit ID is provenance metadata, not a content digest. The adapter requires an explicit 64-character SHA-256 digest with a separately documented digest scope. This prevents accidental comparison of commit IDs, tree IDs, archive digests, and object-content digests as though they were interchangeable.

## Redaction

The offline redact helper recursively removes common credential fields and sanitizes recognized inline authorization values, GitLab/GitHub token formats, URL user-info, and sensitive URL query parameters before evidence is persisted or displayed. It preserves unrelated URL query parameters. This is defense in depth, not a guarantee that arbitrary proprietary or unknown secret formats are detected; collectors must still avoid capturing credentials in the first place and must apply provider-specific review to error bodies and response fields.

## Bounded collection requirements (future, not implemented)

A future live read-only collector must enforce endpoint and project allowlists, bounded page size and maximum page count, request deadlines, response-size limits, safe redirect handling, retry budgets, 401/403/404/429/5xx classification, and rate-limit reset metadata. It must mark the capture partial or failed whenever enumeration is truncated or any required page cannot be fetched. No live API calls are performed by this framework at this stage.

## Authorization

Evidence collection is not authorized by this schema. Any future provider access requires a separately reviewed and explicitly authorized read-only scope. Provider writes, mirror propagation, conflict resolution, and workflow dispatch remain disabled.
