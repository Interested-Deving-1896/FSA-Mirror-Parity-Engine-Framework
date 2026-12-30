# GitLab collector admission contract (offline only)

This stage defines a bounded, deny-by-default policy and an inert request-intent planner. It is **not** a GitLab collector and performs no HTTP requests.

## Contract

The policy requires explicit DNS-host and namespace/project allowlists, a fixed read-only resource vocabulary, and hard limits for pages, page size, request timeout, response size, and retries. Project paths are restricted to slash-separated slug components; traversal segments, empty components, URL syntax, whitespace, and single-component paths are rejected. Boolean values are not accepted as integer bounds. Redirects are disabled. The schema and runtime validator reject any policy that sets execution or authorization to true.

The dry-run planner emits only GET request intents for review. Its output explicitly states that execution, authorization, provider access, credential loading, and mutations are false. It does not construct URLs, load tokens, contact GitLab, or execute intents.

## Future collector admission requirements

A separately reviewed implementation would still need:
- exact endpoint/method allowlisting and strict URL construction;
- credential scope limited to read-only API access, with no token values in policy or logs;
- redirect denial, TLS verification, response-size enforcement, deadlines, and bounded retries;
- pagination exhaustion accounting and partial/failed evidence on any truncation;
- redaction of headers, URL query values, error bodies, and provider-specific secret fields;
- 401/403/404/429/5xx classification, rate-limit reset handling, and freshness metadata;
- independent security review and explicit authorization before any live provider access.

This change hardens only the offline policy validator and schema. It does not implement or authorize live operations. Existing captured-evidence validation remains the only path to parity observations.
