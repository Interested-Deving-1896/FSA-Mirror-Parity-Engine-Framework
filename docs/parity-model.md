# Parity model

Parity is evaluated for each canonical identity tuple: host, namespace, repository, and ref.

| Status | Meaning | Planner result |
|---|---|---|
| `equal` | At least the configured number of observations agree on SHA-256 and authority is recognized | Report only |
| `divergent` | Observed SHA-256 values disagree | Blocked; manual investigation |
| `incomplete` | Evidence, required fields, or minimum observations are missing | Blocked |
| `needs_review` | Authority is missing, ambiguous, or unrecognized | Blocked |

No timestamp-wins, source-wins, or automatic overwrite rule is implemented. The report lists declared authorities as evidence, but does not resolve conflicts.

The current engine expects snapshots to represent the same canonical object across providers. Adapter conformance tests must verify identity normalization, especially case, namespace path, URL encoding, default branches, tags, and host aliases, before live comparisons are trusted.
